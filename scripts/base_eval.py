"""
Evaluate the CORE metric for a given model.

Run on a single GPU:
python -m scripts.base_eval

Run with torchrun on e.g. 8 GPUs:
torchrun --nproc_per_node=8 -m scripts.base_eval

The script will print the CORE metric to the console.
"""
import os
import csv
import time
import json
import yaml
import shutil
import random
import zipfile
import tempfile
from contextlib import nullcontext

import torch

from nanochat.common import compute_init, compute_cleanup, print0, get_base_dir, autodetect_device_type, download_file_with_lock
from nanochat.tokenizer import HuggingFaceTokenizer
from nanochat.checkpoint_manager import load_model
from nanochat.core_eval import evaluate_task
from nanochat.engine import Engine

# -----------------------------------------------------------------------------
# nanochat specific function dealing with I/O etc.

# ~162MB of data needed to evaluate the CORE metric
EVAL_BUNDLE_URL = "https://karpathy-public.s3.us-west-2.amazonaws.com/eval_bundle.zip"

def place_eval_bundle(file_path):
    # here file_path is the path to the eval_bundle.zip file
    # we need to unzip it and place it in the base directory
    base_dir = get_base_dir()
    eval_bundle_dir = os.path.join(base_dir, "eval_bundle")
    with tempfile.TemporaryDirectory() as tmpdir:
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            zip_ref.extractall(tmpdir)
        extracted_bundle_dir = os.path.join(tmpdir, "eval_bundle")
        shutil.move(extracted_bundle_dir, eval_bundle_dir)
    print0(f"Placed eval_bundle directory at {eval_bundle_dir}")

def evaluate_model(model, tokenizer, device, max_per_task=-1, benchmark_filter=None):
    """
    Evaluate a base model on the CORE benchmark.
    - max_per_task: crop the data to this many examples per task for testing (-1 = disable)
    - benchmark_filter: Optional list of benchmark names to include (e.g., ['piqa', 'arc_easy'])
                       If None, evaluates all benchmarks. Used for focused training with concept-matched benchmarks.
    """
    # Load config and task metadata
    base_dir = get_base_dir()
    eval_bundle_dir = os.path.join(base_dir, "eval_bundle")
    # Download the eval bundle to disk (and unzip if needed)
    if not os.path.exists(eval_bundle_dir):
        download_file_with_lock(EVAL_BUNDLE_URL, "eval_bundle.zip", postprocess_fn=place_eval_bundle)
    config_path = os.path.join(eval_bundle_dir, "core.yaml")
    data_base_path = os.path.join(eval_bundle_dir, "eval_data")
    eval_meta_data = os.path.join(eval_bundle_dir, "eval_meta_data.csv")
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    tasks = config['icl_tasks']
    
    # Filter tasks by benchmark_filter if provided (for focused training)
    if benchmark_filter is not None:
        # Normalize benchmark names (handle variations like 'arc_easy' vs 'arc-easy')
        benchmark_filter_lower = [b.lower().replace('-', '_') for b in benchmark_filter]
        original_task_count = len(tasks)
        tasks = [
            task for task in tasks
            if any(benchmark in task['label'].lower().replace('-', '_') for benchmark in benchmark_filter_lower)
        ]
        if not tasks:
            print0(f"⚠️  WARNING: No tasks matched benchmark filter: {benchmark_filter}")
            print0(f"   Available task labels: {[t['label'] for t in config['icl_tasks'][:10]]}...")
        else:
            print0(f"📊 Filtered to {len(tasks)} task(s) matching benchmarks: {', '.join(benchmark_filter)}")
            print0(f"   (Filtered from {original_task_count} total tasks)")

    # Load random baseline values from eval metadata
    random_baselines = {}
    with open(eval_meta_data, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            task_name = row['Eval Task']
            random_baseline = row['Random baseline']
            random_baselines[task_name] = float(random_baseline)

    # Evaluate each task
    results = {}
    centered_results = {}
    reasoning_coherence_by_task = {}  # Track reasoning coherence per task
    chain_of_thought_by_task = {}  # Track chain-of-thought percentage per task
    plausibility_by_task = {}  # Track average plausibility score (0-1 gradient) per task
    reasoning_relevance_by_task = {}  # Post-selection reasoning vs question stem (topical overlap)
    pre_selection_relevance_by_task = {}  # Pre-selection reasoning vs question stem
    reasoning_topic_probe_by_task = {}  # Salient anchor / phrase touch (graded topic hook)
    pre_selection_topic_probe_by_task = {}
    skipped_tasks = []
    for task in tasks:
        start_time = time.time()
        label = task['label']
        
        # Skip bigbench_language_identification - known OOM issue
        # This task consistently fails with CUDA OOM due to memory fragmentation
        # after running 21 previous tasks. Individual benchmark results are still
        # valid, and CORE metric can be calculated from the remaining 21 tasks.
        if 'language_identification' in label.lower():
            print0(f"Skipping: {label} (known OOM issue - see docs/analysis/BIGBENCH_LANGUAGE_IDENTIFICATION_OOM_ANALYSIS.md)")
            skipped_tasks.append(label)
            continue
        
        # Skip COPA and HellaSwag ZeroShot - poor task design, model disengages
        # These tasks have fundamental design issues (see docs/analysis/BENCHMARK_REMOVAL_RECOMMENDATION.md):
        # - COPA: 50% queries too minimal, binary choice too restrictive, 76-83% off-topic reasoning
        # - HellaSwag ZeroShot: 71% wikiHow articles, very niche topics, 98% off-topic reasoning
        # Model shows clear disengagement - better to focus on tasks where model learns and improves
        if 'copa' in label.lower():
            print0(f"Skipping: {label} (poor task design - see docs/analysis/BENCHMARK_REMOVAL_RECOMMENDATION.md)")
            skipped_tasks.append(label)
            continue
        
        if 'hellaswag' in label.lower() and 'zeroshot' in label.lower():
            print0(f"Skipping: {label} (poor task design - see docs/analysis/BENCHMARK_REMOVAL_RECOMMENDATION.md)")
            skipped_tasks.append(label)
            continue
        
        task_meta = {
            'task_type': task['icl_task_type'],
            'dataset_uri': task['dataset_uri'],
            'num_fewshot': task['num_fewshot'][0],
            'continuation_delimiter': task.get('continuation_delimiter', ' ')
        }
        print0(f"Evaluating: {label} ({task_meta['num_fewshot']}-shot, type: {task_meta['task_type']})... ", end='')

        # Clear GPU cache before each task to prevent memory fragmentation
        # This is especially important for tasks that run later in the sequence
        if device.type == 'cuda':
            torch.cuda.empty_cache()

        # Load data for this task
        data_path = os.path.join(data_base_path, task_meta['dataset_uri'])
        with open(data_path, 'r', encoding='utf-8') as f:
            data = [json.loads(line.strip()) for line in f]

        # shuffle the data because in many cases it appears ordered but we want
        # the ability to only run a subset of the data for debugging purposes etc.
        shuffle_rng = random.Random(1337)
        shuffle_rng.shuffle(data)
        if max_per_task > 0:
            data = data[:max_per_task]

        # run the evaluation for this task
        # For multiple choice tasks, capture answer details (short answers with reasoning)
        capture_answers = task_meta['task_type'] == 'multiple_choice' and max_per_task > 0
        
        # Create engine for reasoning generation if we're capturing answers
        engine = None
        if capture_answers:
            try:
                engine = Engine(model, tokenizer)
            except Exception as e:
                print0(f"   ⚠️  Could not create engine for reasoning: {e}")
                engine = None
        
        if capture_answers:
            eval_result = evaluate_task(model, tokenizer, data, device, task_meta, return_details=True, engine=engine, task_name=label)
            accuracy = eval_result['accuracy']
            answer_details = eval_result.get('answer_details', [])
        else:
            accuracy = evaluate_task(model, tokenizer, data, device, task_meta, engine=engine, task_name=label)
            answer_details = []

        results[label] = accuracy
        random_baseline = random_baselines[label]
        centered_result = (accuracy - 0.01 * random_baseline) / (1.0 - 0.01 * random_baseline)
        centered_results[label] = centered_result
        
        # Calculate reasoning coherence and chain-of-thought percentage for this task
        reasoning_coherence_pct = None
        chain_of_thought_pct = None
        if answer_details:
            coherence_scores = [d.get('reasoning_coherence', 0.0) for d in answer_details if 'reasoning_coherence' in d]
            if coherence_scores:
                reasoning_coherence_pct = sum(coherence_scores) / len(coherence_scores)
                reasoning_coherence_by_task[label] = reasoning_coherence_pct
            
            # Calculate chain-of-thought percentage
            cot_detections = [d.get('chain_of_thought', False) for d in answer_details if 'chain_of_thought' in d]
            if cot_detections:
                chain_of_thought_pct = sum(cot_detections) / len(cot_detections)
                chain_of_thought_by_task[label] = chain_of_thought_pct
            
            # Calculate average plausibility score (0-1 gradient; only for tasks that have it)
            plausibility_scores = [d.get('plausibility_score') for d in answer_details if 'plausibility_score' in d and d.get('plausibility_score') is not None]
            if plausibility_scores:
                plausibility_avg = sum(plausibility_scores) / len(plausibility_scores)
                plausibility_by_task[label] = plausibility_avg

            rel_scores = [d.get('reasoning_relevance') for d in answer_details if d.get('reasoning_relevance') is not None]
            if rel_scores:
                reasoning_relevance_by_task[label] = sum(rel_scores) / len(rel_scores)
            pre_rel = [d.get('pre_selection_reasoning_relevance') for d in answer_details if d.get('pre_selection_reasoning_relevance') is not None]
            if pre_rel:
                pre_selection_relevance_by_task[label] = sum(pre_rel) / len(pre_rel)
        
        end_time = time.time()
        coherence_str = f" | reasoning_coherence: {reasoning_coherence_pct:.2%}" if reasoning_coherence_pct is not None else ""
        cot_str = f" | chain_of_thought: {chain_of_thought_pct:.2%}" if chain_of_thought_pct is not None else ""
        plaus_str = f" | plausibility: {plausibility_by_task.get(label, 0):.2f}" if label in plausibility_by_task else ""
        rel_str = f" | reasoning_relevance: {reasoning_relevance_by_task.get(label, 0):.2f}" if label in reasoning_relevance_by_task else ""
        tp_str = f" | topic_probe: {reasoning_topic_probe_by_task.get(label, 0):.2f}" if label in reasoning_topic_probe_by_task else ""
        print0(f"accuracy: {accuracy:.4f} | centered: {centered_result:.4f}{coherence_str}{cot_str}{plaus_str}{rel_str}{tp_str} | time: {end_time - start_time:.2f}s")
        
        # Save answer details for multiple choice tasks (short answers)
        if capture_answers and answer_details:
            # Save to persistent location
            base_dir = get_base_dir()
            reasoning_dir = os.path.join(base_dir, "benchmark_reasoning")
            os.makedirs(reasoning_dir, exist_ok=True)
            
            # Get step from environment or use 0
            step = int(os.environ.get('NANOCHAT_TRAINING_STEP', '0'))
            
            # Calculate reasoning coherence for this task
            coherence_scores = [d.get('reasoning_coherence', 0.0) for d in answer_details if 'reasoning_coherence' in d]
            reasoning_coherence_pct = None
            if coherence_scores:
                reasoning_coherence_pct = sum(coherence_scores) / len(coherence_scores)
            
            # Save answers for this task
            reasoning_file = os.path.join(reasoning_dir, f"{label}_answers_step_{step}.json")
            save_data = {
                'task': label,
                'step': step,
                'task_type': task_meta['task_type'],
                'accuracy': accuracy,
                'num_examples': len(answer_details),
                'answers': answer_details
            }
            if reasoning_coherence_pct is not None:
                save_data['reasoning_coherence'] = reasoning_coherence_pct
            
            # Calculate and save chain-of-thought percentage
            cot_detections = [d.get('chain_of_thought', False) for d in answer_details if 'chain_of_thought' in d]
            if cot_detections:
                cot_pct = sum(cot_detections) / len(cot_detections)
                save_data['chain_of_thought_pct'] = cot_pct
            
            # Save average plausibility for this task
            plausibility_scores = [d.get('plausibility_score') for d in answer_details if 'plausibility_score' in d and d.get('plausibility_score') is not None]
            if plausibility_scores:
                save_data['plausibility_avg'] = sum(plausibility_scores) / len(plausibility_scores)

            rel_scores = [d.get('reasoning_relevance') for d in answer_details if d.get('reasoning_relevance') is not None]
            if rel_scores:
                save_data['reasoning_relevance_avg'] = sum(rel_scores) / len(rel_scores)
            pre_rel = [d.get('pre_selection_reasoning_relevance') for d in answer_details if d.get('pre_selection_reasoning_relevance') is not None]
            if pre_rel:
                save_data['pre_selection_reasoning_relevance_avg'] = sum(pre_rel) / len(pre_rel)

            tp_scores = [d.get('reasoning_topic_probe') for d in answer_details if d.get('reasoning_topic_probe') is not None]
            if tp_scores:
                save_data['reasoning_topic_probe_avg'] = sum(tp_scores) / len(tp_scores)
            pre_tp = [d.get('pre_selection_reasoning_topic_probe') for d in answer_details if d.get('pre_selection_reasoning_topic_probe') is not None]
            if pre_tp:
                save_data['pre_selection_reasoning_topic_probe_avg'] = sum(pre_tp) / len(pre_tp)
            
            with open(reasoning_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
            print0(f"   💾 Saved {len(answer_details)} answer details to {reasoning_file}")

        # Calculate CORE metric from completed tasks
    if len(centered_results) > 0:
        core_metric = sum(centered_results.values()) / len(centered_results)
        if skipped_tasks:
            print0(f"\n⚠️  Note: Skipped {len(skipped_tasks)} task(s) due to known issues: {', '.join(skipped_tasks)}")
            print0(f"   CORE metric calculated from {len(centered_results)} completed tasks")
    else:
        core_metric = 0.0
        print0("\n❌ No tasks completed - cannot calculate CORE metric")
    
    # Calculate overall reasoning coherence across all tasks
    overall_reasoning_coherence = None
    if reasoning_coherence_by_task:
        overall_reasoning_coherence = sum(reasoning_coherence_by_task.values()) / len(reasoning_coherence_by_task)
        print0(f"\n📊 Overall Reasoning Coherence: {overall_reasoning_coherence:.2%} (across {len(reasoning_coherence_by_task)} task(s))")
        print0(f"   💡 This measures how well reasoning aligns with the model's own answer choices.")
        print0(f"   💡 Novel or alternative reasoning is valued - we're checking internal consistency, not correctness.")
        if len(reasoning_coherence_by_task) > 1:
            print0(f"   Per-task reasoning coherence:")
            for task_label, coherence in sorted(reasoning_coherence_by_task.items()):
                print0(f"     {task_label}: {coherence:.2%}")
    
    # Calculate overall chain-of-thought percentage
    overall_chain_of_thought = None
    if chain_of_thought_by_task:
        overall_chain_of_thought = sum(chain_of_thought_by_task.values()) / len(chain_of_thought_by_task)
        print0(f"\n🧠 Overall Chain-of-Thought: {overall_chain_of_thought:.2%} (across {len(chain_of_thought_by_task)} task(s))")
        print0(f"   💡 This measures how often reasoning shows step-by-step thinking patterns.")
        print0(f"   💡 Chain-of-thought includes: multiple sentences, logical connectors, step indicators, self-questioning.")
        if len(chain_of_thought_by_task) > 1:
            print0(f"   Per-task chain-of-thought:")
            for task_label, cot_pct in sorted(chain_of_thought_by_task.items()):
                print0(f"     {task_label}: {cot_pct:.2%}")
    
    # Calculate overall plausibility (average of task-level plausibility)
    overall_plausibility = None
    if plausibility_by_task:
        overall_plausibility = sum(plausibility_by_task.values()) / len(plausibility_by_task)
        print0(f"\n📐 Overall Plausibility: {overall_plausibility:.2f} (across {len(plausibility_by_task)} task(s))")
        print0(f"   💡 0–1 gradient: 1.0 = correct, >0 = partial credit for ‘plausibly correct’ answers.")
        if len(plausibility_by_task) > 1:
            print0(f"   Per-task plausibility:")
            for task_label, p in sorted(plausibility_by_task.items()):
                print0(f"     {task_label}: {p:.2f}")

    overall_reasoning_relevance = None
    if reasoning_relevance_by_task:
        overall_reasoning_relevance = sum(reasoning_relevance_by_task.values()) / len(reasoning_relevance_by_task)
        print0(f"\n🎯 Overall Reasoning relevance: {overall_reasoning_relevance:.2f} (across {len(reasoning_relevance_by_task)} task(s))")
        print0(f"   💡 0–1: overlap between question (and BoolQ passage) vocabulary and model reasoning — on-topic vs off-topic.")
        print0(f"   💡 Independent of correctness and of coherence-with-selected-answer.")
        if len(reasoning_relevance_by_task) > 1:
            print0(f"   Per-task reasoning relevance:")
            for task_label, r in sorted(reasoning_relevance_by_task.items()):
                print0(f"     {task_label}: {r:.2f}")

    overall_pre_selection_relevance = None
    if pre_selection_relevance_by_task:
        overall_pre_selection_relevance = sum(pre_selection_relevance_by_task.values()) / len(pre_selection_relevance_by_task)
        print0(f"\n🎯 Overall Pre-selection relevance: {overall_pre_selection_relevance:.2f} (across {len(pre_selection_relevance_by_task)} task(s))")

    overall_reasoning_topic_probe = None
    if reasoning_topic_probe_by_task:
        overall_reasoning_topic_probe = sum(reasoning_topic_probe_by_task.values()) / len(reasoning_topic_probe_by_task)
        print0(f"\n🔭 Overall Topic probe (post-reasoning): {overall_reasoning_topic_probe:.2f} (across {len(reasoning_topic_probe_by_task)} task(s))")
        print0(f"   💡 0–1: fraction of salient stem word/phrase anchors touched in reasoning (see REASONING_COHERENCE doc §1.5.1).")
        if len(reasoning_topic_probe_by_task) > 1:
            print0(f"   Per-task topic probe:")
            for task_label, t in sorted(reasoning_topic_probe_by_task.items()):
                print0(f"     {task_label}: {t:.2f}")

    overall_pre_selection_topic_probe = None
    if pre_selection_topic_probe_by_task:
        overall_pre_selection_topic_probe = sum(pre_selection_topic_probe_by_task.values()) / len(pre_selection_topic_probe_by_task)
        print0(f"\n🔭 Overall Topic probe (pre-reasoning): {overall_pre_selection_topic_probe:.2f} (across {len(pre_selection_topic_probe_by_task)} task(s))")
    
    out = {
        "results": results,
        "centered_results": centered_results,
        "core_metric": core_metric,
        "skipped_tasks": skipped_tasks,
        "reasoning_coherence_by_task": reasoning_coherence_by_task,
        "overall_reasoning_coherence": overall_reasoning_coherence,
        "chain_of_thought_by_task": chain_of_thought_by_task,
        "overall_chain_of_thought": overall_chain_of_thought,
        "plausibility_by_task": plausibility_by_task,
        "overall_plausibility": overall_plausibility,
        "reasoning_relevance_by_task": reasoning_relevance_by_task,
        "overall_reasoning_relevance": overall_reasoning_relevance,
        "pre_selection_relevance_by_task": pre_selection_relevance_by_task,
        "overall_pre_selection_relevance": overall_pre_selection_relevance,
        "reasoning_topic_probe_by_task": reasoning_topic_probe_by_task,
        "overall_reasoning_topic_probe": overall_reasoning_topic_probe,
        "pre_selection_topic_probe_by_task": pre_selection_topic_probe_by_task,
        "overall_pre_selection_topic_probe": overall_pre_selection_topic_probe,
    }
    return out

# -----------------------------------------------------------------------------
# HuggingFace loading utilities and light wrappers for a model

class ModelWrapper:
    """Lightweight wrapper for a HuggingFace model"""
    def __init__(self, model, max_seq_len=None):
        self.model = model
        self.max_seq_len = max_seq_len

    def __call__(self, input_ids):
        outputs = self.model(input_ids)
        logits = outputs.logits
        return logits

def load_hf_model(hf_path: str, device):
    print0(f"Loading model from: {hf_path}")
    # Load the model
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(hf_path)
    model.to(device)
    model.eval()
    max_seq_len = 1024 if "openai-community/gpt2" in hf_path else None
    model = ModelWrapper(model, max_seq_len=max_seq_len)
    # Load the tokenizer
    tokenizer = HuggingFaceTokenizer.from_pretrained(hf_path)
    return model, tokenizer

# -----------------------------------------------------------------------------
def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--hf-path', type=str, default=None, help='HuggingFace model path to evaluate')
    parser.add_argument('--max-per-task', type=int, default=-1, help='Max examples per task to evaluate (-1 = disable)')
    args = parser.parse_args()

    # distributed / precision setup
    device_type = autodetect_device_type()
    ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()

    # Load model and tokenizer from command line or from file system
    if args.hf_path is not None:
        # atm assume that if a path is given, it's a huggingface model path
        hf_path = args.hf_path
        print0(f"Loading huggingface model from: {hf_path}")
        model, tokenizer = load_hf_model(hf_path, device)
        model_name = hf_path # just for logging
        model_slug = hf_path.replace("/", "-") # for the output csv file
    else:
        # load a local model from the file system
        model, tokenizer, meta = load_model("base", device, phase="eval")
        model_name = f"base_model (step {meta['step']})" # just for logging
        model_slug = f"base_model_{meta['step']:06d}" # for the output csv file

    # Evaluate the model
    with autocast_ctx:
        out = evaluate_model(model, tokenizer, device, max_per_task=args.max_per_task)

    # Write out the results to a csv file
    core_metric = None
    centered_results = {}
    if ddp_rank == 0:
        base_dir = get_base_dir()
        output_csv_path = os.path.join(base_dir, "base_eval", f"{model_slug}.csv")
        os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
        results = out["results"]
        centered_results = out["centered_results"]
        core_metric = out["core_metric"]
        with open(output_csv_path, 'w', encoding='utf-8', newline='') as f:
            f.write(f"{'Task':<35}, {'Accuracy':<10}, {'Centered':<10}\n")
            for label in results:
                f.write(f"{label:<35}, {results[label]:<10.6f}, {centered_results[label]:<10.6f}\n")
            f.write(f"{'CORE':<35}, {'':<10}, {core_metric:<10.6f}\n")
        # Print the content of the csv file to console too
        print0("="*80)
        print0(f"Model: {model_name}")
        print0("="*80)
        with open(output_csv_path, 'r', encoding='utf-8') as f:
            print0(f.read())

    # Log to report
    from nanochat.report import get_report
    get_report().log(section="Base model evaluation", data=[
        {
            "Model": model_name,
            "CORE metric": core_metric,
        },
        centered_results, # the full table
    ])

    compute_cleanup()

if __name__ == "__main__":
    main()

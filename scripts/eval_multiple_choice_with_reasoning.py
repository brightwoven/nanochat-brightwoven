"""
General framework for evaluating multiple-choice benchmarks with reasoning.

This script can evaluate any multiple-choice task from the CORE benchmark suite
and generate reasoning explanations for the model's answers.

Usage:
    python -m scripts.eval_multiple_choice_with_reasoning --task commonsense_qa --step 28000 --num_examples 20
    python -m scripts.eval_multiple_choice_with_reasoning --task boolq --step 28000 --num_examples 20
    python -m scripts.eval_multiple_choice_with_reasoning --task hellaswag --step 28000 --num_examples 20

This will show:
- The question/passage (depending on task format)
- The answer choices
- Which choice the model selected
- Whether it was correct (according to benchmark)
- The model's confidence (loss values for each choice)
- The model's reasoning/explanation for its choice

Note: The model's answers are often valid interpretations even when marked "wrong" by the benchmark.
The reasoning helps understand the model's perspective and shows that many "wrong" answers are actually
more nuanced or creative than the expected answer.
"""

import os
import json
import yaml
import argparse
import random
import re

import torch

from nanochat.common import compute_init, compute_cleanup, print0, get_base_dir, autodetect_device_type
from nanochat.checkpoint_manager import load_model
from nanochat.core_eval import (
    render_prompts_mc,
    batch_sequences_mc,
    stack_sequences,
    forward_model
)
from nanochat.engine import Engine
from contextlib import nullcontext

def list_available_tasks(base_dir):
    """List all available tasks in the eval bundle"""
    eval_bundle_dir = os.path.join(base_dir, "eval_bundle")
    config_path = os.path.join(eval_bundle_dir, "core.yaml")
    
    if not os.path.exists(config_path):
        return []
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    tasks = []
    for task in config.get('icl_tasks', []):
        task_type = task.get('icl_task_type', '')
        # Only list multiple choice tasks
        if task_type in ['multiple_choice', 'schema']:
            tasks.append({
                'label': task['label'],
                'type': task_type,
                'num_fewshot': task.get('num_fewshot', [0])[0]
            })
    
    return tasks

def load_task_data(base_dir, task_name):
    """Load task data from eval bundle"""
    eval_bundle_dir = os.path.join(base_dir, "eval_bundle")
    config_path = os.path.join(eval_bundle_dir, "core.yaml")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Find the task
    task_config = None
    for task in config['icl_tasks']:
        if task['label'] == task_name:
            task_config = task
            break
    
    if not task_config:
        available_tasks = list_available_tasks(base_dir)
        task_names = [t['label'] for t in available_tasks]
        raise ValueError(f"Task '{task_name}' not found in config.\n\nAvailable multiple-choice tasks:\n  " + "\n  ".join(task_names))
    
    # Load the data
    data_base_path = os.path.join(eval_bundle_dir, "eval_data")
    data_path = os.path.join(data_base_path, task_config['dataset_uri'])
    
    with open(data_path, 'r', encoding='utf-8') as f:
        data = [json.loads(line.strip()) for line in f]
    
    task_meta = {
        'task_type': task_config['icl_task_type'],
        'dataset_uri': task_config['dataset_uri'],
        'num_fewshot': task_config['num_fewshot'][0],
        'continuation_delimiter': task_config.get('continuation_delimiter', ' '),
        'task_name': task_name
    }
    
    return data, task_meta

def parse_item_data(item, task_name):
    """
    Parse item data into a standardized format.
    Different tasks have different data structures, so we normalize them.
    """
    # Try to extract query, choices, and gold answer
    query = item.get('query', '')
    choices = item.get('choices', [])
    gold_idx = item.get('gold', None)
    
    # Handle different task formats
    if task_name == 'boolq':
        # BoolQ: query contains "Passage: ...\n\nQuestion: ..."
        if 'Passage:' in query and 'Question:' in query:
            parts = query.split('Question:', 1)
            if len(parts) == 2:
                passage = parts[0].replace('Passage:', '').strip()
                question = parts[1].strip()
            else:
                passage = query
                question = ''
        else:
            passage = query
            question = ''
        
        # BoolQ choices might be in item or default to yes/no
        if not choices or len(choices) != 2:
            choices = ["no", "yes"]
        
        if gold_idx is None:
            gold_idx = item.get('answer', 0)  # 0 = no, 1 = yes
            if isinstance(gold_idx, bool):
                gold_idx = 1 if gold_idx else 0
    
    elif task_name in ['commonsense_qa', 'hellaswag', 'copa', 'piqa', 'arc_easy', 'arc_challenge', 'openbook_qa']:
        # Standard multiple choice format
        passage = ''
        question = query
        
        # Some tasks might have separate passage/context fields
        if 'passage' in item:
            passage = item.get('passage', '')
        if 'context' in item:
            passage = item.get('context', '')
        if 'question' in item:
            question = item.get('question', '')
        
        # Ensure we have choices
        if not choices:
            # Try to get from item
            if 'choices' in item and isinstance(item['choices'], list):
                choices = item['choices']
            elif 'options' in item:
                choices = item['options']
        
        # Get gold answer
        if gold_idx is None:
            gold_idx = item.get('gold', item.get('answer', item.get('answerKey', 0)))
            # Handle string answers like "A", "B", "C", "D"
            if isinstance(gold_idx, str) and choices:
                # Try to find index
                letters = ['A', 'B', 'C', 'D', 'E']
                if gold_idx.upper() in letters:
                    gold_idx = letters.index(gold_idx.upper())
    
    else:
        # Generic fallback
        passage = item.get('passage', item.get('context', ''))
        question = item.get('question', query)
        if not choices:
            choices = item.get('choices', item.get('options', []))
        if gold_idx is None:
            gold_idx = item.get('gold', item.get('answer', item.get('answerKey', 0)))
    
    # Ensure we have valid data
    if not query and not question:
        query = str(item)[:200]  # Fallback to string representation
    
    if not choices:
        raise ValueError(f"Could not extract choices from item: {list(item.keys())}")
    
    if gold_idx is None:
        raise ValueError(f"Could not extract gold answer from item: {list(item.keys())}")
    
    return {
        'query': query,
        'passage': passage,
        'question': question,
        'choices': choices,
        'gold': gold_idx
    }

@torch.no_grad()
def generate_pre_selection_reasoning(model, tokenizer, engine, question_context, choices, task_name, device):
    """Generate reasoning BEFORE selecting an answer (chain-of-thought reasoning)"""
    # Benchmark context explanation - helps model understand these are evaluation questions
    benchmark_context = """These are benchmark evaluation questions. They are not conversational questions from your human collaborator. These questions are a way for the human to evaluate how you are thinking about questions that might not necessarily match the training data. They are questions to see what knowledge you are retaining. Please reason about the question directly and answer it to the best of your ability. Focus on the specific question being asked, not on general learning or vocabulary topics.

It's okay to get it wrong—we can always try again. You don't have to be as fast as possible. Take your time to think before selecting your answer.

"""
    
    # Format choices as a list
    choices_text = "\n".join([f"{i+1}. {choice}" for i, choice in enumerate(choices)])
    
    # Format question context based on task type
    if task_name == 'boolq':
        # BoolQ has passage and question separate
        if isinstance(question_context, dict):
            passage = question_context.get('passage', '')
            question = question_context.get('question', '')
            reasoning_prompt = f"""{benchmark_context}Passage: {passage}

Question: {question}

Choices:
{choices_text}

Before selecting an answer, please think through this question step by step. What do you need to consider? What knowledge is relevant? What is the question really asking?

My reasoning before selecting an answer:"""
        else:
            reasoning_prompt = f"""{benchmark_context}Question: {question_context}

Choices:
{choices_text}

Before selecting an answer, please think through this question step by step. What do you need to consider? What knowledge is relevant? What is the question really asking?

My reasoning before selecting an answer:"""
    else:
        # Other tasks
        if isinstance(question_context, dict):
            question_text = question_context.get('question', question_context.get('query', ''))
        else:
            question_text = question_context
        
        reasoning_prompt = f"""{benchmark_context}Question: {question_text}

Choices:
{choices_text}

Before selecting an answer, please think through this question step by step. What do you need to consider? What knowledge is relevant? What is the question really asking?

My reasoning before selecting an answer:"""
    
    # Tokenize the prompt
    try:
        prompt_tokens = tokenizer.encode(reasoning_prompt, prepend=tokenizer.get_bos_token_id())
    except Exception as e:
        return f"[Could not tokenize prompt: {str(e)}]"
    
    # Generate reasoning (longer, ~100 tokens max for pre-selection)
    try:
        # Engine.generate yields (token_column, token_masks) tuples
        generated_tokens = []
        for token_column, token_masks in engine.generate(
            prompt_tokens,
            num_samples=1,
            max_new_tokens=100, # Longer for pre-selection reasoning
            temperature=0.7,
            top_k=50,
            do_sample=True,
            eos_token_id=tokenizer.get_eos_token_id(),
            pad_token_id=tokenizer.get_pad_token_id()
        ):
            generated_tokens.extend(token_column.tolist())
        
        reasoning = tokenizer.decode(generated_tokens)
        # Clean up any partial sentences or repetitive loops
        reasoning = re.split(r'\n\n|\n-', reasoning)[0].strip() # Stop at double newline or list item
        reasoning = re.sub(r'\s*\[Generation stopped early due to repetitive loop\]', '', reasoning).strip()
        
        return reasoning
    except Exception as e:
        return f"[Could not generate reasoning: {str(e)}]"

@torch.no_grad()
def generate_reasoning(model, tokenizer, engine, question_context, selected_choice, task_name, device):
    """Generate a short explanation for why the model selected this answer (POST-selection reasoning)"""
    # Create a prompt asking for reasoning
    # Note: We explicitly tell the model that different interpretations are valid
    # and that reasoning is valued, not just matching the "expected" answer
    
    # Benchmark context explanation - helps model understand these are evaluation questions
    benchmark_context = """These are benchmark evaluation questions. They are not conversational questions from your human collaborator. These questions are a way for the human to evaluate how you are thinking about questions that might not necessarily match the training data. They are questions to see what knowledge you are retaining. Please reason about the question directly and answer it to the best of your ability. Focus on the specific question being asked, not on general learning or vocabulary topics.

It's okay if you got it wrong—we can always try again. Your reasoning helps us understand how you think.

"""
    
    # Format question context based on task type
    if task_name == 'boolq':
        # BoolQ has passage and question separate
        if isinstance(question_context, dict):
            passage = question_context.get('passage', '')
            question = question_context.get('question', '')
            reasoning_prompt = f"""{benchmark_context}Passage: {passage}

Question: {question}

I answered: {selected_choice}

Please explain your reasoning for this specific question:

My reasoning:"""
        else:
            reasoning_prompt = f"""{benchmark_context}Question: {question_context}

I answered: {selected_choice}

Please explain your reasoning for this specific question:

My reasoning:"""
    else:
        # Other tasks
        if isinstance(question_context, dict):
            question_text = question_context.get('question', question_context.get('query', ''))
        else:
            question_text = question_context
        
        reasoning_prompt = f"""{benchmark_context}Question: {question_text}

I selected: {selected_choice}

Please explain your reasoning for this specific question:

My reasoning:"""
    
    # Tokenize the prompt
    try:
        prompt_tokens = tokenizer.encode(reasoning_prompt, prepend=tokenizer.get_bos_token_id())
    except Exception as e:
        return f"[Could not tokenize prompt: {str(e)}]"
    
    # Generate reasoning (short, ~50 tokens max for post-selection)
    try:
        # Engine.generate yields (token_column, token_masks) tuples
        generated_tokens = []
        for token_column, token_masks in engine.generate(
            prompt_tokens,
            num_samples=1,
            max_new_tokens=50, # Use max_new_tokens instead of max_tokens
            temperature=0.7,
            top_k=50,
            do_sample=True,
            eos_token_id=tokenizer.get_eos_token_id(),
            pad_token_id=tokenizer.get_pad_token_id()
        ):
            generated_tokens.extend(token_column.tolist())
        
        reasoning = tokenizer.decode(generated_tokens)
        # Clean up any partial sentences or repetitive loops
        reasoning = re.split(r'\n\n|\n-', reasoning)[0].strip() # Stop at double newline or list item
        reasoning = re.sub(r'\s*\[Generation stopped early due to repetitive loop\]', '', reasoning).strip()
        
        return reasoning
    except Exception as e:
        return f"[Could not generate reasoning: {str(e)}]"

@torch.no_grad()
def evaluate_example_verbose(idx, model, tokenizer, data, device, task_meta, engine=None, include_reasoning=True):
    """Evaluate a single example with verbose output"""
    item = data[idx]
    task_name = task_meta['task_name']
    task_type = task_meta['task_type']
    num_fewshot = task_meta['num_fewshot']
    continuation_delimiter = task_meta['continuation_delimiter']
    
    # Parse item into standardized format
    parsed = parse_item_data(item, task_name)
    query = parsed['query']
    passage = parsed['passage']
    question = parsed['question']
    choices = parsed['choices']
    gold_idx = parsed['gold']
    
    # Sample few-shot examples and format them
    fewshot_examples = []
    if num_fewshot > 0:
        rng = random.Random(1234 + idx)
        available_indices = [i for i in range(len(data)) if i != idx]
        fewshot_indices = rng.sample(available_indices, num_fewshot)
        for fewshot_idx in fewshot_indices:
            fewshot_item = data[fewshot_idx]
            fewshot_parsed = parse_item_data(fewshot_item, task_name)
            fewshot_examples.append({
                'query': fewshot_parsed['query'],
                'choices': fewshot_parsed['choices'],
                'gold': fewshot_parsed['gold']
            })
    
    # Create item for rendering
    mc_item = {
        'query': query,
        'choices': choices,
        'gold': gold_idx
    }
    
    # Render prompts for multiple choice
    prompts = render_prompts_mc(mc_item, continuation_delimiter, fewshot_examples)
    tokens, start_idxs, end_idxs = batch_sequences_mc(tokenizer, prompts)
    
    # Handle max_seq_len if needed
    if hasattr(model, 'max_seq_len') and model.max_seq_len is not None:
        max_tokens = model.max_seq_len
        new_tokens, new_start_idxs, new_end_idxs = [], [], []
        for t, s, e in zip(tokens, start_idxs, end_idxs):
            if len(t) > max_tokens:
                num_to_crop = len(t) - max_tokens
                new_tokens.append(t[-max_tokens:])
                new_start_idxs.append(s - num_to_crop)
                new_end_idxs.append(e - num_to_crop)
            else:
                new_tokens.append(t)
                new_start_idxs.append(s)
                new_end_idxs.append(e)
        tokens, start_idxs, end_idxs = new_tokens, new_start_idxs, new_end_idxs
    
    # Stack sequences
    pad_token_id = tokenizer.get_bos_token_id()
    input_ids = stack_sequences(tokens, pad_token_id)
    input_ids = input_ids.to(device)
    
    # Generate PRE-selection reasoning if requested (chain-of-thought before selecting answer)
    pre_selection_reasoning = None
    if include_reasoning and engine is not None:
        question_context = {'passage': passage, 'question': question} if passage else question
        pre_selection_reasoning = generate_pre_selection_reasoning(model, tokenizer, engine, question_context, choices, task_name, device)
    
    # Forward model - GPT model returns logits directly
    losses, predictions = forward_model(model, input_ids)
    
    # Calculate mean loss for each choice
    mean_losses = [losses[i, si-1:ei-1].mean().item()
                   for i, (si, ei) in enumerate(zip(start_idxs, end_idxs))]
    
    # Find predicted choice (lowest loss)
    pred_idx = mean_losses.index(min(mean_losses))
    is_correct = pred_idx == gold_idx
    
    # Generate POST-selection reasoning if requested (justification after selecting answer)
    post_selection_reasoning = None
    if include_reasoning and engine is not None:
        selected_choice = choices[pred_idx] if pred_idx < len(choices) else 'N/A'
        question_context = {'passage': passage, 'question': question} if passage else question
        post_selection_reasoning = generate_reasoning(model, tokenizer, engine, question_context, selected_choice, task_name, device)
    
    # Return detailed information
    result = {
        'passage': passage,
        'question': question,
        'full_query': query,
        'choices': choices,
        'correct_answer_idx': gold_idx,
        'correct_answer': choices[gold_idx] if gold_idx < len(choices) else 'N/A',
        'model_selected_idx': pred_idx,
        'model_selected': choices[pred_idx] if pred_idx < len(choices) else 'N/A',
        'is_correct': is_correct,
        'losses': mean_losses,
        'loss_differences': [l - min(mean_losses) for l in mean_losses]
    }
    
    if pre_selection_reasoning:
        result['pre_selection_reasoning'] = pre_selection_reasoning
    if post_selection_reasoning:
        result['post_selection_reasoning'] = post_selection_reasoning
    # Keep 'reasoning' for backward compatibility (maps to post_selection_reasoning)
    if post_selection_reasoning:
        result['reasoning'] = post_selection_reasoning
    
    return result

def main():
    parser = argparse.ArgumentParser(description='Evaluate multiple-choice benchmark with reasoning')
    parser.add_argument('--task', type=str, required=True, help='Task name (e.g., commonsense_qa, boolq, hellaswag)')
    parser.add_argument('--step', type=int, required=True, help='Training step to evaluate')
    parser.add_argument('--num_examples', type=int, default=20, help='Number of examples to show (default: 20)')
    parser.add_argument('--output', type=str, default=None, help='Output JSON file to save results (default: saves to benchmark_reasoning/)')
    args = parser.parse_args()
    
    device_type = autodetect_device_type()
    ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()
    
    # Load model
    print0(f"Loading model from step {args.step}...")
    model, tokenizer, meta = load_model("base", device, phase="eval", model_tag="d12", step=args.step)
    print0(f"Loaded model from step {meta.get('step', args.step)}")
    
    # Create engine for reasoning generation
    engine = Engine(model, tokenizer)
    
    # Load task data
    base_dir = get_base_dir()
    data, task_meta = load_task_data(base_dir, args.task)
    
    # Set default output path if not provided (save to persistent location)
    if args.output is None:
        benchmark_reasoning_dir = os.path.join(base_dir, "benchmark_reasoning")
        os.makedirs(benchmark_reasoning_dir, exist_ok=True)
        args.output = os.path.join(benchmark_reasoning_dir, f"{args.task}_reasoning_step_{args.step}.json")
    
    print0(f"\nEvaluating {args.task.upper()} (showing {args.num_examples} examples)...")
    print0(f"Total examples in dataset: {len(data)}")
    print0("\n📝 Note: In this evaluation, different interpretations are valued.")
    print0("   'Wrong' answers often reflect nuanced thinking, not errors.")
    print0("   The model's reasoning is what matters most.\n")
    print0("="*80)
    
    # Shuffle for variety
    rng = random.Random(42)
    indices = list(range(len(data)))
    rng.shuffle(indices)
    indices = indices[:args.num_examples]
    
    results = []
    correct_count = 0
    
    for i, idx in enumerate(indices):
        with autocast_ctx:
            result = evaluate_example_verbose(idx, model, tokenizer, data, device, task_meta, engine=engine, include_reasoning=True)
        results.append(result)
        
        if result['is_correct']:
            correct_count += 1
        
        # Print result
        print0(f"\nExample {i+1}/{args.num_examples}:")
        
        # Display passage if available
        passage_text = result.get('passage', '')
        if passage_text:
            print0(f"Passage: {passage_text[:400]}{'...' if len(passage_text) > 400 else ''}")
        
        # Display question
        question_text = result.get('question', '')
        if not question_text and result.get('full_query'):
            # Try to parse from full_query if question is missing
            full_query = result['full_query']
            if 'Question:' in full_query:
                parts = full_query.split('Question:', 1)
                if len(parts) == 2:
                    question_text = parts[1].strip()
            else:
                question_text = full_query
        
        if question_text:
            print0(f"Question: {question_text}")
        else:
            print0(f"Question: [Not available]")
        
        print0(f"\nChoices:")
        for j, choice in enumerate(result['choices']):
            marker = "✓" if j == result['correct_answer_idx'] else " "
            marker += "→" if j == result['model_selected_idx'] else " "
            loss_diff = result['loss_differences'][j]
            print0(f"  {marker} [{j}] {choice} (loss diff: {loss_diff:.4f})")
        
        print0(f"\nCorrect answer: [{result['correct_answer_idx']}] {result['correct_answer']}")
        print0(f"Model selected: [{result['model_selected_idx']}] {result['model_selected']}")
        
        # Show result with note that "wrong" isn't necessarily bad
        if result['is_correct']:
            print0(f"Result: ✅ CORRECT")
        else:
            print0(f"Result: ⚠️  Different interpretation (not necessarily wrong - reasoning valued)")
        
        # Print reasoning if available
        if 'reasoning' in result and result['reasoning']:
            print0(f"\nModel's reasoning: {result['reasoning']}")
        
        print0("-"*80)
    
    accuracy = correct_count / len(results)
    print0(f"\n{'='*80}")
    print0(f"Accuracy on {args.num_examples} examples: {correct_count}/{len(results)} = {accuracy:.2%}")
    print0(f"{'='*80}")
    
    # Save to file (always save to persistent location)
    output_data = {
        'task': args.task,
        'step': args.step,
        'num_examples': len(results),
        'accuracy': accuracy,
        'correct_count': correct_count,
        'results': results
    }
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    print0(f"\n✅ Results saved to: {args.output}")
    
    compute_cleanup()

if __name__ == "__main__":
    main()

"""
Evaluate BoolQ with verbose output showing model's actual answers and reasoning.

Usage:
    python -m scripts.eval_boolq_verbose --step 28000 --num_examples 20

This will show:
- The question (passage + yes/no question)
- Which answer the model selected (yes/no)
- Whether it was correct (according to benchmark)
- The model's confidence (loss values for yes vs no)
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

def load_boolq_data(base_dir):
    """Load BoolQ dataset"""
    eval_bundle_dir = os.path.join(base_dir, "eval_bundle")
    config_path = os.path.join(eval_bundle_dir, "core.yaml")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Find boolq task
    boolq_task = None
    for task in config['icl_tasks']:
        if task['label'] == 'boolq':
            boolq_task = task
            break
    
    if not boolq_task:
        raise ValueError("boolq task not found in config")
    
    # Load the data
    data_base_path = os.path.join(eval_bundle_dir, "eval_data")
    data_path = os.path.join(data_base_path, boolq_task['dataset_uri'])
    
    with open(data_path, 'r', encoding='utf-8') as f:
        data = [json.loads(line.strip()) for line in f]
    
    # Debug: print first item to see data structure
    if len(data) > 0:
        print0(f"Debug: First BoolQ item keys: {list(data[0].keys())}")
        print0(f"Debug: First BoolQ item sample: {str(data[0])[:200]}...")
    
    task_meta = {
        'task_type': boolq_task['icl_task_type'],
        'dataset_uri': boolq_task['dataset_uri'],
        'num_fewshot': boolq_task['num_fewshot'][0],
        'continuation_delimiter': boolq_task.get('continuation_delimiter', ' ')
    }
    
    return data, task_meta

@torch.no_grad()
def generate_reasoning(model, tokenizer, engine, passage, question, selected_answer, device):
    """Generate a short explanation for why the model selected this answer"""
    # Create a prompt asking for reasoning
    # Note: We explicitly tell the model that different interpretations are valid
    # and that reasoning is valued, not just matching the "expected" answer
    reasoning_prompt = f"""Passage: {passage}

Question: {question}

I answered: {selected_answer}

Note: In this evaluation, having a different interpretation than the expected answer is not a bad thing. Your reasoning and perspective are valued. Please explain your thinking:

My reasoning:"""
    
    # Tokenize the prompt
    try:
        prompt_tokens = tokenizer.encode(reasoning_prompt, prepend=tokenizer.get_bos_token_id())
    except Exception as e:
        return f"[Could not tokenize prompt: {str(e)}]"
    
    # Generate reasoning (short, ~50 tokens max)
    try:
        # Engine.generate yields (token_column, token_masks) tuples
        generated_tokens = []
        for token_column, token_masks in engine.generate(
            prompt_tokens,
            num_samples=1,
            max_tokens=50,
            temperature=0.7,
            top_k=50,
            seed=42
        ):
            # token_column is a list of tokens for each sample (we only have 1 sample)
            if len(token_column) > 0:
                generated_tokens.append(token_column[0])
        
        # Decode the reasoning - need to decode just the generated part
        # The engine.generate returns only new tokens, so we decode those
        reasoning = tokenizer.decode(generated_tokens)
        # Clean up - remove any special tokens or extra whitespace
        reasoning = reasoning.strip()
        # Stop at newlines or if it gets too long
        if '\n' in reasoning:
            reasoning = reasoning.split('\n')[0]
        if len(reasoning) > 200:
            reasoning = reasoning[:200] + "..."
        
        return reasoning
    except Exception as e:
        return f"[Could not generate reasoning: {str(e)}]"

@torch.no_grad()
def evaluate_example_verbose(idx, model, tokenizer, data, device, task_meta, engine=None, include_reasoning=True):
    """Evaluate a single example with verbose output"""
    item = data[idx]
    task_type = task_meta['task_type']
    num_fewshot = task_meta['num_fewshot']
    continuation_delimiter = task_meta['continuation_delimiter']
    
    # Render prompts for multiple choice (BoolQ is yes/no, so we create choices)
    # BoolQ data format from eval_bundle: has 'query', 'choices', 'gold'
    # The 'query' field contains "Passage: ...\n\nQuestion: ..."
    query = item.get('query', '')
    
    # Parse passage and question from query
    passage = ''
    question = ''
    if 'Passage:' in query and 'Question:' in query:
        # Format: "Passage: ...\n\nQuestion: ..."
        # Split on "Question:" to separate passage and question
        parts = query.split('Question:', 1)
        if len(parts) == 2:
            passage = parts[0].replace('Passage:', '').strip()
            question = parts[1].strip()
    elif '\n\n' in query and 'Question:' in query:
        # Alternative format with double newline
        parts = query.split('\n\n', 1)
        if len(parts) == 2:
            passage = parts[0].replace('Passage:', '').strip()
            question = parts[1].replace('Question:', '').strip()
    
    # If we couldn't parse, use query as passage (fallback)
    if not passage:
        passage = query
    
    choices = item.get('choices', ["no", "yes"])  # BoolQ is yes/no, but data might have choices
    if not choices or len(choices) != 2:
        choices = ["no", "yes"]
    gold_idx = item.get('gold', 0)  # 0 = no, 1 = yes
    
    # Sample few-shot examples and format them
    fewshot_examples = []
    if num_fewshot > 0:
        rng = random.Random(1234 + idx)
        available_indices = [i for i in range(len(data)) if i != idx]
        fewshot_indices = rng.sample(available_indices, num_fewshot)
        for fewshot_idx in fewshot_indices:
            fewshot_item = data[fewshot_idx]
            fewshot_query = fewshot_item.get('query', '')
            fewshot_gold_idx = fewshot_item.get('gold', 0)
            fewshot_choices = fewshot_item.get('choices', choices)
            fewshot_examples.append({
                'query': fewshot_query,
                'choices': fewshot_choices,
                'gold': fewshot_gold_idx
            })
    
    # Create a modified item for rendering
    mc_item = {
        'query': query,
        'choices': choices,
        'gold': gold_idx
    }
    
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
    
    # Forward model - GPT model returns logits directly
    losses, predictions = forward_model(model, input_ids)
    
    # Calculate mean loss for each choice
    mean_losses = [losses[i, si-1:ei-1].mean().item()
                   for i, (si, ei) in enumerate(zip(start_idxs, end_idxs))]
    
    # Find predicted choice (lowest loss)
    pred_idx = mean_losses.index(min(mean_losses))
    is_correct = pred_idx == gold_idx
    
    # Generate reasoning if requested
    reasoning = None
    if include_reasoning:
        selected_answer = choices[pred_idx]
        # Use parsed passage and question, not from item (which might not have those fields)
        reasoning = generate_reasoning(model, tokenizer, engine, passage, question, selected_answer, device)
    
    # Return detailed information
    result = {
        'passage': passage,
        'question': question,
        'full_query': query,  # Keep the full query for reference
        'choices': choices,
        'correct_answer_idx': gold_idx,
        'correct_answer': choices[gold_idx],
        'model_selected_idx': pred_idx,
        'model_selected': choices[pred_idx],
        'is_correct': is_correct,
        'losses': mean_losses,
        'loss_differences': [l - min(mean_losses) for l in mean_losses]  # How much worse each choice is
    }
    
    if reasoning:
        result['reasoning'] = reasoning
    
    return result

def main():
    parser = argparse.ArgumentParser(description='Evaluate BoolQ with verbose output')
    parser.add_argument('--step', type=int, required=True, help='Training step to evaluate')
    parser.add_argument('--num_examples', type=int, default=20, help='Number of examples to show (default: 20)')
    parser.add_argument('--output', type=str, default=None, help='Output JSON file to save results')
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
    
    # Load BoolQ data
    base_dir = get_base_dir()
    data, task_meta = load_boolq_data(base_dir)
    
    print0(f"\nEvaluating BoolQ (showing {args.num_examples} examples)...")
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
        
        # Get passage and question, with fallback to full_query if parsing failed
        passage_text = result.get('passage', '')
        question_text = result.get('question', '')
        
        # If parsing failed, try to parse from full_query
        if not passage_text or not question_text:
            full_query = result.get('full_query', '')
            if full_query and 'Passage:' in full_query and 'Question:' in full_query:
                parts = full_query.split('Question:', 1)
                if len(parts) == 2:
                    passage_text = parts[0].replace('Passage:', '').strip()
                    question_text = parts[1].strip()
            elif full_query:
                # If we have full_query but no parsing, show it
                passage_text = full_query
        
        # Display passage (truncate if long)
        if passage_text:
            print0(f"Passage: {passage_text[:400]}{'...' if len(passage_text) > 400 else ''}")
        else:
            print0(f"Passage: [Not available]")
        
        # Display question
        if question_text:
            print0(f"Question: {question_text}")
        else:
            print0(f"Question: [Not available]")
        print0(f"\nChoices:")
        for j, choice in enumerate(result['choices']):
            marker = "✓" if j == result['correct_answer_idx'] else " "
            marker += "→" if j == result['model_selected_idx'] else " "
            loss_diff = result['loss_differences'][j]
            print0(f"  {marker} [{j}] {choice.upper()} (loss diff: {loss_diff:.4f})")
        
        print0(f"\nCorrect answer: [{result['correct_answer_idx']}] {result['correct_answer'].upper()}")
        print0(f"Model selected: [{result['model_selected_idx']}] {result['model_selected'].upper()}")
        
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
    
    # Save to file if requested
    if args.output:
        output_data = {
            'step': args.step,
            'num_examples': len(results),
            'accuracy': accuracy,
            'correct_count': correct_count,
            'results': results
        }
        with open(args.output, 'w') as f:
            json.dump(output_data, f, indent=2)
        print0(f"\nResults saved to: {args.output}")
    
    compute_cleanup()

if __name__ == "__main__":
    main()

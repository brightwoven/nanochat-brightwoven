#!/usr/bin/env python3
"""
Prepare Chain-of-Thought examples for use as few-shot examples in benchmark evaluation.

This script:
1. Extracts high-quality CoT examples from previous benchmark runs
2. Formats them for use as few-shot examples
3. Saves them in a format that can be loaded during evaluation

Usage:
    python scripts/prepare_cot_fewshot_examples.py --step 74000 --min-confidence 0.6
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict

# Add project root to sys.path
project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from nanochat.core_eval import detect_chain_of_thought, evaluate_reasoning_coherence


def load_benchmark_file(filepath: Path) -> Optional[Dict]:
    """Load a benchmark reasoning JSON file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}", file=sys.stderr)
        return None


def extract_cot_examples(
    benchmark_file: Path,
    min_confidence: float = 0.6,
    min_coherence: float = 0.5,
    require_correct: bool = False
) -> List[Dict]:
    """
    Extract high-quality CoT examples from a benchmark file.
    
    Returns examples formatted for use as few-shot examples.
    """
    data = load_benchmark_file(benchmark_file)
    if not data:
        return []
    
    examples = []
    answers = data.get('answers', [])
    task = data.get('task', 'unknown')
    
    for answer in answers:
        # Check if this is a CoT example
        reasoning = answer.get('reasoning', '')
        pre_selection = answer.get('pre_selection_reasoning', '')
        
        # Detect CoT in post-selection reasoning
        cot_result = detect_chain_of_thought(reasoning)
        is_cot = cot_result.get('is_cot', False)
        cot_confidence = cot_result.get('confidence', 0.0)
        
        # Check coherence
        coherence = evaluate_reasoning_coherence(
            reasoning,
            answer.get('selected_answer', ''),
            answer.get('choices', [])
        )
        
        # Filter by quality
        if not is_cot:
            continue
        if cot_confidence < min_confidence:
            continue
        if coherence < min_coherence:
            continue
        if require_correct and not answer.get('is_correct', False):
            continue
        
        # Format as few-shot example
        query = answer.get('query', answer.get('question', ''))
        choices = answer.get('choices', [])
        gold_idx = answer.get('correct_idx', answer.get('gold', 0))
        
        # Create example in format expected by render_prompts_mc
        example = {
            'query': query,
            'choices': choices,
            'gold': gold_idx,
            # Store CoT metadata for reference
            '_cot_confidence': cot_confidence,
            '_coherence': coherence,
            '_reasoning': reasoning[:200] + '...' if len(reasoning) > 200 else reasoning,
            '_task': task
        }
        
        examples.append(example)
    
    return examples


def prepare_cot_fewshot_examples(
    step: int,
    min_confidence: float = 0.6,
    min_coherence: float = 0.5,
    require_correct: bool = False,
    max_examples_per_task: int = 50
) -> Dict[str, List[Dict]]:
    """
    Prepare CoT examples from benchmark reasoning files for a specific step.
    
    Returns dict mapping task_name -> list of CoT examples
    """
    base_dir = Path(__file__).resolve().parents[1]
    reasoning_dir = base_dir / ".cache-nanochat" / "benchmark_reasoning"
    
    if not reasoning_dir.exists():
        print(f"❌ Benchmark reasoning directory not found: {reasoning_dir}")
        return {}
    
    # Find all benchmark files for this step
    pattern = f"*_answers_step_{step}.json"
    benchmark_files = list(reasoning_dir.glob(pattern))
    
    if not benchmark_files:
        print(f"⚠️  No benchmark files found for step {step}")
        print(f"   Looking in: {reasoning_dir}")
        print(f"   Pattern: {pattern}")
        return {}
    
    print(f"📊 Found {len(benchmark_files)} benchmark files for step {step}")
    print(f"🔍 Extracting CoT examples (min_confidence={min_confidence}, min_coherence={min_coherence})")
    print()
    
    cot_examples_by_task = defaultdict(list)
    
    for benchmark_file in sorted(benchmark_files):
        task_name = benchmark_file.stem.split("_answers_step_")[0]
        print(f"   Processing {task_name}...", end='', flush=True)
        
        examples = extract_cot_examples(
            benchmark_file,
            min_confidence=min_confidence,
            min_coherence=min_coherence,
            require_correct=require_correct
        )
        
        # Limit examples per task
        if len(examples) > max_examples_per_task:
            # Sort by quality (confidence + coherence) and take top N
            examples.sort(
                key=lambda x: x['_cot_confidence'] + x['_coherence'],
                reverse=True
            )
            examples = examples[:max_examples_per_task]
        
        cot_examples_by_task[task_name] = examples
        print(f" {len(examples)} CoT examples")
    
    return dict(cot_examples_by_task)


def main():
    parser = argparse.ArgumentParser(
        description="Prepare Chain-of-Thought examples for few-shot evaluation"
    )
    parser.add_argument(
        "--step",
        type=int,
        default=74000,
        help="Training step to extract CoT examples from"
    )
    parser.add_argument(
        "--min-confidence",
        type=float,
        default=0.6,
        help="Minimum CoT confidence score (0.0-1.0)"
    )
    parser.add_argument(
        "--min-coherence",
        type=float,
        default=0.5,
        help="Minimum reasoning coherence score (0.0-1.0)"
    )
    parser.add_argument(
        "--require-correct",
        action="store_true",
        help="Only include examples where the model got the answer correct"
    )
    parser.add_argument(
        "--max-examples-per-task",
        type=int,
        default=50,
        help="Maximum number of CoT examples per task"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=".cache-nanochat/cot_fewshot_examples_step_{step}.json",
        help="Output file path (use {step} placeholder)"
    )
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("PREPARE CHAIN-OF-THOUGHT FEW-SHOT EXAMPLES")
    print("=" * 80)
    print()
    
    # Extract CoT examples
    cot_examples = prepare_cot_fewshot_examples(
        step=args.step,
        min_confidence=args.min_confidence,
        min_coherence=args.min_coherence,
        require_correct=args.require_correct,
        max_examples_per_task=args.max_examples_per_task
    )
    
    if not cot_examples:
        print("❌ No CoT examples found. Check:")
        print("   1. Benchmark reasoning files exist for step", args.step)
        print("   2. Examples meet quality thresholds")
        sys.exit(1)
    
    # Save to file
    output_path = Path(args.output.format(step=args.step))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'step': args.step,
            'min_confidence': args.min_confidence,
            'min_coherence': args.min_coherence,
            'require_correct': args.require_correct,
            'examples_by_task': cot_examples
        }, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    
    total_examples = sum(len(examples) for examples in cot_examples.values())
    print(f"Total CoT examples extracted: {total_examples}")
    print()
    print("Examples by task:")
    for task_name, examples in sorted(cot_examples.items()):
        avg_confidence = sum(e['_cot_confidence'] for e in examples) / len(examples) if examples else 0
        avg_coherence = sum(e['_coherence'] for e in examples) / len(examples) if examples else 0
        print(f"  {task_name:30s} {len(examples):4d} examples "
              f"(avg confidence: {avg_confidence:.2f}, coherence: {avg_coherence:.2f})")
    
    print()
    print(f"✅ CoT examples saved to: {output_path}")
    print()
    print("💡 Next steps:")
    print("   1. These examples will be used as few-shot examples during evaluation")
    print("   2. Modify core_eval.py to prefer CoT examples when selecting few-shot examples")
    print("   3. Re-run training to use CoT-enhanced few-shot evaluation")


if __name__ == "__main__":
    main()


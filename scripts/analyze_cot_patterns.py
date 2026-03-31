#!/usr/bin/env python3
"""
Analyze Chain-of-Thought (CoT) reasoning patterns from benchmark files.

This script extracts CoT examples and identifies patterns in coherent reasoning.
"""

import json
import sys
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

def load_benchmark_file(filepath: Path) -> Dict:
    """Load a benchmark reasoning JSON file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}", file=sys.stderr)
        return None

def extract_cot_examples(data: Dict, min_confidence: float = 0.0) -> List[Dict]:
    """Extract examples with chain-of-thought reasoning."""
    examples = []
    
    for answer in data.get('answers', []):
        if answer.get('chain_of_thought', False):
            confidence = answer.get('cot_confidence', 0.0)
            if confidence >= min_confidence:
                examples.append({
                    'query': answer.get('query', ''),
                    'selected_answer': answer.get('selected_answer', ''),
                    'correct_answer': answer.get('correct_answer', ''),
                    'is_correct': answer.get('is_correct', False),
                    'pre_selection_reasoning': answer.get('pre_selection_reasoning', ''),
                    'post_selection_reasoning': answer.get('reasoning', ''),
                    'cot_confidence': confidence,
                    'cot_indicators': answer.get('cot_indicators', []),
                    'cot_sentence_count': answer.get('cot_sentence_count', 0),
                    'reasoning_coherence': answer.get('reasoning_coherence', 0.0),
                    'benchmark': data.get('task', 'unknown'),
                    'step': data.get('step', 0)
                })
    
    return examples

def categorize_cot_quality(examples: List[Dict]) -> Dict[str, List[Dict]]:
    """Categorize CoT examples by quality."""
    categories = {
        'high_quality': [],  # High confidence + high coherence
        'medium_quality': [],  # Medium confidence or coherence
        'low_quality': [],  # Low confidence or coherence
        'high_conf_low_coherence': [],  # Interesting case
        'low_conf_high_coherence': []  # Interesting case
    }
    
    for example in examples:
        conf = example['cot_confidence']
        coh = example['reasoning_coherence']
        
        if conf >= 0.7 and coh >= 0.7:
            categories['high_quality'].append(example)
        elif conf >= 0.5 and coh >= 0.5:
            categories['medium_quality'].append(example)
        elif conf < 0.4 or coh < 0.4:
            categories['low_quality'].append(example)
        elif conf >= 0.7 and coh < 0.5:
            categories['high_conf_low_coherence'].append(example)
        elif conf < 0.5 and coh >= 0.7:
            categories['low_conf_high_coherence'].append(example)
        else:
            categories['medium_quality'].append(example)
    
    return categories

def analyze_cot_patterns(examples: List[Dict]) -> Dict:
    """Analyze patterns in CoT reasoning."""
    patterns = {
        'indicator_frequency': defaultdict(int),
        'confidence_distribution': [],
        'coherence_distribution': [],
        'sentence_count_distribution': [],
        'correctness_by_quality': defaultdict(lambda: {'correct': 0, 'total': 0}),
        'common_phrases': defaultdict(int)
    }
    
    for example in examples:
        # Indicator frequency
        for indicator in example.get('cot_indicators', []):
            patterns['indicator_frequency'][indicator] += 1
        
        # Distributions
        patterns['confidence_distribution'].append(example['cot_confidence'])
        patterns['coherence_distribution'].append(example['reasoning_coherence'])
        patterns['sentence_count_distribution'].append(example['cot_sentence_count'])
        
        # Correctness by quality
        quality = 'high' if example['cot_confidence'] >= 0.7 and example['reasoning_coherence'] >= 0.7 else 'medium' if example['cot_confidence'] >= 0.5 else 'low'
        patterns['correctness_by_quality'][quality]['total'] += 1
        if example['is_correct']:
            patterns['correctness_by_quality'][quality]['correct'] += 1
        
        # Extract common phrases from reasoning
        reasoning = example['post_selection_reasoning']
        if reasoning:
            # Look for common CoT phrases
            phrases = [
                'because', 'therefore', 'since', 'thus', 'so',
                'first', 'then', 'next', 'finally',
                'consider', 'think', 'analyze', 'examine',
                'if', 'then', 'when', 'where'
            ]
            reasoning_lower = reasoning.lower()
            for phrase in phrases:
                if phrase in reasoning_lower:
                    patterns['common_phrases'][phrase] += 1
    
    return patterns

def find_best_examples(categories: Dict[str, List[Dict]], max_per_category: int = 5) -> Dict[str, List[Dict]]:
    """Find best examples from each category."""
    best_examples = {}
    
    for category, examples in categories.items():
        # Sort by confidence * coherence
        sorted_examples = sorted(
            examples,
            key=lambda x: x['cot_confidence'] * x['reasoning_coherence'],
            reverse=True
        )
        best_examples[category] = sorted_examples[:max_per_category]
    
    return best_examples

def main():
    """Main analysis function."""
    benchmark_dir = Path('.cache-nanochat/benchmark_reasoning')
    
    if not benchmark_dir.exists():
        print(f"Error: Benchmark directory not found: {benchmark_dir}")
        sys.exit(1)
    
    # Find all benchmark files for step 74000
    step = 74000
    benchmark_files = list(benchmark_dir.glob(f'*_answers_step_{step}.json'))
    
    if not benchmark_files:
        print(f"No benchmark files found for step {step}")
        sys.exit(1)
    
    print(f"Analyzing CoT patterns from {len(benchmark_files)} benchmark files (step {step})...")
    print()
    
    all_examples = []
    benchmark_stats = {}
    
    for file in benchmark_files:
        data = load_benchmark_file(file)
        if not data:
            continue
        
        benchmark_name = data.get('task', 'unknown')
        examples = extract_cot_examples(data)
        all_examples.extend(examples)
        
        benchmark_stats[benchmark_name] = {
            'total': len(data.get('answers', [])),
            'cot_count': len(examples),
            'cot_percentage': (len(examples) / len(data.get('answers', [])) * 100) if data.get('answers') else 0
        }
    
    print(f"Total CoT examples found: {len(all_examples)}")
    print()
    
    # Categorize by quality
    categories = categorize_cot_quality(all_examples)
    
    print("CoT Quality Distribution:")
    print(f"  High Quality (conf≥0.7, coh≥0.7): {len(categories['high_quality'])}")
    print(f"  Medium Quality: {len(categories['medium_quality'])}")
    print(f"  Low Quality: {len(categories['low_quality'])}")
    print(f"  High Conf, Low Coherence: {len(categories['high_conf_low_coherence'])}")
    print(f"  Low Conf, High Coherence: {len(categories['low_conf_high_coherence'])}")
    print()
    
    # Analyze patterns
    patterns = analyze_cot_patterns(all_examples)
    
    print("CoT Indicator Frequency:")
    for indicator, count in sorted(patterns['indicator_frequency'].items(), key=lambda x: x[1], reverse=True):
        percentage = (count / len(all_examples)) * 100
        print(f"  {indicator}: {count} ({percentage:.1f}%)")
    print()
    
    # Statistics
    if patterns['confidence_distribution']:
        avg_conf = sum(patterns['confidence_distribution']) / len(patterns['confidence_distribution'])
        print(f"Average CoT Confidence: {avg_conf:.3f}")
    
    if patterns['coherence_distribution']:
        avg_coh = sum(patterns['coherence_distribution']) / len(patterns['coherence_distribution'])
        print(f"Average Reasoning Coherence: {avg_coh:.3f}")
    
    if patterns['sentence_count_distribution']:
        avg_sentences = sum(patterns['sentence_count_distribution']) / len(patterns['sentence_count_distribution'])
        print(f"Average Sentence Count: {avg_sentences:.1f}")
    print()
    
    # Correctness by quality
    print("Correctness by CoT Quality:")
    for quality in ['high', 'medium', 'low']:
        stats = patterns['correctness_by_quality'][quality]
        if stats['total'] > 0:
            accuracy = (stats['correct'] / stats['total']) * 100
            print(f"  {quality.capitalize()}: {stats['correct']}/{stats['total']} ({accuracy:.1f}%)")
    print()
    
    # Find best examples
    best_examples = find_best_examples(categories, max_per_category=3)
    
    # Save analysis to JSON
    output = {
        'step': step,
        'total_cot_examples': len(all_examples),
        'benchmark_stats': benchmark_stats,
        'quality_distribution': {k: len(v) for k, v in categories.items()},
        'patterns': {
            'indicator_frequency': dict(patterns['indicator_frequency']),
            'avg_confidence': avg_conf if patterns['confidence_distribution'] else 0,
            'avg_coherence': avg_coh if patterns['coherence_distribution'] else 0,
            'avg_sentence_count': avg_sentences if patterns['sentence_count_distribution'] else 0,
            'correctness_by_quality': {k: dict(v) for k, v in patterns['correctness_by_quality'].items()}
        },
        'best_examples': {}
    }
    
    # Add best examples (truncated for size)
    for category, examples in best_examples.items():
        output['best_examples'][category] = []
        for ex in examples:
            output['best_examples'][category].append({
                'query': ex['query'][:200] + '...' if len(ex['query']) > 200 else ex['query'],
                'selected_answer': ex['selected_answer'],
                'is_correct': ex['is_correct'],
                'cot_confidence': ex['cot_confidence'],
                'reasoning_coherence': ex['reasoning_coherence'],
                'cot_indicators': ex['cot_indicators'],
                'post_selection_reasoning': ex['post_selection_reasoning'][:500] + '...' if len(ex['post_selection_reasoning']) > 500 else ex['post_selection_reasoning'],
                'benchmark': ex['benchmark']
            })
    
    output_file = Path(f'.cache-nanochat/cot_analysis_step_{step}.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Analysis saved to: {output_file}")
    print()
    print("Best High-Quality CoT Examples:")
    print("=" * 80)
    for i, ex in enumerate(best_examples['high_quality'][:3], 1):
        print(f"\nExample {i} ({ex['benchmark']}):")
        print(f"  Query: {ex['query'][:150]}...")
        print(f"  Selected: {ex['selected_answer']}")
        print(f"  Correct: {ex['is_correct']}")
        print(f"  Confidence: {ex['cot_confidence']:.2f}, Coherence: {ex['reasoning_coherence']:.2f}")
        print(f"  Indicators: {', '.join(ex['cot_indicators'])}")
        print(f"  Reasoning: {ex['post_selection_reasoning'][:300]}...")
        print()

if __name__ == '__main__':
    main()


#!/usr/bin/env python3
"""
Analyze benchmark reasoning across different steps and benchmarks.

This script helps compare model reasoning vs actual answers and track
how reasoning has developed across training steps.

Usage:
    python scripts/analyze_benchmark_reasoning.py [--benchmark BENCHMARK] [--step STEP] [--compare-steps]
"""

import os
import json
import sys
import argparse
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Optional

def load_benchmark_file(filepath: Path) -> Optional[Dict]:
    """Load a benchmark reasoning JSON file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def get_all_benchmark_files(base_dir: Path) -> Dict[str, List[Path]]:
    """Get all benchmark files organized by benchmark name."""
    reasoning_dir = base_dir / ".cache-nanochat" / "benchmark_reasoning"
    if not reasoning_dir.exists():
        return {}
    
    benchmarks = defaultdict(list)
    for file in reasoning_dir.glob("*_answers_step_*.json"):
        # Extract benchmark name (e.g., "piqa" from "piqa_answers_step_48000.json")
        parts = file.stem.split("_answers_step_")
        if len(parts) == 2:
            benchmark_name = parts[0]
            benchmarks[benchmark_name].append(file)
    
    # Sort files by step number
    for benchmark_name in benchmarks:
        benchmarks[benchmark_name].sort(key=lambda f: int(f.stem.split("_step_")[1]))
    
    return benchmarks

def analyze_single_benchmark(benchmark_name: str, filepath: Path) -> Dict:
    """Analyze a single benchmark file."""
    data = load_benchmark_file(filepath)
    if not data:
        return None
    
    step = data.get('step', 0)
    accuracy = data.get('accuracy', 0.0)
    answers = data.get('answers', [])
    
    # Analyze reasoning quality
    total = len(answers)
    correct = sum(1 for a in answers if a.get('is_correct', False))
    incorrect = total - correct
    
    # Count reasoning characteristics
    reasoning_stats = {
        'has_reasoning': 0,
        'reasoning_length_avg': 0,
        'reasoning_length_min': float('inf'),
        'reasoning_length_max': 0,
        'empty_reasoning': 0,
        'repetitive_reasoning': 0,  # Very short or highly repetitive
    }
    
    reasoning_lengths = []
    for answer in answers:
        reasoning = answer.get('reasoning', '')
        if reasoning:
            reasoning_stats['has_reasoning'] += 1
            reasoning_len = len(reasoning)
            reasoning_lengths.append(reasoning_len)
            reasoning_stats['reasoning_length_min'] = min(reasoning_stats['reasoning_length_min'], reasoning_len)
            reasoning_stats['reasoning_length_max'] = max(reasoning_stats['reasoning_length_max'], reasoning_len)
            
            # Check for repetitive patterns (simple heuristic: very short or many repeated phrases)
            if reasoning_len < 20 or reasoning.count(reasoning[:10]) > 3:
                reasoning_stats['repetitive_reasoning'] += 1
        else:
            reasoning_stats['empty_reasoning'] += 1
    
    if reasoning_lengths:
        reasoning_stats['reasoning_length_avg'] = sum(reasoning_lengths) / len(reasoning_lengths)
    else:
        reasoning_stats['reasoning_length_min'] = 0
    
    return {
        'benchmark': benchmark_name,
        'step': step,
        'accuracy': accuracy,
        'total': total,
        'correct': correct,
        'incorrect': incorrect,
        'reasoning_stats': reasoning_stats,
        'answers': answers
    }

def compare_reasoning_quality(analysis1: Dict, analysis2: Dict) -> Dict:
    """Compare reasoning quality between two steps."""
    stats1 = analysis1['reasoning_stats']
    stats2 = analysis2['reasoning_stats']
    
    return {
        'step1': analysis1['step'],
        'step2': analysis2['step'],
        'accuracy_change': analysis2['accuracy'] - analysis1['accuracy'],
        'reasoning_coverage_change': (stats2['has_reasoning'] / analysis2['total']) - (stats1['has_reasoning'] / analysis1['total']),
        'avg_length_change': stats2['reasoning_length_avg'] - stats1['reasoning_length_avg'],
        'repetitive_change': (stats2['repetitive_reasoning'] / analysis2['total']) - (stats1['repetitive_reasoning'] / analysis1['total']),
    }

def assess_reasoning_quality(reasoning: str, query: str, selected_answer: str) -> Dict:
    """Assess the quality of reasoning."""
    if not reasoning:
        return {
            'score': 0,
            'has_reasoning': False,
            'is_relevant': False,
            'is_coherent': False,
            'length_score': 0,
            'repetitive': True
        }
    
    reasoning_lower = reasoning.lower()
    query_lower = query.lower()
    selected_lower = selected_answer.lower()
    
    # Check if reasoning is relevant to the question
    query_words = set(query_lower.split())
    reasoning_words = set(reasoning_lower.split())
    relevant_words = query_words.intersection(reasoning_words)
    is_relevant = len(relevant_words) > 0 or any(word in reasoning_lower for word in query_lower.split()[:5])
    
    # Check for repetition (simple heuristic)
    words = reasoning_lower.split()
    if len(words) > 0:
        word_counts = {}
        for word in words[:20]:  # Check first 20 words
            word_counts[word] = word_counts.get(word, 0) + 1
        max_repeat = max(word_counts.values()) if word_counts else 1
        is_repetitive = max_repeat > 5 or len(set(words[:10])) < 3
    else:
        is_repetitive = True
    
    # Check coherence (basic: has some structure, not just random words)
    is_coherent = len(reasoning) > 20 and not is_repetitive
    
    # Length score (longer is generally better, but not if repetitive)
    length_score = min(len(reasoning) / 100.0, 1.0) if not is_repetitive else min(len(reasoning) / 200.0, 0.5)
    
    # Overall score (0-1)
    score = 0.0
    if is_relevant:
        score += 0.4
    if is_coherent:
        score += 0.3
    score += length_score * 0.3
    
    return {
        'score': score,
        'has_reasoning': True,
        'is_relevant': is_relevant,
        'is_coherent': is_coherent,
        'length_score': length_score,
        'repetitive': is_repetitive
    }

def find_interesting_cases(answers: List[Dict]) -> Dict:
    """Find interesting cases where reasoning might be better than correctness suggests."""
    interesting = {
        'wrong_but_good_reasoning': [],
        'correct_but_poor_reasoning': [],
        'good_reasoning_correct': [],
        'poor_reasoning_wrong': []
    }
    
    for answer in answers:
        reasoning = answer.get('reasoning', '')
        is_correct = answer.get('is_correct', False)
        quality = assess_reasoning_quality(
            reasoning,
            answer.get('query', ''),
            answer.get('selected_answer', '')
        )
        
        is_good_reasoning = quality['score'] > 0.5
        
        if not is_correct and is_good_reasoning:
            interesting['wrong_but_good_reasoning'].append((answer, quality))
        elif is_correct and not is_good_reasoning:
            interesting['correct_but_poor_reasoning'].append((answer, quality))
        elif is_correct and is_good_reasoning:
            interesting['good_reasoning_correct'].append((answer, quality))
        elif not is_correct and not is_good_reasoning:
            interesting['poor_reasoning_wrong'].append((answer, quality))
    
    return interesting

def print_analysis(analysis: Dict, show_samples: bool = True, num_samples: int = 5, analyze_reasoning_quality: bool = True):
    """Print analysis results in a readable format."""
    print(f"\n{'='*70}")
    print(f"Benchmark: {analysis['benchmark'].upper()}")
    print(f"Step: {analysis['step']}")
    print(f"{'='*70}")
    print(f"Accuracy: {analysis['accuracy']:.4f} ({analysis['correct']}/{analysis['total']} correct)")
    print(f"\nReasoning Statistics:")
    stats = analysis['reasoning_stats']
    print(f"  - Has reasoning: {stats['has_reasoning']}/{analysis['total']} ({100*stats['has_reasoning']/analysis['total']:.1f}%)")
    print(f"  - Empty reasoning: {stats['empty_reasoning']}")
    print(f"  - Average length: {stats['reasoning_length_avg']:.1f} chars")
    print(f"  - Length range: {stats['reasoning_length_min']} - {stats['reasoning_length_max']} chars")
    print(f"  - Repetitive patterns: {stats['repetitive_reasoning']}")
    
    # Analyze reasoning quality if requested
    if analyze_reasoning_quality and analysis['answers']:
        interesting = find_interesting_cases(analysis['answers'])
        
        print(f"\n{'='*70}")
        print("Reasoning Quality Analysis:")
        print(f"{'='*70}")
        print(f"  ⭐ Wrong answer but GOOD reasoning: {len(interesting['wrong_but_good_reasoning'])}")
        print(f"     (These might be cases where model's reasoning is actually better!)")
        print(f"  ⚠️  Correct answer but POOR reasoning: {len(interesting['correct_but_poor_reasoning'])}")
        print(f"  ✅ Correct answer with GOOD reasoning: {len(interesting['good_reasoning_correct'])}")
        print(f"  ❌ Wrong answer with POOR reasoning: {len(interesting['poor_reasoning_wrong'])}")
        
        # Show interesting cases
        if interesting['wrong_but_good_reasoning']:
            print(f"\n{'='*70}")
            print("🔍 INTERESTING: Wrong Answer but Good Reasoning")
            print("   (Model's reasoning might be better than the 'correct' answer)")
            print(f"{'='*70}")
            
            for i, (answer, quality) in enumerate(interesting['wrong_but_good_reasoning'][:num_samples]):
                print(f"\n[{i+1}] Reasoning Quality Score: {quality['score']:.2f}")
                print(f"    Relevant: {quality['is_relevant']} | Coherent: {quality['is_coherent']} | Length: {quality['length_score']:.2f}")
                print(f"\n    Query: {answer.get('query', 'N/A')}")
                print(f"\n    ❌ Model Selected: {answer.get('selected_answer', 'N/A')}")
                print(f"    ✓ Expected Answer: {answer.get('correct_answer', 'N/A')}")
                reasoning = answer.get('reasoning', '')
                if reasoning:
                    print(f"\n    💭 Model's Reasoning:")
                    print(f"    {reasoning}")
                print(f"\n    {'─'*68}")
    
    if show_samples and analysis['answers']:
        print(f"\n{'='*70}")
        print("Sample Answers (showing reasoning vs correctness):")
        print(f"{'='*70}")
        
        # Show mix of correct and incorrect
        samples_shown = 0
        for answer in analysis['answers']:
            if samples_shown >= num_samples:
                break
            
            is_correct = answer.get('is_correct', False)
            status = "✓ CORRECT" if is_correct else "✗ INCORRECT"
            
            # Add reasoning quality assessment
            reasoning = answer.get('reasoning', '')
            quality = assess_reasoning_quality(reasoning, answer.get('query', ''), answer.get('selected_answer', ''))
            quality_label = f" [Reasoning Quality: {quality['score']:.2f}]" if quality['has_reasoning'] else " [No reasoning]"
            
            print(f"\n[{samples_shown + 1}] {status}{quality_label}")
            print(f"Query: {answer.get('query', 'N/A')[:100]}...")
            print(f"Selected: {answer.get('selected_answer', 'N/A')[:80]}...")
            if not is_correct:
                print(f"Correct: {answer.get('correct_answer', 'N/A')[:80]}...")
            if reasoning:
                print(f"Reasoning: {reasoning[:200]}...")
            else:
                print("Reasoning: [No reasoning provided]")
            
            samples_shown += 1

def print_comparison(comparison: Dict, benchmark_name: str):
    """Print comparison between two steps."""
    print(f"\n{'='*70}")
    print(f"Comparison: {benchmark_name.upper()} (Step {comparison['step1']} → {comparison['step2']})")
    print(f"{'='*70}")
    print(f"Accuracy change: {comparison['accuracy_change']:+.4f}")
    print(f"Reasoning coverage change: {comparison['reasoning_coverage_change']:+.2%}")
    print(f"Average reasoning length change: {comparison['avg_length_change']:+.1f} chars")
    print(f"Repetitive reasoning change: {comparison['repetitive_change']:+.2%}")

def main():
    parser = argparse.ArgumentParser(description='Analyze benchmark reasoning across steps')
    parser.add_argument('--benchmark', type=str, help='Specific benchmark to analyze (e.g., piqa, arc_easy)')
    parser.add_argument('--step', type=int, help='Specific step to analyze')
    parser.add_argument('--compare-steps', action='store_true', help='Compare reasoning across all available steps')
    parser.add_argument('--samples', type=int, default=5, help='Number of sample answers to show')
    parser.add_argument('--no-samples', action='store_true', help='Don\'t show sample answers')
    parser.add_argument('--focus-wrong', action='store_true', help='Focus on wrong answers with good reasoning')
    parser.add_argument('--no-quality-analysis', action='store_true', help='Skip reasoning quality analysis')
    
    args = parser.parse_args()
    
    # Get project root
    script_dir = Path(__file__).parent.parent
    base_dir = script_dir
    
    # Get all benchmark files
    all_benchmarks = get_all_benchmark_files(base_dir)
    
    if not all_benchmarks:
        print("No benchmark reasoning files found!")
        print(f"Expected location: {base_dir / '.cache-nanochat' / 'benchmark_reasoning'}")
        return
    
    print(f"Found {len(all_benchmarks)} benchmark(s) with reasoning data:")
    for name, files in sorted(all_benchmarks.items()):
        steps = [int(f.stem.split("_step_")[1]) for f in files]
        print(f"  - {name}: {len(files)} file(s) at steps {min(steps)}-{max(steps)}")
    
    # Filter by benchmark if specified
    if args.benchmark:
        if args.benchmark not in all_benchmarks:
            print(f"\nError: Benchmark '{args.benchmark}' not found!")
            print(f"Available benchmarks: {', '.join(sorted(all_benchmarks.keys()))}")
            return
        benchmarks_to_analyze = {args.benchmark: all_benchmarks[args.benchmark]}
    else:
        benchmarks_to_analyze = all_benchmarks
    
    # Analyze each benchmark
    for benchmark_name, files in sorted(benchmarks_to_analyze.items()):
        analyses = []
        
        for filepath in files:
            step = int(filepath.stem.split("_step_")[1])
            
            # Filter by step if specified
            if args.step and step != args.step:
                continue
            
            analysis = analyze_single_benchmark(benchmark_name, filepath)
            if analysis:
                analyses.append(analysis)
        
        if not analyses:
            continue
        
        # Sort by step
        analyses.sort(key=lambda x: x['step'])
        
        if args.compare_steps and len(analyses) > 1:
            # Compare across steps
            print(f"\n{'#'*70}")
            print(f"# {benchmark_name.upper()} - Step Comparison")
            print(f"{'#'*70}")
            
            for i in range(len(analyses) - 1):
                comparison = compare_reasoning_quality(analyses[i], analyses[i+1])
                print_comparison(comparison, benchmark_name)
            
            # Show latest analysis
            print(f"\n{'#'*70}")
            print(f"# Latest Analysis (Step {analyses[-1]['step']})")
            print(f"{'#'*70}")
            print_analysis(analyses[-1], show_samples=not args.no_samples, num_samples=args.samples, 
                          analyze_reasoning_quality=not args.no_quality_analysis)
        else:
            # Show single analysis
            for analysis in analyses:
                if args.focus_wrong:
                    # Filter to show only wrong answers with good reasoning
                    interesting = find_interesting_cases(analysis['answers'])
                    if interesting['wrong_but_good_reasoning']:
                        print(f"\n{'='*70}")
                        print(f"Focus: Wrong Answers with Good Reasoning")
                        print(f"Benchmark: {analysis['benchmark'].upper()} | Step: {analysis['step']}")
                        print(f"{'='*70}")
                        print(f"Found {len(interesting['wrong_but_good_reasoning'])} cases where model was 'wrong' but had good reasoning")
                        print(f"\nShowing top {args.samples} cases:\n")
                        
                        for i, (answer, quality) in enumerate(interesting['wrong_but_good_reasoning'][:args.samples]):
                            print(f"\n{'─'*70}")
                            print(f"Case {i+1} | Reasoning Quality: {quality['score']:.2f}")
                            print(f"{'─'*70}")
                            print(f"\n📝 Question:")
                            print(f"   {answer.get('query', 'N/A')}")
                            print(f"\n❌ Model's Answer (marked 'wrong'):")
                            print(f"   {answer.get('selected_answer', 'N/A')}")
                            print(f"\n✓ Expected Answer:")
                            print(f"   {answer.get('correct_answer', 'N/A')}")
                            reasoning = answer.get('reasoning', '')
                            if reasoning:
                                print(f"\n💭 Model's Reasoning (Quality: {quality['score']:.2f}):")
                                print(f"   {reasoning}")
                                print(f"\n   Quality Breakdown:")
                                print(f"   - Relevant to question: {quality['is_relevant']}")
                                print(f"   - Coherent: {quality['is_coherent']}")
                                print(f"   - Length score: {quality['length_score']:.2f}")
                                print(f"   - Repetitive: {quality['repetitive']}")
                            print()
                    else:
                        print(f"\nNo cases found where model was wrong but had good reasoning.")
                        print(f"Showing regular analysis instead:\n")
                        print_analysis(analysis, show_samples=not args.no_samples, num_samples=args.samples,
                                      analyze_reasoning_quality=not args.no_quality_analysis)
                else:
                    print_analysis(analysis, show_samples=not args.no_samples, num_samples=args.samples,
                                  analyze_reasoning_quality=not args.no_quality_analysis)

if __name__ == "__main__":
    main()


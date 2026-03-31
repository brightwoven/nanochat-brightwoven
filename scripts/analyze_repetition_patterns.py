#!/usr/bin/env python3
"""
Analyze repetitive patterns in reasoning to understand cognitive processing.

Hypothesis: Repetition may indicate:
- Difficult reasoning
- "Emotional" processing
- Cognitive struggle with complex concepts
"""

import json
import re
from pathlib import Path
from collections import defaultdict, Counter
from typing import Dict, List, Tuple

def detect_repetition(reasoning: str) -> Dict:
    """Detect and analyze repetition patterns in reasoning."""
    if not reasoning or len(reasoning) < 20:
        return {
            'has_repetition': False,
            'repetition_score': 0.0,
            'repetition_type': None,
            'repeated_phrases': [],
            'repetition_count': 0
        }
    
    words = reasoning.split()
    if len(words) < 10:
        return {
            'has_repetition': False,
            'repetition_score': 0.0,
            'repetition_type': None,
            'repeated_phrases': [],
            'repetition_count': 0
        }
    
    # Check for word-level repetition
    word_counts = Counter(words)
    repeated_words = {word: count for word, count in word_counts.items() if count > 5}
    
    # Check for phrase repetition (3+ word phrases)
    phrases = []
    for i in range(len(words) - 2):
        phrase = ' '.join(words[i:i+3])
        phrases.append(phrase)
    
    phrase_counts = Counter(phrases)
    repeated_phrases = {phrase: count for phrase, count in phrase_counts.items() if count > 2}
    
    # Check for sentence-level repetition
    sentences = re.split(r'[.!?]+', reasoning)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    sentence_counts = Counter(sentences)
    repeated_sentences = {sent: count for sent, count in sentence_counts.items() if count > 1}
    
    # Calculate repetition score (0-1)
    repetition_score = 0.0
    
    # Word repetition (max 0.3)
    if repeated_words:
        max_word_repeat = max(repeated_words.values())
        repetition_score += min(max_word_repeat / 20, 0.3)
    
    # Phrase repetition (max 0.4)
    if repeated_phrases:
        max_phrase_repeat = max(repeated_phrases.values())
        repetition_score += min(max_phrase_repeat / 5, 0.4)
    
    # Sentence repetition (max 0.3)
    if repeated_sentences:
        max_sent_repeat = max(repeated_sentences.values())
        repetition_score += min(max_sent_repeat / 3, 0.3)
    
    repetition_score = min(repetition_score, 1.0)
    
    # Determine repetition type
    repetition_type = None
    if repeated_sentences:
        repetition_type = 'sentence'
    elif repeated_phrases:
        repetition_type = 'phrase'
    elif repeated_words:
        repetition_type = 'word'
    
    has_repetition = repetition_score > 0.2
    
    return {
        'has_repetition': has_repetition,
        'repetition_score': repetition_score,
        'repetition_type': repetition_type,
        'repeated_phrases': list(repeated_phrases.keys())[:5],  # Top 5
        'repetition_count': len(repeated_phrases) + len(repeated_sentences),
        'word_repetition': dict(list(repeated_words.items())[:5]),
        'sentence_repetition': dict(list(repeated_sentences.items())[:3])
    }

def analyze_question_complexity(query: str) -> Dict:
    """Analyze question complexity indicators."""
    complexity_score = 0.0
    indicators = []
    
    # Length
    word_count = len(query.split())
    if word_count > 30:
        complexity_score += 0.2
        indicators.append('long_question')
    elif word_count > 15:
        complexity_score += 0.1
        indicators.append('medium_length')
    
    # Technical terms
    technical_terms = ['which', 'what', 'why', 'how', 'when', 'where', 'explain', 'describe', 'analyze', 'compare']
    tech_count = sum(1 for term in technical_terms if term in query.lower())
    if tech_count > 2:
        complexity_score += 0.2
        indicators.append('multiple_question_words')
    
    # Complex concepts
    complex_concepts = ['relationship', 'difference', 'similarity', 'cause', 'effect', 'process', 'system', 'mechanism']
    concept_count = sum(1 for concept in complex_concepts if concept in query.lower())
    if concept_count > 0:
        complexity_score += 0.2
        indicators.append('complex_concepts')
    
    # Multiple clauses
    if ',' in query or ';' in query or 'and' in query.lower():
        complexity_score += 0.1
        indicators.append('multiple_clauses')
    
    # Abstract concepts
    abstract = ['theory', 'concept', 'principle', 'hypothesis', 'phenomenon']
    if any(term in query.lower() for term in abstract):
        complexity_score += 0.2
        indicators.append('abstract_concepts')
    
    complexity_score = min(complexity_score, 1.0)
    
    return {
        'complexity_score': complexity_score,
        'indicators': indicators,
        'word_count': word_count
    }

def main():
    """Main analysis function."""
    benchmark_dir = Path('.cache-nanochat/benchmark_reasoning')
    step = 74000
    
    benchmark_files = list(benchmark_dir.glob(f'*_answers_step_{step}.json'))
    
    if not benchmark_files:
        print(f"No benchmark files found for step {step}")
        return
    
    print(f"Analyzing repetition patterns from {len(benchmark_files)} benchmark files (step {step})...")
    print()
    
    all_analyses = []
    repetition_by_correctness = defaultdict(lambda: {'with_repetition': 0, 'without_repetition': 0, 'total': 0})
    repetition_by_complexity = defaultdict(lambda: {'with_repetition': 0, 'without_repetition': 0, 'total': 0})
    repetition_by_benchmark = defaultdict(lambda: {'with_repetition': 0, 'without_repetition': 0, 'total': 0})
    
    for file in benchmark_files:
        with open(file) as f:
            data = json.load(f)
        
        benchmark_name = data.get('task', 'unknown')
        
        for answer in data.get('answers', []):
            reasoning = answer.get('reasoning', '')
            query = answer.get('query', '')
            is_correct = answer.get('is_correct', False)
            cot_confidence = answer.get('cot_confidence', 0.0)
            coherence = answer.get('reasoning_coherence', 0.0)
            
            # Analyze repetition
            rep_analysis = detect_repetition(reasoning)
            
            # Analyze question complexity
            complexity = analyze_question_complexity(query)
            
            analysis = {
                'benchmark': benchmark_name,
                'query': query,
                'is_correct': is_correct,
                'cot_confidence': cot_confidence,
                'coherence': coherence,
                'repetition': rep_analysis,
                'complexity': complexity,
                'reasoning_length': len(reasoning),
                'reasoning_preview': reasoning[:200] if reasoning else ''
            }
            
            all_analyses.append(analysis)
            
            # Group by correctness
            key = 'correct' if is_correct else 'incorrect'
            repetition_by_correctness[key]['total'] += 1
            if rep_analysis['has_repetition']:
                repetition_by_correctness[key]['with_repetition'] += 1
            else:
                repetition_by_correctness[key]['without_repetition'] += 1
            
            # Group by complexity
            complexity_level = 'high' if complexity['complexity_score'] > 0.5 else 'medium' if complexity['complexity_score'] > 0.2 else 'low'
            repetition_by_complexity[complexity_level]['total'] += 1
            if rep_analysis['has_repetition']:
                repetition_by_complexity[complexity_level]['with_repetition'] += 1
            else:
                repetition_by_complexity[complexity_level]['without_repetition'] += 1
            
            # Group by benchmark
            repetition_by_benchmark[benchmark_name]['total'] += 1
            if rep_analysis['has_repetition']:
                repetition_by_benchmark[benchmark_name]['with_repetition'] += 1
            else:
                repetition_by_benchmark[benchmark_name]['without_repetition'] += 1
    
    # Statistics
    total = len(all_analyses)
    with_rep = sum(1 for a in all_analyses if a['repetition']['has_repetition'])
    
    print(f"Total examples: {total}")
    print(f"With repetition: {with_rep} ({with_rep/total*100:.1f}%)")
    print(f"Without repetition: {total - with_rep} ({(total-with_rep)/total*100:.1f}%)")
    print()
    
    # Repetition by correctness
    print("Repetition by Correctness:")
    for key in ['correct', 'incorrect']:
        stats = repetition_by_correctness[key]
        if stats['total'] > 0:
            rep_pct = (stats['with_repetition'] / stats['total']) * 100
            print(f"  {key.capitalize()}: {stats['with_repetition']}/{stats['total']} ({rep_pct:.1f}%) with repetition")
    print()
    
    # Repetition by complexity
    print("Repetition by Question Complexity:")
    for level in ['low', 'medium', 'high']:
        stats = repetition_by_complexity[level]
        if stats['total'] > 0:
            rep_pct = (stats['with_repetition'] / stats['total']) * 100
            print(f"  {level.capitalize()} complexity: {stats['with_repetition']}/{stats['total']} ({rep_pct:.1f}%) with repetition")
    print()
    
    # Repetition by benchmark
    print("Repetition by Benchmark:")
    for benchmark, stats in sorted(repetition_by_benchmark.items()):
        if stats['total'] > 0:
            rep_pct = (stats['with_repetition'] / stats['total']) * 100
            print(f"  {benchmark}: {stats['with_repetition']}/{stats['total']} ({rep_pct:.1f}%) with repetition")
    print()
    
    # Find examples with high repetition
    high_rep_examples = [a for a in all_analyses if a['repetition']['repetition_score'] > 0.5]
    high_rep_examples.sort(key=lambda x: x['repetition']['repetition_score'], reverse=True)
    
    print(f"High repetition examples (score > 0.5): {len(high_rep_examples)}")
    print()
    
    # Analyze patterns in high repetition examples
    print("Patterns in High Repetition Examples:")
    
    # Correctness
    high_rep_correct = sum(1 for a in high_rep_examples if a['is_correct'])
    high_rep_incorrect = len(high_rep_examples) - high_rep_correct
    if len(high_rep_examples) > 0:
        print(f"  Correct: {high_rep_correct}/{len(high_rep_examples)} ({high_rep_correct/len(high_rep_examples)*100:.1f}%)")
        print(f"  Incorrect: {high_rep_incorrect}/{len(high_rep_examples)} ({high_rep_incorrect/len(high_rep_examples)*100:.1f}%)")
    
    # Complexity
    high_rep_high_complexity = sum(1 for a in high_rep_examples if a['complexity']['complexity_score'] > 0.5)
    if len(high_rep_examples) > 0:
        print(f"  High complexity questions: {high_rep_high_complexity}/{len(high_rep_examples)} ({high_rep_high_complexity/len(high_rep_examples)*100:.1f}%)")
    
    # Coherence
    avg_coherence_high_rep = sum(a['coherence'] for a in high_rep_examples) / len(high_rep_examples) if high_rep_examples else 0
    avg_coherence_all = sum(a['coherence'] for a in all_analyses) / len(all_analyses) if all_analyses else 0
    print(f"  Average coherence (high rep): {avg_coherence_high_rep:.3f}")
    print(f"  Average coherence (all): {avg_coherence_all:.3f}")
    print()
    
    # Save detailed analysis
    output = {
        'step': step,
        'total_examples': total,
        'with_repetition': with_rep,
        'repetition_by_correctness': {k: dict(v) for k, v in repetition_by_correctness.items()},
        'repetition_by_complexity': {k: dict(v) for k, v in repetition_by_complexity.items()},
        'repetition_by_benchmark': {k: dict(v) for k, v in repetition_by_benchmark.items()},
        'high_rep_examples': [
            {
                'benchmark': a['benchmark'],
                'query': a['query'][:200],
                'is_correct': a['is_correct'],
                'repetition_score': a['repetition']['repetition_score'],
                'repetition_type': a['repetition']['repetition_type'],
                'complexity_score': a['complexity']['complexity_score'],
                'coherence': a['coherence'],
                'repeated_phrases': a['repetition']['repeated_phrases'],
                'reasoning_preview': a['reasoning_preview']
            }
            for a in high_rep_examples[:20]
        ]
    }
    
    output_file = Path(f'.cache-nanochat/repetition_analysis_step_{step}.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Detailed analysis saved to: {output_file}")
    print()
    
    # Show top examples
    print("Top 5 High Repetition Examples:")
    print("=" * 80)
    for i, ex in enumerate(high_rep_examples[:5], 1):
        print(f"\nExample {i} ({ex['benchmark']}):")
        print(f"  Correct: {ex['is_correct']}")
        print(f"  Repetition Score: {ex['repetition']['repetition_score']:.2f}")
        print(f"  Repetition Type: {ex['repetition']['repetition_type']}")
        print(f"  Complexity Score: {ex['complexity']['complexity_score']:.2f}")
        print(f"  Coherence: {ex['coherence']:.2f}")
        print(f"  Query: {ex['query'][:150]}...")
        print(f"  Repeated Phrases: {ex['repetition']['repeated_phrases'][:3]}")
        print(f"  Reasoning Preview: {ex['reasoning_preview']}...")

if __name__ == '__main__':
    main()


#!/usr/bin/env python3
"""
Extract all "wrong but good reasoning" cases from benchmark files.
"""

import json
from pathlib import Path
from typing import Dict, List

def assess_reasoning_quality(reasoning: str, query: str, selected_answer: str) -> Dict:
    """Assess the quality of reasoning."""
    if not reasoning:
        return {'score': 0, 'has_reasoning': False, 'is_relevant': False, 'is_coherent': False, 'repetitive': True}
    
    reasoning_lower = reasoning.lower()
    query_lower = query.lower()
    
    # Check relevance
    query_words = set(query_lower.split())
    reasoning_words = set(reasoning_lower.split())
    relevant_words = query_words.intersection(reasoning_words)
    is_relevant = len(relevant_words) > 0 or any(word in reasoning_lower for word in query_lower.split()[:5])
    
    # Check repetition
    words = reasoning_lower.split()
    if len(words) > 0:
        word_counts = {}
        for word in words[:20]:
            word_counts[word] = word_counts.get(word, 0) + 1
        max_repeat = max(word_counts.values()) if word_counts else 1
        is_repetitive = max_repeat > 5 or len(set(words[:10])) < 3
    else:
        is_repetitive = True
    
    # Check coherence
    is_coherent = len(reasoning) > 20 and not is_repetitive
    
    # Length score
    length_score = min(len(reasoning) / 100.0, 1.0) if not is_repetitive else min(len(reasoning) / 200.0, 0.5)
    
    # Overall score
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
        'repetitive': is_repetitive,
        'length_score': length_score
    }

def extract_interesting_cases(base_dir: Path, step: int = 50000, max_per_benchmark: int = 20) -> Dict[str, List[Dict]]:
    """Extract all interesting cases from benchmark files."""
    reasoning_dir = base_dir / ".cache-nanochat" / "benchmark_reasoning"
    interesting_cases = {}
    
    for file in sorted(reasoning_dir.glob(f"*_answers_step_{step}.json")):
        benchmark = file.stem.split("_answers_step_")[0]
        
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            cases = []
            for answer in data.get('answers', []):
                if not answer.get('is_correct', False):  # Wrong answer
                    reasoning = answer.get('reasoning', '')
                    quality = assess_reasoning_quality(
                        reasoning,
                        answer.get('query', ''),
                        answer.get('selected_answer', '')
                    )
                    
                    if quality['score'] > 0.5:  # Good reasoning
                        cases.append({
                            'query': answer.get('query', ''),
                            'selected': answer.get('selected_answer', ''),
                            'correct': answer.get('correct_answer', ''),
                            'reasoning': reasoning,
                            'quality_score': quality['score'],
                            'is_relevant': quality['is_relevant'],
                            'is_coherent': quality['is_coherent'],
                            'repetitive': quality['repetitive']
                        })
            
            # Sort by quality score and take top N
            cases.sort(key=lambda x: x['quality_score'], reverse=True)
            interesting_cases[benchmark] = cases[:max_per_benchmark]
            
        except Exception as e:
            print(f"Error processing {file}: {e}")
    
    return interesting_cases

if __name__ == "__main__":
    import sys
    base_dir = Path(__file__).parent.parent
    step = int(sys.argv[1]) if len(sys.argv) > 1 else 50000
    max_per = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    
    cases = extract_interesting_cases(base_dir, step, max_per)
    
    # Output as JSON
    output = {
        'step': step,
        'benchmarks': cases,
        'summary': {
            bench: len(cases_list) for bench, cases_list in cases.items()
        }
    }
    
    print(json.dumps(output, indent=2, ensure_ascii=False))


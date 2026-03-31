#!/usr/bin/env python3
"""
Summarize the latest benchmark run and extract the best reasoning answers.
Usage: python scripts/summarize_latest_benchmark.py [--step STEP]
"""

import json
import argparse
from pathlib import Path

def load_benchmark(filepath: Path) -> dict | None:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def is_good_reasoning(answer: dict) -> bool:
    """Filter for high-quality reasoning: correct, coherent, substantive."""
    reasoning = answer.get('reasoning', '') or ''
    coherence = answer.get('reasoning_coherence', 0)
    # Avoid repetitive (same short phrase repeated many times)
    words = reasoning.split()
    if len(words) < 10:
        return False
    # Check for repetition collapse
    if len(set(words[:20])) < 5 and len(words) > 30:
        return False
    # Must have reasonable coherence
    return coherence >= 0.6 and len(reasoning) > 100

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--step', type=int, default=82000)
    parser.add_argument('--output', type=str, default=None)
    args = parser.parse_args()

    base = Path(__file__).resolve().parent.parent
    reasoning_dir = base / ".cache-nanochat" / "benchmark_reasoning"
    step = args.step

    files = list(reasoning_dir.glob(f"*_answers_step_{step}.json"))
    if not files:
        print(f"No benchmark files found for step {step}")
        return

    summary_lines = []
    best_cases = []
    wrong_cases = []

    summary_lines.append(f"# Benchmark Run Summary — Step {step}\n")
    summary_lines.append(f"*Latest benchmark run*\n\n")

    # Build overview table
    overview = []
    for filepath in sorted(files):
        data = load_benchmark(filepath)
        if data:
            task = data.get('task', filepath.stem.split('_')[0]).replace('_', '-')
            acc = data.get('accuracy', 0) * 100
            n = data.get('num_examples', 0)
            c = sum(1 for a in data.get('answers', []) if a.get('is_correct', False))
            overview.append((task, acc, c, n))
    summary_lines.append("## Overview\n\n")
    summary_lines.append("| Benchmark | Accuracy | Correct / Total |")
    summary_lines.append("|-----------|----------|-----------------|")
    for task, acc, c, n in overview:
        summary_lines.append(f"| **{task.title()}** | {acc:.1f}% | {c} / {n} |")
    summary_lines.append("")

    for filepath in sorted(files):
        data = load_benchmark(filepath)
        if not data:
            continue

        task = data.get('task', filepath.stem.split('_')[0])
        answers = data.get('answers', [])

        # Extract best reasoning: correct + high coherence + substantive
        for a in answers:
            if a.get('is_correct') and is_good_reasoning(a):
                best_cases.append({
                    'task': task,
                    'query': (a.get('query', '') or '')[:200] + ('...' if len(a.get('query', '')) > 200 else ''),
                    'answer': a.get('selected_answer', ''),
                    'correct_answer': a.get('correct_answer', ''),
                    'reasoning': a.get('reasoning', ''),
                    'coherence': a.get('reasoning_coherence', 0),
                })
            elif not a.get('is_correct') and is_good_reasoning(a):
                wrong_cases.append({
                    'task': task,
                    'query': (a.get('query', '') or '')[:200] + ('...' if len(a.get('query', '')) > 200 else ''),
                    'answer': a.get('selected_answer', ''),
                    'correct_answer': a.get('correct_answer', ''),
                    'reasoning': a.get('reasoning', ''),
                    'coherence': a.get('reasoning_coherence', 0),
                })

    # Sort by coherence, then by reasoning length
    best_cases.sort(key=lambda x: (-x['coherence'], -len(x['reasoning'])))
    wrong_cases.sort(key=lambda x: (-x['coherence'], -len(x['reasoning'])))
    best_cases = best_cases[:15]
    wrong_cases = wrong_cases[:15]

    summary_lines.append("---\n")
    summary_lines.append("## Best Reasoning (Correct Answers)\n")
    summary_lines.append("*Correct answers with coherent, substantive reasoning*\n")

    for i, c in enumerate(best_cases, 1):
        summary_lines.append(f"### {i}. {c['task'].replace('_', ' ').title()} (coherence: {c['coherence']:.2f})")
        summary_lines.append(f"**Q:** {c['query']}")
        summary_lines.append(f"**A:** {c['answer']}")
        # Truncate very long reasoning for readability
        reasoning = c['reasoning']
        if len(reasoning) > 600:
            reasoning = reasoning[:600].rsplit('.', 1)[0] + '. [...]'
        summary_lines.append(f"**Reasoning:** {reasoning}")
        summary_lines.append("")

    # Wrong answers with reasoning
    summary_lines.append("---\n")
    summary_lines.append("## Wrong Answers with Reasoning\n")
    summary_lines.append("*Incorrect answers where the model produced coherent reasoning — shows what it was thinking*\n")

    for i, c in enumerate(wrong_cases, 1):
        summary_lines.append(f"### {i}. {c['task'].replace('_', ' ').title()} (coherence: {c['coherence']:.2f})")
        summary_lines.append(f"**Q:** {c['query']}")
        summary_lines.append(f"**Model chose:** {c['answer']}")
        summary_lines.append(f"**Correct answer:** {c['correct_answer']}")
        reasoning = c['reasoning']
        if len(reasoning) > 600:
            reasoning = reasoning[:600].rsplit('.', 1)[0] + '. [...]'
        summary_lines.append(f"**Reasoning:** {reasoning}")
        summary_lines.append("")

    out = '\n'.join(summary_lines)
    if args.output:
        outpath = Path(args.output)
        outpath.write_text(out, encoding='utf-8')
        print(f"Written to {outpath}")
    else:
        outpath = base / f"BENCHMARK_SUMMARY_STEP_{step}.md"
        outpath.write_text(out, encoding='utf-8')
        print(f"Written to {outpath}")

    print(out[:1500] + "\n... [see full file for all best reasoning answers]")

if __name__ == "__main__":
    main()

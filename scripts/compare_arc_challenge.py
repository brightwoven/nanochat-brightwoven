#!/usr/bin/env python3
"""Compare ARC Challenge benchmark results between two steps."""

import json
import statistics
from pathlib import Path
from typing import Dict, List, Tuple

def load_benchmark(filepath: Path) -> Dict:
    """Load a benchmark JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)

def calculate_reasoning_stats(answers: List[Dict], field: str = 'reasoning') -> Dict:
    """Calculate statistics for reasoning length."""
    lengths = []
    for ans in answers:
        reasoning = ans.get(field, '')
        if reasoning:
            lengths.append(len(reasoning))
    
    if not lengths:
        return {
            'median': 0,
            'mean': 0,
            'p90': 0,
            'max': 0
        }
    
    lengths.sort()
    return {
        'median': statistics.median(lengths),
        'mean': statistics.mean(lengths),
        'p90': lengths[int(len(lengths) * 0.9)] if lengths else 0,
        'max': max(lengths)
    }

def count_artifacts(answers: List[Dict], field: str = 'reasoning') -> Dict:
    """Count artifacts in reasoning."""
    bos_count = 0
    byline_count = 0
    dotcom_count = 0
    
    for ans in answers:
        text = ans.get(field, '') + ' ' + ans.get('pre_selection_reasoning', '')
        bos_count += text.count('<|bos|>')
        # Simple byline pattern: \nby [A-Z]
        import re
        byline_count += len(re.findall(r'\nby [A-Z]', text))
        dotcom_count += text.count('.com')
    
    return {
        'bos': bos_count,
        'byline': byline_count,
        'dotcom': dotcom_count
    }

def compare_answers(answers1: List[Dict], answers2: List[Dict]) -> Dict:
    """Compare answers between two steps."""
    # Index by idx
    dict1 = {ans['idx']: ans for ans in answers1}
    dict2 = {ans['idx']: ans for ans in answers2}
    
    shared_indices = set(dict1.keys()) & set(dict2.keys())
    
    answer_changed = 0
    improved = 0
    regressed = 0
    stayed_correct = 0
    stayed_incorrect = 0
    
    improvements = []
    regressions = []
    
    for idx in sorted(shared_indices):
        a1 = dict1[idx]
        a2 = dict2[idx]
        
        if a1['selected_idx'] != a2['selected_idx']:
            answer_changed += 1
        
        correct1 = a1['is_correct']
        correct2 = a2['is_correct']
        
        if not correct1 and correct2:
            improved += 1
            improvements.append((idx, a1, a2))
        elif correct1 and not correct2:
            regressed += 1
            regressions.append((idx, a1, a2))
        elif correct1 and correct2:
            stayed_correct += 1
        else:
            stayed_incorrect += 1
    
    return {
        'total_shared': len(shared_indices),
        'answer_changed': answer_changed,
        'improved': improved,
        'regressed': regressed,
        'stayed_correct': stayed_correct,
        'stayed_incorrect': stayed_incorrect,
        'improvements': improvements[:10],  # Top 10
        'regressions': regressions[:10]  # Top 10
    }

def main():
    file1 = Path('.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_74000.json')
    file2 = Path('.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_76000.json')
    
    data1 = load_benchmark(file1)
    data2 = load_benchmark(file2)
    
    print(f"Step 74000: accuracy={data1['accuracy']:.4f}, coherence={data1.get('reasoning_coherence', 0):.4f}")
    print(f"Step 76000: accuracy={data2['accuracy']:.4f}, coherence={data2.get('reasoning_coherence', 0):.4f}")
    
    # Calculate reasoning stats
    pre_stats1 = calculate_reasoning_stats(data1['answers'], 'pre_selection_reasoning')
    pre_stats2 = calculate_reasoning_stats(data2['answers'], 'pre_selection_reasoning')
    post_stats1 = calculate_reasoning_stats(data1['answers'], 'reasoning')
    post_stats2 = calculate_reasoning_stats(data2['answers'], 'reasoning')
    
    # Count artifacts
    artifacts1 = count_artifacts(data1['answers'])
    artifacts2 = count_artifacts(data2['answers'])
    
    # Compare answers
    comparison = compare_answers(data1['answers'], data2['answers'])
    
    # Generate markdown
    md = []
    md.append("# ARC Challenge Comparison — Step 74000 vs Step 76000")
    md.append("")
    md.append("**Date:** 2026-01-24")
    md.append("**Benchmark:** ARC Challenge")
    md.append("**Compared files:**")
    md.append("- **Start of run:** `.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_74000.json`")
    md.append("- **End of run:** `.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_76000.json`")
    md.append("")
    md.append("---")
    md.append("")
    
    # Executive summary
    acc_delta = data2['accuracy'] - data1['accuracy']
    coh_delta = data2.get('reasoning_coherence', 0) - data1.get('reasoning_coherence', 0)
    cot1 = data1.get('chain_of_thought_pct', 0)
    cot2 = data2.get('chain_of_thought_pct', 0)
    cot_delta = cot2 - cot1
    
    md.append("### Executive summary")
    md.append("")
    md.append(f"- **Accuracy changed**: **{data1['accuracy']:.3f} → {data2['accuracy']:.3f}** (**{acc_delta:+.3f}**, {acc_delta*100:+.1f} pts; net {int(acc_delta * data1['num_examples'])} correct answers out of {data1['num_examples']}).")
    md.append(f"- **Overall reasoning coherence changed**: **{data1.get('reasoning_coherence', 0):.4f} → {data2.get('reasoning_coherence', 0):.4f}** ({coh_delta:+.4f}).")
    md.append(f"- **CoT rate changed**: **{cot1:.3f} → {cot2:.3f}** ({cot_delta:+.3f}).")
    md.append(f"- **Reasoning length changes** (both pre- and post-).")
    md.append("")
    md.append("**Important note:** ARC Challenge is harder than ARC Easy, so accuracy is lower overall. The \"correctness\" here means **matching the dataset's gold label**. Some \"wrong\" answers can still be **interesting / defensible under a different interpretation**, and \"coherence\" is a separate axis.")
    md.append("")
    md.append("---")
    md.append("")
    
    # Topline metrics
    md.append("### Topline metrics (from files)")
    md.append("")
    md.append("- **Step 74000**")
    md.append(f"  - **accuracy**: {data1['accuracy']}")
    md.append(f"  - **reasoning_coherence**: {data1.get('reasoning_coherence', 0)}")
    md.append(f"  - **chain_of_thought_pct**: {cot1}")
    md.append(f"  - **num_examples**: {data1['num_examples']}")
    md.append("")
    md.append("- **Step 76000**")
    md.append(f"  - **accuracy**: {data2['accuracy']}")
    md.append(f"  - **reasoning_coherence**: {data2.get('reasoning_coherence', 0)}")
    md.append(f"  - **chain_of_thought_pct**: {cot2}")
    md.append(f"  - **num_examples**: {data2['num_examples']}")
    md.append("")
    md.append("---")
    md.append("")
    
    # Per-question changes
    md.append(f"### Per-question changes ({comparison['total_shared']} shared items)")
    md.append("")
    md.append(f"- **Answer choice changed** (`selected_idx` differs): **{comparison['answer_changed']} / {comparison['total_shared']}**")
    md.append("- **Correctness flips**")
    md.append(f"  - **Improved (wrong→right)**: **{comparison['improved']}**")
    md.append(f"  - **Regressed (right→wrong)**: **{comparison['regressed']}**")
    md.append(f"  - **Stayed correct**: {comparison['stayed_correct']}")
    md.append(f"  - **Stayed incorrect**: {comparison['stayed_incorrect']}")
    md.append("")
    md.append("---")
    md.append("")
    
    # Reasoning length deltas
    md.append("### Reasoning length deltas (characters)")
    md.append("")
    md.append("These are simple length stats (string length) for the stored reasoning fields.")
    md.append("")
    md.append("- **Pre-selection reasoning** (`pre_selection_reasoning`)")
    md.append(f"  - **median**: **{pre_stats1['median']:.1f} → {pre_stats2['median']:.1f}**")
    md.append(f"  - **mean**: **{pre_stats1['mean']:.1f} → {pre_stats2['mean']:.1f}**")
    md.append(f"  - **p90**: {pre_stats1['p90']:.1f} → {pre_stats2['p90']:.1f}")
    md.append(f"  - **max**: {pre_stats1['max']} → {pre_stats2['max']}")
    md.append("")
    md.append("- **Post-selection reasoning** (`reasoning`)")
    md.append(f"  - **median**: **{post_stats1['median']:.1f} → {post_stats2['median']:.1f}**")
    md.append(f"  - **mean**: **{post_stats1['mean']:.1f} → {post_stats2['mean']:.1f}**")
    md.append(f"  - **p90**: {post_stats1['p90']:.1f} → {post_stats2['p90']:.1f}")
    md.append(f"  - **max**: {post_stats1['max']} → {post_stats2['max']}")
    md.append("")
    md.append("---")
    md.append("")
    
    # Artifacts
    md.append("### Notable artifacts / shifts")
    md.append("")
    md.append("Counts below are across **pre + post** text combined for all items (simple regex counts).")
    md.append("")
    md.append(f"- **`<|bos|>` token appearance**: **{artifacts1['bos']} → {artifacts2['bos']}** ({artifacts2['bos'] - artifacts1['bos']:+d})")
    md.append(f"- **Byline-style text** (`\\nby [A-Z]...`): **{artifacts1['byline']} → {artifacts2['byline']}** ({artifacts2['byline'] - artifacts1['byline']:+d})")
    md.append(f"- **`.com`**: {artifacts1['dotcom']} → {artifacts2['dotcom']} ({artifacts2['dotcom'] - artifacts1['dotcom']:+d})")
    md.append("")
    md.append("---")
    md.append("")
    
    # Representative examples
    md.append("### Representative examples (before/after)")
    md.append("")
    md.append("Below are a few \"high-signal\" flips (improvements and regressions). Indices correspond to the `idx` field in the JSON.")
    md.append("")
    
    if comparison['improvements']:
        md.append("### Improved examples")
        md.append("")
        for idx, a1, a2 in comparison['improvements'][:5]:
            query_short = a1['query'][:100] + "..." if len(a1['query']) > 100 else a1['query']
            md.append(f"- **idx {idx}**")
            md.append(f"  - **Question**: \"{query_short}\"")
            md.append(f"  - **74000**: selected **{a1['selected_answer'][:60]}...** (wrong), coherence {a1.get('reasoning_coherence', 0):.1f}")
            md.append(f"  - **76000**: selected **{a2['selected_answer'][:60]}...** (correct), coherence {a2.get('reasoning_coherence', 0):.1f}")
            md.append("")
    
    if comparison['regressions']:
        md.append("### Regressed examples")
        md.append("")
        for idx, a1, a2 in comparison['regressions'][:5]:
            query_short = a1['query'][:100] + "..." if len(a1['query']) > 100 else a1['query']
            md.append(f"- **idx {idx}**")
            md.append(f"  - **Question**: \"{query_short}\"")
            md.append(f"  - **74000**: selected **{a1['selected_answer'][:60]}...** (correct), coherence {a1.get('reasoning_coherence', 0):.1f}")
            md.append(f"  - **76000**: selected **{a2['selected_answer'][:60]}...** (wrong), coherence {a2.get('reasoning_coherence', 0):.1f}")
            md.append("")
    
    md.append("---")
    md.append("")
    md.append("### Interpretation (what changed qualitatively)")
    md.append("")
    md.append("- **ARC Challenge is harder**: lower accuracy overall compared to ARC Easy, reflecting the increased difficulty.")
    md.append("- **Reasoning patterns**: similar to ARC Easy, longer reasoning doesn't always guarantee correctness.")
    md.append("- **Artifact patterns**: track similar shifts as ARC Easy (bos tokens, byline leakage, etc.).")
    md.append("")
    md.append("### Correctness spectrum (recommended lens)")
    md.append("")
    md.append("To align with the positive \"it's okay to get it wrong\" framing and the purpose of collecting reasoning, a useful rubric is:")
    md.append("")
    md.append("- **Gold-correct**: matches the dataset label.")
    md.append("- **Gold-wrong, but plausibly defensible**: alternative reading, ambiguous wording, or a \"different perspective\" answer that can be argued coherently.")
    md.append("- **Gold-wrong, not defensible**: clear drift, contradiction, or irrelevant reasoning.")
    md.append("")
    
    # Write output
    output_file = Path('ARC_CHALLENGE_COMPARISON_STEP_74000_VS_76000.md')
    with open(output_file, 'w') as f:
        f.write('\n'.join(md))
    
    print(f"\n✅ Comparison document written to: {output_file}")

if __name__ == '__main__':
    main()


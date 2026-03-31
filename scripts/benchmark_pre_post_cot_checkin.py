#!/usr/bin/env python3
"""
Pre/post reasoning and chain-of-thought check-in for benchmark runs.
Loads step-N benchmark_reasoning JSONs, aggregates pre/post + CoT stats,
samples random examples per benchmark, and writes a markdown report.

Usage:
    python scripts/benchmark_pre_post_cot_checkin.py [--step 100000] [--samples 4]
    # Output: collaborative_journals/shared/BENCHMARK_PRE_POST_COT_CHECKIN_STEP_100000.md
"""
import json
import random
import argparse
from pathlib import Path
from typing import Dict, List, Optional

BENCH_DIR = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "benchmark_reasoning"
OUT_DIR = Path(__file__).resolve().parent.parent / "collaborative_journals" / "shared"


def truncate(s: str, max_len: int = 380) -> str:
    s = (s or "").strip().replace("<|bos|>", "").strip()
    if len(s) <= max_len:
        return s
    return s[:max_len].rsplit(" ", 1)[0] + "…"


def load_benchmark(filepath: Path) -> Optional[Dict]:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def aggregate_stats(answers: List[dict]) -> Dict:
    pre_lens = []
    post_lens = []
    coherences = []
    plausibilities = []
    cot_count = 0
    for a in answers:
        pre = (a.get("pre_selection_reasoning") or "").strip()
        post = (a.get("reasoning") or "").strip()
        if pre:
            pre_lens.append(len(pre))
        if post:
            post_lens.append(len(post))
        c = a.get("reasoning_coherence")
        if c is not None:
            coherences.append(float(c))
        p = a.get("plausibility_score")
        if p is not None:
            plausibilities.append(float(p))
        if a.get("chain_of_thought") is True:
            cot_count += 1
    n = len(answers) or 1
    return {
        "pre_len_avg": sum(pre_lens) / len(pre_lens) if pre_lens else 0,
        "post_len_avg": sum(post_lens) / len(post_lens) if post_lens else 0,
        "coherence_avg": sum(coherences) / len(coherences) if coherences else 0,
        "plausibility_avg": sum(plausibilities) / len(plausibilities) if plausibilities else None,
        "cot_pct": 100.0 * cot_count / n,
        "n": n,
        "has_pre": len(pre_lens),
    }


def main():
    ap = argparse.ArgumentParser(description="Pre/post reasoning + CoT check-in from benchmark JSONs")
    ap.add_argument("--step", type=int, default=100000, help="Training step (e.g. 100000)")
    ap.add_argument("--samples", type=int, default=4, help="Random examples per benchmark")
    ap.add_argument("--seed", type=int, default=42, help="Random seed for sampling")
    args = ap.parse_args()
    step = args.step
    n_samples = max(1, min(args.samples, 8))
    random.seed(args.seed)

    if not BENCH_DIR.exists():
        print(f"Missing {BENCH_DIR}")
        return
    files = sorted(BENCH_DIR.glob(f"*_answers_step_{step}.json"))
    if not files:
        print(f"No *_answers_step_{step}.json in {BENCH_DIR}")
        return

    lines = [
        "# Benchmark pre/post reasoning and chain-of-thought check-in",
        "",
        f"**Step:** {step} (post 100k)",
        "",
        "Aggregate stats and **randomly sampled examples** from benchmark reasoning runs. "
        "Pre-selection = reasoning before answer; post-selection = reasoning after answer; "
        "Coherence = internal consistency of reasoning with selected answer; CoT = chain-of-thought detection; "
        "Plausibility = 0–1 gradient (partial credit for plausibly correct answers).",
        "",
        "---",
        "",
        "## Overall metrics",
        "",
        "| Benchmark | Accuracy | Pre len (avg) | Post len (avg) | Coherence (avg) | Plausibility (avg) | CoT % |",
        "|-----------|----------|---------------|----------------|-----------------|---------------------|-------|",
    ]

    all_bench_data = []
    for fpath in files:
        data = load_benchmark(fpath)
        if not data:
            continue
        task = data.get("task", fpath.stem.replace(f"_answers_step_{step}", ""))
        answers = data.get("answers") or []
        if not answers:
            continue
        stats = aggregate_stats(answers)
        acc = data.get("accuracy", 0)
        plaus_str = f"{stats['plausibility_avg']:.2f}" if stats.get("plausibility_avg") is not None else "—"
        lines.append(
            f"| {task} | {acc:.2%} | {stats['pre_len_avg']:.0f} | {stats['post_len_avg']:.0f} | "
            f"{stats['coherence_avg']:.2f} | {plaus_str} | {stats['cot_pct']:.1f}% |"
        )
        chosen = random.sample(answers, min(n_samples, len(answers)))
        all_bench_data.append((task, data, stats, chosen))

    lines.extend(["", "---", "", "## Random examples (pre → post, coherence, CoT)", ""])

    for task, data, stats, chosen in all_bench_data:
        lines.append(f"### {task}")
        lines.append("")
        for i, a in enumerate(chosen, 1):
            correct = "✓" if a.get("is_correct") else "✗"
            q = (a.get("query") or "")[:220] + ("…" if len((a.get("query") or "")) > 220 else "")
            pre = truncate(a.get("pre_selection_reasoning"), 360)
            post = truncate(a.get("reasoning"), 360)
            coh = a.get("reasoning_coherence")
            cot = a.get("chain_of_thought", False)
            cot_conf = a.get("cot_confidence", 0)
            cot_ind = a.get("cot_indicators") or []
            sel = (a.get("selected_answer") or "")[:80]
            if len((a.get("selected_answer") or "")) > 80:
                sel += "…"
            lines.append(f"#### Example {i} {correct}")
            lines.append("")
            lines.append(f"**Q:** {q}")
            lines.append("")
            lines.append(f"**Selected:** {sel}")
            lines.append("")
            lines.append("**Pre-selection reasoning (excerpt):**")
            lines.append(f"> {pre}")
            lines.append("")
            lines.append("**Post-selection reasoning (excerpt):**")
            lines.append(f"> {post}")
            lines.append("")
            plaus = a.get("plausibility_score")
            plaus_str = f" | *plausibility: {plaus:.2f}*" if plaus is not None else ""
            lines.append(f"*reasoning_coherence: {coh}* | *chain_of_thought: {cot}* (confidence: {cot_conf}){plaus_str} | *indicators: {cot_ind}*")
            lines.append("")
        lines.append("---")
        lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUT_DIR / f"BENCHMARK_PRE_POST_COT_CHECKIN_STEP_{step}.md"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {out_file}")


if __name__ == "__main__":
    main()

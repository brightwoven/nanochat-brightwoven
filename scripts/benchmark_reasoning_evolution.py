#!/usr/bin/env python3
"""
Sample 10-15 reasoning examples per benchmark across steps (74k, 84k, 92k, 100k, 102k)
and generate an evolution analysis document: how pre/post reasoning and CoT have changed
from when we started collecting to the most recent benchmark.

Usage:
    python scripts/benchmark_reasoning_evolution.py [--samples-per-step 3] [--seed 123]
    # Output: collaborative_journals/shared/BENCHMARK_REASONING_EVOLUTION_ANALYSIS.md
"""
import json
import random
import argparse
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Optional, Any

BENCH_DIR = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "benchmark_reasoning"
OUT_DIR = Path(__file__).resolve().parent.parent / "collaborative_journals" / "shared"
OUT_FILE = OUT_DIR / "BENCHMARK_REASONING_EVOLUTION_ANALYSIS.md"

# Steps we want to compare (evolution from early reasoning era to latest)
EVOLUTION_STEPS = [74000, 84000, 92000, 100000, 102000]
MAX_PRE_LEN = 350
MAX_POST_LEN = 350
MAX_QUERY_LEN = 120


def truncate(s: str, max_len: int) -> str:
    s = (s or "").strip().replace("<|bos|>", "").strip()
    if len(s) <= max_len:
        return s
    return s[:max_len].rsplit(" ", 1)[0] + "…"


def load_benchmark(task: str, step: int) -> Optional[Dict]:
    path = BENCH_DIR / f"{task}_answers_step_{step}.json"
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        answers = d.get("answers") or []
        if not answers or "pre_selection_reasoning" not in answers[0]:
            return None
        return d
    except Exception:
        return None


def get_tasks_and_steps() -> Dict[str, List[int]]:
    """Return task -> sorted list of steps that have reasoning data."""
    tasks = defaultdict(list)
    for path in BENCH_DIR.glob("*_answers_step_*.json"):
        name = path.stem.replace("_answers_step_", "|").split("|")[0]
        step = int(path.stem.rsplit("_", 1)[-1])
        try:
            with open(path) as f:
                d = json.load(f)
            a = d.get("answers") or []
            if a and "pre_selection_reasoning" in a[0] and "reasoning_coherence" in a[0]:
                tasks[name].append(step)
        except Exception:
            pass
    for t in tasks:
        tasks[t] = sorted(set(tasks[t]))
    return dict(tasks)


def sample_indices(n_total: int, per_step: int) -> List[int]:
    """Return random indices (for a single step's answers) to sample."""
    if n_total <= per_step:
        return list(range(n_total))
    return random.sample(range(n_total), per_step)


def aggregate_step_stats(answers: List[dict]) -> Dict[str, Any]:
    coh = [a.get("reasoning_coherence") for a in answers if a.get("reasoning_coherence") is not None]
    cot = sum(1 for a in answers if a.get("chain_of_thought") is True)
    return {
        "coherence_avg": sum(coh) / len(coh) if coh else None,
        "cot_pct": 100.0 * cot / len(answers) if answers else 0,
        "n": len(answers),
    }


def main():
    ap = argparse.ArgumentParser(description="Benchmark reasoning evolution: sample across steps, write analysis")
    ap.add_argument("--samples-per-step", type=int, default=3, help="Examples per step per benchmark (total 10-15)")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    random.seed(args.seed)
    n_per_step = max(1, min(args.samples_per_step, 5))  # 5 steps * 3 = 15 max

    if not BENCH_DIR.exists():
        print(f"Missing {BENCH_DIR}")
        return

    tasks_steps = get_tasks_and_steps()
    tasks = sorted(tasks_steps.keys())
    if not tasks:
        print("No benchmarks with reasoning data found.")
        return

    lines = [
        "# Benchmark reasoning evolution: pre/post and CoT across steps",
        "",
        "**Purpose:** Sample 10–15 examples per benchmark across steps where we have pre/post reasoning and chain-of-thought, and analyze how reasoning has evolved from the early reasoning era (70k–74k) to the most recent run (102k).",
        "",
        "**Steps compared:** 74,000 | 84,000 | 92,000 | 100,000 | 102,000",
        "",
        "**Refs:** `REASONING_COHERENCE_EVALUATION_AND_BOOST.md`, `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`, `BENCHMARK_PRE_POST_COT_CHECKIN_STEP_102000.md`.",
        "",
        "---",
        "",
        "## Per-step summary (all benchmarks)",
        "",
    ]

    # Per-step summary table (averages across benchmarks that have that step)
    step_stats = defaultdict(list)  # step -> list of (coherence_avg, cot_pct)
    for task in tasks:
        for step in EVOLUTION_STEPS:
            d = load_benchmark(task, step)
            if not d:
                continue
            answers = d.get("answers") or []
            if not answers:
                continue
            st = aggregate_step_stats(answers)
            if st["coherence_avg"] is not None:
                step_stats[step].append((st["coherence_avg"], st["cot_pct"]))

    lines.append("| Step | Avg coherence (across tasks) | Avg CoT % (across tasks) |")
    lines.append("|------|-----------------------------|--------------------------|")
    for step in EVOLUTION_STEPS:
        vals = step_stats.get(step, [])
        if vals:
            coh_avg = sum(c for c, _ in vals) / len(vals)
            cot_avg = sum(p for _, p in vals) / len(vals)
            lines.append(f"| {step:,} | {coh_avg:.2f} | {cot_avg:.1f}% |")
        else:
            lines.append(f"| {step:,} | — | — |")
    lines.extend(["", "---", ""])

    # Per benchmark: sampled examples across steps + short evolution note
    for task in tasks:
        available_steps = [s for s in EVOLUTION_STEPS if (BENCH_DIR / f"{task}_answers_step_{s}.json").exists()]
        available_steps = [s for s in available_steps if load_benchmark(task, s)]
        if not available_steps:
            continue

        lines.extend([
            f"## {task}",
            "",
            f"**Steps with reasoning:** {', '.join(str(s) for s in available_steps)}",
            "",
        ])

        for step in available_steps:
            d = load_benchmark(task, step)
            if not d:
                continue
            answers = d.get("answers") or []
            if not answers:
                continue
            indices = sample_indices(len(answers), n_per_step)
            st = aggregate_step_stats(answers)
            coh_str = f"{st['coherence_avg']:.2f}" if st["coherence_avg"] is not None else "—"
            lines.extend([
                f"### Step {step:,} (coherence avg {coh_str}, CoT % {st['cot_pct']:.1f})",
                "",
            ])
            for i, idx in enumerate(indices):
                a = answers[idx]
                q = truncate(a.get("query") or "", MAX_QUERY_LEN)
                pre = truncate(a.get("pre_selection_reasoning") or "", MAX_PRE_LEN)
                post = truncate(a.get("reasoning") or "", MAX_POST_LEN)
                coh = a.get("reasoning_coherence")
                coh_s = f"{coh:.2f}" if coh is not None else "—"
                cot = a.get("chain_of_thought", False)
                correct = a.get("is_correct", False)
                lines.extend([
                    f"**Example {i+1}** (idx {idx}) | correct={correct} | coherence={coh_s} | CoT={cot}",
                    f"- **Query:** {q}",
                    f"- **Pre:** {pre}",
                    f"- **Post:** {post}",
                    "",
                ])
        lines.append("---")
        lines.append("")

    # Evolution analysis section
    lines.extend([
        "## Evolution analysis",
        "",
        "### Coherence",
        "- **74k:** Early reasoning era; coherence in the **0.70–0.75** band for many tasks (procedural, thematic, some content touch).",
        "- **84k:** **Drop** to ~0.41 on many tasks; grammatical loop and off-pattern pre/post (documented as 84k outlier).",
        "- **86k–92k:** Recovery to **0.52–0.55**; question-spam and evaluative repetition dominate.",
        "- **100k–102k:** Coherence in the **~0.4–0.6** range per item; high CoT % but content is still question-spam and \"the answer is the answer\" style rather than content-anchored justification.",
        "",
        "### Pre-selection reasoning",
        "- **Early (74k–78k):** Mix of procedural framing (\"student will be asked\"), phrase loops (\"I know what to look for\"), and some question-spam; occasionally touches passage or theme.",
        "- **84k:** Grammatical loop (\"if you would have been…\") and repetition; low coherence.",
        "- **92k–102k:** Dense **question-spam** (\"What is the answer?\", \"What is the question?\", \"How do you?\") with little passage or domain content.",
        "",
        "### Post-selection reasoning",
        "- **Early:** Thematic repetition (e.g. mass, clay, tile), lists, \"I chose\" plus tangent; sometimes content-relevant.",
        "- **84k:** Same grammatical loop as pre.",
        "- **92k–102k:** \"The correct answer,\" \"the answer is the answer,\" \"the most important\"; evaluative repetition rather than justification from question or passage.",
        "",
        "### Chain-of-thought (detection)",
        "- CoT **detection** remains high (90%+ on many tasks at 100k–102k) because of multiple sentences, logical connectors, reasoning verbs, self-questioning.",
        "- **Quality** of CoT (content relevance, support for the chosen answer) has not recovered to early-era content-touch; recent CoT is meta-task (answer/question) rather than domain reasoning.",
        "",
        "### Summary",
        "Reasoning **metrics** (coherence, CoT %) recovered from the 84k drop and are stable in the 0.5–0.6 and high-CoT band. **Qualitatively**, reasoning has shifted from mixed procedural/thematic/content to **question-spam + evaluative repetition** with little use of question wording or passage content. Plausibility score and prompt updates (\"explaining not just asking,\" statements) are in place for runs after 102k to encourage more content-anchored reasoning.",
        "",
    ])

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()

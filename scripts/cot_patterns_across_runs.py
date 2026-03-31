#!/usr/bin/env python3
"""
Chain-of-thought patterns across the last N runs, for all benchmarks.
Builds summary tables + reasoning samples per benchmark and calls out 84k as outlier.

Usage:
    python scripts/cot_patterns_across_runs.py [--steps 15]
    # Output: collaborative_journals/shared/CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md
"""
import json
import re
from pathlib import Path
from collections import Counter

BENCH_DIR = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "benchmark_reasoning"
OUT_FILE = Path(__file__).resolve().parent.parent / "collaborative_journals" / "shared" / "CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md"
LAST_N_STEPS = 15
SAMPLE_TRUNCATE = 180


def trunc(s: str, max_len: int = SAMPLE_TRUNCATE) -> str:
    s = (s or "").strip().replace("\n", " ")[:max_len]
    return s + ("…" if len((s or "")) >= max_len else "")


def discover_tasks_and_steps() -> dict:
    """Return {task: sorted list of step ints}."""
    pattern = re.compile(r"^(.+)_answers_step_(\d+)\.json$")
    by_task = {}
    if not BENCH_DIR.exists():
        return by_task
    for f in BENCH_DIR.iterdir():
        if not f.is_file():
            continue
        m = pattern.match(f.name)
        if not m:
            continue
        task, step_str = m.group(1), m.group(2)
        step = int(step_str)
        by_task.setdefault(task, []).append(step)
    for task in by_task:
        by_task[task] = sorted(set(by_task[task]))
    return by_task


def load_benchmark(task: str, step: int) -> dict | None:
    path = BENCH_DIR / f"{task}_answers_step_{step}.json"
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def row_for_step(data: dict) -> dict | None:
    answers = data.get("answers") or []
    if not answers:
        return None
    n = len(answers)
    cot_true = sum(1 for a in answers if a.get("chain_of_thought") is True)
    confs = [a.get("cot_confidence") for a in answers if a.get("cot_confidence") is not None]
    cohs = [a.get("reasoning_coherence") for a in answers if a.get("reasoning_coherence") is not None]
    plaus = [a.get("plausibility_score") for a in answers if a.get("plausibility_score") is not None]
    all_indicators = []
    for a in answers:
        for ind in a.get("cot_indicators") or []:
            all_indicators.append(ind)
    top = Counter(all_indicators).most_common(4)
    return {
        "step": data.get("step", 0),
        "n": n,
        "accuracy": data.get("accuracy", 0),
        "cot_pct": 100 * cot_true / n,
        "avg_cot_conf": sum(confs) / len(confs) if confs else 0,
        "avg_coherence": sum(cohs) / len(cohs) if cohs else 0,
        "avg_plausibility": sum(plaus) / len(plaus) if plaus else None,
        "top_indicators": top,
    }


def main():
    tasks_steps = discover_tasks_and_steps()
    if not tasks_steps:
        print("No benchmark files found in", BENCH_DIR)
        return

    # For each task, take last LAST_N_STEPS steps
    task_steps = {}
    for task, steps in sorted(tasks_steps.items()):
        task_steps[task] = steps[-LAST_N_STEPS:] if len(steps) > LAST_N_STEPS else steps

    lines = [
        "# Chain-of-thought patterns across the last 15 runs",
        "",
        "**All benchmarks** — summary by step, reasoning samples (82k / 84k / 86k to highlight outlier), and **84k treated as outlier**.",
        "",
        "---",
        "",
        "## 84k as outlier",
        "",
        "We treat **step 84,000** as an outlier. Across benchmarks, 84k consistently shows:",
        "- **Lower CoT %** (often a sharp drop vs 82k and 86k)",
        "- **Lower avg coherence**",
        "- **Fewer `multiple_sentences`** and sometimes different indicator mix",
        "",
        "So when reading the tables and samples below, compare 82k → 84k → 86k to see the dip and recovery. Pattern: structure (CoT indicators) and coherence drop at 84k, then plateau at a new level after.",
        "",
        "### 82k vs 84k vs 86k (all benchmarks)",
        "",
        "| Task | Step | CoT % | Avg coherence | Avg plausibility |",
        "|------|------|-------|---------------|------------------|",
    ]

    # Build 82k/84k/86k comparison rows for outlier section
    for task in sorted(task_steps.keys()):
        for step in (82000, 84000, 86000):
            data = load_benchmark(task, step)
            if not data:
                continue
            r = row_for_step(data)
            if not r:
                continue
            plaus_str = f"{r['avg_plausibility']:.2f}" if r.get("avg_plausibility") is not None else "—"
            lines.append(f"| {task} | {step} | {r['cot_pct']:.1f}% | {r['avg_coherence']:.2f} | {plaus_str} |")
    lines.extend(["", "---", ""])

    # Per-task: summary table + reasoning samples (82k, 84k, 86k)
    for task in sorted(task_steps.keys()):
        steps = task_steps[task]
        rows = []
        for step in steps:
            data = load_benchmark(task, step)
            if not data:
                continue
            r = row_for_step(data)
            if not r:
                continue
            rows.append(r)

        if not rows:
            continue

        lines.extend([
            f"## {task}",
            "",
            f"**Steps:** {steps[0]} → {steps[-1]}  ({len(steps)} runs)",
            "",
            "| Step | Accuracy | CoT % | Avg CoT conf | Avg coherence | Avg plausibility | Top indicators |",
            "|------|----------|-------|--------------|---------------|------------------|----------------|",
        ])
        for r in rows:
            ind_str = ", ".join(f"{k}({c})" for k, c in r["top_indicators"])
            plaus_str = f"{r['avg_plausibility']:.2f}" if r.get("avg_plausibility") is not None else "—"
            lines.append(f"| {r['step']} | {r['accuracy']:.2%} | {r['cot_pct']:.1f}% | {r['avg_cot_conf']:.2f} | {r['avg_coherence']:.2f} | {plaus_str} | {ind_str} |")

        # Reasoning samples for every step (same treatment as original arc_challenge section)
        lines.extend(["", "### Reasoning samples (one CoT true, one CoT false per step)", ""])
        for step in steps:
            data = load_benchmark(task, step)
            if not data:
                continue
            r = row_for_step(data)
            if not r:
                continue
            answers = data.get("answers") or []
            with_cot = [a for a in answers if a.get("chain_of_thought") is True]
            without_cot = [a for a in answers if a.get("chain_of_thought") is not True]
            lines.append(f"#### Step {step}")
            lines.append("")
            if with_cot:
                lines.append(f"**CoT true:**")
                lines.append(f"> {trunc(with_cot[0].get('reasoning') or '')}")
                lines.append("")
            if without_cot:
                lines.append(f"**CoT false:**")
                lines.append(f"> {trunc(without_cot[0].get('reasoning') or '')}")
                lines.append("")
            lines.append("---")
            lines.append("")
        lines.append("")

    lines.extend([
        "",
        "## Pattern notes",
        "",
        "- **84k:** Treat as outlier; CoT % and coherence dip across benchmarks, then recover by 86k.",
        "- **Indicators:** `multiple_sentences` and `logical_connectors` dominate when not at 84k; at 84k, indicator mix often shifts.",
        "- **Samples:** Compare 82k vs 84k vs 86k text to see the coherence/quality dip at 84k.",
        "",
    ])

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print("Wrote", OUT_FILE)
    print("Tasks:", list(task_steps.keys()))


if __name__ == "__main__":
    main()

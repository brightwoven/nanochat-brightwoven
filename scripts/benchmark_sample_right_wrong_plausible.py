#!/usr/bin/env python3
"""
Sample N Right, N Wrong, and N Plausible examples from each benchmark at a given step.
Plausible = wrong by benchmark but high word overlap with gold (candidate defensible).
Writes to a markdown doc.

Usage:
    python scripts/benchmark_sample_right_wrong_plausible.py [--step 102000] [--per-category 10]
"""
import json
import re
from pathlib import Path

BENCH_DIR = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "benchmark_reasoning"
OUT_DIR = Path(__file__).resolve().parent.parent / "collaborative_journals" / "shared"
STEP = 102000
MAX_QUERY = 300
MAX_ANSWER = 200
MAX_REASONING = 150


def word_overlap(a: str, b: str) -> float:
    """Jaccard-like overlap [0,1] between word sets."""
    a = (a or "").strip().lower()
    b = (b or "").strip().lower()
    wa = set(re.findall(r"\w+", a))
    wb = set(re.findall(r"\w+", b))
    if not wa and not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def trunc(s: str, max_len: int) -> str:
    s = (s or "").strip().replace("\n", " ")[:max_len]
    return s + ("…" if len(s) >= max_len else "")


def load_benchmark(task: str, step: int) -> list | None:
    path = BENCH_DIR / f"{task}_answers_step_{step}.json"
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("answers") or []
    except Exception:
        return None


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Sample right/wrong/plausible from benchmark JSONs")
    ap.add_argument("--step", type=int, default=STEP, help="Training step")
    ap.add_argument("--per-category", type=int, default=10, help="Number of examples per category (right, wrong, plausible)")
    args = ap.parse_args()
    step = args.step
    n_per = max(1, args.per_category)

    # Discover tasks that have this step
    pattern = re.compile(r"^(.+)_answers_step_\d+\.json$")
    tasks = set()
    for f in BENCH_DIR.glob(f"*_answers_step_{step}.json"):
        m = pattern.match(f.name)
        if m:
            tasks.add(m.group(1))

    lines = [
        "# Benchmark sample: Right, Wrong, and Plausible answers (step " + str(step) + ")",
        "",
        f"**{n_per}** **right** (correct), **{n_per}** **wrong** (incorrect, low similarity to gold), and **{n_per}** **plausible** (wrong by benchmark but high similarity to gold) per benchmark.",
        "",
        "---",
        "",
    ]

    for task in sorted(tasks):
        answers = load_benchmark(task, step)
        if not answers:
            continue
        correct_list = [a for a in answers if a.get("is_correct") is True]
        wrong_list = [a for a in answers if a.get("is_correct") is not True]

        right_picks = correct_list[:n_per]
        if wrong_list:
            with_overlap = [(a, word_overlap(a.get("selected_answer") or "", a.get("correct_answer") or "")) for a in wrong_list]
            with_overlap.sort(key=lambda x: x[1])
            wrong_picks = [a for a, _ in with_overlap[:n_per]]
            with_overlap.sort(key=lambda x: -x[1])
            plausible_picks = [a for a, _ in with_overlap[:n_per]]
        else:
            wrong_picks = []
            plausible_picks = []

        lines.append(f"## {task}")
        lines.append("")

        lines.append("### ✓ Right")
        lines.append("")
        if right_picks:
            for i, a in enumerate(right_picks, 1):
                lines.append(f"**{i}.** {trunc(a.get('query') or '', MAX_QUERY)}")
                lines.append(f"**Selected (correct):** {trunc(a.get('selected_answer') or '', MAX_ANSWER)}")
                lines.append(f"*Reasoning (excerpt):* {trunc(a.get('reasoning') or '', MAX_REASONING)}")
                lines.append("")
        else:
            lines.append("*No correct examples.*")
            lines.append("")

        lines.append("### ✗ Wrong")
        lines.append("")
        if wrong_picks:
            for i, a in enumerate(wrong_picks, 1):
                lines.append(f"**{i}.** {trunc(a.get('query') or '', MAX_QUERY)}")
                lines.append(f"**Selected:** {trunc(a.get('selected_answer') or '', MAX_ANSWER)}")
                lines.append(f"**Gold:** {trunc(a.get('correct_answer') or '', MAX_ANSWER)}")
                lines.append(f"*Reasoning (excerpt):* {trunc(a.get('reasoning') or '', MAX_REASONING)}")
                lines.append("")
        else:
            lines.append("*No wrong examples.*")
            lines.append("")

        lines.append("### ∼ Plausible (wrong by benchmark, high overlap with gold)")
        lines.append("")
        if plausible_picks:
            for i, a in enumerate(plausible_picks, 1):
                ov = word_overlap(a.get("selected_answer") or "", a.get("correct_answer") or "")
                lines.append(f"**{i}.** {trunc(a.get('query') or '', MAX_QUERY)}")
                lines.append(f"**Selected:** {trunc(a.get('selected_answer') or '', MAX_ANSWER)}")
                lines.append(f"**Gold:** {trunc(a.get('correct_answer') or '', MAX_ANSWER)}")
                lines.append(f"*Overlap: {ov:.2f}* | *Reasoning (excerpt):* {trunc(a.get('reasoning') or '', MAX_REASONING)}")
                lines.append("")
        else:
            lines.append("*No wrong answers to sample.*")
            lines.append("")

        lines.append("---")
        lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUT_DIR / f"BENCHMARK_SAMPLE_RIGHT_WRONG_PLAUSIBLE_{step}.md"
    out_file.write_text("\n".join(lines), encoding="utf-8")
    print("Wrote", out_file)

    # Add link to post-run summary if it exists
    summary_file = OUT_DIR / "POST_RUN_SUMMARY_102000.md"
    if summary_file.exists() and step == 102000:
        content = summary_file.read_text(encoding="utf-8")
        anchor = "BENCHMARK_SAMPLE_RIGHT_WRONG_PLAUSIBLE"
        if anchor not in content:
            insert = "\n| **Right / Wrong / Plausible samples** | `BENCHMARK_SAMPLE_RIGHT_WRONG_PLAUSIBLE_102000.md` — 10 right, 10 wrong, 10 plausible per benchmark. |\n"
            if "| **PIQA reasoning review** |" in content:
                content = content.replace(
                    "| **PIQA reasoning review** |",
                    insert + "| **PIQA reasoning review** |",
                )
            else:
                content = content.replace("## Done after run", "## Done after run\n\n" + insert.strip() + "\n")
            summary_file.write_text(content, encoding="utf-8")
            print("Updated", summary_file, "with link to sample doc")


if __name__ == "__main__":
    main()

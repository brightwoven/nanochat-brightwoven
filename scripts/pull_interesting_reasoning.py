#!/usr/bin/env python3
"""
Pull the most interesting reasoning segments from step 88000 benchmark JSONs.
Selects by: high reasoning_coherence, interesting content (you/problem/steps), mix of correct/incorrect.
Outputs markdown for collaborative_journals/shared.
"""
import json
import os
from pathlib import Path

BENCH_DIR = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "benchmark_reasoning"
STEP = 88000
OUT_PATH = Path(__file__).resolve().parent.parent / "collaborative_journals" / "shared" / "benchmark_reasoning_highlights_step_88000.md"

def truncate(s: str, max_len: int = 420) -> str:
    s = (s or "").strip().replace("<|bos|>", "").strip()
    if len(s) <= max_len:
        return s
    return s[: max_len].rsplit(" ", 1)[0] + "…"

def interesting_score(a: dict) -> float:
    """Score for 'interesting' reasoning: coherence + thematic hooks."""
    r = a.get("reasoning") or ""
    coh = float(a.get("reasoning_coherence") or 0)
    # Boost if contains relational/problem/step language
    boost = 0
    if "you " in r or " your " in r:
        boost += 0.1
    if "problem" in r or "question" in r:
        boost += 0.05
    if "First" in r or "Step" in r or "1." in r[:100]:
        boost += 0.05
    return coh + boost

def main():
    if not BENCH_DIR.exists():
        print(f"Missing {BENCH_DIR}")
        return
    files = sorted(BENCH_DIR.glob(f"*_answers_step_{STEP}.json"))
    lines = [
        "# Benchmark reasoning highlights — Step 88000",
        "",
        "Selected **interesting reasoning segments** from step 88000 benchmark runs.",
        "Selection favors **reasoning coherence** and **thematically interesting** content; includes both correct and incorrect answers.",
        "",
        f"**Step:** {STEP}  |  **Source:** `.cache-nanochat/benchmark_reasoning/*_answers_step_{STEP}.json`",
        "",
        "---",
        "",
    ]
    for fpath in files:
        task = fpath.stem.replace(f"_answers_step_{STEP}", "").replace("_", " ").title()
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            lines.append(f"## {task}\n\n*Error loading: {e}*\n")
            continue
        answers = data.get("answers") or []
        if not answers:
            lines.append(f"## {task}\n\n*No answers.*\n")
            continue
        # Sort by interesting score desc, take top 3
        scored = [(interesting_score(a), a) for a in answers]
        scored.sort(key=lambda x: -x[0])
        chosen = [a for _, a in scored[:4]]
        # Prefer at least one correct and one incorrect if available
        correct = [a for a in chosen if a.get("is_correct")]
        incorrect = [a for a in chosen if not a.get("is_correct")]
        if correct and incorrect:
            display = [correct[0], incorrect[0]]
            rest = [a for a in chosen if a not in display]
            if rest and len(display) < 3:
                display.append(rest[0])
        else:
            display = chosen[:3]
        lines.append(f"## {task}")
        lines.append("")
        for i, a in enumerate(display, 1):
            q = (a.get("query") or "")[:200] + ("…" if len((a.get("query") or "")) > 200 else "")
            reasoning = truncate(a.get("reasoning") or "", 400)
            correct_lab = "✓" if a.get("is_correct") else "✗"
            sel = a.get("selected_answer") or ""
            if len(sel) > 120:
                sel = sel[:120] + "…"
            lines.append(f"### Excerpt {i} {correct_lab}")
            lines.append("")
            lines.append(f"**Q:** {q}")
            lines.append("")
            lines.append(f"**Selected:** {sel}")
            lines.append("")
            lines.append(f"**Reasoning (excerpt):** {reasoning}")
            lines.append("")
            lines.append(f"*reasoning_coherence: {a.get('reasoning_coherence', 0):.2f}*")
            lines.append("")
        lines.append("---")
        lines.append("")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {OUT_PATH}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Compare reasoning coherence + CoT + plausibility + relevance between two benchmark steps (pre/post).
Stratified samples: right, definitely wrong (low overlap with gold), plausibly wrong (high overlap).

Relevance: uses JSON field ``reasoning_relevance`` / ``pre_selection_reasoning_relevance`` when present;
otherwise recomputes via ``nanochat.core_eval.evaluate_reasoning_relevance`` on the saved ``query`` text
(note: cached ``query`` is truncated — scores may be conservative vs live eval).

Usage:
  python scripts/benchmark_pre_post_coherence_cot_compare.py \\
    --pre-step 102000 --post-step 104000 --seed 42

  # Short excerpts (old behavior: 320 / 180 / 220 char caps):
  python scripts/benchmark_pre_post_coherence_cot_compare.py --excerpts

Output: collaborative_journals/shared/BENCHMARK_PRE_POST_COHERENCE_COT_STEP_<pre>_vs_<post>.md

**Defaults:** full question (all bytes in JSON `query`), full answers, full reasoning in fenced blocks.
Cached JSON still truncates `query` (~200 chars) at eval time — only reasoning/pre-reasoning are complete on disk.
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BENCH_DIR = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "benchmark_reasoning"
OUT_DIR = Path(__file__).resolve().parent.parent / "collaborative_journals" / "shared"

# Legacy excerpt caps (used with --excerpts)
_EXCERPT_Q = 320
_EXCERPT_ANS = 180
_EXCERPT_REASON = 220


def word_overlap(a: str, b: str) -> float:
    a = (a or "").strip().lower()
    b = (b or "").strip().lower()
    wa = set(re.findall(r"\w+", a))
    wb = set(re.findall(r"\w+", b))
    if not wa and not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def clip_inline(s: Optional[str], max_len: int) -> str:
    """Single-line display. max_len <= 0 means no cap (newlines → spaces)."""
    t = (s or "").strip().replace("\n", " ")
    if max_len <= 0 or len(t) <= max_len:
        return t
    return t[: max_len - 1] + "…"


def fenced_code_lines(body: str) -> List[str]:
    """Markdown fence; lengthen fence if body contains the same run of tildes."""
    body = body or ""
    fence = "~~~~"
    while fence in body:
        fence += "~"
    return [fence, body.rstrip("\n"), fence]


def emit_reasoning_block(title: str, body: Optional[str], max_len: int) -> List[str]:
    """
    If max_len > 0: one blockquote line (truncated, flattened).
    If max_len <= 0: full text in a tilde-fenced block (newlines preserved).
    """
    body = body or ""
    out: List[str] = [f"**{title}**", ""]
    if max_len <= 0:
        if not body.strip():
            out.append("*—*")
        else:
            out.extend(fenced_code_lines(body))
        out.append("")
        return out
    one = body.strip().replace("\n", " ")
    if len(one) > max_len:
        one = one[: max_len - 1] + "…"
    out.append(f"> {one}")
    out.append("")
    return out


def load_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def relevance_query_for_saved_answer(answer: dict) -> str:
    """Question text as stored in benchmark JSON (often truncated to ~200 chars)."""
    return (answer.get("query") or answer.get("question") or "")[:4000]


def _import_evaluate_reasoning_relevance():
    try:
        from nanochat.core_eval import evaluate_reasoning_relevance

        return evaluate_reasoning_relevance
    except Exception:
        return None


def get_post_reasoning_relevance(answer: dict, _task: str) -> Optional[float]:
    """Post-selection reasoning vs question vocabulary (0–1)."""
    if answer.get("reasoning_relevance") is not None:
        return float(answer["reasoning_relevance"])
    reasoning = answer.get("reasoning")
    if not reasoning or not str(reasoning).strip():
        return None
    fn = _import_evaluate_reasoning_relevance()
    if fn is None:
        return None
    return float(fn(relevance_query_for_saved_answer(answer), reasoning))


def get_pre_reasoning_relevance(answer: dict, _task: str) -> Optional[float]:
    """Pre-selection reasoning vs question vocabulary (0–1)."""
    if answer.get("pre_selection_reasoning_relevance") is not None:
        return float(answer["pre_selection_reasoning_relevance"])
    pre = answer.get("pre_selection_reasoning")
    if not pre or not str(pre).strip():
        return None
    fn = _import_evaluate_reasoning_relevance()
    if fn is None:
        return None
    return float(fn(relevance_query_for_saved_answer(answer), pre))


def aggregate(answers: List[dict], task: str = "") -> Dict[str, Any]:
    coherences: List[float] = []
    plaus: List[float] = []
    cot_n = 0
    pre_lens: List[int] = []
    post_lens: List[int] = []
    post_rels: List[float] = []
    pre_rels: List[float] = []
    for a in answers:
        c = a.get("reasoning_coherence")
        if c is not None:
            coherences.append(float(c))
        p = a.get("plausibility_score")
        if p is not None:
            plaus.append(float(p))
        if a.get("chain_of_thought") is True:
            cot_n += 1
        pr = (a.get("pre_selection_reasoning") or "").strip()
        po = (a.get("reasoning") or "").strip()
        if pr:
            pre_lens.append(len(pr))
        if po:
            post_lens.append(len(po))
        rv = get_post_reasoning_relevance(a, task)
        if rv is not None:
            post_rels.append(rv)
        prv = get_pre_reasoning_relevance(a, task)
        if prv is not None:
            pre_rels.append(prv)
    n = len(answers) or 1
    return {
        "coherence_avg": sum(coherences) / len(coherences) if coherences else 0.0,
        "plausibility_avg": sum(plaus) / len(plaus) if plaus else None,
        "plausibility_pct_mean": (sum(plaus) / len(plaus) * 100.0) if plaus else None,
        "pct_plaus_ge_half": 100.0 * sum(1 for x in plaus if x >= 0.5) / len(plaus) if plaus else None,
        "cot_pct": 100.0 * cot_n / n,
        "pre_len_avg": sum(pre_lens) / len(pre_lens) if pre_lens else 0.0,
        "post_len_avg": sum(post_lens) / len(post_lens) if post_lens else 0.0,
        "post_relevance_avg": sum(post_rels) / len(post_rels) if post_rels else None,
        "pre_relevance_avg": sum(pre_rels) / len(pre_rels) if pre_rels else None,
        "n": len(answers),
    }


def pick_stratified(
    answers_post: List[dict],
    n_right: int,
    n_wrong: int,
    n_plausible: int,
    rng: random.Random,
) -> List[Tuple[str, dict]]:
    """Categories from POST step; returns (label, answer_dict)."""
    correct = [a for a in answers_post if a.get("is_correct") is True]
    wrong = [a for a in answers_post if a.get("is_correct") is not True]
    scored = [(a, word_overlap(a.get("selected_answer") or "", a.get("correct_answer") or "")) for a in wrong]
    scored.sort(key=lambda x: x[1])  # low overlap first
    definitely_wrong_pool = [a for a, ov in scored if ov < 0.35]
    plausible_wrong_pool = [a for a, ov in scored if ov >= 0.35]

    def sample(pool: List[dict], k: int) -> List[dict]:
        if len(pool) <= k:
            return list(pool)
        return rng.sample(pool, k)

    rights = sample(correct, n_right)
    wrongs = sample(definitely_wrong_pool if definitely_wrong_pool else wrong, n_wrong)
    plaus = sample(plausible_wrong_pool if plausible_wrong_pool else wrong, n_plausible)

    out: List[Tuple[str, dict]] = []
    for a in rights:
        out.append(("right", a))
    for a in wrongs:
        out.append(("definitely_wrong", a))
    for a in plaus:
        out.append(("plausibly_wrong", a))
    rng.shuffle(out)
    return out


def by_idx(answers: List[dict]) -> Dict[int, dict]:
    return {int(a["idx"]): a for a in answers if "idx" in a}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pre-step", type=int, default=102000)
    ap.add_argument("--post-step", type=int, default=104000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--n-right", type=int, default=7)
    ap.add_argument("--n-wrong", type=int, default=7)
    ap.add_argument("--n-plausible", type=int, default=6)
    ap.add_argument(
        "--excerpts",
        action="store_true",
        help="Short excerpts only (query 320 / answers 180 / reasoning 220 chars)",
    )
    ap.add_argument(
        "--max-query-chars",
        type=int,
        default=0,
        help="Cap question line length; 0 = no cap (still limited by JSON truncation)",
    )
    ap.add_argument(
        "--max-answer-chars",
        type=int,
        default=0,
        help="Cap selected/gold lines; 0 = full text",
    )
    ap.add_argument(
        "--max-reason-chars",
        type=int,
        default=0,
        help="Cap reasoning blocks; 0 = full text in fenced blocks (post + pre selection, both checkpoints)",
    )
    args = ap.parse_args()
    if args.excerpts:
        max_q, max_a, max_r = _EXCERPT_Q, _EXCERPT_ANS, _EXCERPT_REASON
    else:
        max_q = args.max_query_chars
        max_a = args.max_answer_chars
        max_r = args.max_reason_chars
    pre_s, post_s = args.pre_step, args.post_step
    rng = random.Random(args.seed)

    if not BENCH_DIR.exists():
        print(f"Missing {BENCH_DIR}")
        return

    pattern = re.compile(r"^(.+)_answers_step_\d+\.json$")
    tasks_pre = set()
    for f in BENCH_DIR.glob(f"*_answers_step_{pre_s}.json"):
        m = pattern.match(f.name)
        if m:
            tasks_pre.add(m.group(1))
    tasks_post = set()
    for f in BENCH_DIR.glob(f"*_answers_step_{post_s}.json"):
        m = pattern.match(f.name)
        if m:
            tasks_post.add(m.group(1))
    tasks = sorted(tasks_pre & tasks_post)
    if not tasks:
        print("No overlapping tasks between steps.")
        return

    lines: List[str] = [
        "# Pre/post benchmark: reasoning coherence, CoT, plausibility, relevance",
        "",
        f"**Pre step:** {pre_s} (before latest reasoning/plausibility prompt pipeline)  ",
        f"**Post step:** {post_s} (after adjustments)  ",
        f"**Stratified sample per task:** {args.n_right} right + {args.n_wrong} definitely wrong + "
        f"{args.n_plausible} plausibly wrong = **{args.n_right + args.n_wrong + args.n_plausible}** examples.  ",
        f"**Random seed:** {args.seed}",
        "",
        "Plausibility is **0–1** (model-estimated); **Plausibility %** = mean × 100. "
        "**% ≥0.5** = fraction of items with plausibility score at least 0.5.",
        "",
        "**Relevance (post / pre):** **0–1** lexical overlap between the **question text** (saved `query` field) "
        "and **post-selection** or **pre-selection** reasoning (`evaluate_reasoning_relevance` in `nanochat/core_eval.py`). "
        "Uses stored `reasoning_relevance` / `pre_selection_reasoning_relevance` when present; otherwise recomputed. "
        "**Note:** cached JSON usually truncates `query` (~200 chars), so recomputed relevance can be **conservative** vs live eval with full stems.",
        "",
        "**Reasoning text in this file:** By default, **post-selection** and **pre-selection** reasoning are printed **in full** "
        "(tilde-fenced blocks). Pass `--excerpts` or `--max-reason-chars N` for shorter reports.",
        "",
        "### Limitations / confounds",
        "",
        f"This **{pre_s} → {post_s}** slice is **not** a clean “prompt-only” or “grad-only” experiment. Around the same window, **training dynamics also changed** (e.g. **gradient / LR / clip / loss weighting**). A **dip in mean reasoning coherence** (or shifts in CoT %) can therefore reflect:",
        "",
        "- **Prompt / eval-pipeline** changes (what the model is asked to write, how coherence is scored), **and/or**",
        "- **Optimization noise** — larger or sharper gradients often perturb subtle behaviors (consistent internal reasoning) even when headline accuracy moves differently.",
        "",
        "**Interpretation:** treat deltas here as a **bundle effect** unless you isolate variables in a follow-up (see below). Mention this whenever citing this file as evidence that “the prompt hurt coherence.”",
        "",
        "### Alternatives for tracking pre/post reasoning (cleaner than step A vs step B alone)",
        "",
        "1. **Stagger interventions** — Hold **grad schedule fixed** for N steps while only changing reasoning prompts (or vice versa). Compare checkpoints **before/after one change** with the other held constant.",
        "2. **Checkpoint replay** — Take a **single frozen weight** (e.g. step 102000), run **two eval passes**: old prompt vs new prompt in the benchmark harness. Attributes differences to **prompt/instrumentation**, not training.",
        "3. **Frozen-data micro-runs** — Short runs (same data slice, few hundred–few k steps): **prompt-only** vs **grad-only** vs **both**; same eval JSON schema so tables are comparable.",
        "4. **Per-run metadata in JSON** — When writing `benchmark_reasoning/*_answers_step_*.json`, log **`training_config_hash`** or explicit fields: `lr`, `grad_clip`, `reasoning_prompt_id`, `eval_script_git_sha`. Makes “what changed” queryable without archaeology.",
        "5. **Time series, not just two points** — Export coherence / plausibility / CoT % / **relevance** **every K steps** (or every benchmark run) into one CSV/plot; spikes line up with config commits in git or wandb tags.",
        "6. **Held-out probe set** — A **fixed small set of items** (ids + questions) evaluated every checkpoint with **identical decoding**; pre/post reasoning text is easier to eyeball than full benchmarks.",
        "7. **Pairwise on same items** — What this report does for **same `idx`** pre/post is good; extend with **replay** (item 2) so **weights are identical** when testing prompt wording.",
        "8. **Reasoning relevance** — Track **on-topic vocabulary** (question ↔ reasoning) separately from correctness and from coherence-with-selected-answer; see `REASONING_COHERENCE_EVALUATION_AND_BOOST.md` §1.5.",
        "",
        "---",
        "",
        "## Aggregate comparison (all examples in each JSON)",
        "",
        "| Task | Acc (pre) | Acc (post) | Coh (pre) | Coh (post) | Plaus mean % (pre) | Plaus mean % (post) | %≥0.5 (pre) | %≥0.5 (post) | CoT % (pre) | CoT % (post) | Post-rel (pre) | Post-rel (post) | Pre-rel (pre) | Pre-rel (post) |",
        "|------|-----------|------------|-----------|------------|--------------------|---------------------|-------------|--------------|-------------|-------------|----------------|-----------------|---------------|----------------|",
    ]

    for task in tasks:
        p_pre = BENCH_DIR / f"{task}_answers_step_{pre_s}.json"
        p_post = BENCH_DIR / f"{task}_answers_step_{post_s}.json"
        d_pre = load_json(p_pre)
        d_post = load_json(p_post)
        if not d_pre or not d_post:
            continue
        a_pre = d_pre.get("answers") or []
        a_post = d_post.get("answers") or []
        if not a_pre or not a_post:
            continue
        s_pre = aggregate(a_pre, task)
        s_post = aggregate(a_post, task)
        acc_pre = float(d_pre.get("accuracy") or 0)
        acc_post = float(d_post.get("accuracy") or 0)

        def pmean(s: Dict[str, Any]) -> str:
            v = s.get("plausibility_pct_mean")
            return f"{v:.1f}%" if v is not None else "—"

        def pge(s: Dict[str, Any]) -> str:
            v = s.get("pct_plaus_ge_half")
            return f"{v:.1f}%" if v is not None else "—"

        def rel3(s: Dict[str, Any], key: str) -> str:
            v = s.get(key)
            return f"{float(v):.3f}" if v is not None else "—"

        lines.append(
            f"| {task} | {acc_pre:.2%} | {acc_post:.2%} | {s_pre['coherence_avg']:.3f} | {s_post['coherence_avg']:.3f} | "
            f"{pmean(s_pre)} | {pmean(s_post)} | {pge(s_pre)} | {pge(s_post)} | "
            f"{s_pre['cot_pct']:.1f}% | {s_post['cot_pct']:.1f}% | "
            f"{rel3(s_pre, 'post_relevance_avg')} | {rel3(s_post, 'post_relevance_avg')} | "
            f"{rel3(s_pre, 'pre_relevance_avg')} | {rel3(s_post, 'pre_relevance_avg')} |"
        )

    lines.extend(["", "---", "", "## Stratified examples (same `idx` pre vs post)", ""])

    for task in tasks:
        p_pre = BENCH_DIR / f"{task}_answers_step_{pre_s}.json"
        p_post = BENCH_DIR / f"{task}_answers_step_{post_s}.json"
        d_pre = load_json(p_pre)
        d_post = load_json(p_post)
        if not d_pre or not d_post:
            continue
        a_pre = d_pre.get("answers") or []
        a_post = d_post.get("answers") or []
        map_pre = by_idx(a_pre)
        map_post = by_idx(a_post)
        picks = pick_stratified(
            a_post,
            args.n_right,
            args.n_wrong,
            args.n_plausible,
            rng,
        )
        lines.append(f"### {task}")
        lines.append("")
        shown = 0
        for label, ap_ in picks:
            idx = int(ap_["idx"])
            pre_a = map_pre.get(idx)
            post_a = map_post.get(idx)
            if pre_a is None or post_a is None:
                continue
            shown += 1
            ov = word_overlap(post_a.get("selected_answer") or "", post_a.get("correct_answer") or "")
            lines.append(f"#### Example {shown} — **{label}** (idx={idx}, word-overlap wrong vs gold: {ov:.2f})")
            lines.append("")
            q_raw = post_a.get("query") or ""
            q = clip_inline(q_raw, max_q)
            q_label = "Question (excerpt)" if max_q > 0 else "Question (full text in JSON)"
            lines.append(f"**{q_label}:** {q}")
            lines.append("")
            lines.append("| | **Pre (step " + str(pre_s) + ")** | **Post (step " + str(post_s) + ")** |")
            lines.append("|---|----------------|----------------|")
            lines.append(
                f"| Correct? | {'✓' if pre_a.get('is_correct') else '✗'} | "
                f"{'✓' if post_a.get('is_correct') else '✗'} |"
            )
            pc_pre = pre_a.get("plausibility_score")
            pc_post = post_a.get("plausibility_score")
            lines.append(
                f"| Plausibility (0–1) | {pc_pre if pc_pre is not None else '—'} | "
                f"{pc_post if pc_post is not None else '—'} |"
            )
            if pc_pre is not None and pc_post is not None:
                lines.append(
                    f"| Plausibility % | {100 * float(pc_pre):.1f}% | {100 * float(pc_post):.1f}% |"
                )
            else:
                lines.append("| Plausibility % | — | — |")
            coh_pre = pre_a.get("reasoning_coherence")
            coh_post = post_a.get("reasoning_coherence")
            coh_pre_s = f"{float(coh_pre):.3f}" if coh_pre is not None else "—"
            coh_post_s = f"{float(coh_post):.3f}" if coh_post is not None else "—"
            lines.append(f"| Coherence | {coh_pre_s} | {coh_post_s} |")
            pr_pre = get_post_reasoning_relevance(pre_a, task)
            pr_post = get_post_reasoning_relevance(post_a, task)
            r0_pre = get_pre_reasoning_relevance(pre_a, task)
            r0_post = get_pre_reasoning_relevance(post_a, task)
            lines.append(
                "| Relevance post (0–1) | "
                f"{f'{pr_pre:.3f}' if pr_pre is not None else '—'} | "
                f"{f'{pr_post:.3f}' if pr_post is not None else '—'} |"
            )
            lines.append(
                "| Relevance pre (0–1) | "
                f"{f'{r0_pre:.3f}' if r0_pre is not None else '—'} | "
                f"{f'{r0_post:.3f}' if r0_post is not None else '—'} |"
            )
            lines.append(
                f"| CoT | {pre_a.get('chain_of_thought')} | {post_a.get('chain_of_thought')} |"
            )
            lines.append(
                f"| CoT conf | {pre_a.get('cot_confidence', '—')} | {post_a.get('cot_confidence', '—')} |"
            )
            lines.append("")
            lines.append(f"**Selected (post):** {clip_inline(post_a.get('selected_answer'), max_a)}")
            lines.append(f"**Gold:** {clip_inline(post_a.get('correct_answer'), max_a)}")
            lines.append("")
            lines.extend(
                emit_reasoning_block(
                    "Post-selection reasoning — post checkpoint (step " + str(post_s) + ")",
                    post_a.get("reasoning"),
                    max_r,
                )
            )
            lines.extend(
                emit_reasoning_block(
                    "Post-selection reasoning — pre checkpoint (step " + str(pre_s) + ")",
                    pre_a.get("reasoning"),
                    max_r,
                )
            )
            lines.extend(
                emit_reasoning_block(
                    "Pre-selection reasoning — post checkpoint (step " + str(post_s) + ")",
                    post_a.get("pre_selection_reasoning"),
                    max_r,
                )
            )
            lines.extend(
                emit_reasoning_block(
                    "Pre-selection reasoning — pre checkpoint (step " + str(pre_s) + ")",
                    pre_a.get("pre_selection_reasoning"),
                    max_r,
                )
            )
        if shown == 0:
            lines.append("*No paired idx examples.*")
            lines.append("")

    out_path = OUT_DIR / f"BENCHMARK_PRE_POST_COHERENCE_COT_STEP_{pre_s}_vs_{post_s}.md"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()

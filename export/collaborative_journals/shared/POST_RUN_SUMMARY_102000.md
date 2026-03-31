# Post-run summary — step 102,000 (training_20260311_212121)

**Run finished:** Step 102000. Full validation + CORE benchmarks ran at 102k; checkpoints and benchmark reasoning JSONs saved.

---

## Done after run

| Task | Output / link |
|------|----------------|
| **Benchmark pre/post CoT check-in** | `BENCHMARK_PRE_POST_COT_CHECKIN_STEP_102000.md` — metrics + random examples for 102k; compare to 100k for reasoning-prompt impact. |
| **CoT patterns across runs** | `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md` — regenerated to include 102k; 84k outlier section + all benchmarks. |

| **Right / Wrong / Plausible samples** | `BENCHMARK_SAMPLE_RIGHT_WRONG_PLAUSIBLE_102000.md` — 10 right, 10 wrong, 10 plausible per benchmark. |
| **PIQA reasoning review** | `PIQA_REASONING_COHERENCE_COT_STEP_102000.md` — 15 random PIQA examples + "marked wrong but plausibly correct" section (from earlier 102k data). |
| **Reasoning evolution** | `BENCHMARK_REASONING_EVOLUTION_ANALYSIS.md` — 10–15 examples per benchmark across steps 74k, 84k, 92k, 100k, 102k; evolution of pre/post and CoT to latest. |

---

## 100k vs 102k (quick comparison)

From the two check-in docs:

- **Coherence:** 100k overall ~0.52–0.56 (arc_challenge 0.56, piqa 0.66); 102k similar (arc_challenge 0.55, piqa 0.65, hellaswag 0.76). No big shift.
- **CoT %:** 100k 90.9–100% by task; 102k 98.2–100%. Slight uptick on agi_eval_lsat_ar (90.9% → 100%) and boolq (96.6% → 98.2%).
- **Accuracy:** Small changes (e.g. arc_easy 28%→28.4%, boolq 45.6%→48.6%, piqa 52.8%→51.4%). Plausibility score and prompt wording are in place for the *next* run to show any effect.

---

## Scripts to re-run later

- `python3 scripts/benchmark_pre_post_cot_checkin.py --step <step> --samples 4`
- `python3 scripts/cot_patterns_across_runs.py`
- `python3 scripts/benchmark_sample_right_wrong_plausible.py --step 102000`
- `python3 scripts/benchmark_reasoning_evolution.py --samples-per-step 3` (evolution analysis)

---

## Refs

- Reasoning coherence + plausibility: `REASONING_COHERENCE_EVALUATION_AND_BOOST.md`
- 84k outlier (loss/grad, wandb): `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md` § "84k as outlier"
- Post–98k to-do (most done): `POST_RUN_TODO_after_98k_run.md`

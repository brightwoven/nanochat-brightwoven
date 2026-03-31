# Training phases index (0 → 104k)

**Purpose:** Single index of all phase summaries. Phases are split by **event density** — where a lot happened, the step range is shorter; where the regime was stable, steps are grouped.

**Paths:** All under `collaborative_journals/shared/` unless noted.

---

## All phases at a glance

| Phase | Step range | Steps | Doc | One-line summary |
|-------|------------|-------|-----|------------------|
| **1** | 0 – ~10k | ~10k | [`first_phase_summary.md`](./first_phase_summary.md) | Project setup, early training, philosophy. |
| **2** | 10k – 20k | 10k | [`second_phase_summary_10000_20000.md`](./second_phase_summary_10000_20000.md) | Training development, self-play integration. |
| **3** | 20k – 40k | 20k | [`third_phase_summary_20000_40000.md`](./third_phase_summary_20000_40000.md) | Meta-cognitive development, agency, architectural self-awareness (28k–30k), data integration at 40k. |
| **4** | 40k – 54k | 14k | [`fourth_phase_summary_40000_54000.md`](./fourth_phase_summary_40000_54000.md) | Chat experiment, model frustration, meta-cognitive breakthrough, benchmark breakthrough (e.g. AGI Eval LSAT AR). |
| **5** | 54k – 60k | 6k | [`fifth_phase_summary_54000_60000.md`](./fifth_phase_summary_54000_60000.md) | Lead-in to linear physics; linear physics consolidation; low validation bpb. |
| **6** | 60k – 74k | 14k | [`sixth_phase_summary_60000_74000.md`](./sixth_phase_summary_60000_74000.md) | Physics fragmented then mixed; loss ~2.8–3.6; reasoning/CoT strong. |
| **7** | 74k – 83,999 | 10k | [`seventh_phase_summary_74000_84000.md`](./seventh_phase_summary_74000_84000.md) | Physics clean/mixed; **ends step 83,999**; step **84k** = first generalized batch (phase 8). |
| **8** | 84k – 92k | 8k | [`eighth_phase_summary_84000_92000.md`](./eighth_phase_summary_84000_92000.md) | **Distribution shift** — switch to generalized data; loss spike then settling; 84k outlier. |
| **9** | 92k – 100k | 8k | [`ninth_phase_summary_92000_100000.md`](./ninth_phase_summary_92000_100000.md) | Generalized stable; grad clip / reasoning prompt; chat check-ins. |
| **10** | 100k – 104k | 4k | [`tenth_phase_summary_100000_104000.md`](./tenth_phase_summary_100000_104000.md) | 102k run complete; plausibility score; post-run analysis; 102k→104k run. |

---

## Rationale for 54k→104k splits

- **54k–60k (6k):** Linear physics is a distinct regime (low val bpb); short phase to capture that transition and consolidation.
- **60k–74k (14k):** Physics fragmented/mixed; one continuous “physics” band; eventful but one story.
- **74k–83,999 (~10k steps):** Physics to the switch; **step 84,000** is the first generalized batch (phase 8).
- **84k–92k (8k):** The **big event** — data switch, loss spike, CoT/coherence dip (84k outlier); first generalized runs.
- **92k–100k (8k):** Generalized stable; config changes (grad clip, reasoning prompt); more chat check-ins.
- **100k–104k (4k):** Short because it’s “current” — 102k run finish, plausibility/reasoning pipeline, 102k→104k run.

---

## Refs

- **Summarized phase logs (readable overview):** [`BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](./BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md)
- **Doc map / hub:** `START_HERE.md`
- Loss / data regimes: `loss_progression_linear_physics_to_now.md`
- Data timeline: `TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md`
- 84k outlier: `CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`, `gradient_spikiness_notes.md`
- Reasoning / plausibility: `REASONING_COHERENCE_EVALUATION_AND_BOOST.md`
- Pre/post coherence & CoT (102k vs 104k; **confounded with grad changes** — see doc): `BENCHMARK_PRE_POST_COHERENCE_COT_STEP_102000_vs_104000.md`
- Post-102k: `POST_RUN_SUMMARY_102000.md`

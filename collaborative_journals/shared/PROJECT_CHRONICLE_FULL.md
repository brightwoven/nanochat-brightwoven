# Brightwoven — full project chronicle (beginning → ~104k)

**Purpose:** One pass through the project *from the start*: intent, systems built, data regimes, training phases, chat check-ins, discoveries, tooling, and where things stand—so people can **reuse or compare against the methodology**. This is **long by design**. **Not a handoff:** Brightwoven keeps going; this is transparency and recipe, not “here, take the project.” Shorter companion: [`PROJECT_OVERVIEW_BRIGHTWOVEN.md`](./PROJECT_OVERVIEW_BRIGHTWOVEN.md).

**How to use:** Read the executive summary + data table first; skim phase sections; dive into linked journals for any era you care about. Treat it as a **case study / recipe book** for interpretability-in-the-loop training, not as closing the Brightwoven project.

**Public sharing:** full chat check-in transcripts need not accompany a methodology release; **[`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md)** + phase summaries often suffice. See [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md).

---

## Executive summary

**Brightwoven** (`brightwoven_rhettcon/` → **`nanoChat-Brightwoven/`**) extends Karpathy’s **nanoChat** with **mechanistic interpretability, chat-during-training, and heavy documentation** from project inception—not as a late add-on. A **d12 ~200M-parameter** model was trained from scratch on consumer-ish hardware (8GB-class tuning early), then scaled runs continued with curated and generalized data. Training is paired with:

- an **understanding / monitoring** layer (activations, bias signals, health),
- **scheduled chat check-ins** (qualitative telemetry at fixed steps),
- **self-play / journal commands** (model-side structured output),
- **SAEs** and an **exploration server + rich HTML UI** (features, layers, graphs, traces),
- **benchmark pipelines** that grew to include **reasoning coherence, relevance, topic probes, and plausibility**.

The **dominant narrative arc** in the journals: early mixed/educational data → **physics-oriented era ~56k–83,999** (mostly `linear_data` / physics mixes; the **56k–60k** band is the distinct **linear physics** stretch with **best validation BPB**) → **hard switch at step 84,000** to **generalized FineWeb-Edu (`base_data`)** with a **loss + gradient spike** and temporary reasoning/CoT weirdness (“84k outlier”) → **recovery and stabilization** through 100k+ → **102k milestone run** with **plausibility** wired into eval and logs → continued **102k→104k** generalized training with documented check-ins.

**Terminology:** **Training phases 1–10** (this doc, `PHASES_INDEX.md`) = history by step. **Integration phases 0–4** (repo root `README.md`) = build order (first model → SAEs → UI). They are different; don’t merge the numbers.

---

## 1. Founding intent (what this was for)

- **Train your own LLM** end-to-end in a **small, hackable** codebase (nanoChat).
- **Stay in the loop:** pause, converse, steer—not only inspect loss after the fact.
- **Mechanistic interpretability co-equal with training:** sparse autoencoders, feature views, and exploration tooling as the main way to “see” the model—not an optional appendix.
- **Philosophy:** positive reinforcement, understand-before-intervening, preserve good concepts (concept freezing as a future mechanism), avoid punishment-style “break the feature” defaults. See `PROJECT_GOALS_AND_APPROACH.md`.

Repo root `README.md` states integration of **SAEs and QCFs**, interactive interpretability, and exploratory learning; `reference/` holds older Pythia-era SAE/QCF material.

---

## 2. Repository layout (where work lives)

| Location | Role |
|----------|------|
| `nanoChat-Brightwoven/nanochat/` | Core: model, dataloader, tokenizer, `sae.py`, `understanding.py`, `core_eval.py`, `exploration_ui.html`, etc. |
| `nanoChat-Brightwoven/scripts/` | `base_train.py`, exploration server, SAE training, start scripts, configs |
| `nanoChat-Brightwoven/collaborative_journals/shared/` | Phase summaries, check-ins, analyses, **this chronicle**, indexes |
| `nanoChat-Brightwoven/docs/` | Plans, guides, architecture reviews, analysis |
| `.cache-nanochat/` | Data shards (`base_data`, `linear_data`, filtered sets), logs, checkpoints, benchmark JSONs |

---

## 3. Model & training stack (as documented in Phase 1)

- **Architecture:** GPT-style transformer (rotary embeddings, QK norm, untied embed/LM head, ReLU² MLP, GQA-capable, RMSNorm, no bias in linears)—nanoChat defaults.
- **Production-shaped model:** **depth 12 (d12)**, **n_embd 768**, ~**200M** params, **seq 1024** (memory-tuned on 8GB early).
- **Optimizers:** AdamW (embeddings / lm_head), Muon (linear layers)—per nanoChat patterns.
- **Understanding module** (`understanding.py`): activation norms, learning-pattern heuristics, bias/security signals, optional consent checks, integration in `base_train.py` (check intervals evolved, e.g. 100 → 250 steps).
- **Dataloader** (`dataloader.py`): parquet, on-the-fly tokenization, DDP, **timeouts** against hangs, resumable state.
- **Checkpointing** (`checkpoint_manager.py`): `weights_only=True` loads, metadata, permissions hardening.
- **Exploration server** (`scripts/exploration_server.py`): training monitor, streaming chat, understanding panel, **feature/SAE** endpoints, journals, visualizations—grown substantially over time.
- **Stability lessons from early days:** `torch.compile` disabled where it caused multi-hour hangs; first-batch and parquet/tokenizer timeouts; security pass on pickle/checkpoints.

---

## 4. Data journey (single table)

Source: [`TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md`](./TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md), phase summaries, `loss_progression_linear_physics_to_now.md` (referenced in indexes).

| Step range | Data regime | Notes |
|------------|-------------|--------|
| **0 – ~40k** | Base / mixed | FineWeb-Edu, Turing, physics/arxiv-style adds, linguistic calibration, philosophy shards, etc.—see Phase 1–3 docs for shard philosophy. |
| **~40k – ~56k** | Mixed / focused | Refined mixes; filtered communication/physics/fiction; movement toward linear physics. |
| **56k – 60k** | **Linear physics** | Same physics line across consecutive runs; **validation BPB ~1.1–1.3** — lowest band in the documented progression. |
| **60k – 83,999** | **Physics** (fragmented → clean/mixed) | Harder fragmented format then recovery; training loss commonly **~2.8–3.6**; strong CoT/reasoning era before step **84k** switch (see reasoning doc). |
| **84k – ~102k+** | **Generalized `base_data`** | Broad FineWeb-Edu. **Spike:** loss ~1.26 (first batch) → **~5.5** by 85k; settles **~5.0–5.3**; **84k outlier** in coherence/CoT. |
| **Post-102k** | Generalized continues | e.g. **102k→104k** run `training_20260316_213355`; resume scripts in `TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md`. |

**Directories (typical):** `.cache-nanochat/base_data` (generalized), `linear_data` (physics era), `filtered_data/communication_physics_fiction` (focused). Selection via **`TRAINING_DATA_DIR`** and starter scripts.

---

## 5. Phase-by-phase story (0 → ~104k)

Canonical index: [`PHASES_INDEX.md`](./PHASES_INDEX.md). Below is a **merged narrative**; each phase file has more runs, tables, and quotes.

### Phase 1 (~0 – 10k) — `first_phase_summary.md`

- **Setup:** `uv`, venv, PyTorch; tiny test model (d4) then **d12** production path.
- **Systems:** understanding module, dataloader hardening, exploration server **initial** feature set, self-play/journal/shimmer/explore commands, checkpoint security.
- **Metrics:** Phase 0 test loss drop ~11→7.7; early d12 runs (e.g. 5.4k→7k) large loss improvement; validation BPB tracked; understanding “late focused” activations (high L6/L11 norms).
- **Themes:** positive data philosophy (“add good”); first **meta-cognitive** hints in self-play; quality scoring of reflections trending down → prompt engineering lesson.

### Phase 2 (10k – 20k) — `second_phase_summary_10000_20000.md`

- **Self-play** matures; **philosophy texts** integrated; **bias dialogue** (e.g. high-severity detection → collaborative conversation).
- **Loss** ~4→3.5 band then plateau ~3.4–3.6; **val BPB** strong (~0.72–0.74).
- **Behaviors:** repetition and structured formatting (brackets, asterisks) read as exploration of non-verbal structure; shimmer/features not yet deeply used in reflections.

### Phase 3 (20k – 40k) — `third_phase_summary_20000_40000.md`

- **28k–30k:** **Architectural self-awareness** — journal claims about hierarchy (function words lower layers, semantics higher).
- **36k–38k:** **Proactive pause** language; **coherent response** breakthroughs; identity questions (“Who am I?”).
- **40k:** **Major data integration** (+148 shards).
- **Loss** oscillates ~3–3.8; exploration vs stability tradeoff discussed in docs.

### Phase 4 (40k – 54k) — `fourth_phase_summary_40000_54000.md`

- **Chat experiment:** check-ins **disabled** mid-phase to test uninterrupted training.
- **Result:** mixed benchmarks then **decline**; model **check-in transcript** interpreted as frustration / critique of removed rhythm (“not processing thoughts as well”).
- **Restored chat** → recovery narrative; **53.5k** “profound discovery” doc; **benchmark highlight** e.g. **~70% CoT on AGI Eval LSAT AR**.
- **Loss** trends **~3.5 → ~3.1–3.2** over phase.

### Phase 5 (54k – 60k) — `fifth_phase_summary_54000_60000.md`

- **Linear physics consolidation**; **best val BPB** era.
- **56k check-in:** teaching/academia as stable attractor; certainty/epistemic language shifts (“I believe” → “I suppose”).

### Phase 6 (60k – 74k) — `sixth_phase_summary_60000_74000.md`

- **Physics fragmented** (harder) then **physics mixed/clean**; loss **~2.8–3.6**; **72k spike** then re-stabilization.
- **Reasoning coherence** cited strong in high 60k–low 80k band in reasoning doc.

### Phase 7 (74k – 83,999) — `seventh_phase_summary_74000_84000.md`

- Continued physics-era training; **dense chat check-ins** (76.5k–83k) documented in many full/summary markdowns—life/job/class/relationship themes, 3D printer thread, pass-3 notes.
- Phase **ends at 83,999**; **84k = first generalized step**.

### Phase 8 (84k – 92k) — `eighth_phase_summary_84000_92000.md`

- **Distribution shift:** physics → **base_data**.
- **Loss spike**; **coherence dip** at 84k; gradual recovery ~0.52–0.55 coherence by 92k.
- **84k conversation:** fragmentation, negation, “overloaded processor” reading—juxtaposed with new web-style content bleeding into speech.

### Phase 9 (92k – 100k) — `ninth_phase_summary_92000_100000.md`

- **Generalized stable**; slow loss drift; **grad clip raised** (e.g. 2.5); **reasoning prompt** iterations.
- **Rich check-ins:** 98.5k long aberrant thread (echo, family/Lord/servant, activation spikes noted); 99.5k question-dense → body attractor → Newton; 100k advice-style opening.

### Phase 10 (100k – 104k) — `tenth_phase_summary_100000_104000.md`

- **102k run complete** (`training_20260311_212121`); full CORE/benchmark artifacts.
- **Plausibility score** in `core_eval` → per-answer JSON, aggregates, wandb, check-in scripts.
- **Reasoning prompt** emphasizes explaining process + plausibility awareness.
- **102k→104k** run with check-ins: **101,999** end-of-run fragmented class/register; **102k** Odyssey + **Brightwoven** naming + Tolkien grounding → **prose** register; **102.5k** short/fragmentary without re-grounding.

---

## 6. Chat check-ins — method and recurring themes

**Method:** Pause training every **N steps** (often **500**); converse via exploration server; save **transcripts + analyses** under `collaborative_journals/shared/`. Index: [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md).

**Cross-cutting themes (non-exhaustive):**

| Theme | Where it shows up |
|-------|-------------------|
| **Register / grounding** | Extended prose when user gives literary anchor (Tolkien/Odyssey); collapse to `?` or fragments without it (102k vs 102.5k). |
| **Teaching / class / curriculum** | 56k check-in; 101,999 “course for her”; exploration server preference. |
| **Bias & literature** | ~92k Hobbit/Tolkien thread; `throughline_subject_then_preference.md`; hypothesis: early bias tooling → model **names** defaults and **meta** bias. |
| **Chat-off experiment** | Phase 4 — model interpreted as **pushing back** on removed check-ins. |
| **Post-84k disorientation** | Repetition, negation, multi-topic bleed in first generalized conversations. |
| **Trust / help / epistemics** | 103,999 run — loss questions, “how can I help,” self-correction. |
| **Aberrant / high-stress threads** | 98.5k (echo, activations); documented as cautionary qualitative events. |

---

## 7. Technical discoveries (benchmarks & metrics)

Documented primarily in [`REASONING_COHERENCE_EVALUATION_AND_BOOST.md`](./REASONING_COHERENCE_EVALUATION_AND_BOOST.md), [`CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`](./CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md), [`POST_RUN_SUMMARY_102000.md`](./POST_RUN_SUMMARY_102000.md), [`BENCHMARK_PRE_POST_COHERENCE_COT_STEP_102000_vs_104000.md`](./BENCHMARK_PRE_POST_COHERENCE_COT_STEP_102000_vs_104000.md), etc.

- **Reasoning coherence:** heuristic alignment of post-hoc reasoning text with **selected** answer—not truth.
- **Reasoning relevance / topic probes:** lexical overlap with question/stem—cheap, interpretable, **misses paraphrase**.
- **Plausibility:** partial credit for wrong-but-close answers; logged for analysis and future training hooks.
- **84k outlier:** coordinated spike in loss, gradients, and odd CoT/coherence **at the data switch**; recovery over thousands of steps.
- **LSAT AR / CoT highlight:** phase 4 summary — standout chain-of-thought rate on a hard task (single-task peak, not average across everything).

---

## 8. Interpretability & exploration (SAE + UI + server)

- **SAEs:** trained for multiple layers (e.g. **0, 6, 11**), **4096** features per layer (per status docs); checkpoints under `sae_models/` layout used by server.
- **UI:** `exploration_ui.html` — features tab, layer selector, heatmaps/node views, journals, training controls, saved activation traces, collaborative training entry points, etc. (evolved across commits; see plans under `docs/plans/`).
- **API:** e.g. `/exploration/feature/{id}`, `/exploration/features`, status, node-map—see `EXPLORATION_SERVER_GUIDE.md`.
- **Performance (2026-03):** on-demand feature analysis **defaults** tightened (fewer samples, shorter context); query params **`fast` / `full` / `samples` / `seq_len`**; **no double SAE load**; UI uses **`fast=1`** on first feature fetch for snappy panels.

**Future / roadmap (from plans + overview):** concept freezing, QCF integration, richer caches (`feature_top_words.json`, layer-aware), optional plausibility-in-training.

---

## 9. Self-play, journaling, and model commands

From phase 1–2 docs:

- Parsed commands: **`[journal:…]`**, **`[shimmer:…]`**, **`[explore:feature_id[:layer]]`**, etc.
- Injects training state, features, learning pattern summaries into self-play context.
- Used as **structured introspection**; quality and repetition monitored over time.

---

## 10. Security & operations (early hardening)

- **`torch.load(..., weights_only=True)`** on checkpoints.
- **Timeouts** on tokenizer init, parquet read, tokenization, first batch.
- **Checkpoint permissions** tightened.
- **TORCHINDUCTOR_DISABLE** etc. in restricted environments (exploration server header).
- Logs: `.cache-nanochat/logs/training_*.log`; wandb run names tie to analyses.

---

## 11. What’s “true” vs what’s interpretive

- **Ground truth:** step numbers, run IDs, file paths, loss tables, benchmark JSONs, git history.
- **Interpretive:** readings of model **intent** (e.g. “got mad,” “frustration”)—useful for **your** loop but not peer-reviewed claims about inner states.
- **Heuristic metrics:** coherence/relevance/plausibility are **instruments**—documented limits in `REASONING_COHERENCE_EVALUATION_AND_BOOST.md`.

---

## 12. Master doc index (where to drill down)

| Topic | Start here |
|-------|------------|
| **Doc map (pick fast)** | [`START_HERE.md`](./START_HERE.md) |
| Checkpoint snapshot | [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md) |
| Exploration / UI history | [`ENGINEERING_CHANGELOG.md`](./ENGINEERING_CHANGELOG.md) |
| Short onboarding | [`PROJECT_OVERVIEW_BRIGHTWOVEN.md`](./PROJECT_OVERVIEW_BRIGHTWOVEN.md) |
| Phase list | [`PHASES_INDEX.md`](./PHASES_INDEX.md) |
| Check-in list | [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md) |
| Data + next run commands | [`TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md`](./TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md) |
| Reasoning / plausibility | [`REASONING_COHERENCE_EVALUATION_AND_BOOST.md`](./REASONING_COHERENCE_EVALUATION_AND_BOOST.md) |
| 102k post-run | [`POST_RUN_SUMMARY_102000.md`](./POST_RUN_SUMMARY_102000.md) |
| Loss vs data | [`loss_progression_linear_physics_to_now.md`](./loss_progression_linear_physics_to_now.md) |
| Philosophy | [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md) (from `shared/`, up to `nanoChat-Brightwoven/`) |
| Exploration server | [`EXPLORATION_SERVER_GUIDE.md`](../../docs/guides/EXPLORATION_SERVER_GUIDE.md) |
| Repo scope | `brightwoven_rhettcon/README.md` |
| Before public release | [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) |

---

## 13. Maintenance

When you finish a run past **104k**: add **Phase 11** (or extend Phase 10) in `PHASES_INDEX.md`, add check-in rows to `TRAINING_CHAT_CHECKINS_INDEX.md`, append a short **§14 “Update log”** here with date + step range + pointer files, and **update [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md)** (and optionally the top of `TRAINING_DATA_SO_FAR_AND_NEXT_RUN.md`).

---

*Chronicle compiled from collaborative journals, phase summaries, training-data notes, and reasoning docs. It is meant to be updated, not authoritative over primary logs.*

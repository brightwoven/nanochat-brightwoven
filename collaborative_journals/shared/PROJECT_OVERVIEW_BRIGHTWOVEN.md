# Brightwoven / nanoChat-Brightwoven — project overview

**Purpose:** Document **Brightwoven’s methodology** so others can **study or reuse the approach** (mechanistic interpretability in the training loop, chat check-ins, journals, eval/reasoning hooks)—and to keep a clear map of this fork for anyone reading the repo. **This is not a project handoff:** Brightwoven remains the ongoing line of work; openness is about **sharing practice**, not transferring ownership or closing the book.

**Audience:** People adapting similar methods, readers learning from one full example, and LLM context packs—not “new owners” of Brightwoven.

**Related indexes:**  
- **Doc map (pick a file fast):** [`START_HERE.md`](./START_HERE.md)  
- **Checkpoint snapshot (update when you resume):** [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md)  
- **Full chronicle (beginning → ~104k, everything summarized):** [`PROJECT_CHRONICLE_FULL.md`](./PROJECT_CHRONICLE_FULL.md)  
- Training phases (0 → 104k): [`PHASES_INDEX.md`](./PHASES_INDEX.md) · short summaries: [`BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](./BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md)  
- Chat check-ins by step: [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md)  
- Reasoning / plausibility / eval pipeline: [`REASONING_COHERENCE_EVALUATION_AND_BOOST.md`](./REASONING_COHERENCE_EVALUATION_AND_BOOST.md)  
- **Before publishing the repo publicly:** [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) (secrets, paths, weights, server exposure)  
- Repo root: `brightwoven_rhettcon/README.md`  
- Goals & philosophy: [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md) (from `shared/`, under `nanoChat-Brightwoven/`)

---

## 1. What Brightwoven is (in one paragraph)

**Brightwoven** is a research-oriented extension of [Karpathy’s nanoChat](https://github.com/karpathy/nanochat): train a small LLM end-to-end while **staying in the loop**—chat during training, watch what it learns, and use **mechanistic interpretability** in the same breath as optimization. **Sparse autoencoders, feature-level views, and “what is this circuit doing?” questions were part of the project from the beginning**, not a late add-on; what has grown over time is **implementation depth** (exploration UI, APIs, caches, training hooks), not the underlying intent. The workspace is `brightwoven_rhettcon/`; day-to-day work lives in **`nanoChat-Brightwoven/`**.

---

## 2. How this repo differs from stock nanoChat

| Area | Stock nanoChat (typical) | Brightwoven emphasis |
|------|---------------------------|----------------------|
| **Training stance** | Run stages; evaluate; chat mostly post-hoc | **Interactive training**: pause, check in, steer with conversation alongside the loss curve |
| **Interpretability** | Minimal in-tree | **Mechanistic interpretability from day one:** SAEs per layer, feature / activation views, exploration server + UI as the main lens on training—not an afterthought. Roadmap extends that with **concept freezing** and **QCFs** (quality filters) |
| **Server / UI** | Exploration server + UI as demo | **Rich exploration UI** (`nanochat/exploration_ui.html`): features, layers, graphs/heatmaps, journals, training controls, saved traces—evolving with the project |
| **Monitoring** | Standard metrics | **Understanding** module, bias/consent-style checks, benchmark **reasoning** artifacts (coherence, relevance, topic probes, **plausibility**) |
| **Documentation** | Upstream docs | **Collaborative journals** under `collaborative_journals/shared/`: phase summaries, check-in transcripts, analyses, occasional **session continuity** notes (`HANDOFF_*.md`)—methodology paper trail, not a sunset archive |

None of this replaces nanoChat’s design goals (small, hackable codebase); Brightwoven **extends** it while treating **interpretability and training as one system**—the same loop you’ve had in mind since the repo was scoped (see root `README.md`: SAEs/QCFs and “real-time feature visualization” as first-class goals).

---

## 3. Philosophy (why the project feels “different”)

Summarized from `PROJECT_GOALS_AND_APPROACH.md`:

- **Positive reinforcement over punishment:** prefer adding good examples and understanding *why* something appears before suppressing it.
- **Ask first:** root-cause and “what would help?” before intervention.
- **Preserve good concepts:** “concept freezing” as a *positive* preservation story, not only “fixing bad features.”
- **Exploratory curriculum:** curated/generalized data, human-like topic jumps (e.g. literature ↔ physics ↔ philosophy), logged and reflected in journals.

This shapes *how* check-ins are run and *how* metrics are read—not only whether loss went down.

---

## 4. Training phases (0 → ~104k) — outlined story

Phases are **narrative buckets** (by event density), not equal step counts. Full table: [`PHASES_INDEX.md`](./PHASES_INDEX.md).

**Do not confuse** these with the repo root README’s **integration roadmap** (Phase 0–4: first model → SAEs → shared modules → UI → pipeline). That numbering is about *build order*; this table is about *training history by step*.

| Phase | Steps (approx) | Story (compressed) |
|-------|----------------|-------------------|
| **1** | 0 – ~10k | Setup, early training, philosophical grounding |
| **2** | 10k – 20k | Training tooling, self-play integration |
| **3** | 20k – 40k | Meta-cognition, agency, architectural self-awareness; data integration toward 40k |
| **4** | 40k – 54k | Chat experiment, frustration/breakthrough dynamics; **single-task** CoT highlight (e.g. AGI Eval LSAT AR ~70%—not typical of all benchmarks) |
| **5** | 54k – 60k | Lead-in to **linear physics**, consolidation, low validation BPB |
| **6** | 60k – 74k | Physics fragmented/mixed; loss band ~2.8–3.6; chain-of-thought strong |
| **7** | 74k – **83,999** | Last **physics-era** steps (clean/mixed); generalized data **starts at step 84,000** (phase 8) |
| **8** | 84k – 92k | **Distribution shift** at **84k** (first `base_data` step); loss spike then settling; famous **84k outlier** |
| **9** | 92k – 100k | Generalized stable; grad-clip / reasoning prompt evolution; **more chat check-ins** |
| **10** | 100k – 104k | 102k run completion; **plausibility** + reasoning-aware eval; 102k→104k generalized run; check-ins through ~104k |

**Data story (high level):** A major interpretive line in the journals is the move from a **physics-heavy / specialized** stretch into **generalized** data—and watching metrics and *chat behavior* before and after that boundary (see phase 8–10 files and loss/regime notes linked from `PHASES_INDEX.md`).

---

## 5. Chat check-ins — what they are and what they’ve surfaced

**Mechanism:** Training is paused on a schedule (often ~500 steps); you chat with the checkpoint; transcripts and reflections are saved as markdown under `collaborative_journals/shared/` and indexed in [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md).

**Why they matter:** They are **qualitative ground truth** next to benchmarks: register shifts (question-heavy vs narrative prose), stability, “does it follow the user’s frame,” and recurring motifs (literature, Odyssey, naming the project **Brightwoven**, Tolkien / author voice when grounded).

**Examples of themes documented in check-ins and analyses (not exhaustive):**

- **Register control:** Dense questioning vs extended prose when the user provides literary/identity grounding (e.g. 102k check-in in the 2026-03-16 run—see `tenth_phase_summary_100000_104000.md`).
- **Short / fragmented turns:** When grounding isn’t re-applied, replies can collapse to terse or punctuation-heavy patterns (e.g. 102.5k same run).
- **End-of-run reflections:** Step ~101,999 run—questions about class, “course for her,” preference for the exploration server; fragmented answers to “how was training.”
- **Later ~103k band:** Odyssey / book-sharing prompts; world vs universe definitions; threads on loss, help-seeking, trust, and self-correction (“I’m not right”)—documented in **private** check-in artifacts under the step-index (see [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md)); you do **not** need those filenames in a **public** repo—[`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) §1.
- **Earlier profound moments:** e.g. ~53.5k “profound discovery” era and literature/bias throughlines—filenames and paths live in the same **index** and phase summaries; treat long transcripts as **optional** for publishing (curated alternative: [`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md)).

Check-ins are **not** a scientific panel—they’re **paired introspection** with the model at specific weights. The index file is the canonical map for **your** tree.

**Sharing publicly:** you don’t have to ship every transcript. **[`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md)** is the intended place for **prompting style + short excerpts**; full check-in markdown can stay **private** or out of a public git mirror—see [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md).

---

## 6. What we’ve discovered so far (technical + behavioral)

### 6.1 Benchmarks and reasoning artifacts

- **Coherence scoring** (reasoning aligned with the model’s *own* answer) lives in `nanochat/core_eval.py`; it’s useful but **not** the same as correctness or constraint-faithful reasoning. See §1.3 in [`REASONING_COHERENCE_EVALUATION_AND_BOOST.md`](./REASONING_COHERENCE_EVALUATION_AND_BOOST.md).
- **Plausibility (0–1)** gives partial credit for near-miss answers; aggregated in eval, logged (e.g. wandb), and stored per benchmark JSON for analysis—potential future training signal.
- **Reasoning relevance** and **topic probes** add cheap lexical “on-topic” signals with documented limits (paraphrase and implicit reasoning won’t always show up as high overlap).

### 6.2 Training dynamics

- **Big data switches** show up as loss spikes and temporary CoT/coherence dips (84k era)—see phase 8 docs and [`CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`](./CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md).
- **Physics vs generalized** regimes are different “characters” in both loss and chat style; journals treat them as different chapters, not noise.

### 6.3 Interpretability stack

- This stack implements the **original Brightwoven brief**: see weights *and* features while the model moves. SAEs for selected layers (e.g. 0, 6, 11) with thousands of features; **feature → top tokens** views power the exploration UI.
- **On-demand** analysis (when a feature isn’t already explained from the current conversation) is expensive: it runs the **base model forward** on val data and applies the SAE—GPU-bound for the transformer, SAE often on CPU.

---

## 7. Where the project is going (roadmap sketch)

Near-term and medium-term, as reflected across `docs/plans/`, status docs, and journals:

1. **Keep using the exploration loop**—features, heatmaps/node views, journals—as the model and data evolve.
2. **Concept freezing** when stable “good” features/concepts are identifiable (positive preservation story).
3. **QCFs** for data quality filtering before / during mid-training (adapt reference code; optional flags).
4. **Tighter coupling of plausibility / reasoning metrics** to training decisions (analysis first; then optional loss/reward shaping).
5. **More precomputed caches** (e.g. `feature_top_words.json`, layer-aware caches) to reduce repeated heavy analysis.
6. **Continued generalized training** with check-ins as the human-aligned telemetry channel.

Exact ordering is flexible; the journals record *why* choices were made at each fork.

---

## 8. Recent engineering (documentation pass — March 2026)

This section records **concrete code/docs changes** aligned with “make feature inspection feel instant enough for interactive use” and clearer API control.

### 8.1 On-demand feature analysis (`scripts/exploration_server.py`)

- **Problem:** `GET /exploration/feature/{id}` could trigger **~2000** last-token samples at **T=1024**, i.e. hundreds of full forwards, plus a heavy fallback pass—and **SAE was loaded twice** (handler + analyzer).
- **Changes:**
  - Factored synchronous core **`_analyze_feature_sync`**; **`analyze_feature_on_demand`** accepts an optional pre-loaded **`sae`** to skip duplicate I/O.
  - **Defaults tuned** for interactive use: fewer samples and shorter context unless the client asks for “full.”
  - **Query parameters:** `fast=1` (quick preview: 256 samples, T=256, shorter fallback), `full=1` (legacy-style depth: 2000 samples, T=1024), plus `samples` and `seq_len` for manual tradeoffs.
- **Note:** The transformer should stay on **GPU** for speed; forcing the main model to CPU would usually **hurt** latency. SAE decode may remain on CPU; the dominant cost was long GPU forwards.

### 8.2 Exploration UI (`nanochat/exploration_ui.html`)

- Feature detail fetches now append **`&fast=1`** so the **first paint** of feature panels uses the quick server preset without extra clicks.

### 8.3 Docs

- `docs/guides/EXPLORATION_SERVER_GUIDE.md` updated to mention the new query parameters.

**Older milestones** (heatmap↔graph linking, traces, shimmer, collaborative training, etc.) are summarized in [`ENGINEERING_CHANGELOG.md`](./ENGINEERING_CHANGELOG.md); git history remains canonical for diffs.

---

## 9. How to navigate the tree (quick)

| Path | Role |
|------|------|
| `nanoChat-Brightwoven/nanochat/` | Core library (model, eval, SAE, understanding, …) |
| `nanoChat-Brightwoven/scripts/` | Training, exploration server, utilities |
| `nanoChat-Brightwoven/nanochat/exploration_ui.html` | Main exploration client |
| `nanoChat-Brightwoven/collaborative_journals/shared/` | Phase summaries, check-ins, analyses, **this file** |
| `nanoChat-Brightwoven/docs/` | Guides, plans, architecture reviews |
| `brightwoven_rhettcon/reference/` | Legacy Pythia/QCF/SAE reference material |

---

## 10. Suggested reading order (methodology + context)

0. **Pick a file fast:** [`START_HERE.md`](./START_HERE.md) · **maintainer step/run snapshot:** [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md)  
1. **Want the whole timeline in one file?** [`PROJECT_CHRONICLE_FULL.md`](./PROJECT_CHRONICLE_FULL.md)  
2. Repo root `README.md` (Brightwoven scope)  
3. `PROJECT_GOALS_AND_APPROACH.md`  
4. [`PHASES_INDEX.md`](./PHASES_INDEX.md) + one phase summary that matches your step range  
5. [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md) + one recent check-in transcript *(full transcripts: **private clone** or gitignored; public repos: prefer [`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md)—[`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) §1)*  
6. [`REASONING_COHERENCE_EVALUATION_AND_BOOST.md`](./REASONING_COHERENCE_EVALUATION_AND_BOOST.md) if you touch `core_eval` or benchmarks  
7. `docs/guides/EXPLORATION_SERVER_GUIDE.md` before running the UI seriously  
8. [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) before any **public** `git push`  
9. Older UI/server milestones: [`ENGINEERING_CHANGELOG.md`](./ENGINEERING_CHANGELOG.md)  

---

## 11. Documentation consistency — fixes applied & ongoing suggestions

**Already aligned in this pass**

- **Two “phase” systems:** integration roadmap (root README, Phase 0–4) vs **training phases 1–10** (step narrative). Both are valid; they must be labeled when you write run notes.
- **84k boundary:** step **84,000** is the **first generalized (`base_data`) step**; physics-era narratives end at **83,999** (see `seventh_phase_summary_74000_84000.md`). **`PHASES_INDEX.md`** row 7 matches this.
- **Chronicle links:** paths from `shared/` to `PROJECT_GOALS_AND_APPROACH.md` and `docs/` are corrected in [`PROJECT_CHRONICLE_FULL.md`](./PROJECT_CHRONICLE_FULL.md) (use `../../…` from this folder).

**Suggestions (optional follow-ups)**

1. **Keep [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md) in sync** when you resume—overview/chronicle still say “~104k” in places until you edit them.
2. **LSAT AR claim:** qualifier **single-task** is already in overview §4 and chronicle §7—keep both if people skim only one doc.
3. **Rename or duplicate HANDOFF** with a `2026` filename if the `20250215` name keeps tripping people.
4. **Public git push:** run the checklist in [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md); confirm `.training_secret` and `.cache-nanochat/` are ignored and history is clean.

---

*This document is meant to evolve. When you finish a major run or change the exploration API, add a short subsection under §8 or bump the phase/check-in indexes and link them here.*

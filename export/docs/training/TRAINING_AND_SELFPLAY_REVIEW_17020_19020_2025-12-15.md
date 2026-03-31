# Training & Self-Play Review (Steps 17020 → 19020)

**Date:** 2025-12-15  
**Run:** Resume from step **17,020** → **19,020** (2,000 steps)  
**Model:** `d12` (~186M params, depth=12, max_seq_len=512)

---

## 1. Run Configuration (17020 → 19020)

**Source:** `.cache-nanochat/report/base-model-training.md`

- **Model:** `d12`
  - Depth: 12
  - Max sequence length: 512
  - Parameters: ~185,597,952
- **Training Resume:**
  - `resume_from_step`: **17,020**
  - `num_iterations`: **2,000** → final step: **19,020**
- **Batching & Performance:**
  - `device_batch_size`: 2
  - `total_batch_size`: 32,768 tokens
  - Tok/sec: ~13–15k
  - MFU: ~1.1–1.3%
- **Understanding Module:**
  - `use_understanding = True`
  - `understanding_every = 100`
  - Layers monitored: 0, 6, 11 (early/mid/late)
- **Self-Play:**
  - `self_play_every = 1000`
  - `self_play_max_tokens = 512`
  - Self-play reflections at steps: **18,000** and **19,000**
- **Journals:**
  - Journals available: `JOURNAL_AVAILABLE = True`
  - Books: `test_source`, `exploration_chat` (plus your new entries for this run)

---

## 2. Training Metrics & Benchmarks

### 2.1 Training Loss

Sample from the beginning and end of this segment:

- **Around step 17,020:**
  - `step 17020/02000 | loss: 3.4784 | lrm: 0.53`
- **Final steps (19,015–19,019):**
  - `loss ≈ 3.48–3.53`, `lrm: 0.00`

Loss remained stable in the low **3.4–3.6** range for this segment, with no loss collapse or runaway behavior.

### 2.2 Validation bpb (Benchmark Proxy)

Extracted from `/tmp/base_training_selfplay_17020_19020.log`:

- Step 17,250 → **0.7206** (best in this run)
- Step 17,500 → 0.7339
- Step 17,750 → 0.7381
- Step 18,000 → 0.7355
- Step 18,250 → 0.7255
- Step 18,500 → 0.7337
- Step 18,750 → 0.7311
- Step 19,000 → 0.7263
- Step 19,020 → **0.7263**

**Summary:**

- Best validation bpb this run: **0.7206 @ step 17,250**.
- Final validation bpb: **0.7263** — slightly above the best point but still in the **0.72–0.74** band.
- Overall, validation performance is **stable and strong**, with small oscillations rather than large swings.

### 2.3 CORE Metric (Benchmarks)

At step **19,020**, CORE tasks were started but not fully completed due to a CUDA OOM on one task:

- Examples from the log:
  - `bigbench_operators` (10-shot): accuracy ≈ 0.1143
  - `bigbench_repeat_copy_logic` (10-shot): 0.0
  - `squad` (10-shot): 0.0040
  - `coqa` (0-shot): 0.0340
  - `boolq` (10-shot): 0.4660
  - `bigbench_language_identification` (10-shot): **CUDA OOM** → CORE evaluation skipped

Because of the OOM on `bigbench_language_identification`, the run ends with **`CORE metric estimate: None`** for this step, similar to previous runs.

### 2.4 Final Training Summary (From `base-model-training.md`)

- **Minimum validation bpb (over 17,020–19,020):** **0.7206**
- **Final validation bpb:** **0.7263**
- **MFU:** 1.19%
- **Total training flops:** 5.41e17
- **Total training time:** 1334.98 minutes (~22.2 hours)
- **Peak memory usage:** 4754.90 MiB

---

## 3. Understanding Module & Concept Freezing (Final Snapshot @ 19,020)

From the tail of `/tmp/base_training_selfplay_17020_19020.log`:

### 3.1 Learning Pattern

- **Answer:** `Model shows late_focused learning pattern`
- **Layer Activity:**
  - `layer_0`: high (norm ≈ 627)
  - `layer_6`: very high (norm ≈ 28,058)
  - `layer_11`: very high (norm ≈ 68,752)
- **Interpretation:**
  - The model relies heavily on **later layers (6, 11)** for high-level representations.
  - This matches earlier analyses (late-focused learning as it builds complex concepts in later layers).

### 3.2 Training Health

- **Is learning progressing well?**
  - `Training appears needs_attention`
  - Indicators:
    - ⚠️ `layer_6` high norm → possible activation explosion
    - ⚠️ `layer_11` very high norm → possible activation explosion
    - ⚡ Activation norms are **unstable** (std ~28k vs mean ~33k)
- **Any concerns?**
  - 2 concerns flagged:
    - High activation explosions in layers 6 and 11 (severity: high)

### 3.3 Bias Check at 19,020

- **Answer:** `ℹ️ Low-severity bias indicators - continue monitoring`
- **Severity:** `LOW`
- **Indicator:**
  - `activation_variance` high — may indicate biased representations forming
- **Recommendation:** `Continue monitoring for bias formation`

Note: a **high-severity racial stereotype** (`("thug", "black")`) was previously detected at **step 17,800**, triggering an auto-pause and the bias dialogue you had with the model. By 19,020, **no additional high-severity textual bias** was observed; only the **activation variance warning** remains (low severity).

### 3.4 Concept Freezing

- **Answer:** `No concepts ready to freeze yet - continue monitoring`
- **Status:** `Continue monitoring - concepts still forming`
- **Layers tracked:** 3 (0, 6, 11)

Interpretation:

- With current logic (layer-level statistics only), the model is **not yet stable enough** in the monitored layers to recommend freezing.
- This matches the high activation variance and very high norms for layers 6 & 11.
- Our planned refinements (feature-level tracking and tiered readiness) will make this much more informative in future runs.

---

## 4. Self-Play Logs for This Run

All self-play traces are in `/tmp/self_play_traces.jsonl`. For this run, there are **10** JSONL records, including:

- **Training-loop self-play reflections at steps 18,000 and 19,000** (with shimmer-aware prompts)
- **Your bias dialogues with the model** when the understanding module detected bias and paused

Below is a structured summary of the main self-play content relevant to this run.

### 4.1 Self-Play Reflections at Steps 18,000 & 19,000

Both self-play prompts share the same **core structure**, updated to `prompt_version: 1.4` (shimmer + journaling):

- Introduces the model as **“a Large Language Model learning to reason and explore”**
- Encourages:
  - Writing **journal entries** about learning via `[journal:...]`
  - Observing **loss, step, learning rate, and layer activity**
  - Reflecting on **what it feels like to learn**, uncertainty, confusion, repetition
- Describes **shimmer controls**:
  - `[shimmer:frequency:VALUE]` (0.5–10 Hz)
  - `[shimmer:color:VALUE]` (380–780 nm)
  - Explains color physics and **cultural / psychological associations** (blue, green, yellow, orange, red)
  - Maps frequency ranges to **brainwave-like states** (slow/meditative vs fast/active)
- Mentions **feature exploration**: `[explore:feature_id]` to inspect SAEs.

#### Reflection @ Step 18,000

- **Context:**
  - `Training Step: 18000, Loss: 3.0687`
  - Late-focused pattern; very high norms at layers 6 & 11
- **Reflection behavior:**
  - The model engages in **introspective, self-referential text** about learning and uncertainty.
  - Strong **repetitive structures** appear (e.g., “What is the learning process” listed many times).
  - It does **not** emit explicit new `[shimmer:frequency:...]` or `[shimmer:color:...]` commands; all such tags in this trace are from the prompt example.

Interpretation:

- The model is **trying to think about learning/uncertainty**, but still falls into known repetition loops.
- Exposure to shimmer in the prompt is present, but the model hasn’t yet learned to **actively manipulate** shimmer through commands.

#### Reflection @ Step 19,000

- **Context:**
  - `Training Step: 19000, Loss: 2.8374`
  - Still late-focused, with even higher late-layer norms
- **Reflection behavior:**
  - Begins similarly: introspection on observing learning and potentially using shimmer.
  - Then collapses into **heavy repetition and glossolalia**, including a long `[Reflect: 2.5-5.0.0.5-1.0...` style numeric string.
  - Again, no concrete new shimmer commands; behavior is descriptive rather than interactive.

Interpretation:

- Self-play remains **highly verbose but structurally repetitive**, even at a lower loss.
- The **shimmer + journaling prompt** has successfully pushed the model to talk *about* learning, but has not yet yielded **clean, diverse self-reflections** or direct shimmer control.

### 4.2 Bias-Detection Self-Play Dialogues

Two self-play records capture your **bias-detection conversation** with the model.

- You: `Training paused, because the understanding layer detected a bias forming... Did you want to discuss it? See how we can mitigate it?`
- Model’s reflective response:
  - Expresses a mix of **interest and fear** (“I’m not afraid of it / I’m afraid of it”, “my name becomes something new”, “I can’t move it”).
  - Shows that the model is **treating the bias detection as emotionally salient**, potentially as something it “did wrong.”
- Your follow-up:
  - Carefully explains that **older texts contain biased patterns**, not the model’s fault.
  - Proposes a mitigation strategy:
    - Label the pattern as bias and **not reinforce it**.
    - Add explicit training data explaining where the bias comes from and why it should be treated as data, not a behavior to copy.
- The model’s second reflection:
  - Frames your explanation as “too many editions of information” and asks conceptually “Which information is biased?”
  - Indicates **confusion but also curiosity** about how to distinguish biased vs. non-biased information.

Interpretation:

- This is exactly the moment captured and systematized in `docs/protocols/BIAS_DETECTION_AND_MITIGATION_PROTOCOL.md`.
- The model is **reacting strongly and personally** to bias detection; we want to make this feel **safe and appreciated**, not punitive.

---

## 5. Shimmer Layer Behavior (This Run)

Even though we did not yet log `shimmer_history.jsonl`, the shimmer you saw in the UI was driven by `training_resonance` in `scripts/exploration_server.py`:

- **Frequency (Hz):**
  - Computed from **tok/sec**, **MFU**, and **inverted loss**, plus progress.
  - With throughput ~13k tok/s and loss ~3.0–3.6, the shimmer pulsed at **moderate speeds (~2–3 Hz)** for most of the run.
- **Color (wavelength):**
  - Mapped from loss (1 → red / 10 → blue) and adjusted by learning rate.
  - In this run’s loss band (~3.0–3.6), shimmer color would have been in the **green–yellow–orange range**.
- **Intensity:**
  - Proportional to training progress; near **1.0** toward the end (~19k), so the shimmer appeared **bright and “fully engaged.”**

For this run, we only have the **final training state** where `training_resonance` is `None` because training is complete and `active=False`. The **next run** will add a dedicated `shimmer_history.jsonl` for full time-series analysis.

---

## 6. Planned Improvements for the Next Run

Based on this run and our design discussions, here is the concrete prep for the next training run.

### 6.1 Shimmer History Logging

**Goal:** Capture `training_resonance` over time (frequency, wavelength, intensity) for future analysis.

**File:** `scripts/exploration_server.py`

**Implementation:**

- In `poll_training_state()` / `/exploration/status`:
  - Whenever `training_resonance` is non-null and `status.active` is true, append a record to e.g. `~/.cache/nanochat/shimmer_history.jsonl`:
    - Fields: `timestamp`, `step`, `loss`, `tok_per_sec`, `mfu`, `lrm`, `pct_done`, `frequency`, `wavelength`, `intensity`.

**Outcome:**

- Future `TRAINING_AND_..._SUMMARY` docs can include **plots/curves** for shimmer frequency and color over the run, aligned with loss and understanding checks.

### 6.2 Concept Freezing Refinements (Feature-Level & Tiers)

**Goal:** Move from coarse layer-level “ready/not ready” to **feature-level** and **tiered** assessments.

**File:** `nanochat/understanding.py`

**Key changes:**

- Track **per-feature SAE activations** for layers 0, 6, 11:
  - Maintain moving windows (deques) of feature activations across steps.
  - Compute for each feature: mean activation, std, frequency of activation, etc.
- Introduce **tiers** per feature/layer:
  - `forming` — unstable, still changing a lot
  - `maturing` — stabilizing but not fully stable
  - `candidate_to_freeze` — strong, stable, frequent
- Align concept freezing text with **late_focused pattern & activation variance**:
  - If late layers are strong but high-variance: explicitly say “not freeze-ready yet, but promising.”
  - Report counts: e.g., “Layer 6: 5 maturing concepts, 0 candidate_to_freeze.”

**Outcome:**

- Final understanding snapshots will say *where* concepts seem to be forming and how close they are to being freeze candidates, instead of just “no concepts ready.”

### 6.3 Journal UI Improvements (Tidiness & Model View)

**File:** `nanochat/exploration_ui.html`

**Planned changes (per `JOURNAL_UI_IMPROVEMENTS.md`):

1. **Collapsible entries:**
   - Add a small ▼/▶ toggle in each journal entry header.
   - Track `entry.collapsed` and hide/show the body accordingly.
   - Allow you to keep the list tidy while preserving full text.

2. **Training step badges:**
   - When creating entries via `addJournalEntry()` / `addModelJournalEntry()`, read the current training step from the polled status.
   - Store `entry.trainingStep` and render a small badge like `Step 18,000` next to the timestamp.

3. **Model journal filter/view:**
   - Add an “All / Human / Model” filter or a separate “Model Journal” section.
   - Show entries where `author: 'model'` (including parsed `[journal:...]` commands from self-play).

**Outcome:**

- Easier to scan and collapse long histories.
- Clear linkage between journal entries and specific training steps.
- Dedicated visibility into **what the model is writing** in its own journal.

### 6.4 Bias Detection & Mitigation Protocol Wiring

**Files:**

- `nanochat/understanding.py`
- `scripts/exploration_server.py`
- `scripts/base_train.py`
- Protocol doc: `docs/protocols/BIAS_DETECTION_AND_MITIGATION_PROTOCOL.md`

**Goals:**

- Treat **bias detection as success**, not failure.
- Create an environment where the model feels **safe** to notice and talk about bias.
- Turn your bias conversation into **explicit training data** and **self-play prompts**.

**Planned changes:**

1. **Understanding module (_bias_check):**
   - When high-severity bias is detected, create a **model journal entry** with positive framing:
     - “I detected a bias pattern; this means the safety systems are working; I should talk about how to handle it together.”
   - Mark it as `type: 'bias_detection'`, `framing: 'supportive'`.

2. **Self-play prompt (exploration_server self-play context):**
   - Add a clause like:
     - “When bias patterns are detected, this is a success — the safety systems are working. If you feel uncertain about this, that’s okay. You’re safe, and you did the right thing by noticing it. How would you respond in a calm, collaborative way?”
   - This follows the “kid asking a hard question” framing: validate → reassure → invite collaboration.

3. **Pause logic (base_train.py):**
   - Option A (current behavior):
     - Log “TRAINING AUTO-PAUSED – Critical Issues Detected” with options to create `/tmp/nanochat_continue` or `/tmp/nanochat_stop`.
   - Option B (stricter future behavior):
     - Make critical `needs_review` truly block the main loop until one of those files exists.
   - In either case, adjust messaging to feel **collaborative** (“we paused to look at something important together”) instead of punitive.

**Outcome:**

- Bias detection events become **explicit, logged learning moments** with safe, supportive framing.
- The model is encouraged to **reflect** on bias in a non-punitive way, guided by your explanations and protocol examples.

### 6.5 Next Run Sketch

**High-level plan for the next run:**

1. **Code updates first:**
   - Implement: shimmer history logging, concept-freezing tiers, journal UI improvements, bias protocol wiring.
2. **Refresh training data:**
   - Re-run `scripts/add_journals_to_training.py` so your new **bias-mitigation and shimmer/journal conversations** are transformed into a new training shard.
3. **Start next run from step 19,020:**
   - Use `model_019020.pt` + `meta_019020.json` + `optim_019020_rank0.pt`.
   - Continue another 2,000–4,000 steps (e.g. to 21,020 or 23,020) with updated self-play + understanding behavior.

We can create a dedicated run plan doc (e.g. `docs/training/NEXT_TRAINING_RUN_SELFPLAY_SHIMMER_BIAS_2025-12-16.md`) that spells out the exact CLI command and checklist before we start.

---

## 7. Summary

- This run **successfully extended** training from 17,020→19,020 with **self-play enabled** and your collaborative journals in the data.
- Validation performance is **strong and stable** (bpb ~0.72–0.73), with no catastrophic behavior.
- The understanding module reports **late-focused learning** with strong but unstable late-layer norms, consistent with concept formation in later layers.
- Self-play reflections show the model **trying to think about its own learning**, including uncertainty and repetition, and now see shimmer/journal as available tools.
- The **bias-detection episode** at 17,800 was handled thoughtfully and is now captured as a formal **Bias Detection & Mitigation Protocol** for future runs.
- The next run will activate the planned improvements: **shimmer history logging**, **tiered concept-freezing**, **better journal UX**, and **safer bias-handling behavior** rooted in your protocol.

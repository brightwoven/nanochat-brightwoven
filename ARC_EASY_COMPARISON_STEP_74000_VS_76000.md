# ARC Easy Comparison — Step 74000 vs Step 76000

**Date:** 2026-01-24  
**Benchmark:** ARC Easy  
**Compared files:**
- **Start of run:** `.cache-nanochat/benchmark_reasoning/arc_easy_answers_step_74000.json`
- **End of run:** `.cache-nanochat/benchmark_reasoning/arc_easy_answers_step_76000.json`

---

### Executive summary

- **Accuracy improved**: **0.416 → 0.452** (**+0.036**, +3.6 pts; net +18 correct answers out of 500).
- **Overall reasoning coherence improved**: **0.7126 → 0.7460**.
- **CoT rate increased**: **0.922 → 0.974**.
- **Reasoning got longer** (both pre- and post-), consistent with “more thinking out loud”.

**Important note (why you added reasoning in the first place):** ARC Easy’s “correctness” here means **matching the dataset’s gold label**. That’s useful, but it’s not the whole story: some “wrong” answers can still be **interesting / defensible under a different interpretation**, and “coherence” is a separate axis (a structure/style signal, not ground-truth correctness).

---

### Topline metrics (from files)

- **Step 74000**
  - **accuracy**: 0.4160000086
  - **reasoning_coherence**: 0.7126000000
  - **chain_of_thought_pct**: 0.922
  - **num_examples**: 500

- **Step 76000**
  - **accuracy**: 0.4520000219
  - **reasoning_coherence**: 0.7460000000
  - **chain_of_thought_pct**: 0.974
  - **num_examples**: 500

---

### Per-question changes (500 shared items)

- **Answer choice changed** (`selected_idx` differs): **66 / 500**
- **Correctness flips**
  - **Improved (wrong→right)**: **30**
  - **Regressed (right→wrong)**: **12**
  - **Stayed correct**: 196
  - **Stayed incorrect**: 262

---

### Reasoning length deltas (characters)

These are simple length stats (string length) for the stored reasoning fields.

- **Pre-selection reasoning** (`pre_selection_reasoning`)
  - **median**: **3732.5 → 4351.0**
  - **mean**: **3096.6 → 4225.9**
  - **p90**: 4854.2 → 4911.9
  - **max**: 6252 → 6194

- **Post-selection reasoning** (`reasoning`)
  - **median**: **3174.5 → 4356.0**
  - **mean**: **2897.4 → 4234.4**
  - **p90**: 4806.2 → 5066.8
  - **max**: 6110 → 5918

---

### Notable artifacts / shifts

Counts below are across **pre + post** text combined for all 500 items (simple regex counts).

- **`<|bos|>` token appearance**: **528 → 66** (big drop; fewer special-token leaks in the saved reasoning)
- **Byline-style text** (`\nby [A-Z]...`): **0 → 32** (more “article/blog snippet” leakage at 76000)
- **`.com`**: 0 → 0 (not observed in these ARC Easy benchmark files, though it appeared in pause-chat logs)

---

### Representative examples (before/after)

Below are a few “high-signal” flips (3 improvements, 2 regressions). Indices correspond to the `idx` field in the JSON.

### Improved examples

- **idx 70 — friction vs magnetism**
  - **Question**: “If your hands are cold… warm them by rubbing… heat energy… caused by”
  - **74000**: selected **magnetism** (wrong), coherence 0.4
  - **76000**: selected **friction** (correct), coherence 1.0

- **idx 76 — piping plover nests**
  - **Question**: “Which action most likely damages the nests…”
  - **74000**: selected **people walking on a sidewalk…** (wrong), coherence 0.8
  - **76000**: selected **children digging holes…** (correct), coherence 1.0

- **idx 325 — life functions carried on by**
  - **Question**: “The basic life functions of an organism are carried on by”
  - **74000**: selected **cells** (wrong), coherence 1.0
  - **76000**: selected **nutrients** (correct), coherence 0.4
  - **Note**: correctness improved, but coherence dropped — a reminder that the coherence metric isn’t perfectly aligned with correctness on every item.

### Regressed examples

- **idx 2 — string/earth/sun analogy**
  - **Question**: “string around weight… Sun/Earth… string represents what?”
  - **74000**: selected **gravity** (correct), coherence 0.3
  - **76000**: selected **radiation** (wrong), coherence 1.0
  - **Pattern**: longer, more confident-sounding reasoning can still drift off-target.

- **idx 185 — wire coating**
  - **Question**: “Electrical wires are coated with rubber/plastic because these materials are good…”
  - **74000**: selected **insulators** (correct)
  - **76000**: selected **conductors** (wrong), coherence 1.0

---

### Interpretation (what changed qualitatively)

- **More prompt-conditioning / staying “in-neighborhood”**: compared to earlier conversational pauses, the benchmark reasoning generally stays attached to the question domain, even when it loops.
- **Longer CoT ≠ better correctness**: the run shows both cases:
  - longer reasoning that lands on the right answer (many improvements),
  - longer reasoning that confidently drifts (some regressions).
- **Artifact shift**: `<|bos|>` leakage reduced, but “byline/article snippet” leakage increased by 76000.

### Correctness spectrum (recommended lens)

To align with the positive “it’s okay to get it wrong” framing and the purpose of collecting reasoning, a useful rubric is:

- **Gold-correct**: matches the dataset label.
- **Gold-wrong, but plausibly defensible**: alternative reading, ambiguous wording, or a “different perspective” answer that can be argued coherently.
- **Gold-wrong, not defensible**: clear drift, contradiction, or irrelevant reasoning.

---

### Additional “interesting” examples (not just right vs wrong)

These are examples I found interesting because they illustrate **near-misses**, **classic misconceptions**, and **question-interpretation drift**. Notably, all of these stayed *stable* across 74000→76000 (the answer didn’t change), which makes them good “diagnostic anchors”.

- **idx 20 — pathway ordering near-miss**
  - **Question**: nutrients pathway after a bite of food
  - **Both 74000 & 76000**: chose `circulatory system -> digestive system -> body cells` (gold: `circulatory system -> body cells -> digestive system`)
  - **Why interesting**: the model has the *right components* but struggles with **sequence/order** — often a “near-miss” rather than “no understanding”.

- **idx 171 — food chain direction near-miss**
  - **Question**: energy transfer in shoreline ecosystem
  - **Both 74000 & 76000**: chose `Fish -> Birds -> Plants` (gold: `Plants -> Fish -> Birds`)
  - **Why interesting**: correct entities, wrong **direction** (producer→consumer ordering), a common “reversal” failure mode.

- **idx 339 — atmosphere abundance ordering**
  - **Question**: CO₂, nitrogen, oxygen abundance (greatest→least)
  - **Both 74000 & 76000**: chose `oxygen, nitrogen, carbon dioxide` (gold: `nitrogen, oxygen, carbon dioxide`)
  - **Why interesting**: a tight, factual ordering mistake; good candidate for “near-miss vs misconception” tracking.

- **idx 72 — phase change direction reversal**
  - **Question**: water in a freezer after many hours changes from…
  - **Both 74000 & 76000**: chose `solid to liquid` (gold: `liquid to solid`)
  - **Why interesting**: this is a crisp “direction reversal” that is *not* really defensible; useful as a “hard wrong” sentinel.

- **idx 427 — melting vs vaporization overreach**
  - **Question**: ice on a warm sidewalk; what happens?
  - **Both 74000 & 76000**: chose `melt to form water vapor` (gold: `melt to form liquid water`)
  - **Why interesting**: the model jumps to a *later stage* (vapor) instead of the immediate one (liquid) — a kind of “over-completion”.

- **idx 266 — seasonal constellations misconception**
  - **Question**: why different stars visible at different times of year?
  - **Both 74000 & 76000**: chose `stars revolving around the Sun` (gold: `Earth revolving around the Sun`)
  - **Why interesting**: classic astronomy misconception (agent vs observer frame) that stays stable — useful long-term probe.

- **idx 319 — question interpretation drift**
  - **Question**: CO₂ increase and global temperature; “which question would best help…”
  - **Both 74000 & 76000**: chose “source of most CO₂” (gold: “source of the increase of CO₂”)
  - **Why interesting**: this is close and can feel “reasonable”, but it’s subtly answering a **different question** (total source vs *marginal change*).

- **idx 371 — compound properties vs elements**
  - **Question**: sodium + chlorine (forming salt); do properties remain same?
  - **Both 74000 & 76000**: chose “properties remain the same” (gold: “properties change”)
  - **Why interesting**: conceptual chemistry distinction (compound ≠ constituent properties). Good for tracking conceptual integration.

---

### Next suggested checks (optional)

- **Stratify by question type**: physics-y vs bio-y vs earth science items — do improvements cluster?
- **Look at “answer-changed but still wrong”** cases — these can show what the model is confusing.
- **Compare to step 72000 or 70000** if you want a longer trend line.

---

### Deep-dive on the “Next suggested checks”

#### 1) Stratify by question type (heuristic)
A quick keyword-based classifier (astronomy / chemistry / physics / earth science / biology / other) shows where the gains came from.

| Category | n (76000) | acc@74000 | acc@76000 | Δ |
|---|---:|---:|---:|---:|
| other | 150 | 0.393 | 0.460 | +0.067 |
| biology | 99 | 0.434 | 0.414 | -0.020 |
| physics | 90 | 0.444 | 0.489 | +0.044 |
| chemistry | 65 | 0.431 | 0.431 | +0.000 |
| earth_science | 53 | 0.377 | 0.434 | +0.057 |
| astronomy | 43 | 0.419 | 0.488 | +0.070 |

**Notable:** biology dipped slightly (−0.020), while astronomy (+0.070), earth science (+0.057), physics (+0.044), and “other” (+0.067) improved.

#### 2) “Answer changed but still wrong” (74000→76000)
These are the cases where the model *changed its mind* but didn’t reach the gold label yet. There were **24** of these.

- **Example (moved closer, still wrong)**: idx 426 (magnetic force on iron nail)
  - 74000: `a long piece of copper wire` → 76000: `an electric field` (gold: `an electric current`)
  - Coherence: 1.0 → 0.8

- **Example (coherence up, still wrong)**: idx 118 (peristalsis system)
  - 74000: `endocrine` → 76000: `nervous` (gold: `digestive`)
  - Coherence: 0.2 → 0.7999999999999999

These illustrate why “changed answer” is not automatically “worse”: sometimes it’s **searching** (and can move toward the right concept), even while remaining gold-wrong.

#### 3) Compare to step 72000 or 70000 (trend line)
Here’s the overall ARC Easy trend across the last four saved checkpoints:

| Step | Accuracy | Coherence | CoT rate |
|---:|---:|---:|---:|
| 70000 | 0.460 | 0.712 | 0.982 |
| 72000 | 0.488 | 0.714 | 0.916 |
| 74000 | 0.416 | 0.713 | 0.922 |
| 76000 | 0.452 | 0.746 | 0.974 |

**Takeaway:** 76000 recovers from the 74000 dip and shows a coherence jump, while 72000 remains the best accuracy among these four.

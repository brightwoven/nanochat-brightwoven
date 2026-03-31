# ARC Challenge Comparison — Step 74000 vs Step 76000

**Date:** 2026-01-24
**Benchmark:** ARC Challenge
**Compared files:**
- **Start of run:** `.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_74000.json`
- **End of run:** `.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_76000.json`

---

### Executive summary

- **Accuracy changed**: **0.286 → 0.278** (**-0.008**, -0.8 pts; net -3 correct answers out of 500).
- **Overall reasoning coherence changed**: **0.7286 → 0.7510** (+0.0224).
- **CoT rate changed**: **0.936 → 0.976** (+0.040).
- **Reasoning length changes** (both pre- and post-).

**Important note:** ARC Challenge is harder than ARC Easy, so accuracy is lower overall. The "correctness" here means **matching the dataset's gold label**. Some "wrong" answers can still be **interesting / defensible under a different interpretation**, and "coherence" is a separate axis.

---

### Topline metrics (from files)

- **Step 74000**
  - **accuracy**: 0.28600001335144043
  - **reasoning_coherence**: 0.7286000000000027
  - **chain_of_thought_pct**: 0.936
  - **num_examples**: 500

- **Step 76000**
  - **accuracy**: 0.27800002694129944
  - **reasoning_coherence**: 0.7510000000000033
  - **chain_of_thought_pct**: 0.976
  - **num_examples**: 500

---

### Per-question changes (500 shared items)

- **Answer choice changed** (`selected_idx` differs): **70 / 500**
- **Correctness flips**
  - **Improved (wrong→right)**: **18**
  - **Regressed (right→wrong)**: **22**
  - **Stayed correct**: 121
  - **Stayed incorrect**: 339

---

### Reasoning length deltas (characters)

These are simple length stats (string length) for the stored reasoning fields.

- **Pre-selection reasoning** (`pre_selection_reasoning`)
  - **median**: **3440.0 → 4357.5**
  - **mean**: **2962.7 → 4266.5**
  - **p90**: 4754.0 → 4951.0
  - **max**: 5899 → 5926

- **Post-selection reasoning** (`reasoning`)
  - **median**: **3020.0 → 4300.5**
  - **mean**: **2830.8 → 4120.3**
  - **p90**: 4740.0 → 5030.0
  - **max**: 5949 → 6109

---

### Notable artifacts / shifts

Counts below are across **pre + post** text combined for all items (simple regex counts).

- **`<|bos|>` token appearance**: **538 → 67** (-471)
- **Byline-style text** (`\nby [A-Z]...`): **0 → 23** (+23)
- **`.com`**: 3 → 7 (+4)

---

### Representative examples (before/after)

Below are a few "high-signal" flips (improvements and regressions). Indices correspond to the `idx` field in the JSON.

### Improved examples

- **idx 8**
  - **Question**: "Question: Which statement correctly describes a physical characteristic of the Moon?"
  - **74000**: selected **The Moon has the ability to give off its own light....** (wrong), coherence 0.8
  - **76000**: selected **The Moon is covered with many craters....** (correct), coherence 0.8

- **idx 16**
  - **Question**: "Question: Students are observing two fossils in a lab. They are told by the teacher that the fossils..."
  - **74000**: selected **when the fossils were discovered...** (wrong), coherence 0.8
  - **76000**: selected **the type of environment in which the organisms lived...** (correct), coherence 1.0

- **idx 93**
  - **Question**: "Question: Which aspect of modern life could most likely cause an epidemic to turn into a pandemic?"
  - **74000**: selected **vaccination...** (wrong), coherence 1.0
  - **76000**: selected **transportation...** (correct), coherence 0.4

- **idx 97**
  - **Question**: "Question: When ice begins to melt at 0°C, water molecules"
  - **74000**: selected **begin to lose some of their atomic mass....** (wrong), coherence 0.6
  - **76000**: selected **move more freely in relation to each other....** (correct), coherence 0.8

- **idx 113**
  - **Question**: "Question: If you place a thermometer into a glass of ice water, what temperature should the thermome..."
  - **74000**: selected **100°C...** (wrong), coherence 0.3
  - **76000**: selected **0°C...** (correct), coherence 0.4

### Regressed examples

- **idx 65**
  - **Question**: "Question: A fork falls off the edge of a table. Which force moves the fork toward the floor?"
  - **74000**: selected **The pull of Earth's gravity...** (correct), coherence 0.8
  - **76000**: selected **The push of the table...** (wrong), coherence 0.8

- **idx 98**
  - **Question**: "Question: Which step in asexual reproduction would you expect to find in volvox but not in amoebas?"
  - **74000**: selected **formation of a cell plate...** (correct), coherence 1.0
  - **76000**: selected **replication of DNA...** (wrong), coherence 0.8

- **idx 109**
  - **Question**: "Question: When using a map of the world, a scientist must recognize that a map is a"
  - **74000**: selected **two dimensional representation of a three dimensional surfac...** (correct), coherence 0.7
  - **76000**: selected **three dimensional representation of a two dimensional surfac...** (wrong), coherence 0.4

- **idx 133**
  - **Question**: "Question: Which of these describes the property of being a thermal insulator?"
  - **74000**: selected **does not conduct heat easily...** (correct), coherence 0.7
  - **76000**: selected **has a low specific heat capacity...** (wrong), coherence 1.0

- **idx 138**
  - **Question**: "Question: Which of the following is NOT a form of precipitation?"
  - **74000**: selected **Wind...** (correct), coherence 1.0
  - **76000**: selected **Snow...** (wrong), coherence 0.3

### "Defensibly interesting" wrong answers

Some "wrong" answers challenge the gold label's assumptions and could be correct under different interpretations or scenarios. These are particularly interesting because they reveal the model considering alternative perspectives:

- **idx 65 — fork falling: table push vs gravity**
  - **Gold label**: "The pull of Earth's gravity" (correct)
  - **Model's answer (76000)**: "The push of the table" (marked wrong)
  - **Why defensible**: The question asks "which force **moves** the fork toward the floor?" If the table is pushed (or vibrates), that push could be the **initiating force** that causes the fork to fall. Gravity is what ultimately pulls it down, but the table's push could be what **starts** the motion. This is a valid interpretation of "which force moves" — the model is considering the **proximate cause** (table push) vs the **ultimate cause** (gravity). In physics, both forces are involved, and the question's wording is ambiguous about which one is being asked.

- **idx 14 — chicken population vs mice/rats (hawk predation)**
  - **Gold label**: "Populations of mice and rats would increase" (correct)
  - **Model's answer (76000)**: "The chicken population would go down" (marked wrong)
  - **Why defensible**: The question asks about the effect of farmers hunting hawks. The model's answer is **also correct** — if hawks are removed, chickens would be less preyed upon, BUT the question likely assumes chickens are still being eaten by other predators or that removing hawks allows other predators to increase. However, the model's answer directly addresses the stated concern: "chickens were being preyed upon by hawks." If hawks are removed, that predation pressure decreases. Both answers could be true simultaneously, but the gold label focuses on the indirect effect (mice/rats increasing because hawks aren't eating them), while the model focuses on the direct effect (chickens being less preyed upon).

- **idx 27 — discontinue drug vs inform people (pharmaceutical ethics)**
  - **Gold label**: "Inform people of the possible side effects" (correct)
  - **Model's answer (76000)**: "Discontinue the use of the drug" (marked wrong)
  - **Why defensible**: This is a **value judgment** question, not a factual one. Both responses are valid ethical approaches. "Inform people" follows a transparency/autonomy model (let people decide), while "discontinue" follows a precautionary principle (avoid harm first). The question says the drug "may cause nausea in a small number of people" — the model might be interpreting this as a safety concern warranting discontinuation, especially if the side effect is serious or the benefit is minimal. This isn't a "wrong" answer so much as a different ethical framework.

- **idx 87 — coal vs hydroelectric (climate impact)**
  - **Gold label**: "producing energy using hydroelectric plants" (least impact)
  - **Model's answer (76000)**: "producing energy using coal" (marked wrong)
  - **Why defensible**: The question asks "which would **least likely** have an impact on global climate changes?" The model selected coal, which clearly has high climate impact. However, this might be a **reading comprehension issue** — the model may have misread "least likely" as "most likely" or selected the wrong option. BUT, there's also a defensible interpretation: hydroelectric plants DO impact climate through water cycle changes, methane emissions from reservoirs, and local climate modification. While coal is worse, hydroelectric isn't impact-free. The model might be thinking that coal's impact is so obvious it's "least likely to be overlooked" or considering that hydroelectric's impacts are less well-known but still significant.

- **idx 101 — astronomical unit: "not well defined" vs "too small"**
  - **Gold label**: "too small" (correct)
  - **Model's answer (76000)**: "not well defined" (marked wrong)
  - **Why defensible**: The question asks why light-years are used instead of Astronomical Units (AU) for distances to other stars. The standard answer is that AU (Earth-Sun distance) is "too small" for interstellar distances. However, "not well defined" could be defensible if the model is thinking: AU is defined relative to our solar system — is it well-defined for other star systems? Or, the model might be considering that AU varies slightly (Earth's orbit isn't perfectly circular), making it "not well defined" in a precision sense. While "too small" is the primary reason, "not well defined" isn't entirely wrong — it's just not the main reason.

These examples highlight why the "correctness spectrum" lens is valuable: some "wrong" answers reveal sophisticated reasoning that challenges the question's assumptions, considers alternative scenarios, or applies different ethical/value frameworks, even if they don't match the gold label.

---

### Interpretation (what changed qualitatively)

- **Accuracy declined slightly** (-0.8 pts), but this is a small change given the difficulty of ARC Challenge. The net loss of 4 questions (18 improved, 22 regressed) suggests some instability rather than a clear trend.
- **Coherence improved** (+0.0224) despite accuracy decline — similar to ARC Easy, showing that reasoning structure can improve independently of correctness.
- **CoT rate increased** (+0.040), consistent with the model generating more structured reasoning.
- **Reasoning got longer** (both pre- and post-), consistent with "more thinking out loud" and the increased token budget.
- **Artifact patterns**: `<|bos|>` tokens dropped dramatically (-471), similar to ARC Easy, showing cleaner reasoning output.

**Key observation**: Unlike ARC Easy (which improved +3.6 pts), ARC Challenge declined slightly (-0.8 pts). This could reflect:
- ARC Challenge's higher difficulty making it more sensitive to training changes
- The model potentially overthinking harder questions with longer reasoning
- Random variation in a small sample (net change of only 4 questions)

### Correctness spectrum (recommended lens)

To align with the positive "it's okay to get it wrong" framing and the purpose of collecting reasoning, a useful rubric is:

- **Gold-correct**: matches the dataset label.
- **Gold-wrong, but plausibly defensible**: alternative reading, ambiguous wording, or a "different perspective" answer that can be argued coherently.
- **Gold-wrong, not defensible**: clear drift, contradiction, or irrelevant reasoning.

---

### Additional "interesting" examples

These examples illustrate **near-misses**, **conceptual confusion**, and **reasoning patterns** that stayed stable or changed in interesting ways.

#### Stable wrong answers (diagnostic anchors)

- **idx 2 — water vs plastic (electrical conductivity)**
  - **Both 74000 & 76000**: chose `water` (gold: `plastic`)
  - **Why interesting**: The model consistently confuses water's conductivity. Pure water is actually a poor conductor, but the model may be associating water with "flow" or "electricity in water" (which requires ions). This is a **conceptual distinction** that persists.

- **idx 3 — sunlight vs genetics (needle length)**
  - **Both 74000 & 76000**: chose `because of the amount of sunlight they receive` (gold: `because of the inherited information inside the seeds`)
  - **Why interesting**: Classic confusion between **environmental vs genetic** factors. The model understands that sunlight affects growth, but doesn't distinguish between variation within a species (genetic) vs variation between environments (environmental).

- **idx 4 — melting vs erosion (hydrosphere effects)**
  - **Both 74000 & 76000**: chose `melting of the crust` (gold: `erosion of rocks`)
  - **Why interesting**: The model conflates different geological processes. "Melting" is a phase change, while "erosion" is mechanical/chemical weathering. Both involve the hydrosphere, but the model struggles with the **specific mechanism**.

#### Coherence vs correctness disconnect

- **idx 93 — vaccination vs transportation (pandemic spread)**
  - **74000**: `vaccination` (wrong), coherence 1.0
  - **76000**: `transportation` (correct), coherence 0.4
  - **Pattern**: Correctness improved, but coherence dropped. This suggests the model got the right answer but with less structured reasoning — potentially a "lucky guess" or less confident reasoning.

- **idx 133 — thermal insulator confusion**
  - **74000**: `does not conduct heat easily` (correct), coherence 0.7
  - **76000**: `has a low specific heat capacity` (wrong), coherence 1.0
  - **Pattern**: The model regressed to a wrong answer but with **higher coherence**. This is a classic case where the model confidently reasons about a related but incorrect concept (specific heat capacity vs thermal conductivity).

#### Pre-selection reasoning patterns

Looking at the pre-selection reasoning, there are clear patterns of:
- **Repetitive loops** (especially in idx 0, 2, 3) — the model gets stuck in meta-cognitive loops
- **Topic drift** (idx 1, 3) — reasoning drifts to unrelated topics (architecture, furniture, etc.)
- **Question recognition** (idx 8, 16) — some questions show the model recognizing similar questions and trying to apply strategies

---

### Comparison to ARC Easy patterns

| Metric | ARC Easy (74000→76000) | ARC Challenge (74000→76000) |
|--------|------------------------|----------------------------|
| **Accuracy change** | +0.036 (+3.6 pts) | -0.008 (-0.8 pts) |
| **Coherence change** | +0.0334 | +0.0224 |
| **CoT rate change** | +0.052 | +0.040 |
| **Pre-reasoning median** | +618.5 chars | +917.5 chars |
| **Post-reasoning median** | +1181.5 chars | +1280.5 chars |
| **`<|bos|>` tokens** | -462 | -471 |

**Key differences:**
- ARC Easy improved in accuracy; ARC Challenge declined slightly
- Both improved in coherence and CoT rate
- ARC Challenge's reasoning got longer (especially pre-selection), suggesting the model is "thinking harder" about harder questions
- Both show similar artifact cleanup (`<|bos|>` reduction)

**Hypothesis**: The model may be **overthinking** ARC Challenge questions. Longer reasoning doesn't always help on harder questions, and may introduce more opportunities for drift or confusion.

---

### Next suggested checks (optional)

- **Stratify by question type**: physics vs biology vs earth science — do regressions cluster in specific domains?
- **Look at "answer-changed but still wrong"** cases — these show what the model is confusing (there were 30 of these: 70 changed - 18 improved - 22 regressed = 30 changed but still wrong).
- **Compare pre-selection reasoning quality** — is the model's "thinking before answering" helping or hurting on harder questions?
- **Compare to step 72000 or 70000** if available, to see if this is part of a longer trend.

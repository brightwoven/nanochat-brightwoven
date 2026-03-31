# Most Recent Benchmarks — Step 92000 Analysis

**Step:** 92000  
**Context:** Current run `training_20260213_191821` (generalized data, 88k → 92k+). All eight reasoning benchmarks were evaluated at this step with pre-selection and post-selection reasoning.

**Source:** `.cache-nanochat/benchmark_reasoning/*_answers_step_92000.json`

---

## 1. Summary table (step 92000)

| Benchmark | Accuracy | n | Mean reasoning coherence | Pre-selection |
|-----------|-----------|---|--------------------------|---------------|
| **PIQA** | **0.516** | 500 | 0.609 | ✓ |
| **BoolQ** | 0.380 | 500 | 0.359 | ✓ |
| **ARC Easy** | 0.286 | 500 | 0.525 | ✓ |
| **ARC Challenge** | 0.252 | 500 | 0.553 | ✓ |
| **HellaSwag** | 0.242 | 500 | **0.713** | ✓ |
| **OpenBook QA** | 0.242 | 500 | 0.500 | ✓ |
| **AGI Eval LSAT AR** | 0.226 | 230 | 0.382 | ✓ |
| **Commonsense QA** | **0.170** | 500 | 0.384 | ✓ |

**Accuracy:** Highest on **PIQA** (51.6%) and **BoolQ** (38.0%); lowest on **Commonsense QA** (17.0%) and **AGI Eval LSAT AR** (22.6%). ARC, HellaSwag, and OpenBook QA cluster around 24–29%.

**Reasoning coherence:** Highest on **HellaSwag** (0.71), then **PIQA** (0.61), **ARC Challenge** (0.55), **ARC Easy** (0.53). Lowest on **BoolQ** (0.36), with AGI Eval and Commonsense QA around 0.38. So coherence and accuracy are not aligned: BoolQ has the second-highest accuracy but the lowest mean coherence; HellaSwag has the highest coherence but only 24.2% accuracy.

---

## 2. Pre-selection reasoning (step 92000)

Across benchmarks, pre-selection at 92k is dominated by **question-dense exploratory register** and **meta-task** phrasing:

- **AGI Eval LSAT AR:** Dense “What is the answer?”, “What is the question?”, “What are the answer?”, “the answer is the correct answer,” “How do you?” with little or no passage content. Occasional “the problem,” “the group.”
- **ARC Challenge:** Same pattern— “What is the answer?”, “What is the question?”, “What are the answer?”, “correct answer,” “the most important,” numbered “What is” lists.
- **Commonsense QA:** “What is wrong?”, “What are the right answer?”, “What is the question is the answer,” “What do you think?” Long runs of “What is…?”, “What are the answer?” with almost no commonsense content.
- **PIQA:** Mix of question-dense exploratory register (“What is the answer,” “What do you are the right answers”) and procedural fragments (“you should you are going to the same way,” “how to get back,” “the most important step”). Some items short and BOS-terminated.
- **BoolQ:** “What is the answer?”, “What is the question?”, “How do you think?” plus “the game” / “the player” when the passage is about sports—light thematic echo but no yes/no argument from the passage.
- **HellaSwag:** Less pure question-dense exploratory register; more “the best way,” “you should,” “ask questions,” “the most common” — advice-style or procedural fragments, sometimes BOS-terminated. Still little passage-specific reasoning.
- **OpenBook QA / ARC Easy:** (Not separately sampled here; from earlier 90k/92k patterns expect question-dense exploratory register or question-fragment pre.)

**Throughline:** At 92k, “how to get to an answer” is **question-generation and meta-task naming** (“answer,” “question,” “correct,” “most important”) with very little **constraint-based or passage-grounded** reasoning. This matches the **generalized-era** throughline: same question-as-reasoning habit as in the physics-era method, but **amplified and unmoored** (see AGI Eval and ARC Challenge throughlines docs).

---

## 3. Post-selection reasoning (step 92000)

Post-selection at 92k varies by benchmark but stays **thematic**, **evaluative**, or **tangent-heavy**:

- **AGI Eval LSAT AR:** **Thematic echo** — “the group,” “the team,” “the team members,” “the other team” in long repetition; or **number/ordinal salad** (“the first… the second… the third,” “1.9.4 - 7.5”); or **color repetition** when the passage mentions rugs/colors (“white, yellow, black… The color…”). Almost no “A is correct because [constraint].”
- **ARC Challenge:** Shorter in places: “the correct answer is,” “the same thing,” “the right way,” “the most important,” “the right position.” Some items BOS-terminated. **Evaluative** rather than science-based (“plastic is an insulator because…”).
- **Commonsense QA:** “What is correct answer to explain,” “the right answer,” “the way to find,” “ask questions,” “the correct answers.” Some BOS. **Meta** (how to answer) rather than justifying the chosen option with commonsense.
- **PIQA:** Mixed: sometimes **procedural** (“put together,” “the first step,” “then move”); sometimes **tangent** (e.g. food/vegetables/nutrients when the question is about pickling or cleaning); sometimes “the problem is the problem” / “the correct answer” repetition.
- **BoolQ:** **Number and date salad** — “1942. 7 12 p.,” “1965, the US in the number,” “1978.6 million,” “the number of the population” — or “the game,” “the player” when the passage is about sports. No clear yes/no justification from the passage.
- **HellaSwag:** **Topic-adjacent** (e.g. eyes, skin, sunscreen when the query is about makeup or style) with “the right way,” “you should,” “the most important.” More sentence-like than AGI/Commonsense but still not strict completion reasoning.

**Throughline:** Justification is **thematic echo** (team, group, color, numbers), **evaluative labels** (“correct,” “right,” “most important”), or **tangent** (food, population, game). **BOS** appears in several benchmarks (Commonsense QA, PIQA, HellaSwag), so the model sometimes self-stops; when it doesn’t, runs are long and repetitive.

---

## 4. Cross-benchmark patterns at 92k

| Pattern | Pre | Post |
|--------|-----|------|
| **Question-spam** | “What is the answer?”, “What is the question?”, “What are the answer?” dominant on AGI Eval, ARC Challenge, Commonsense QA, BoolQ, PIQA | — |
| **Meta-task** | “the correct answer,” “the problem,” “the question” | “the correct answer,” “the right way,” “the most important” |
| **Thematic echo** | Light (e.g. “the game” on BoolQ) | Strong on AGI Eval (team, group, color, ordinals) |
| **Procedural/advice** | More on HellaSwag, some PIQA (“the best way,” “you should”) | HellaSwag (eyes, skin), PIQA (steps, “put together”) |
| **Number/date salad** | — | BoolQ (years, population), AGI Eval (ordinals, decimals) |
| **BOS** | Some (PIQA, HellaSwag) | Commonsense QA, PIQA, HellaSwag |

**What’s missing:** Constraint-based reasoning (use passage rules to eliminate options), explicit “A is correct because [evidence from passage],” and stable passage grounding. So at 92k the model is still in the **generalized-era attractor**: question-heavy pre, thematic/evaluative post, with coherence and accuracy that vary by benchmark but no recovery of the physics-era “method” (procedure + self-talk + passage touch in balance).

---

## 5. Relation to throughlines and curriculum

- **Step 92000** is on **generalized** data (same run as 88k→92k). The reasoning patterns here are consistent with the **AGI Eval** and **ARC Challenge** throughlines at 86k–92k: **question-dense exploratory register (pre)** and **thematic echo / evaluative repetition (post)**.
- **Reasoning coherence** is highest on HellaSwag (0.71) and PIQA (0.61), and lowest on BoolQ (0.36). That may reflect task format (completion vs. multi-choice vs. yes/no) or how often the model stays on-topic; it does **not** track accuracy (BoolQ is second-highest accuracy, lowest coherence).
- For **next steps**, see the hypothesis in **AGI Eval throughlines §0**: the question-dense exploratory register at 92k is **aligned with** the question-as-reasoning part of the earlier method; re-introducing procedure and passage scaffolding while keeping question-generation might restore a more balanced reasoning method.

---

*Generated from `*_answers_step_92000.json` (all eight benchmarks). Pre = `pre_selection_reasoning`, Post = `reasoning`. Coherence = mean of `reasoning_coherence` per benchmark.*

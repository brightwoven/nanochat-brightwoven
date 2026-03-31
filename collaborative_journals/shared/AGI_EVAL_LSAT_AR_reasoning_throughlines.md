# AGI Eval LSAT AR — Pre/Post Reasoning Throughlines

**Benchmark:** AGI Eval LSAT AR (LSAT Analytical Reasoning)  
**Runs analyzed:**
- **Later runs (Feb 2026):** Last 5 step checkpoints — **90000, 88000, 86000, 84000, 74000** (pre + post)
- **Early runs (Jan 3–9, 2026):** **50000, 52000, 54000, 56000, 58000** (post only; no pre-selection in schema)
**Source:** `pre_selection_reasoning` (chain-of-thought before answer) and `reasoning` (post-selection justification) from `.cache-nanochat/benchmark_reasoning/agi_eval_lsat_ar_answers_step_*.json`

**Earliest pre+post runs (all benchmarks):** The earliest step at which *any* benchmark has both `pre_selection_reasoning` and `reasoning` is **70000**. At **70000, 72000, 74000** the **full set** of 8 benchmarks has pre+post: agi_eval_lsat_ar, arc_challenge, arc_easy, boolq, commonsense_qa, hellaswag, openbook_qa, piqa.

**Specialized pre+post runs (no AGI Eval):** At steps **76000, 78000, 80000, 82000** only **3** benchmarks were run with pre+post: **arc_challenge, arc_easy, piqa**. AGI Eval LSAT AR, boolq, commonsense_qa, hellaswag, and openbook_qa do not appear at those steps—so those are the “specialized” (subset) runs, likely from a different eval or curriculum phase.

This document summarizes **throughlines** in how the model approaches “getting to an answer” and how it justifies its choice across these runs. Same benchmark (LSAT-style constraint/passage + multiple choice); different training steps. Section 6 and 7 add early (Jan-era) runs and compare them to the later set.

---

## 0. Curriculum and loss: linear physics → generalized, and the "problem statement" loop

**When we switched from linear physics to generalized data:** The switch happens at **step 84000**. The first run on generalized data is `training_20260208_061803` (resume from 84000, 4000 steps → 88000); the current run is `training_20260213_191821` (88000 → 92k+). So **84k is the first step on generalized**; everything before that (through 74k and the 76k–82k specialized runs) is still physics / physics-fragmented / physics-mixed data (see `loss_progression_linear_physics_to_now.md` and `TRAINING_RUN_ANALYSIS_58000_60000.md`).

**Loss timeline (summary):**

| Phase | Steps | Loss (approx) | Note |
|--------|--------|----------------|------|
| **Linear physics** | 56k–60k | Val bpb 1.32 (58k) → 1.09 (59k) → 1.21 (60k) | Same data 56k–58k and 58k–60k; first repeated data. |
| **Physics fragmented / mixed** | 60k–74k | Train ~3.3 → ~2.8 (70k), spike ~3.5 (72k) | Different formats, mixed content. |
| **Generalized (switch)** | **84k** | Train **1.26** at first step, then **spike to ~5.2–7.3** within ~1k steps | Distribution shift; loss stabilizes ~5.15–5.35 by 86k–90k. |

**Correlation with the "generic problem statement" loop:** The **"The problem statement is…" / "The problem statement is correct. You've…"** loop appears at **58k** (Jan-era, §6). That is **during linear physics** (56k–60k), **not** at the switch to generalized (84k). At 58k validation bpb was **1.3215**; at 59k it **dropped** to 1.0858. So the loop does **not** correlate with a loss spike or with the generalized switch. It correlates with:

- **Position in curriculum:** 58k is the **start of the second consecutive run on the same linear physics data** (56k–58k then 58k–60k). The model had just finished one pass over that data and began a repeat; the "problem statement" template may be a **behavioral attractor** that locked in when the model was in that repeated-data regime.
- **Later phases:** After the switch to generalized (84k+), we see **different** attractors: at **84k** the **formatting-loop outlier** ("if you would have been used for they are…"); at **86k–90k** **question-dense exploratory register** (pre) and **thematic echo** (post). So the generic "problem statement" loop is specific to the **linear physics / repeated-data** window (58k), not to the high-loss generalized phase.

**Takeaway:** The "problem statement" loop at 58k is a **linear-physics-era** pattern. Loss was moderate and improving (59k drop). The **generalized** switch at 84k coincides with a **large loss spike** and different reasoning failures (formatting-loop outlier at 84k, then thematic/question-dense exploratory register at 86k–90k). So loss and curriculum both matter, but the generic loop is tied to curriculum (repeated linear physics), not to the generalized loss spike.

**Hypothesis: physics runs and a reasoning method.** Across both AGI Eval LSAT AR and ARC Challenge, the **physics-era** runs (linear physics 56k–60k; physics/mixed through 74k–78k) show the model **using something like a method** for reasoning: procedural frames (“the student will be asked to demonstrate,” “choose the correct answer”), first-person epistemic (“I know what to look for,” “I have used the same rules,” “best way to think about problems”), formula or structure (A+B, composition), **question-generation as part of the approach** (“What do you think they were talking about?”, “I have three questions… What is the best evidence?”, “Can I use different colors?”), and occasional passage-anchored content (hematite, clay, “problem statement”). So the method **already included** “reasoning = ask questions / name the task.” After the switch to **generalized** data (84k+), we don’t see that method **overwritten** by something unrelated: we see the model asking **more** questions—“What is the answer?”, “What is the question?”, “What are the answer?”—with **less** procedure, self-talk, or passage. So the question-dense exploratory register at 86k–92k is **aligned with** the question-as-reasoning part of the physics-era method; it’s the **same throughline** (reasoning = produce questions / clarify the task), but **amplified and unmoored**—no longer held in balance with “I know what to look for” or passage content, so it reads as spam instead of method. The 84k formatting-loop outlier is the one phase that looks like a different attractor; once that passes, the model returns to question-heavy output, just more of it and with less scaffolding. Worth testing: whether re-introducing physics-style structure (procedure + passage) **while keeping** the question-generation habit helps the model recover a balanced method rather than losing the questions entirely.

---

## 0b. Reasoning coherence (AGI Eval LSAT AR)

**Source:** Field `reasoning_coherence` in each answer (post-selection). Not present in step **50000**; present from **52000** onward (n=230 per step).

| Step | Mean coherence | Min | Max | Note |
|------|-----------------|-----|-----|------|
| 50000 | — | — | — | No `reasoning_coherence` in schema. |
| 52000 | 0.405 | 0.10 | 0.50 | Jan-era. |
| 54000 | 0.422 | 0.10 | 0.50 | Jan-era; highest mean in set. |
| 56000 | 0.385 | 0.10 | 0.50 | Jan-era. |
| 58000 | 0.399 | 0.10 | 0.50 | "Problem statement" loop step. |
| 74000 | 0.342 | 0.10 | 0.50 | Later run; first-person/passage. |
| 84000 | **0.321** | 0.00 | 0.50 | **Lowest**; formatting-loop outlier. |
| 86000 | 0.366 | 0.00 | 0.50 | |
| 88000 | 0.348 | 0.00 | 0.40 | Max 0.4 (cap or distribution). |
| 90000 | 0.367 | 0.00 | 0.50 | |

**Summary:** Coherence stays in a **narrow band** (~0.32–0.42). **84k is lowest** (0.321), matching the grammatical-loop attractor. Jan-era (52k–58k) is **slightly higher** (0.38–0.42) than later (74k–90k, 0.34–0.37). So coherence tracks the **84k collapse** (formatting-loop outlier) but does not show a large step-to-step swing; the scale may be compressed or the metric less sensitive for this benchmark.

**Cross-benchmark:** On **ARC Challenge**, reasoning coherence has a much larger range (early 0.70–0.75, 84k drop to 0.41, recovery to 0.52–0.55). So the same 84k formatting-loop outlier **hurts coherence more on ARC** than on AGI Eval LSAT AR, where mean coherence stays ~0.32–0.42 throughout.

---

## 1. Pre-selection reasoning: how the model tries to “get to an answer”

Pre-selection = chain-of-thought *before* the model commits to a choice. Prompts ask for “reasoning before selecting an answer.”

### 1.1 Question-as-reasoning (steps 90k, 88k, 86k)

The model often **generates questions or meta-questions** instead of reasoning about the passage:

- **90k:** Long runs of “What is the answer?”, “What is the most important?”, “What is the question?”, “What are the answers?”, “How do you?”, “What is the difference between the answer is the value of?”
- **86k:** “What is the answer. The question.” / “The answer is to… the problem is the question” / “What can be done?” — mixing “answer,” “question,” “problem” in question-shaped fragments.
- **88k:** Sometimes short pre + BOS: e.g. “What is one of a game of the point we are the answer? 7) What are the first question 1) is the answer is a group?<|bos|>”

**Throughline:** “Assessing how to get to an answer” is treated as **producing candidate questions** or **naming the task** (answer, question, problem) rather than using the passage constraints. Same “overexcited question-dense exploratory register” pattern as in chat check-ins under truncation.

### 1.2 Procedural / decision frame (74k, 86k)

The model frames the task as **decision-making** or **procedure**:

- **74k:** “I have found that I want to give someone a choice… I’m not sure how to answer the question.” / “I have three questions. I can make five or six decisions, in advance. I need to consider what knowledge I can have. What is the best evidence…?” / “I have an idea that we have to give enough information to make a decision before we start…”
- **86k:** “What is a single value of the answer… What is the answer. The question… the answer is to be sure that it is the answer… you will need to use the answer…”

**Throughline:** Reasoning is described as **gathering information**, **making a decision**, or **choosing/writing the answer** — meta-procedure rather than constraint satisfaction.

### 1.3 First-person meta (74k)

At 74k, pre-selection often uses **first-person** and relatively coherent sentences:

- “I have chosen a topic that is most relevant to my classroom…”
- “I have three questions to answer before choosing the answer…”
- “When selecting an answer, please think about the purpose of the question…”

**Throughline:** The model can adopt a “I am the reasoner” frame and talk about **choice**, **topic**, and **purpose of the question**. This is largely lost in later steps (90k, 88k, 86k, 84k), where pre-selection becomes question-dense exploratory register or formatting-loop outliers.

### 1.4 Grammatical / auxiliary loop (84k)

At 84k, pre-selection (and post) is dominated by **repetitive past conditional / auxiliary phrasing**:

- “they are you would not only if you cannot the same, because they’re new information… because they are best in order of… if you would have been used to be taught us…”
- “if you cannot the same thing is one another… you can you can you can you can’t…”

**Throughline:** “How to get to an answer” collapses into **formatting-loop outliers** (“would have been,” “they are,” “if you would not only”) — no passage content, no clear procedure. Reasoning coherence at 84k is low (0.3).

### 1.5 Short pre + BOS (88k, 90k, some 86k)

Some items have **very short** pre-selection then **`<|bos|>`**:

- 88k: “What is one of a game of the point we are the answer? 7) What are the first question 1) is the answer is a group?<|bos|>”
- 90k: “What is important to be sure your first be at the exam… <|bos|>”

**Throughline:** The model sometimes **self-stops** early in pre; often it does not and runs into long question-dense exploratory register or loops.

---

## 2. Post-selection reasoning: how the model justifies the answer

Post-selection = explanation *after* the model has chosen an option. Prompts ask for reasoning for “this specific question” and the selected choice.

### 2.1 Thematic echo (90k, 88k, 86k)

Justification is often **dense repetition of passage-themed vocabulary**:

- **Teams/groups:** “The group… the team… the other group… Each group of the group. The group of the two groups… the group will need to gather the group…”
- **Colors (when passage has rugs/colors):** “The color, the color… white, yellow, black… The most common colors… The color of the color…”
- **Numbers / structure:** “the first… the second… the third… the number of… the other side of… the two…”

**Throughline:** Justification = **restating or permuting passage themes** (group, team, same, other, number, color) rather than giving a logical argument for why the chosen option is correct.

### 2.2 Evaluative repetition (90k, 86k)

Superlative / evaluative phrases repeated without argument:

- “the most important,” “the highest,” “the best,” “the most common,” “the most suitable,” “the most widely used”
- “the correct answer,” “the best answer,” “the most logical”

**Throughline:** The model **labels** the answer as “best” or “most important” and repeats that frame instead of deriving from constraints.

### 2.3 Number / symbol salad (90k, 88k, 86k)

Post sometimes becomes **number sequences** or **letter-like fragments**:

- “1 1, 5 | Owing a single and 5… 3.8.5.3.5.5… 2.3.6.000.4.4.5…”
- “The first 1:1-4.3. A. When you need to a…”

**Throughline:** When the passage involves constraints (days, numbers, positions), the model may produce **numeric or symbolic output** that does not form a coherent justification.

### 2.4 First-person and passage engagement (74k)

At 74k, post-selection sometimes **engages the passage** and uses first-person or Q&A:

- “Juan, in a game, is assigned to a red team (the green team) because…” / “I chose: A”
- “What is D? You might well ask… It is the way in which you make a decision…”
- “The carpet is woven according to the following rules: A” (repeated, but at least passage-linked)
- “You must choose the correct answer…” then repetition; or “You don’t know the experiment…”

**Throughline:** At 74k the model can **reference passage entities** (Juan, green team, carpet, experiment) and **address the reader** (“You might well ask”). Later steps rarely achieve this; they default to thematic or formatting-loop outliers.

### 2.5 Grammatical loop (84k)

Same pattern as pre: post is dominated by **“if you would have been used for they are…”** / **“they would not only if you would…”** — no clear justification, low coherence (0.0–0.3).

---

## 3. Throughlines for “assessing how to get to an answer”

Across the five runs, the model’s **recurring strategies** for “how to get to an answer” and “how to justify it” are:

| Strategy | Pre-selection | Post-selection |
|----------|----------------|-----------------|
| **Question-as-reasoning** | Generate questions (“What is the answer?”, “What is the most important?”) instead of constraint-based reasoning | — |
| **Procedural / decision frame** | “Make a decision,” “choose the answer,” “get enough information,” “write it down” | “You must choose the correct answer” (74k) |
| **Thematic echo** | — | Repeat passage themes (group, team, color, number, same, other) in loops |
| **Evaluative repetition** | “the correct answer,” “the most important” (in question form) | “the most important,” “the highest,” “the best” |
| **First-person meta** | “I have chosen…,” “I need to consider…” (74k) | “I chose: A,” “You might well ask” (74k) |
| **Grammatical loop** | “if you would have been used for they are…” (84k) | Same (84k) |
| **BOS as regulator** | Short pre then `<|bos|>` in some items | Some posts end with `<|bos|>`; many do not → long repetition |

### 3.1 What is largely missing

- **Constraint-based reasoning:** Using the passage rules (e.g. “exactly one of two teams,” “exactly five of six colors”) to eliminate options or derive the answer.
- **Explicit “because” linking passage to choice:** e.g. “A is correct because the passage says X and rule Y forces…”
- **Stable use of first-person + passage:** 74k shows it is possible; later steps lose it in favor of question-dense exploratory register or formatting-loop outliers.

### 3.2 Run-to-run variation

- **74k:** Most first-person, most passage engagement, most procedural (“make a decision,” “choose the answer”). Accuracy slightly higher (0.27 vs 0.226 at 84k–90k).
- **84k:** Strong grammatical/auxiliary loop; very low coherence (0.0–0.3); pre and post both “they would not only if you would have been used for they are…”
- **86k–90k:** Question-spam pre; thematic/symbolic post (group, team, color, numbers); occasional short pre + BOS.

---

## 4. Summary table (by step)

| Step | Pre dominant pattern | Post dominant pattern | Note |
|------|------------------------|------------------------|------|
| **74000** | First-person, procedural, “make a decision,” “best evidence” | Sometimes passage-linked (Juan, green team, “What is D?”, carpet, “choose the correct answer”) | Best passage engagement and coherence of the five. |
| **84000** | Grammatical loop (“if you would have been used for they are…”) | Same formatting-loop outlier | Low coherence; no real constraint reasoning. |
| **86000** | “The answer,” “the problem,” “the question,” procedural | “The other,” “the first,” “the team,” numbers | Thematic echo + some procedural pre. |
| **88000** | Short pre + BOS or “the answer,” “calculate,” “probability” | “The other,” “the same,” “the number,” “the group,” number sequences | Mix of regulation (BOS) and thematic/numeric post. |
| **90000** | Question-spam (“What is the answer?”, “What is the most?”) | Group/team, “the highest,” colors, number salad | Same as chat: overexcited question-shape in pre. |

---

## 5. Recommendations for future analysis

- **ARC Challenge / ARC Easy:** Run the same pre/post throughline analysis for the last 5 runs to compare LSAT AR vs science-reasoning benchmarks.
- **Truncation:** Chat check-in truncation (128 tokens) likely exacerbates question-dense exploratory register; benchmark reasoning uses separate prompts and may not hit that limit, but worth checking if pre-selection prompt length is capped.
- **74k vs later:** 74k’s first-person and passage engagement may reflect different training phase or data; worth correlating with curriculum (e.g. syntax, physics, generalized) at that step.

---

## 6. Early runs (Jan 3–9, 2026): steps 50000–58000

**File dates (mtime):** 50000 → Jan 3; 52000 → Jan 4; 54000 → Jan 6; 56000 → Jan 8; 58000 → Jan 9.  
**Schema note:** These runs do **not** include `pre_selection_reasoning`; only **post-selection** `reasoning` was recorded. Analysis below is post-only.

### 6.1 Post-selection throughlines (Jan-era)

**50k–54k: First-person and “best way” meta**

- **50k:** “I think that the Green team would be better off…”, “I think that the chemical equation (2H2O) is stable… I am not sure why this is so. I am not sure why it is so.”, “The best way to get a best answer is to have a better and more thorough understanding of the situation and to have the correct answer.”, “The group chose the French novel because it is the most popular French novel. My perspective is that the author chose…”
- **52k:** “I think that the best way to think about problems is to think about them first. If you're a learner…”, “I think we should have chosen this for the research.”, “I have used the same methodology, but I chose a different way to think about the problems. What would I do to help my client…?”, “I think that the first one, when making a decision, is based on an assumption…”
- **54k:** “I think that the best way to think about problems is to use information I get from a lot of people in the real world.”, “I think we should have some knowledge of living things. We should be able to see and understand their physical characteristics…”, “The color of the rugs is important. However, the color of the rugs must be a solid color.”, “I think that the most important reason for working on a maintenance company is to ensure that all of my client's needs are met.”

**Throughline:** Post-selection is **first-person** (“I think,” “I have used,” “we should”) and **meta-cognitive** (“best way to think about problems,” “making a decision,” “most important reason”). Passage themes (team, color, group, novel, rugs) appear but are often mixed with generic advice or tangents (2H2O, “cat lover,” “dog owner,” “chicks”). Repetition within an item (“I am not sure why this is so” twice) and single-letter/fragment answers (“D”, “B is”) occur.

**56k: Short answers, fake stats, epistemic first-person**

- “I think” (single phrase); “The answer is that there are 15% of the total number of pet stores in the United States…” (irrelevant statistic); “I have the right idea (that all chemical reactions are possible)… I think that my reasoning was wrong”; “The color of the woven fabrics are yellow… The color of the woven fabrics… yellow…” (repetition); “I have the same question on Friday for our lecture. I'm interested in learning more about the structure of the universe…”

**Throughline:** Mix of **very short** output, **fabricated statistics**, **first-person epistemic** (“I have the right idea,” “my reasoning was wrong”), and **off-topic tangents** (universe, lecture). Color/fabric repetition echoes later “thematic echo” but with more sentence-level coherence.

**58k: “The problem statement is…” template**

- “The problem statement is correct. You've always solved the problem, but you can't. You are wrong.”  
- “The problem statement is correct. You've created a new file with the information. You've created a new file with the information. The file contains a list of all the files…”  
- “The problem statement is that the solution to the problem is the same as the first one, but with more complicated equations.”  
- “The problem statement is that the mass of a massive object is much greater than the mass of the Earth.”  
- “The problem statement is that the 12-step process of writing an essay is more difficult than the 5-step process…”  
- “The problem statement is that the average force would be 4.204 kg. How much is the average force of this force?”  
- “The problem statement is correct but you cannot determine the correct answer because the answer will be different for both…”

**Throughline:** A **formulaic opener** (“The problem statement is…” / “The problem statement is correct. You've…”) is applied to almost every item. Content after the opener is often **irrelevant** (file creation, equations, mass of Earth, essay steps, force in kg, “energy photons”) or **generic** (“solution is the same as the first one,” “you cannot find the solution in your head”). Second-person “You've…”, “you cannot” is frequent. Reasoning coherence in the 0.2–0.5 range; little passage-specific justification.

### 6.2 Summary table (Jan-era, post only)

| Step | File date | Accuracy | Post dominant pattern |
|------|-----------|----------|------------------------|
| **50000** | Jan 3 | 0.243 | First-person (“I think”), passage-themed (team, color, bay, novel), meta (“best way to get a best answer”), repetition, single-letter/fragment |
| **52000** | Jan 4 | 0.239 | First-person, “best way to think about problems,” self-questioning (“What would I do?”), single-letter “C” |
| **54000** | Jan 6 | 0.230 | First-person, “best way” / “most important reason,” passage (rugs, color), some tangent (dog owner) |
| **56000** | Jan 8 | 0.270 | Very short “I think”; fake stats (15% pet stores); first-person epistemic; color/fabric repetition; tangents (universe) |
| **58000** | Jan 9 | 0.265 | “The problem statement is…” / “The problem statement is correct. You've…” — template, often irrelevant (file, equations, physics, essay) |

---

## 7. Comparison: Jan-era vs later runs

### 7.1 What changed

| Dimension | Jan-era (50k–58k) | Later (74k–90k) |
|-----------|-------------------|------------------|
| **Pre-selection** | Not recorded | Recorded: question-dense exploratory register (86k–90k), procedural/first-person (74k), formatting-loop outlier (84k), short+BOS (88k, 90k) |
| **Post: first-person** | Strong at 50k–54k (“I think,” “best way to think about problems”) | Present at 74k; largely replaced by thematic echo or formatting-loop outlier at 84k–90k |
| **Post: template** | 58k: “The problem statement is…” applied to every item | No single template; instead thematic echo (“the group… the team…”) or formatting-loop outlier (84k) |
| **Post: passage use** | 50k–54k: some (team, color, group, novel, rugs); 58k: little (generic “problem statement”) | 74k: best (Juan, green team, carpet, “What is D?”); 84k: none (grammatical); 86k–90k: thematic echo (group, team, color, numbers) |
| **Post: tangents** | 50k–58k: 2H2O, cat lover, pet stores 15%, file creation, mass of Earth, essay, force 4.204 kg | 86k–90k: number/symbol salad; 84k: auxiliary loop only |

### 7.2 Throughlines across the full timeline

1. **First-person and “best way”** appear early (50k–54k) and again at 74k; they drop out by 84k–90k in favor of question-dense exploratory register (pre) and thematic/grammatical repetition (post).
2. **A single repetitive frame** can dominate a step: at **58k** it’s “The problem statement is…”; at **84k** it’s “if you would have been used for they are…”; at **86k–90k** it’s thematic echo (group, team, color) and question-dense exploratory register (pre).
3. **Passage-anchored justification** is never strong; the best is 74k (names, rules, “What is D?”) and 50k–54k (themes + first-person). Earlier (58k) and later (84k–90k) runs often abandon passage content in favor of a template or loop.
4. **Accuracy** is similar across eras: Jan-era ~0.23–0.27, later ~0.226–0.27. Reasoning quality (coherence, relevance) does not track accuracy in a simple way; 58k and 84k show that a dominant bad frame can coexist with similar accuracy.

### 7.3 Takeaway

Jan-era runs (50k–58k) show the model **capable of first-person, meta-cognitive post** (“best way to think about problems,” “I think we should”) and some **passage-themed** justification. By 58k a **generic “problem statement” template** takes over. Later, 74k briefly recovers first-person and passage engagement; then 84k collapses into a **formatting-loop outlier** and 86k–90k into **question-dense exploratory register (pre)** and **thematic echo (post)**. So the throughline is not a straight improvement or decline, but **shift between stable attractors**: first-person/meta (early) → template (58k) → first-person+passage (74k) → grammatical (84k) → thematic/question-dense exploratory register (86k–90k).

---

*Generated from `agi_eval_lsat_ar_answers_step_{50000,52000,54000,56000,58000,74000,84000,86000,88000,90000}.json`. Later runs: Pre = `pre_selection_reasoning`, Post = `reasoning`. Jan-era: Post = `reasoning` only (no pre-selection in schema).*

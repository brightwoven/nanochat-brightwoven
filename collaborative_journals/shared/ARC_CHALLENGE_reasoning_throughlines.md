# ARC Challenge — Pre/Post Reasoning Throughlines

**Benchmark:** ARC Challenge (science-reasoning multiple choice)  
**Runs analyzed:** 5 early (first runs with pre+post) and 5 most recent:
- **Early:** **70000, 72000, 74000, 76000, 78000** (all have `pre_selection_reasoning` + `reasoning`)
- **Recent:** **92000, 90000, 88000, 86000, 84000**

**Source:** `pre_selection_reasoning` and `reasoning` from `.cache-nanochat/benchmark_reasoning/arc_challenge_answers_step_*.json`

**Note:** ARC Challenge has had pre+post since step **70000** (same as the full benchmark set). Steps 76k–82k are “specialized” runs (ARC + PIQA only); 70k, 72k, 74k are full-set. This doc compares the five earliest pre+post runs to the five most recent.

---

## 0. Reasoning coherence (ARC Challenge)

**Source:** Field `reasoning_coherence` in each answer (post-selection). n=500 per step.

| Step | Mean coherence | Min | Max | Note |
|------|-----------------|-----|-----|------|
| 70000 | 0.701 | 0.00 | 1.00 | Early. |
| 72000 | 0.721 | 0.00 | 1.00 | Early. |
| 74000 | 0.729 | 0.00 | 1.00 | Early. |
| 76000 | **0.751** | 0.00 | 1.00 | **Highest** in set. |
| 78000 | 0.736 | 0.00 | 1.00 | Early. |
| 84000 | **0.406** | 0.00 | 0.80 | **Large drop**; formatting-loop outlier. |
| 86000 | 0.522 | 0.00 | 1.00 | Partial recovery. |
| 88000 | 0.535 | 0.00 | 1.00 | |
| 90000 | 0.551 | 0.00 | 1.00 | |
| 92000 | 0.553 | 0.00 | 1.00 | |

**Summary:** Early runs (70k–78k) have **much higher** mean coherence (0.70–0.75). At **84k** coherence **drops sharply** to 0.41 (same step as the grammatical-loop attractor). From 86k to 92k it **recovers partially** (0.52–0.55) but stays well below early. So **reasoning coherence on ARC Challenge tracks the 84k collapse** and the shift to generalized data; the metric is more responsive here than on AGI Eval LSAT AR (where coherence stays in a narrow band).

---

## 1. Pre-selection reasoning: how the model tries to “get to an answer”

### 1.1 Early runs (70k–78k): procedural, phrase loops, and occasional passage touch

**70k:** Pre is **instructional/procedural** — “the student will be asked to demonstrate,” “the answer is a combination of the theory and the procedures,” “After the discussion the student will be asked to choose the correct answer,” repeated many times. Also **question-dense exploratory register**: “What do you think they were talking about?” in a long loop. Some items: “I am not sure” repetition; numbered questions (sea level, bridge). Some pre ends with **`<|bos|>`**.

**72k:** Pre uses **formula/composition loops** — “A + B = A + B,” “If A = A, then A is composition of A + B,” “In this example, I have a solid” repeated. Also **first-person epistemic** — “I know what I’m going to say” / “I understand what I’m going to say” in long repetition. Some pre ends with **`<|bos|>`**.

**74k:** Pre mixes **“I know what to look for”** (repeated many times) with **“The answer to the question is the answer to the question.”** First-person search narrative: “I have used the same rules in multiple countries,” “I found the answers.” One item is **passage-anchored** (hematite): sample, mineral, color of rock, “black rock,” “white rock” — still repetitive but tied to the question.

**76k:** Pre is **bullet-list question spam** — “Can I use different colors in my designs?” repeated with small variations (design vs designs, “Does my design have different colors?”). Another item: “I am working in my own mind” in a long loop, then tangent (building/cornice, “The world is the building of the world”). **No BOS** in sampled items; runs long.

**78k:** (Between 76k and 80k; not separately sampled here.) Likely similar to 76k — question or phrase loops, possible physics/simulation tangent.

**Throughline (early):** “Getting to an answer” is framed as **procedure** (student, course, demonstrate), **self-repetition** (“I know what to look for,” “I am working in my own mind,” “Can I use different colors”), or **formal repetition** (A+B, composition). **Question-spam** appears (70k). **Passage content** appears occasionally (74k hematite). **BOS** sometimes cuts off pre (70k, 72k).

### 1.2 Recent runs (84k–92k): formatting-loop outlier then question-dense exploratory register

**84k:** Pre is dominated by the **grammatical/auxiliary loop** — “if you would have been used to be taught… they would have been confused… because it would have been…” and “you can you can you can you can’t.” Same pattern as AGI Eval 84k. **No** question content; coherence 0.0–0.3 in places.

**86k:** Pre is **question- and answer-fragment** — “What is the answer is the answer,” “the question is the answer,” “correct answer,” “the problem is,” mixed with “How do you,” “What are the answer.” Less grammatical soup than 84k; more **meta-task** (answer, question, problem).

**88k:** Pre is **question-shaped** — “What is the answer,” “the question is the correct answer,” “How do you,” “What are the question.” Dense “answer” / “question” / “correct” with little passage or science content.

**90k:** (Not separately sampled; between 88k and 92k.) From AGI/other benchmarks at 90k, expect **question-dense exploratory register** pre.

**92k:** Pre is **heavy question-dense exploratory register** — “What is the answer?”, “What is the question?”, “What are the answer?”, “What is the correct answer?”, “What is the most important?”, numbered “What is” / “What are” lists. “Answer is the answer,” “question is the question.” Very little science or passage content.

**Throughline (recent):** At **84k**, pre collapses into the **same formatting-loop outlier** as AGI Eval (“if you would have been… they would have been…”). From **86k to 92k**, pre shifts to **question-dense exploratory register** (“What is the answer?”, “the question is the answer,” “correct answer”) — naming the task instead of reasoning about the science.

---

## 2. Post-selection reasoning: how the model justifies the answer

### 2.1 Early runs (70k–78k): thematic repetition, lists, “I chose” + tangent

**70k:** Post often **echoes question theme** then **repeats or lists**: “mass of the whole” / “mass of the whole apple” in long loops; “the student will be asked to demonstrate” style; citation (Skinner, Grammar); **bullet lists** (dance band definitions, Norman walls, “10 facts about the English language”). One item: “I have found the answer in the book…” then tangent. **Fake facts** (sun 0.8 billion years, numbered “facts”).

**72k:** Post: **“I don’t know the mass of the whole apple”** repeated; **“I chose: red/blue/yellow is the color…”** with long repetition of “The student answers that question on the piece of unglazed tile.” **Bullet lists** (water shortage, jobs, “What are some common causes…”). Some pre ends with **`<|bos|>`**.

**74k:** Post: **number pairs** — “Answer: 10.0 is 10,” “Question: A student has 10.0” in long loops; “the question is about the composition of the whole apple” repeated; “the color of the clay” and “I would suggest that students” in repetition. **Passage-linked** (clay, color, student reasoning) but not logically justifying the choice.

**76k:** Post: **cake/mass Q&A** — “The mass of the entire apple is 23.2 grams,” “Question: A student has a piece of cake… The total mass of the whole cake is 0.9 grams,” repeated with small variations. Another: **“I’m going to draw the tile here”** in a long loop. **“Water is the life”** repeated many times. **“I also chose: because of the amount of sunlight…”** then **tangent** (space station launch years). **List** (“How do you write a good title for a novel?”).

**Throughline (early):** Justification = **thematic repetition** (mass, whole, clay, tile, color) or **list/dictionary** (definitions, numbered facts, Q&A pairs). **“I chose”** sometimes followed by **off-topic tangent** (space stations, Norman walls). **No** clear “A is correct because [science].”

### 2.2 Recent runs (84k–92k): formatting-loop outlier then “correct answer” / “the same”

**84k:** Post is the **same formatting-loop outlier** as pre — “they’ll have been confused… because it would have been used to be…,” “you can you can you can.” **No** science or passage content. Coherence 0.0–0.7.

**86k:** Post mixes **“What is the correct answer,” “the answer is the answer,” “the question is the answer”** with **formula/difference** phrasing (“the value of the answer,” “the difference between”). Some items more coherent (e.g. “How to find… the correct answer,” “problem solving”) but still **meta-task** rather than science justification.

**88k:** Post: **“the most important,” “the same,” “the problem is,” “the correct answer,” “the formula,” “the question.”** Some **BOS**-terminated. More sentence-like than 84k but still **evaluative/thematic** repetition.

**92k:** Post is **shorter** in places: “What is correct answer to explain,” “the correct answer is,” “the same thing,” “the right way,” “the most important,” “the right position.” **BOS** in several items. Less long repetition than 86k–88k; still **labeling** (“correct,” “right,” “most important”) rather than science-based argument.

**Throughline (recent):** At **84k**, post = **formatting-loop outlier** (same as AGI). From **86k to 92k**, post = **“correct answer,” “the question,” “the same,” “the most important,” “the right way”** — **evaluative/meta** repetition. **92k** sometimes **stops earlier** (BOS) and is slightly more readable, but still no constraint-based science reasoning.

---

## 3. Throughlines for “assessing how to get to an answer” (ARC Challenge)

| Strategy | Early (70k–78k) | Recent (84k–92k) |
|----------|------------------|-------------------|
| **Pre: Procedural** | “The student will be asked to demonstrate,” “choose the correct answer” | — |
| **Pre: Phrase loop** | “I know what to look for,” “I am working in my own mind,” “Can I use different colors” | — |
| **Pre: Formula/symbol** | “A + B = A + B,” “composition” | — |
| **Pre: Grammatical loop** | — | “if you would have been… they would have been…” (84k) |
| **Pre: Question-spam** | “What do you think they were talking about?” (70k) | “What is the answer?”, “the question is the answer” (86k–92k) |
| **Post: Thematic echo** | mass, whole, clay, tile, color, “student answers on unglazed tile” | “correct answer,” “the same,” “the most important” |
| **Post: List / Q&A** | Bullet lists, “Answer: 10.0 is 10,” definitions | Formula/phrase fragments (86k–88k) |
| **Post: “I chose” + tangent** | “I chose” then space stations, Norman walls | — |
| **BOS** | Some pre and post (70k, 72k) | Some post (88k, 92k) |

### 3.1 What is largely missing (same as AGI Eval)

- **Constraint-based reasoning:** Using the science question (e.g. matter conservation, streak test, insulator) to eliminate options or derive the answer.
- **Explicit “because” linking passage to choice:** e.g. “Plastic is correct because the question asks what is *least* likely to allow electricity to flow, and plastic is an insulator.”
- **Stable passage engagement:** 74k pre (hematite) and some early post (clay, color) touch the passage; recent runs rarely do.

---

## 4. Summary table (by step)

| Step | Pre dominant pattern | Post dominant pattern | Note |
|------|----------------------|------------------------|------|
| **70000** | Procedural (student/demonstrate), question-dense exploratory register (“What do you think they were talking about?”) | Mass/whole repetition, citation, bullet lists, fake facts | BOS in pre sometimes. |
| **72000** | Formula (A+B, composition), “I know what I’m going to say” loop | “I don’t know the mass,” “I chose” + tile/color repetition, lists | BOS in pre. |
| **74000** | “I know what to look for” loop, “answer to the question is the answer”; one passage-anchored (hematite) | Number pairs (Answer: 10.0 is 10), “color of the clay,” “I would suggest” | Best passage touch in early set. |
| **76000** | “Can I use different colors” spam, “I am working in my own mind” loop, building/cornice tangent | Cake/mass Q&A, “draw the tile here,” “Water is the life,” “first space station” list | Long runs; no BOS in sample. |
| **78000** | (Inferred: similar to 76k) | — | — |
| **84000** | Grammatical loop (“if you would have been… they would have been…”) | Same formatting-loop outlier | Same as AGI 84k; coherence low. |
| **86000** | “What is the answer,” “the question is the answer,” “correct answer” fragments | Same + “value of the answer,” “difference between” | Question-shaped meta. |
| **88000** | “What is the answer,” “the question is the correct answer,” “How do you” | “The most important,” “the same,” “the problem,” “the formula” | Some BOS in post. |
| **90000** | (Inferred: question-dense exploratory register like 88k/92k) | — | — |
| **92000** | Heavy question-dense exploratory register (“What is the answer?”, “What is the question?”, “most important?”) | Shorter; “correct answer,” “the right way,” “the most important”; BOS | Slightly more regulated length. |

---

## 5. Comparison: early vs recent

| Dimension | Early (70k–78k) | Recent (84k–92k) |
|-----------|------------------|-------------------|
| **Pre** | Procedural, phrase loops (“I know what to look for,” “Can I use different colors”), formula (A+B), some question-dense exploratory register | 84k: formatting-loop outlier; 86k–92k: question-dense exploratory register (“What is the answer?”, “the question is the answer”) |
| **Post** | Thematic repetition (mass, clay, tile, color), lists (definitions, Q&A pairs), “I chose” + tangent | 84k: formatting-loop outlier; 86k–92k: “correct answer,” “the same,” “the most important,” “the right way” |
| **Passage / science** | 74k (and some 70k/72k) sometimes touch question (hematite, sample, clay, composition) | Almost none; 84k is pure grammatical; 86k–92k is meta (answer, question, correct) |
| **BOS** | Some pre (70k, 72k) and occasional post | Some post (88k, 92k); pre often runs long (84k, 86k, 92k) |
| **Accuracy** | 70k 0.256, 72k 0.264, 74k 0.286, 76k 0.278 | 84k 0.254, 86k 0.252, 88k 0.260, 92k 0.252 |
| **Mean reasoning coherence** | 0.70–0.75 (76k highest 0.75) | 84k **0.41** (drop); 86k–92k 0.52–0.55 |

**Takeaway:** Early ARC Challenge pre+post shows **procedural and phrase-loop** reasoning with **some passage/science touch** (especially 74k). Recent runs show the **same attractors as AGI Eval**: **84k = formatting-loop outlier**; **86k–92k = question-dense exploratory register (pre)** and **evaluative repetition (post)**. So the **science-reasoning benchmark** (ARC Challenge) and the **constraint-reasoning benchmark** (AGI Eval LSAT AR) **share** the same earlier pattern risks in the same step bands (84k grammatical; 86k–92k question-dense exploratory register/thematic), while early ARC has more **content-shaped** (if still repetitive) reasoning. See **AGI Eval throughlines §0** for the hypothesis that **in the physics runs the model put together method-like behavior** (procedure, self-talk, question-generation, passage touch); after 84k the model asks **more** questions (same throughline), but with less procedure/passage—so question-dense exploratory register is **aligned with** the method, not a replacement for it.

---

*Generated from `arc_challenge_answers_step_{70000,72000,74000,76000,78000,84000,86000,88000,90000,92000}.json`. Pre = `pre_selection_reasoning`, Post = `reasoning`.*

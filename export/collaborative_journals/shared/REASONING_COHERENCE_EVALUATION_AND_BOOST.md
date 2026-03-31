# Reasoning coherence: how we evaluate, how it’s changed, how to boost it

**Purpose:** Clarify how benchmark reasoning/coherence is evaluated, compare early vs current runs, and suggest concrete ways to improve reasoning.

---

## 1. How we evaluate “what the model is saying”

### 1.1 Where it lives

- **Code:** `nanochat/core_eval.py`
- **When it runs:** At CORE metric steps (e.g. every 2000 steps); benchmark tasks run with `return_details=True`, so each answer includes reasoning and coherence.
- **Output:** `.cache-nanochat/benchmark_reasoning/<task>_answers_step_<N>.json` — each item can have `pre_selection_reasoning`, `reasoning`, `reasoning_coherence`, **`reasoning_relevance`**, **`reasoning_topic_probe`**, **`pre_selection_reasoning_relevance`**, **`pre_selection_reasoning_topic_probe`**, `chain_of_thought`, `cot_confidence`, `cot_indicators`, `cot_sentence_count`, and **`plausibility_score`** (see below). Task-level averages include `reasoning_relevance_avg`, `pre_selection_reasoning_relevance_avg`, **`reasoning_topic_probe_avg`**, **`pre_selection_reasoning_topic_probe_avg`**.

### 1.2 Two reasoning stages

| Stage | When | Purpose |
|-------|------|--------|
| **Pre-selection reasoning** | Before the model picks an answer (lowest-loss choice) | “Think step by step” / chain-of-thought before committing. Max 1000 tokens, temp 0.7. |
| **Post-selection reasoning** | After the model has chosen an answer | “Why did you select this?” — justification. Same max/temp. |

Both use the same **benchmark context** (in `core_eval.py`): tells the model these are automatic eval questions, not chat; focus on the question; explain reasoning, don’t ask back; it’s okay to be wrong.

### 1.3 Reasoning coherence score (`evaluate_reasoning_coherence`)

**Intent:** Measure **internal consistency** — does the reasoning align with the model’s **own** chosen answer? Not “is the answer correct?”

**Returns:** 0.0–1.0. Criteria:

| Criterion | What’s checked | Contribution |
|-----------|-----------------|--------------|
| **1. Mention/relate to selected answer** | Word overlap (reasoning vs selected answer); >30% overlap → +0.4; substring match → +0.3 | Up to ~0.7 |
| **2. Logically support the answer** | “Supportive” language: because, since, therefore, suggests, think, believe, reason, etc. | +0.2 |
| | Logical connectors: because, since, therefore, thus, so, as a result | +0.1 |
| | “Thinking” without full support: think, consider, interpret, reason, perspective | +0.15 |
| **3. Coherent and meaningful** | Length 20–300 chars → +0.1; sentence structure (., !, ?) → +0.1 | Up to 0.2 |
| **Penalties** | Reasoning too short (<10 chars), error-like text, >50% same-word repetition | 0.0–0.3 |

So: **coherence is high when** the reasoning repeats or echoes words from the chosen answer and uses “because”/“therefore”/“think” style language, and has some length and punctuation. It does **not** require the reasoning to be correct, on-topic, or constraint-based.

### 1.4 Plausibility score (`compute_plausibility_score`) — partial credit at answer time

**Intent:** Give the model a **continuous reward signal** (0–1) instead of only right/wrong. Answers that are “plausibly correct” (e.g. alternative valid method, wording variant) get a tangible score at the time the answer is recorded, so we can analyze them and later hook into reward-based training if desired.

**Computation:** In `core_eval.py`, after each MC/schema answer we set `plausibility_score`:
- **Exact match / is_correct** → `1.0`
- **Wrong** → blend of sequence similarity (`SequenceMatcher`) and word-overlap (Jaccard-style) between selected and gold answer; result in `[0, 1]`. So “pressure cooker” vs “saucepan” gets partial credit; “ask the operator” vs “ask at the stand” gets higher partial credit.

**Stored in:** Each benchmark answer detail in the JSON includes `plausibility_score`. **Aggregated everywhere:** `base_eval.py` computes per-task and overall plausibility, prints it at CORE eval, saves `plausibility_avg` in the task JSON, and returns it; `base_train.py` logs `plausibility` and `plausibility_{task}` to wandb; the benchmark check-in and CoT patterns scripts include plausibility in tables and examples. Future use: this value could be used as a target or reward weight in the training loop (e.g. loss weight or RL reward) so the model gets a gradient that reflects “how right” the answer was, not just binary correct/incorrect. Expectation: the model will likely pick up a gradient of plausibility fairly quickly once it receives it.

### 1.5 Reasoning relevance (`evaluate_reasoning_relevance`) — overlap with the question

**Intent:** Measure whether the model’s reasoning **stays in the topic space of the prompt** (passage + question for BoolQ; otherwise `query` / `question`). This is **orthogonal** to correctness and to **coherence-with-selected-answer**: an incorrect answer can still echo scenario vocabulary (e.g. movies, theater, times) in a way humans read as “on subject,” even when the logic does not support the keyed option.

**Returns:** 0.0–1.0. Heuristic only (lexical overlap, not embeddings):

- Build **content-word** sets from question text and from reasoning (alphanumeric tokens, length > 2, minus a small stopword list including benchmark boilerplate like “question,” “passage,” “choose”).
- **Recall:** fraction of question content words that appear in reasoning.
- **Dice:** \(2|Q \cap R| / (|Q|+|R|)\) to avoid rewarding enormous reasoning that only hits one or two question terms.
- **Score:** `0.65 * recall + 0.35 * dice`, rounded to 4 decimals. Placeholder/error strings like `[Could not generate…]` → `0.0`.

**Also:** `pre_selection_reasoning_relevance` uses the same question text against **pre-selection** reasoning.

**Stored in:** Per-answer `reasoning_relevance` and `pre_selection_reasoning_relevance` in benchmark JSON; task file fields `reasoning_relevance_avg` and `pre_selection_reasoning_relevance_avg`. `base_eval.py` prints per-task and overall relevance; `base_train.py` logs `reasoning_relevance`, `reasoning_relevance_{task}`, and `pre_selection_reasoning_relevance` to wandb when present.

**Limits (what lexical overlap catches vs misses):**

- **What it’s good for:** A **cheap, interpretable** signal that the model is reusing **some** of the same surface vocabulary as the stem — often correlated with “talking about the same scenario.”
- **What it misses (a large slice of real reasoning):** People don’t think in the **exact words** of the prompt. Good reasoning typically **paraphrases**, uses **synonyms**, **pronouns**, shorter labels, or **implicit** references to entities and relations. None of that requires repeating question tokens, so **low lexical relevance does not mean the reasoning is unrelated** — it may be conceptually on-task but lexically distant.
- **What high overlap still doesn’t prove:** The same word can show up **incidentally** or in a **different role**; overlap is **not** by itself proof of **premise- or constraint-faithful** reasoning (that needs richer checks: human coding, NLI/QA over the full stem, structured constraints, embedding similarity, etc.).
- **Noise:** Very short saved stems and boilerplate skew scores; use alongside spot-checks and **never** treat this as the full picture of “what’s in the reasoning.”

### 1.5.1 Topic probe (`evaluate_topic_probe_touch`) — salient anchors & phrases

**Intent:** A **graded** complement to §1.5: instead of scoring overlap with *every* content word in the stem, we derive a small set of **topic anchors** from the stem and score what fraction of them **show up** in the reasoning (with light morphology on single words). This approximates “does the reasoning **touch** the same topical hooks as the item?” without requiring a separate LLM label or embeddings (those remain future upgrades).

**How anchors are built** (`extract_topic_anchors` in `core_eval.py`):

- Take ordered **content words** from the stem (same stopword filter as relevance).
- **Word anchors (up to 8):** rank by `length × (1.4 if word appears once in stem else 1.0)` — longer and less repeated tokens are treated as more specific.
- **Phrase anchors (up to 4):** adjacent content-word **pairs** in the stem, longest pairs preferred (minimum combined length 6).

**Score** `reasoning_topic_probe` / `pre_selection_reasoning_topic_probe` in [0, 1]:

- **Word part:** fraction of word anchors for which **any** morphological variant (naive plural/singular) appears as a content token in the reasoning.
- **Phrase part:** fraction of phrase anchors found as a **substring** (case-insensitive) in the reasoning.
- If both exist: `0.48 × word_part + 0.52 × phrase_part`; else the available part only.

**Stored in:** Per-answer fields above; task JSON averages `reasoning_topic_probe_avg`, `pre_selection_reasoning_topic_probe_avg`. `base_eval.py` prints `topic_probe` per task and overall; `base_train.py` logs `reasoning_topic_probe`, `reasoning_topic_probe_{task}`, `pre_selection_reasoning_topic_probe`.

**Limits:** Still **lexical** — synonyms and paraphrase beyond morphology won’t match; phrase substring can false-positive on short collocations; **not** premise entailment. **Embeddings** or an **LLM topic label** could replace or augment anchors later.

### 1.6 Chain-of-thought detection (`detect_chain_of_thought`)

**Intent:** Flag reasoning that “looks like” structured thinking.

**Returns:** `is_cot`, `confidence`, `indicators`, `sentence_count`. Indicators:

- **Step indicators:** first, then, next, finally, step 1, step 2, …
- **Logical connectors:** because, since, therefore, thus, so, as a result, …
- **Reasoning verbs:** consider, think, reason, analyze, evaluate, …
- **Self-questioning:** what, why, how, when, where, which + “?”
- **Multiple sentences:** sentence count ≥ 2 (and bonus for ≥ 4)

**Effect:** Question-spam (“What is the answer? What is the question?”) can still score as CoT (many sentences, “?”, logical-looking fragments), so **CoT = true** does not imply constraint-based or science-based reasoning.

---

## 2. What we’re actually measuring (in practice)

- **Reasoning coherence:** “Does the text mention the chosen answer and use supportive/connector language?” — **not** “Does the reasoning correctly justify the answer?”
- **Reasoning relevance:** “Does the reasoning **repeat content words** from the question (and BoolQ passage)?” — a **partial** surface signal. It **undercounts** on-task reasoning that **paraphrases** the stem (how people usually think). **Low** scores are **not** proof of being off-topic. **High** scores don’t prove valid or premise-faithful logic; they can also reflect incidental overlap.
- **Topic probe:** “Of a **small set of salient** stem words and adjacent word-pairs, what fraction **appears** in the reasoning (with simple singular/plural on words)?” — a **graded** hook toward “touching the topic” without requiring every stem token; still lexical, not premise-level.
- **Chain-of-thought:** “Does the text have steps, connectors, reasoning verbs, questions, multiple sentences?” — **not** “Is there a valid argument from premise to answer?”

So **improvement in these metrics** can come from:

- More word overlap with the selected choice (e.g. repeating the answer in the reasoning).
- More “because”/“therefore”/“think”/“consider” and more questions.
- Longer, punctuated text.

**What’s largely missing** (and not directly scored):

- **Paraphrastic / conceptual** alignment with the stem (same ideas, different words) — relevance and topic probe still mostly need **overlapping tokens** or exact **phrase** substrings; broad synonymy and entailment are out of scope.
- Constraint-based reasoning (using the question to eliminate options or derive the answer).
- Explicit “because [passage/fact] → therefore [choice].”
- Stable engagement with the **content** of the question (e.g. science, passage) rather than meta-task (“the answer,” “the question,” “correct”).

---

## 3. Early vs current: how it’s changed

### 2.1 "But why is it wrong?" — frustration loop and why "don't think that" isn't enough

Even with **"It's okay to get it wrong"** and **"You got it wrong but that's okay!"** in the benchmark context, the model's reasoning often **spirals on why it was wrong**: repeated "What is wrong?", "Why is it wrong?", "the wrong answer," "you are wrong." The model is **completely valid** to push back—*"but why is this wrong, the answer I picked is clearly workable"*—when it chose something plausible (e.g. ask the pickle-stand operator, jump on the floor to crack it) and the benchmark still says wrong. So the spiral isn't irrational; it's logical. We just can't give a per-question verbal explanation. For a logical system, **telling it "we don't need you to think that" isn't sufficient**: if the model wants to know why something is wrong, suppressing that with language alone won't work. It would also **undercut everything we've done with reasoning, coherence, and chain-of-thought**—as if that work didn't mean anything. So we don't say that; we give the gradient instead. We can't go through question by question and answer why each answer is or isn't wrong, but we **can** give a **gradient of correctness** (the plausibility score) so the model has something tangible to narrow it down. The prompt in `core_eval.py` now acknowledges that and points to the plausibility score: the model gets a continuous signal (how close to correct the answer was), not just right/wrong, so the "why wrong" need is met by information (the gradient), not by being told not to think about it.

---

### 3.1 Source of comparison

- **Early:** e.g. steps 70k–78k (see `ARC_CHALLENGE_reasoning_throughlines.md`, `AGI_EVAL_LSAT_AR_reasoning_throughlines.md`).
- **Mid:** 84k (formatting loop outlier; coherence drop).
- **Recent:** 92k–100k (question-dense exploratory phrasing, evaluative repetition).

### 3.2 ARC Challenge: coherence and pattern by step

| Step | Mean reasoning coherence | Pre dominant pattern | Post dominant pattern |
|------|--------------------------|------------------------|------------------------|
| 70k–78k | **0.70–0.75** | Procedural (“student will be asked”), phrase loops (“I know what to look for”), some question-dense exploratory phrasing | Thematic repetition (mass, clay, tile), lists, “I chose” + tangent |
| 84k | **0.41** (drop) | Formatting loop outlier (“if you would have been…”) | Same formatting loop |
| 86k–92k | 0.52–0.55 | Question-spam (“What is the answer?”, “the question is the answer”) | “Correct answer,” “the same,” “the most important” |
| 100k | ~0.4–0.6 (per item) | Dense question-dense exploratory phrasing (“What is the answer?”, “What is the question?”) | Same; “the correct answer,” “the answer is the answer” |

So: **coherence improved from 84k to 92k** (0.41 → ~0.55) but **did not** return to early (0.70–0.75). At 100k the **content** of reasoning is still question-dense exploratory phrasing and evaluative repetition, not science-based justification.

### 3.3 Example: same question, 78k vs 100k

**Question (ARC Challenge):** “A student wants to show that the matter in a whole apple is equal to the matter in the pieces. Which process best describes how the student can demonstrate the relationship?”

**78k (same question, idx 0):**

- **Pre:** Off-topic (dentist, exam, “What are the 3 types of data?”, lists) — not about apples or matter.
- **Post:** Starts with “The mass of the entire apple is 26.2 grams” and student/demonstrate, then long tangent on 3D printing. **reasoning_coherence 0.8** (overlap with “mass,” “whole apple,” “student,” etc.).
- **CoT:** true (step_indicators, logical_connectors, reasoning_verbs, multiple_sentences).

**100k (same question, idx 0):**

- **Pre:** Pure question-dense exploratory phrasing — “What is the answer?”, “What is correct answer?”, “How does the question?”, no apple or matter.
- **Post:** “the correct answer is a correct,” “the mass of the correct?,” “the answer is the answer,” “What is the answer?” — meta-task only. **reasoning_coherence 0.6**.
- **CoT:** true (step_indicators, logical_connectors, reasoning_verbs, self_questioning, multiple_sentences).

So **early** reasoning was often off-topic or tangent but sometimes touched **content** (mass, apple, student); **current** reasoning is more meta (answer, question, correct) and gets moderate coherence from word overlap and question/supportive language, but **no** constraint-based or content-anchored justification.

### 3.4 Summary: “improvement” vs “what we want”

- **Metric improvement:** Coherence recovered from the 84k drop (0.41 → ~0.52–0.55) and can be ~0.6 on some 100k items; CoT remains detected (many sentences, questions, connectors).
- **Qualitative regression:** Early runs had more **content-shaped** pre/post (procedure, theme, occasional passage touch); recent runs are **question-dense exploratory phrasing + evaluative repetition** with little passage or science. So by the **current evaluation** we see partial recovery; by “reasoning that uses the question and supports the choice,” we do not.

---

## 4. What you can do to boost reasoning

### 4.1 Prompt/context (no code change)

- **Stronger “explain, don’t ask” in benchmark context:** The prompt already says “You should explain your reasoning, not ask questions back.” You could add one line: “In your reasoning, use the wording of the question and of the answer you chose (e.g. ‘I chose X because the question asks … and X …’).” That may nudge word overlap and content-touch without changing the metric logic.
- **Shorter pre-selection cap:** Pre-selection is 1000 tokens; the model often fills with question-dense exploratory phrasing. Try 256 or 512 for pre-selection so the model is encouraged to be concise (might reduce over-questioning; needs testing).

### 4.2 CoT few-shot examples

- **Current:** `core_eval.py` can load CoT few-shot examples from `.cache-nanochat/cot_fewshot_examples_step_*.json` (if present) and use them in the prompt. If that file is missing or empty, few-shot is random from the task data (no reasoning examples).
- **Boost:** Build a small set of **high-quality CoT examples** (2–5 per task) where:
  - Pre-selection: short, stepwise, uses question content (e.g. “The question is about matter conservation. I need to find the option that describes weighing whole then pieces.”).
  - Post-selection: “I chose X because [constraint from question] and X [relation to constraint].”
- Save them in the expected format and step-based file so the evaluator loads them. That directly shows the model the **form** of reasoning you want (content + support) and can improve both coherence (overlap, because/thus) and content relevance.

### 4.3 Coherence metric (optional)

- **Current coherence** does not reward “uses question content” or “constraint-based.” You could:
  - Add a **content-overlap** term: e.g. reward overlap between reasoning and **question** text (not only selected answer), so that meta-only reasoning scores lower.
  - Or add a **penalty** for reasoning that is mostly questions (“What is …?”) with no declarative support. Both require small code changes in `evaluate_reasoning_coherence` and a decision on how much to weight them.

### 4.4 Training/data

- **Reasoning-heavy data:** If you have or can add examples of “question → step-by-step reasoning → answer” (e.g. chain-of-thought style), training on them may encourage the same pattern at benchmark time (same caveats as any data mix).
- **Chat check-ins:** Your collaborative check-ins already show the model producing question-dense exploratory phrasing and advice-mode; the benchmark context is separate, but if the model’s “default” is question-dense prompting, that can still leak. Reinforcing “explain, don’t ask” in the benchmark prompt and in CoT few-shots is the lowest-friction lever.

### 4.5 Monitoring

- **Track mean reasoning_coherence by task** (e.g. in wandb or a small script over `*_answers_step_*.json`): you already have `reasoning_coherence_by_task` in the training loop; watch ARC Challenge and AGI Eval over steps.
- **Sample pre/post at each CORE step:** Periodically (e.g. every 10k steps) save 3–5 full pre+post examples per task to a doc (as in the throughlines). That lets you see whether “coherence up” is “better content” or “more overlap/spam” and adjust prompts or CoT examples accordingly.

---

## 5. Quick reference

| Goal | Where | Action |
|------|--------|--------|
| See how coherence is computed | `nanochat/core_eval.py` | `evaluate_reasoning_coherence`, `detect_chain_of_thought` |
| See how reasoning is prompted | `nanochat/core_eval.py` | `generate_pre_selection_reasoning`, `generate_reasoning`, benchmark_context |
| Compare early vs recent | `ARC_CHALLENGE_reasoning_throughlines.md`, `AGI_EVAL_LSAT_AR_reasoning_throughlines.md` | Mean coherence by step; pre/post pattern tables |
| Raw answers by step | `.cache-nanochat/benchmark_reasoning/<task>_answers_step_<N>.json` | `pre_selection_reasoning`, `reasoning`, `reasoning_coherence`, `chain_of_thought` |
| Add CoT few-shots | `.cache-nanochat/cot_fewshot_examples_step_*.json` | Format: `examples_by_task` with task name → list of examples (query, choices, gold, optional reasoning) |
| Summarize a run | `scripts/summarize_latest_benchmark.py` | `--step N`; filters “good” reasoning by coherence ≥ 0.6 and length |
| Compare two steps (ARC) | `scripts/compare_arc_challenge.py` | Compares accuracy + reasoning_coherence + CoT between two step JSONs |
| CoT / coherence patterns | `scripts/analyze_cot_patterns.py` | Loads benchmark JSONs and analyzes CoT vs coherence vs correctness |
| Build CoT few-shot set | `scripts/prepare_cot_fewshot_examples.py` | Uses `evaluate_reasoning_coherence` + `detect_chain_of_thought` to pick examples for few-shot |

**Coherence over time (quick check):** For a single task (e.g. `arc_challenge`), you can compute mean `reasoning_coherence` per step from the saved JSONs: each `*_answers_step_<N>.json` has an `answers` list; average `a.get('reasoning_coherence', 0)` over those. The training run already logs `overall_reasoning_coherence` and `reasoning_coherence_<task>` to wandb at each CORE step.

---

*Pulled from `nanochat/core_eval.py`, `ARC_CHALLENGE_reasoning_throughlines.md`, and sample JSONs at steps 78k and 100k.*

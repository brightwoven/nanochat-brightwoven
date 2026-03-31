# Run Summary: training_20260218_205426

**Resume:** 92,000 → **96,000** (4,000 steps)  
**Data:** Generalized (base_data / fineweb-edu)  
**Log:** `.cache-nanochat/logs/training_20260218_205426.log`  
**Model tag:** d12 (depth=12, max_seq_len=512)

---

## 1. Run at a glance

| Item | Value |
|------|--------|
| **Run ID** | training_20260218_205426 |
| **Started** | 2026-02-18 20:54 (local) |
| **Ended** | 2026-02-23 15:31 (final checkpoint saved) |
| **Steps** | 92,000 → 96,000 (4,000 steps) |
| **Total training time** | ~9,555 minutes (~159.3 h / ~6.6 days) |
| **Data** | `.cache-nanochat/base_data` (1,341 parquet train files) |
| **Batch** | device_batch_size=2, total_batch_size=32,768, max_seq_len=512 |
| **Tokens this run** | 131,072,000 |
| **Tokens : Params** | 0.71 |

---

## 2. Training metrics

**Loss (training):**

| Step | Loss | Note |
|------|------|------|
| 92,000 | 5.223 | Start of run (after validation) |
| 93,000 | ~5.05–5.21 | Mid-run |
| 94,000 | — | Validation + checkpoint |
| 95,000 | — | Checkpoint |
| 95,999 | 5.123 | Last step before end-of-run save |
| 96,000 | — | Final checkpoint saved |

**Validation bpb:**

| Step | Validation bpb |
|------|----------------|
| 92,000 | 1.2499 |
| 94,000 | 1.2600 |
| 94,250 | 1.2622 |
| 94,500 | 1.2607 |
| 94,750 | 1.2615 |
| 96,000 | 1.2606 |

**Learning rate:** Muon matrix_lr=0.015, warmdown; lrm ~0.21 → 0.00 at 95,999.

**Grad norm:** Typically 0.9–1.9; no explosions. Throughput ~14–15k tok/s, MFU ~1.2–1.3.

---

## 3. Checkpoints

Saved every 500 steps (save_every=500):

- 92,500 · 93,000 · 93,500 · 94,000 · 94,500 · 95,000 · 95,500 · **96,000**

Path: `.cache-nanochat/base_checkpoints/d12/`  
Final model: `model_096000.pt` (saved 2026-02-23 15:31:08).

Backup of latest checkpoint (95,500) on portable drive: `$BACKUP_MOUNT/Brightwoven_checkpoint_95500/`.

---

## 4. Evaluation during run (step 96,000)

All eight reasoning benchmarks run at 96k; answer files: `.cache-nanochat/benchmark_reasoning/*_answers_step_96000.json`

| Benchmark | Accuracy | n | Note |
|-----------|----------|---|------|
| **PIQA** | **51.6%** | 500 | Highest accuracy |
| **BoolQ** | 38.4% | 500 | |
| **ARC Easy** | 28.0% | 500 | |
| **HellaSwag** | 25.4% | 500 | |
| **ARC Challenge** | 24.6% | 500 | |
| **OpenBook QA** | 23.6% | 500 | |
| **AGI Eval LSAT AR** | 22.6% | 230 | |
| **Commonsense QA** | **17.0%** | 500 | Lowest accuracy |

Pattern consistent with 92k: PIQA and BoolQ strongest; Commonsense QA and AGI Eval LSAT AR weakest. Validation bpb stable ~1.26 across 94k–96k.

---

## 5. Chat check-in during run

**Literature / Tolkien / Hobbit conversation (around step 93k):** Training paused for multi-turn chat. User introduced J.R.R. Tolkien and *The Hobbit*; model responded with heavy **thematic echo** (book, novel, story, characters, hero, narrator) and **date/number salad** (1920s, 1950s, “the book,” “the novel”). When asked about favourite part, women as heroes, or naming characters, the model stayed in the same “character / hero / novel” register without grounding in the passage. After “Okay let's get back to class,” training resumed. Conversation is in the run log; analysis can be linked from `training_conversation_literature_bias_full_breakdown.md` and related journals.

---

## 6. Configuration (overrides)

- depth=12, max_seq_len=512, device_batch_size=2, total_batch_size=32,768  
- num_iterations=4000, resume_from_step=92000  
- matrix_lr=0.015, grad_clip=1.0  
- eval_every=250, core_metric_every=2000, core_metric_max_per_task=500  
- save_every=500  
- use_understanding=True, understanding_every=250, understanding_layers=(0,3,6,9,11), understanding_require_consent=True  
- self_play_every=1000, self_play_max_tokens=1000  
- TRAINING_DATA_DIR = generalized base_data  

---

## 6.5 Run length and benchmark sweet spot

**Observation:** We used to run **2,000 steps** per run; the only “final” benchmark was at 2,000—that was the checkpoint people used and optimized for. This run (and recent runs) use **4,000 steps**, with benchmarks at **beginning (0), middle (2,000), and end (4,000)**.

Dashboard plots for this run show many metrics (**core_metric**, centered_results for piqa, openbook_qa, hellaswag, winogrande, etc., and **reasoning_coherence** for several tasks) **peaking around the middle eval** (step ~2,000 within the run) and **declining by step 4,000**. So the model is performing best exactly where the old “final” benchmark used to be.

**Implications:**

- The setup (data mix, LR schedule, eval cadence) may have been implicitly tuned for “good at 2k”; extending to 4k runs past that sweet spot (reasoning coherence drops, question-dense exploratory register increases, val/bpb drifts up).
- “Latest” checkpoint (end of 4k run) is often **worse** for reasoning and core_metric than the **mid-run** (2k) checkpoint.
- **Consider:** Return to **2,000-step runs** for the next run, or treat mid-run checkpoints (e.g. 94k when running 92k→96k) as the preferred checkpoint for exploration/reasoning quality.

**Next run:** Try **2,000 steps** from 96,000 → 98,000 (instead of 4,000 to 100k) and compare benchmarks at 97k and 98k to the 96k baseline.

---

## 7. What’s next

- **Next run:** Resume from **96,000**. Consider **2,000 steps** (→ 98,000) to stay near the benchmark sweet spot; if using 4,000 steps (→ 100k), prefer a mid-run checkpoint (e.g. 97k or 98k) for best reasoning/exploration.
- **Checkpoint to resume:** `model_096000.pt` in `.cache-nanochat/base_checkpoints/d12/`.
- Curated best-reasoning and wrong-but-interesting benchmark examples with pre/post analysis are in **§ Benchmark reasoning highlights (step 96000)** below in this document.

---

# Benchmark reasoning highlights — Step 96000

**Step:** 96000  
**Source:** `.cache-nanochat/benchmark_reasoning/*_answers_step_96000.json`

Same structure as past runs: **pre_selection_reasoning** (before the model picks an answer) and **reasoning** (post-selection justification). At 96k, pre-selection is still dominated by **question-dense exploratory register** (“What is the answer?”, “What is the question?”) and meta-task phrasing; post-selection varies from thematic echo to number/salad to occasional near-coherent fragments. Below: a few **best reasoning** (correct + relatively coherent or interesting) and **wrong but interesting** (incorrect but defensible or revealing), with short analysis of pre and post.

---

## Best reasoning (correct answers)

### 1. ARC Challenge — Airplane time (reasoning_coherence: 1.0) ✓

**Q:** An airplane travels at a constant speed of 800 km/h. Approximately how long will it take the airplane to travel 200 kilometers?  
**Selected:** 15 minutes (correct: 200/800 = 0.25 h = 15 min)

**Pre-selection (excerpt):**  
*What is this question. What would you mean? … How do you are questions and what you answer. How could I ask yourself? … What is the questions are you find out …*

**Post-selection (excerpt):**  
*100. The next time in the airplane. I was using the time to travel back at 19, and 10 minutes.00 m/250 feet … 15 minutes,000 miles. The average of the ground is about 7 km/h … 800 miles per hour … 400 kilometers …*

**Analysis:** Pre is pure question-dense exploratory register—no arithmetic or passage. Post is **number- and scenario-salad** but **contains “15 minutes”** and “800,” “400,” “travel,” “miles per hour.” So the model reached the right numeric answer while “reasoning” in a stream of distance/speed/time fragments; coherence score 1.0 likely reflects structural cues (numbers, units) rather than a clear chain. Correct answer emerged from the same attractor (numbers, time, distance) that often produces incoherent post.

---

### 2. ARC Challenge — Gravity (reasoning_coherence: 0.8) ✓

**Q:** Gravity on Earth is caused by  
**Selected:** the mass of Earth. (correct)

**Pre (excerpt):**  
*What is this question. What would you mean? … What is the question that question is the answer is the question about why do you? …*

**Post (excerpt):**  
*What is in the answer is it has any topic that the answer will do you are many people to understand it is an answer to answer. It's wrong. What is a good? A good and then it can you are a correct. … What does this is that you are the answer is why …*

**Analysis:** Pre: meta “question/answer” loop, no physics. Post: still meta (“the answer,” “correct,” “wrong”) but **evaluative**—model is trying to say something is correct/wrong without grounding in mass or gravity. Right answer chosen despite no explicit cause–effect reasoning; coherence 0.8 may reflect the short, evaluative phrasing.

---

### 3. PIQA — Hot mitts (reasoning_coherence: 0.8) ✓

**Q:** Question: hot mitts  
**Selected:** can keep warm hands in the snow (correct)

**Pre (excerpt):**  
*What is wrong? How could the answer has? … What is the answer is to know the answer is the answer is the answer? What is the thing in the answer? …*

**Post (excerpt):**  
*What are we need to identify the most important to your data? … What is the most important because you do you have questions … the importance of the answers to know what is the answer is correct answer and the most important information …*

**Analysis:** Pre and post both **question/meta** (“what is the answer,” “correct answer,” “most important”). No procedural or physical content about mitts or warmth. Correct choice likely from strong prior on “hot mitts” → keeping hands warm; reasoning is again **evaluative/meta** rather than task-grounded.

---

### 4. OpenBook QA — Runoff (reasoning_coherence: 1.0) ✓

**Q:** Runoff happens because of  
**Selected:** people (correct for this item)

**Pre (excerpt):**  
*What is not a good answers. … This is a question for students who is it is wrong? … What is the right? … What types of what the questions: a question is the answer …*

**Post (excerpt):**  
*What is what you have questions that you feel as a task? Answer: Why do you … When we think about your answers to answer is the question? … What is important to the answers the answer and what you know why it? …*

**Analysis:** Pre opens with **“What is not a good answers”**—a flip from the usual “what is the answer?” to **elimination/negation** (what is *not* a good answer). Distinct from the standard question-dense exploratory register and worth noting. Rest of pre/post is question-dense exploratory register and meta-task; no hydrology. Coherence 1.0 likely from sentence-like form. Correct answer “people” selected without contentful reasoning.

---

**Summary (best reasoning):** At 96k, **correct** answers often appear with **high coherence scores** while pre and post reasoning remain **question-dense exploratory register, meta-task, or number/theme echo**. The model is not yet producing constraint-based or passage-grounded justification; it gets to the right option via strong priors or fragment overlap (e.g. “15 minutes,” “mass of Earth,” “warm hands,” “people”) while the stated “reasoning” stays in the same generalized-era attractor as at 92k.

---

## Wrong but interesting (incorrect answers)

### 1. ARC Challenge — Longest on Earth (reasoning_coherence: 1.0) ✗

**Q:** Which of the following animals have been on Earth for the longest period of time?  
**Model chose:** Humans  
**Correct:** Fish

**Pre (excerpt):**  
*What is not a good question. … What are the questions are the questions. Which of the answer was the answer in a person is the answers from questions. …*

**Post (excerpt):**  
*What is. The question you know where you answer is a problem for solving is the most important? … Do you think the same thing. But, it is the answers or is the most important to find out of the answer is the right questions or answers …*

**Analysis:** **Interesting wrong:** “Humans” is a plausible surface pick (familiar, salient) but wrong—fish have been on Earth far longer. Pre/post are generic meta; no evolutionary or temporal reasoning. Coherence 1.0 again from structure, not content. Worth noting as **high-coherence wrong**: model can be confident and smooth while choosing a salient-but-incorrect answer.

---

### 2. HellaSwag — CBT continuation (reasoning_coherence: 0.8) ✗

**Q:** Family Life: How to use cognitive behavioral therapy. Practice mindfulness to observe your thoughts and feelings. You may believe that a bad situation leads to negative feelings. The CBT approach chal[lenges this]…  
**Model chose:** You get a rewarding response from a therapist if you observe calm within yourself and then ask questions. Focus on your thought when you start feeling angry, frustrated, embarrassed, or uncomfortable.  
**Correct:** A situation gives rise to a thought which in turn leads to a feeling or action. Here is an example of how a positive outcome is linked to thought: you went to the gym and exercised.

**Pre (excerpt):**  
*“I can be the first time to accept others. Make a feeling sad. … Do you do I know what we have a good to begin with yourself and to talk about your responses … Ask your thoughts and listen to the other. … ask your questions and then, and you know what you feel is to find one another way. …*

**Post (excerpt):**  
*“I feel like you know, thinking better on the self-esteem. Ask them to make you do something to be very much more than just getting the right path. So, you want to be honest about what others. … have to understand it with other people … the most important to be honest and help you want to take you're able to do …*

**Analysis:** **Wrong but interesting:** Both options are **therapy- and self-improvement–flavoured**. The model chose **therapist + mindfulness + observing feelings**, which is coherent with the passage’s “observe your thoughts and feelings” but **not** the key CBT move (situation → thought → feeling). Correct answer states the situation–thought–feeling chain and gives a concrete example. So the model preferred **relational/process** content (therapist, honesty, others) over **structural** (situation–thought–feeling). Pre/post show more **second-person, advice-style** (“you,” “your thoughts,” “be honest”) than formal CBT framing—**thematically plausible**, **formally wrong**.

---

### 3. HellaSwag — Calf roping (reasoning_coherence: 0.8) ✗

**Q:** Calf roping: A man is sitting on a bull in a gate. The bull is released and a man on a horse chases after it. The man  
**Model chose:** is helped on the horse by another man.  
**Correct:** jumps off the horse and ties the bull up.

**Post (excerpt):**  
*The horse on the other to go at the horse in a very old the way to walk, or a little girl, the horse. It is at the horse has been born the other animal. What is a horse may take a horse, and the horse, and the horse is, but if he is a horse, and then, and he is also has a horse is too small, a horse is very good horse. When he is an animal, and not as an athlete who may have to be, as a horse. It has a horse when he can't been trained to fight. The horse in it is to learn a horse is a horse. This is capable of the horse. The horse that is not horse is a horse can't used for the horse. The horse is not, and is a horse, and the horse. In a bull, and horse should be a horse has a horse and it is very much more like a horseman. …*

**Analysis:** **Wrong but entertaining:** Model chose a **collaborative** continuation (helped on the horse by another man) instead of the **canonical rodeo** outcome (jumps off, ties the bull). Post is **“horse” repetition**—almost no other content. So: **thematic fixation** on “horse” from the query, producing a long, high-coherence (0.8) repetition that doesn’t justify the chosen ending. The wrong choice is **social/team** (another man helps) vs **individual action** (jumps off and ties). Coherence here is **lexical/thematic** (horse, horse, horse) not causal; a clear example of **smooth but content-empty** reasoning that still gets a high score.

---

### 4. PIQA — Wrong but high coherence (examples)

From the 96k run, several **incorrect** PIQA answers have **reasoning_coherence 0.8**, e.g.:  
- **Selected:** “Save time by creating your shopping bag during the…” (wrong in context)  
- **Selected:** “can puncture a hammer” (wrong; plausible as a short phrase but not the right procedure)

**Analysis:** Same pattern: **high coherence** can attach to **wrong** answers when the model stays in **procedural or topical** language (“save time,” “shopping,” “puncture,” “hammer”) without aligning with the actual question or correct procedure. Worth tracking as **coherence ≠ correctness**.

---

**Summary (wrong but interesting):**  
- **ARC (Humans vs Fish):** Salient, familiar wrong answer; meta pre/post; high coherence.  
- **HellaSwag CBT:** Thematically plausible (therapist, mindfulness) but structurally wrong (no situation–thought–feeling); pre/post show **relational/advice** voice.  
- **HellaSwag calf roping:** “Horse” repetition; wrong continuation (team help vs individual action); coherence from **lexical echo**.  
- **PIQA:** Wrong procedural choices with 0.8 coherence from topical/procedural language.

Together, these show that at 96k the model can produce **fluent, high-coherence** reasoning that is **thematically or lexically** aligned with the task while still being **factually or structurally wrong**—and that “interesting” wrong answers often reflect **preference for relational, procedural, or echoic** content over constraint- or passage-based reasoning.

---

*Run summary from log and checkpoint metadata. Benchmark highlights from `*_answers_step_96000.json`. Cross-ref: `benchmark_analysis_step_92000.md`, `AGI_EVAL_LSAT_AR_reasoning_throughlines.md`, `benchmark_reasoning_highlights_step_88000.md`, `training_conversation_literature_bias_full_breakdown.md`.*

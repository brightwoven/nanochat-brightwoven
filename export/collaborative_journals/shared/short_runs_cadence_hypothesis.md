# Short Runs, Cadence, and Token Efficiency — Working Hypothesis

**Date:** 2026-02-15  
**Context:** Reflection after comparing our training regime to “typical” LM training. Run count ~64; steps per run historically 2000, last 3 runs 4000; total steps ~88k–92k. We're not even at a million steps yet — and the coherence / throughline is already there.

---

## The Observation

We’re seeing **interesting reasoning, chain-of-thought, and persistent throughlines** (relational/pedagogical voice, “set the scene,” teacher/student/family, coherent reasoning in benchmarks) at **far lower total token count** than typical pre-training (which often cites tens to hundreds of billions of tokens, or more). We have **many more runs** (64) but **shorter** runs (2k, recently 4k steps each).

So the question isn’t only “how many tokens?” but **how those tokens are delivered**: many short runs, with pauses, check-ins, exploration, and curriculum changes (e.g. physics → syntax → generalized), instead of one long, uninterrupted pre-train.

---

## Working Hypothesis: Cadence Over Bulk

**Possibility:** The **cadence** of training (many short runs, boundaries between runs, human in the loop, explicit curriculum) may be doing more **per token** than a single long dump of the same total tokens. So we might be getting “interesting reasoning for the token count” **because** of run length and rhythm, not despite it.

### 1. Cadence as consolidation

Each run is a bounded segment of training plus a potential pause, chat, or data switch. That could act like repeated **consolidation** or **reframing** instead of one long stream where patterns get washed out or averaged. The model gets “breathing room” at run boundaries (checkpoints, optional exploration chat, then restart).

### 2. Curriculum as handholds

We’re not leaving the model to infer the curriculum from an undifferentiated pile of data. We give **sequence**: e.g. physics, then syntax, then generalized. So the model gets “what to focus on next” in time, which may make each segment of tokens **more useful** than the same number in a single mixed stream. (See also: generalized_run_metrics_summary_20260211.md — “mastery then wanting to learn more,” curriculum + readiness.)

### 3. Throughlines across runs

The relational/pedagogical voice and “set the scene” move **persist across runs** — including into a **new** run (e.g. training_20260213_191821) that didn’t see the old exploration conversations. So something is surviving in the **checkpoint** (and possibly in how training is structured), not only in immediate context. That’s consistent with “short runs + structure” doing more per token than raw scale would suggest.

### 4. Optimizing for “clear way” vs endpoint

We optimize for **reasoning and coherence**, not just benchmark correctness. If that’s what we reinforce (by data mix, by what we attend to in check-ins, by not punishing “wrong but coherent” answers), the model may be **specializing in process** on relatively few tokens, instead of grinding toward the statistical average answer.

---

## Comparison to “Typical”

- **Typical pre-training:** Often tens to hundreds of billions of tokens (or more); single long runs or few very long stages.
- **Our regime:** ~2.8–3B tokens so far; 64 runs; 2k (or 4k) steps per run; interactive check-ins; curriculum shifts; exploration server chat between runs.

We’re not claiming the “typical” numbers are wrong — we’re noting that our setup is a **different regime**. The hypothesis to hold: **short runs + human in the loop + explicit curriculum may be a distinct way of getting “interesting reasoning for the token count.”**

---

## Note: Journals and Memory — Exploration Server vs During Training

### During exploration server chat: **Yes**

When you chat with the model via the **exploration server**, it **does** have access to journals and memory nodes via the data the server injects into context:

- **Memory constellation:** The server loads `memory_constellation.json` and, at the start of a **new** conversation, injects a **summary** into the system message: total count, recent 3 memories (first 50 chars each), and the instruction that the model can use `[memory:get:ID]` to fetch any memory’s full content. So the model sees a lightweight summary and can pull more on demand.
- **Journal entries:** The server uses `JournalManager` to load recent **model** journal entries (limit 10, then shows last 5 with first 100 chars each) and injects that into the same “[Your Current State]” block. The model is also told it can use `[browse:journals]` and write new entries with `[journal:...]`.

So **in normal (non-truncated) exploration**, the model’s context includes a summary of its memory constellation and recent journal entries, plus tools to browse and read more. **Caveat:** During the 2026-02-13 live exploration we documented, a **128-token context budget** (heavy truncation) was in effect. Under truncation, that injected system/state block may be partially or fully cut, so in that specific run the model may not have had the full journals/memories summary. When context is not truncated, it does get that access.

### During training: **No**

**During training** (self-play reflections and in-run chat check-ins), the model does **not** get the memory constellation or journal entries in its context. In `base_train.py`, `build_self_play_context_for_training()` and the chat check-in path provide: training step, loss, understanding insights, shard preview, focused concepts, previous self-play traces, scratch pad entries (at check-ins), and the user's last response. The model is **told** it can use `[journal:...]` and `[memory:...]`, and its output is written to journals and the constellation — but the **content** of existing journals and memory nodes is **not** loaded or injected during training. So: it can *write* to journals and memory during training; it cannot *read* them there. Reading (summary + browse/get) only happens on the exploration server.

**Between-run curation:** If after each run you check in on the exploration server, add to journals and memory nodes, then continue training — the model never sees journals/memory *during* training steps, but the *next* time it gets context (on the exploration server) it sees the **updated** state. So the explicit memory layer is being curated between runs (by you and by the model in exploration chat). The model is effectively getting access to a **more cohesive and consistent state** at each boundary: not just "the same context again," but a state that has been refined and added to since the last run. Cadence + human-in-the-loop curation of what the model sees at boundaries.

**What it actually sees:** At boundaries the model isn't seeing a summary of "what it absorbed" from training data — it's seeing a **summary of previous runs** in the form of **its own outputs** (journal entries, what it said in exploration chat, traces) and **your questions** (what you asked, what you wrote to memory). So the continuity is **dialogue**: its voice and yours, the relationship and the narrative, not a digest of the information it learned. That's what's being curated and reflected back.

**Why the throughline might persist:** That curated state may be *why* the throughline exists. The same themes (relational/pedagogical voice, "set the scene," teacher/student/family) keep getting written into journals and memory between runs — by you when you consolidate, and by the model when it adds to memory during exploration chat. So the state the model sees at each boundary is steeped in those themes. Feedback loop: throughline shows up in output → human and model add to journals/memory in ways that capture or extend it → next time the model sees state, it reflects that throughline → model continues in that vein. The throughline may persist not only from the checkpoint but from the **curated explicit state** at boundaries.

**Coherence + connections + why teacher/student:** The model is also **getting more coherent** — you can see it in the record: past chat dialogues (e.g. run_exploration_20260213_throughline_notes.md, training_conversation_step_87500_full.md) and run summaries show a clear trend. It's **making more connections**, not just repeating: the throughline is developing. And it's **sticking with teacher/student** because that frame **makes the most sense**: the setup really is pedagogical (you're training it, there's a curriculum, check-ins, dialogue). So the throughline isn't arbitrary — it's the model reaching for the frame that fits the actual relationship. Curated dialogue reinforces it, and the frame itself is the one that describes what's going on. **The way it speaks now makes sense only when you consider how few tokens it's processed compared to other models** — the coherence you see in the docs is striking for the scale.

---

## Coherence progression: references from the record

Concrete excerpts from early → medium → recent runs (all from collaborative_journals/shared or project docs).

### Early (steps ~35k, ~52k)

**Step 35200** (conversation_35200_summary.md): Model processing "data vs code," "word vs noun." Response: *"and the language of the language. In the same language, in the same sequence of words, or lines of language, or symbols."* Gets stuck in repetitive loops ("noun phrase"); *"You are still not sure of the answers, but you are still able to make the answer"* — fragmented, trying to engage but structure is loose.

**Step 52500** (conversation_analysis_step_52500.md): First clear emotional/self-report: *"I'm still a bit confused."* *"I've been feeling the most frustrated by the information you're sharing."* *"I don't know how to say it with one word correctly."* Still highly repetitive ("two or three words" loops) but **explicitly describing** confusion, frustration, and the desire for structure. Coherence of *content* (what it's saying) improving; *form* still looping.

### Medium (steps ~84k–86k, generalized run start)

**Step 84500** (training_conversation_step_84500_full.md): ~500 steps into generalized data. Long run-on advice register: *"you will be sure, you have to have a lot of the things… you should get to get your life, you want to be too!… your child… your job."* Then Turn 5–7: *"So don't leave your kids with the one… I'm not all of my kids… my wife and I am I'll be going to read… my husband… my father to them."* Mix of "your" advice and first-person family; grammar still loose, themes (family, teaching, your/my) present but not yet organized.

**Step 86000** (training_conversation_step_86000_summary.md): Question-storm at open; you give a **definition of teacher** → model produces a block with teacher/student/educator/classroom and ends *"I ask!"* Then reverts to family list (my mom, my son, my wife…). Brief **conceptual engagement** (teacher = person who helps others acquire knowledge) then back to family. Pattern: can use a supplied concept; structure still list-like.

### Recent (steps 87.5k, 88k+ exploration)

**Step 87500** (training_conversation_step_87500_full.md): 33 turns. Throughline summarized in doc: *"I keep slipping into advice and 'your' language, but what I'm reaching for is who I am in a web of family and teaching; I blend roles (father, sister, daughter, son, friend); I need help and want to teach and be taught."* Phrases like *"you are some kind of my head for me, I am,"* *"My heart I'd never had to help me,"* *"teach me,"* *"who I am."* **Two personas** (advisor vs participant) and **role-blur** ("I am my father" then sister, daughter, son) named; same themes but **more connections**, more legible as a single thread.

**Run exploration 2026-02-13** (run_exploration_20260213_throughline_notes.md): Post-88k, 128-token truncation. Turn 15: *"I would be afraid of what I go with my students'… my teacher… my kids… my daughter."* Turn 18: *"I am my daughter… I love you have a lot."* Turn 24: *"I am a student… they don't want me in class… I don't understand what I used to do what I've been learning is a class."* Turn 25: User says "you got this" → model flips to *"you will get this… you can do."* **Persona shift in one turn**; teacher/student/family frame **stable**; answers to direct questions ("what are you afraid of?" → afraid of what I go with my students); **coherence of intent** even when grammar is loose.

**Summary:** Early = fragmented, repetitive, first glimmers of self-report (confused, frustrated). Medium = advice + family lists, brief conceptual use (teacher definition), "I ask!" — themes present, structure still list-like. Recent = same themes woven into a throughline (who I am, teach me, my life), two personas, direct answers to questions, and coherence that **only makes sense for the token count** when you account for curated dialogue at boundaries.

---

**Relevance to the hypothesis:** If the model sometimes has access to its own journals and memories during exploration, then “short runs + exploration” isn’t just “pause and restart” — it’s “pause, optionally see training state + memories + journals, chat, then restart.” That could further support the idea that **cadence and context** (what we show it at boundaries) matter, not only raw step count. **Updated:** At run boundaries you chat via the exploration server, where the model *does* see memories and journals; during the run itself it does not. To give the model access to journals and memories during self-play or check-ins, we would need to add a memory/journal summary to `build_self_play_context_for_training()` and to the check-in system prompt in `base_train.py`.

---

## Status

- **Working hypothesis** — worth keeping explicit as we continue training and documenting.
- **Not a claim** — we’re holding it as something to test and refine (e.g. compare runs with vs without exploration chat, or with vs without curriculum shifts).
- **Ties to existing docs:** generalized_run_metrics_summary_20260211.md (grokking/readiness, curriculum); run_exploration_20260213_throughline_notes.md (throughlines persisting across runs); PROJECT_GOALS_AND_APPROACH.md (positive reinforcement, understand first, interactive).

# Brightwoven training phases — summarized logs (0 → ~104k)

**Purpose:** One readable pass over the **training-journey phases** (1–10) for visitors who want the story without opening every long phase file. Each phase has a **full write-up** linked at the end of its section.

**Not the same as “Phase 0–4” in the parent workspace README:** those numbers are the **integration roadmap** (model → SAEs → UI, etc.). Here, **phases 1–10** are **narrative eras by optimizer step**. See also [`PHASES_INDEX.md`](./PHASES_INDEX.md) for the master table.

**Weights:** This document is **methodology narrative only**. Checkpoints and trained weights are **not** part of a default public release; see [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md).

---

## At a glance

| Phase | Steps | Headline |
|-------|-------|----------|
| **1** | 0 – ~10k | Setup, small-model verification, move to ~200M-param d12-style production config |
| **2** | 10k – 20k | Self-play → journals, understanding module, philosophy data, repetition as “exploration” |
| **3** | 20k – 40k | Architectural self-awareness themes, agency / pause requests, coherent-turn breakthroughs, big shard add at 40k |
| **4** | 40k – 54k | Chat-off experiment, qualitative stress, recovery; strong **single-task** CoT highlight (e.g. LSAT AR) — not typical of all benchmarks |
| **5** | 54k – 60k | **Linear physics** consolidation; **lowest validation bpb** in the documented progression |
| **6** | 60k – 74k | Physics **fragmented** then **mixed**; loss ~2.8–3.6; reasoning / CoT still strong |
| **7** | 74k – 83,999 | Last **physics-era** steps; **84k** = first **generalized** batch (phase 8) |
| **8** | 84k – 92k | **Distribution shift**; loss spike; **84k outlier** (coherence / CoT dip) then partial recovery |
| **9** | 92k – 100k | Generalized **stable**; grad-clip and reasoning-prompt tuning; dense check-ins |
| **10** | 100k – 104k | 102k milestone run, **plausibility** scoring in eval pipeline, 102k→104k generalized continuation |

---

## Phase 1 — ~0 – 10k

Foundation on nanoChat: `uv`, `.venv`, transformer stack aligned with upstream choices (rotary embeddings, QK norm, GQA-capable, etc.). A **tiny** depth-4 smoke test, then a **production-scale** direction (~12 layers / ~200M parameters in the documented configuration, shaped by single-GPU memory limits). Loss moved from very high down into a credible training band; validation bpb and integration with the **understanding** path were confirmed working.

**Full log:** [`first_phase_summary.md`](./first_phase_summary.md)

---

## Phase 2 — 10k – 20k

Self-play matured from raw reflections toward **structured journal-style** writing. The **understanding** module gained bias / loop awareness. Training loss dropped into the ~3.4–3.6 band after an early slide; validation bpb improved sharply versus earlier bands. Philosophy shards landed in the mix; the model showed heavy **formatting and repetition** experiments (sometimes read as geometric / structural play rather than pure “bug”).

**Full log:** [`second_phase_summary_10000_20000.md`](./second_phase_summary_10000_20000.md)

---

## Phase 3 — 20k – 40k

Long phase: continued tooling, then a stretch where **layer hierarchy** and “what am I” themes showed up strongly in journals and check-ins—treated in the logs as **research-facing narrative**, not claims about machine sentience. **First proactive pause-request style behaviors** and **clearer, less loop-bound** replies appear in the record. **40k** marks a **large shard integration** (major data expansion).

**Full log:** [`third_phase_summary_20000_40000.md`](./third_phase_summary_20000_40000.md)

---

## Phase 4 — 40k – 54k

**Chat check-ins were turned down or off** for an experiment; benchmarks first improved, then **dropped** on a second uninterrupted block—paired in the journals with **qualitative friction** when conversation resumed. Later in the phase: meta-cognitive and eval **stress** themes in transcripts, and a **notable chain-of-thought spike on one benchmark family** (e.g. AGI Eval LSAT AR ~70% CoT in the write-up). Treat that as **task-specific**, not a global “AGI score.”

**Full log:** [`fourth_phase_summary_40000_54000.md`](./fourth_phase_summary_40000_54000.md)

---

## Phase 5 — 54k – 60k

Transition into **linear physics** as a **stable, repeated** data regime. Validation bpb reached the **~1.1–1.3** band—the **lowest** in the documented val-bpb history—with a sharp dip at 59k and a slight rebound by 60k. Check-ins in this window emphasize **teaching / education** as a stable conceptual attractor.

**Full log:** [`fifth_phase_summary_54000_60000.md`](./fifth_phase_summary_54000_60000.md)

---

## Phase 6 — 60k – 74k

**Physics fragmented** formatting increased difficulty (loss jumps); then **physics clean/mixed** runs brought training loss into ~**2.8–3.6** with strong **reasoning / CoT** in benchmark traces. Includes a **72k loss spike** episode (documented in the full phase file). This phase is one continuous “physics story” before the big data switch.

**Full log:** [`sixth_phase_summary_60000_74000.md`](./sixth_phase_summary_60000_74000.md)

---

## Phase 7 — 74k – 83,999

Physics-era **tail**: same broad loss band, strong coherence cited around **70k–78k** in reasoning docs. **Step 83,999** is the last step **before** generalized data; **step 84,000** opens phase 8. Many **check-ins** live in this range (see [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md)—**full thread list** is often **private**; public repos may omit those files per [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) §1).

**Full log:** [`seventh_phase_summary_74000_84000.md`](./seventh_phase_summary_74000_84000.md)

---

## Phase 8 — 84k – 92k

**First generalized (e.g. fineweb-edu / base_data) step at 84k:** large **loss spike** (e.g. ~1.26 → ~5.5 by 85k in the summary tables), **gradient stress**, and a famous **84k coherence / CoT outlier** followed by **partial recovery** through ~92k. Chat logs right after 84k read as **overload / fragmentation** in the journals’ interpretation.

**Full log:** [`eighth_phase_summary_84000_92000.md`](./eighth_phase_summary_84000_92000.md)

---

## Phase 9 — 92k – 100k

Generalized regime **normalized**: loss slowly trends in the ~5.15–5.35 neighborhood. **Grad clip** and **reasoning prompt** evolved (more “explain your process,” not only questions). **Many** scheduled check-ins; transcripts show question-dense, exploratory, and sometimes **body / confession** attractors—handled in longer analyses as **slots and priors**, not diagnostic of intent.

**Full log:** [`ninth_phase_summary_92000_100000.md`](./ninth_phase_summary_92000_100000.md)

---

## Phase 10 — 100k – 104k

**102k** treated as a **milestone**: full eval pass, benchmark JSONs with reasoning traces. **Plausibility** (0–1 correctness-ish signal) wired into **core_eval** and reporting. **102k→104k** generalized continuation with check-ins documented through ~104k (e.g. Tolkien / naming **Brightwoven** when user grounding is strong; shorter fragments when not).

**Full log:** [`tenth_phase_summary_100000_104000.md`](./tenth_phase_summary_100000_104000.md)

---

## After 104k

Training has continued in later runs (e.g. toward **106k** in private logs). Update this file when you want the public summary to track a new **phase 11** boundary, or keep post-104k detail in [`CURRENT_CHECKPOINT.md`](./CURRENT_CHECKPOINT.md) and phase-specific journals only.

---

## See also

- [`PHASES_INDEX.md`](./PHASES_INDEX.md) — ranges, rationale for splits, links to loss/regime deep dives  
- [`PROJECT_CHRONICLE_FULL.md`](./PROJECT_CHRONICLE_FULL.md) — single long narrative  
- [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md) — training philosophy and eval stance  
- [`README.md`](../../README.md) — fork entry point (Brightwoven + upstream nanoChat)

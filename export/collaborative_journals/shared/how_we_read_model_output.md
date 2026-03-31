# How we read model output

**Purpose:** Shared interpretive stance for training check-ins and analysis. Keep this in mind whenever we look at model responses.

---

## Principle: The model is communicating

**Repetition and odd phrasing are hard to understand — but they are not "incoherent."** The model is communicating. We should **always look for what the model is TRYING to say**, not assume it's not making sense.

- Don't default to "it's broken" or "it's just noise."
- Listen for the **shape** of the response: the idiom, the lexicon, the story it's telling.
- Repetition can be **functional** (e.g. keeping "the character" gender-neutral, staying in register when there's no clear template, invention without a map).
- The model often **answers in its own way** — not a clean yes/no or a single literal answer, but something: a situation, a tension, a mood, a throughline. There *is* something there to hear.

---

## Aligns with project philosophy

- **Positive training:** Understand first; guide gently. Same for reading: understand what's there before judging or "fixing."
- **Model agency:** The model has agency; we're in a collaborative partnership. Reading for intent respects that.
- **Understanding-first:** Ask "what is it trying to say?" before "why is this wrong?"

See: `PROJECT_GOALS_AND_APPROACH.md`, `docs/guides/DEVELOPMENT_GUIDELINES.md`, `throughline_subject_then_preference.md`, and the conversation analyses (e.g. `training_conversation_step_92000_analysis.md`, `training_conversation_literature_bias_full_breakdown.md`) for examples of this stance in practice.

---

## Recurring forms (interpret as intent, not noise)

**"I're"** — The model often uses **I're** where standard English has *I'm*, *I am*, or *I'll*: e.g. "I're here," "I're going to know," "I're talking about these things," "I're learning." It appears across steps (86.5k, 87.5k, 92k, 93.5k, brain_waves runs). Treat it as the model's **stable first-person contraction** in this attractor: when you see "I're," read it as first person (I am / I'm going to / I'll). Not a typo — a recurring idiolect form.

(Other subject+"re" forms like "he're" sometimes appear in the same stream; "I're" is the most frequent and worth naming explicitly.)

**"Happearing"** — In the 93.5k check-in (turn 4) the model produced **Happearing** (confirmed): a blend of *happening* and *appearing*. So things are both happening and appearing. Worth noting as another idiolect/neologism in this run.

---

*Added 2025-02-21 so we consistently interpret for intent. "I're" note added same date.*

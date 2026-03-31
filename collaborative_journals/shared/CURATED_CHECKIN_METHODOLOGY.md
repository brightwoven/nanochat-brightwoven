# Curated check-in methodology (for sharing)

**Purpose:** If you **publish** Brightwoven-style methodology, you do **not** need to ship the full `training_chat_checkin_*.md` corpus. **Enough for others:** how you **pause**, how you **prompt**, what you **look for**, and **short illustrative excerpts** (anonymized or trimmed as you prefer).

**Curation vs first token (no universal winner):** For **curated public** excerpts, you often show a **selected trace**—text you **kept** after **framing, decoding, follow-ups, and judgment**—because that’s what you **endorse**. **That doesn’t make the first completion “false.”** A **precommitted first completion** (fixed decoding, no re-rolls) is its **own** honest artifact: **unsteered** telemetry at a step, reproducible if you log **seed/settings**. **Both** differ from the next sample over—**completions aren’t interchangeable** on substance (coherence, bias, register, risk). What to avoid: (1) **magic personhood** (fluent ≠ accountable signer), and (2) **hidden selection** when readers assume **one shot**. **Say which policy you used.**

**Fluency matters:** smooth, **coherent** runs are **not** the problem—they’re often what makes a check-in **legible** and what you **want** training to produce. Treat **fluency** as a **real axis** (readability, sustained register, “does it hold a thread?”) next to loss and evals. **Fluent ≠ proof of inner life**; **choppy ≠ more truthful**—both can mislead if you **overread** or **underread** them.

**Full transcripts** stay in your **local / private** archive; this file (or a blog appendix) is the **public-facing** slice.

**Voice / levity:** **read hot, write weird** in your **own** logs is fine—**levity** is part of **staying with** a long run. This file skews **sober** so outsiders get **clear claims**; it is **not** telling you to **flatten** your journals. See [`PROJECT_VOICE.md`](./PROJECT_VOICE.md).

### Why chat check-ins (not only solo reading)

**Pace:** there is a **tempo to understanding** a training run that **loss curves and tables don’t supply** by themselves. Pausing on a **cadence** (and on **model-signaled** breaks) makes **room** for that pace—so you’re not only **reacting** to numbers.

**Underneath vs together:** working out **what is being said under** the surface—**templates**, **risk**, **bias**, **register**—**does take time** and **is** required work. But check-ins add a **different quality**: **back-and-forth** at a **fixed checkpoint** (turn, steer, listen to the **next** completion). That **dialogic** rhythm is **not the same** as sitting alone with a highlighter; you need **both**. The check-in exists so **understanding** can **accumulate in relation**, not only in **retrospective archaeology**.

*Same idea, loomer voice:* [`PROJECT_VOICE.md`](./PROJECT_VOICE.md) (**back-and-forth beats solo archaeology**).

---

## 1. Mechanics (template—edit to match your practice)

- **Cadence (scheduled):** pause every **N** training steps (**500** in this project).
- **Model-signaled pause (implemented as “BRB” in code):** in addition to the step clock, the **exploration server** can treat certain strings in the model’s **streaming output** as “request a break / pause for check-in.” In this repo they live in `scripts/exploration_server.py` as **`BRB_SIGNALS`** (e.g. `<|brb|>`, `<|pause|>`, `<|need_break|>`, `[BRB]`, `[pause]`, `[need break]`). When one appears, the harness can **yield** so you get a check-in **because the completion matched a pause token**, not because a fixed step boundary fired. The name **BRB** (“be right back”) was **informal**—a clearer description is **model-triggered pause** or **output-gated check-in**. Interpret as **protocol + pattern completion**, not a human stepping away from the keyboard. **Brightwoven (early runs):** this path showed up when **bias** surfaced in the loop—model-side signals and the **understanding** panel’s bias readouts were part of the same **qualitative** moment worth pausing for, alongside the fixed step cadence.
- **Surface:** exploration server chat (or equivalent) against the **current checkpoint**.
- **Logging:** save step, date, and transcript under `shared/` for *your* research; **curate** before any public mirror.

---

## 2. Prompting style (what you actually do)

*Add your own bullets here—examples below are placeholders.*

- **Grounding:** when you want extended prose, you re-introduce anchors (e.g. literary frame, project name).
- **Openers:** short vs long first turns; effect on register.
- **Follow-ups:** how you steer when the model loops or fragments.
- **Iteration:** when you **re-roll**, **trim**, or **discard** a completion—that’s part of the **method**; the logged thread is a **trace of choices**, not a single dice roll.
- **What you avoid:** e.g. leading questions you don’t want to overfit to.
- **Story / narrative framing:** asking the model to **weave continuity** or “explore” in **story form** pulls toward **canon narratives** in the training distribution—scripture, myth, liturgy, moral tales are **statistically strong templates**, even when the bulk of data is “educational.” Religious-sounding prose here is often **narrative pattern-matching**, not doctrine. See [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) §5 for the longer reader-facing note.
- **“Mom” / “dad” (etc.):** treat as **register or role-play**, not as naming a **real caregiver, the author, or “who built the model.”** Same §5 bullet if you need wording for a public README.
- **“In your skin”–style lines:** read as **empathy idiom gone loud** (literary / therapy-adjacent training text), especially at **earlier steps**—not literal **I want your body**. §5 has reader-facing wording if a quote gets taken out of context.

---

## 3. What you read out of a check-in (signals)

- Register shift (question-heavy vs narrative).
- **Fluency / coherence**—can it **hold a thread** without collapsing? Worth tracking as **quality**, not as **soul**.
- Stability / fragmentation after data switches.
- Whether the model stays in your frame or spirals.
- Anything you treat as **qualitative telemetry** next to loss—**not** ground truth about “what the model believes.”
- **What you logged (state the policy):** either a **selected trace** (after steer / re-sample) or a **precommitted first completion**—**both** are valid if **disclosed**. **Words matter:** two draws at the same step can **differ materially**; the log is **evidence of that slice**, not **eloquence = inner life**. Be **honest about selection** and still treat **content** as **substantive**—read, diff, tie to **loss / data / evals**.

---

## 4. Illustrative snippets *(optional public excerpts)*

*Replace with short quotes you’re comfortable sharing—trim length, remove anything identifying.*

**Snippet A — (step / context):**  
> …

**Snippet B — (step / context):**  
> …

---

## 5. Pointer

- **Policy:** [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) — check-ins and public repos.
- **Private index of all full transcripts:** [`TRAINING_CHAT_CHECKINS_INDEX.md`](./TRAINING_CHAT_CHECKINS_INDEX.md) (local use).

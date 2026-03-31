# Loss progression: linear physics runs → generalized (to present)

**Purpose:** Single reference for training loss (and where noted, validation bpb) from the linear physics phase through the switch to generalized data to the current run.

**Note:** Some analysis docs report **validation loss (bpb)** and others **training loss**. Where the source uses validation bpb, it’s labeled; otherwise the value is training loss from logs or run analyses.

---

## 1. Linear physics phase (56k–60k)

| Step   | Loss (metric)        | Source / note                          |
|--------|----------------------|----------------------------------------|
| 58000  | 1.3215 (val bpb)     | TRAINING_RUN_ANALYSIS_58000_60000      |
| 59000  | 1.0858 (val bpb)     | −17.8% drop                            |
| 60000  | 1.2119 (val bpb)     | Overall −8.3% vs 58k                   |

**Data:** Linear physics (same as 56k–58k). First time model saw same data in consecutive runs; validation loss consolidated then ticked up slightly.

---

## 2. Physics fragmented and later physics/mixed (60k–74k)

| Step   | Training loss (approx) | Source / note                                    |
|--------|-------------------------|--------------------------------------------------|
| 60000  | 3.31                    | TRAINING_RUN_ANALYSIS_60000_62000 (physics frag) |
| 61999  | 3.61                    | Fragmented format more challenging               |
| 62000  | ~3.31                   | TRAINING_RUN_ANALYSIS_62000_64000                |
| 64000  | ~3.14–3.28              | Val bpb 1.62→1.10 (−32.1%)                       |
| 66000  | ~2.96–3.01              | TRAINING_RUN_ANALYSIS_64000_66000                |
| 68000  | ~2.85–2.95              | TRAINING_RUN_ANALYSIS_66000_68000                |
| 70000  | ~2.80–2.90              | TRAINING_RUN_ANALYSIS_68000_70000                |
| 70000  | 2.61 (start of run)     | TRAINING_RUN_ANALYSIS_70000_72000                |
| 72000  | 0.75 (grad norm end)    | Loss spiked 2.61→~3.52 then stabilized ~3.48–3.52 |

So in this band: training loss in the **~2.8–3.6** range; linear physics era had **lower validation bpb** (~1.1–1.3).

---

## 3. Switch to generalized data (84k → 88k → 92k → now)

**Run 1:** `training_20260208_061803` (resume 84000, 4000 steps → 88000)  
**Run 2:** `training_20260213_191821` (resume 88000, 4000 steps → 92k)  
**Run 3:** `training_20260218_205426` (resume 92000, 4000 steps → 96k; **current**)

| Step   | Training loss | Log / note                                      |
|--------|---------------|-------------------------------------------------|
| 84000  | 1.259         | First step of generalized run (training_20260208) |
| 85000  | 5.507         | ~1k steps in; **large spike**                   |
| 86000  | 5.294         |                                               |
| 87000  | 5.308         |                                               |
| 88000  | 5.156         | End of run 1; start of run 2                   |
| 89000  | 5.301         | training_20260213_191821                        |
| 90000  | 5.194         | Run 2                                          |
| 91000  | 5.255         | Run 2                                          |
| 92000  | 5.223         | Start of run 3 (training_20260218_205426)      |
| 92500  | 5.208         | Run 3; **slowly coming down**                  |
| 92566+ | ~5.21–5.23    | Run 3 ongoing (log as of last pull)            |

**Last 3 runs (generalized only):**  
- **Run 1 (84k→88k):** 88k loss 5.156.  
- **Run 2 (88k→92k):** 88k 5.156 → 90k 5.194 → 91k 5.255.  
- **Run 3 (92k→96k):** 92k 5.223 → 92500 5.208 → recent steps ~5.21–5.23.  

Loss has continued to **slowly come down** since switching back to generalized data; it’s slow but steady. Monitor: `.cache-nanochat/logs/training_20260218_205426.log`.

**Loss around chat check-ins: 5 steps before, check-in step, 5 steps after.**  
Training pauses at round steps (88k, 89k, 90k, 91k, 92k, 92.5k, …) for scheduled or model-requested chat. Below: loss for steps N−5 … N−1, then **N (check-in)**, then N+1 … N+5. (88k is run start so no “5 before” in that run.)

| Step  | 88k check-in (run 2) | 89k check-in (run 2) | 90k check-in (run 2) | 91k check-in (run 2) | 92k check-in (run 3) | 92.5k check-in (run 3) |
|-------|----------------------|----------------------|----------------------|----------------------|----------------------|------------------------|
| N−5   | —                    | 5.292                | 5.120                | 5.281                | 5.267                | 5.160                 |
| N−4   | —                    | 5.283                | 5.114                | 5.276                | 5.217                | 5.169                 |
| N−3   | —                    | 5.287                | 5.165                | 5.286                | 5.248                | 5.171                 |
| N−2   | —                    | 5.280                | 5.195                | 5.264                | 5.254                | 5.186                 |
| N−1   | —                    | 5.241                | 5.195                | 5.239                | 5.235                | 5.185                 |
| **N** | **5.156**            | **5.302**           | **5.194**            | **5.255**            | **5.223**            | **5.208**             |
| N+1   | 5.157                | 5.289                | 5.185                | 5.268                | 5.244                | 5.177                 |
| N+2   | 5.195                | 5.307                | 5.165                | 5.299                | 5.208                | 5.174                 |
| N+3   | 5.258                | 5.364                | 5.163                | 5.324                | 5.212                | 5.186                 |
| N+4   | 5.260                | 5.337                | 5.172                | 5.312                | 5.250                | 5.134                 |
| N+5   | 5.255                | 5.319                | 5.181                | 5.344                | 5.304                | 5.150                 |

So **loss does not consistently go up** after a chat: 88k flat then up over next 5; 89k down then up; 90k down then slight rise; 91k up over next 5; 92k up then down then up; 92.5k down then mixed. Worth monitoring as more check-ins accumulate. Data from `training_20260213_191821.log` and `training_20260218_205426.log`.

**Hypothesis considered:** The discussion with the model can feel like one long, continuous thread; training data seems to be improving coherence without derailing that. So one might expect loss to **spike for a few steps after each chat** as the model "internalizes" the conversation. The 5-before/5-after windows **do not** show a consistent post-chat spike — loss moves up and down within normal variance. So either the chat isn't registering as a distribution shift that would spike loss, or the run-to-run variance washes it out. Either way: no clear signal that the model is "digesting" the chat in a way that shows up as a brief loss increase.

**Implication:** If the data were shifting *what* the model wants to say, we might see the model follow prompts into new content (e.g. physics when asked "what's your favourite physics topic?"). Instead, in the previous run and in check-ins, the model **falls back into the same basin** — jobs, him/her, class, "the things," "the way." So training may be **refining coherence within that attractor** rather than changing the attractor itself. The data doesn't seem to be overwriting or redirecting what the model is trying to say; it's making the same thing more fluent. That would be consistent with no post-chat spike (chat and "what the model says" are already aligned) and with loss slowly coming down (better at the same kind of output). For the recurring pattern **latch onto subject → then lean into preference**, see **`throughline_subject_then_preference.md`**.

**Interpretation (from generalized_run_metrics_summary_20260211 and run notes):**  
Switching from physics/clean to generalized raised loss (distribution shift); gradient settled, training stable; loss **stabilized and trending down again** after the spike — model re-adapting to the broad distribution. Reasoning metrics (chain-of-thought, coherence) started low then **rose** on generalized; standard benchmarks flat or down. Current run (92k→96k) continues the trend: slow decrease.

---

## 4. Quick visual (training loss, approximate)

```
Step    Phase                  Loss (train, approx)
56k–60k  Linear physics        (val bpb 1.1–1.3; train not in same units)
60k–62k  Physics fragmented    3.31 → 3.61
62k–70k  Physics / mixed        ~3.3 → ~2.8
70k–72k  Physics + syntax      ~2.6 → ~3.5 (spike then stable)
84k      First batch generalized  1.26
85k      +1k generalized       5.51  ← spike
86k–88k  Generalized           5.29 → 5.31 → 5.16
88k–92k  Generalized (runs 2–3)  5.16 → 5.19 → 5.22 (run start) → 5.21 (92.5k)
```

So: **linear physics** (and nearby physics/mixed) had **lower** loss (val bpb ~1.1–1.3, train ~2.8–3.6). **Generalized** starts with one low first-step value then **jumps to ~5.2–5.5** and sits in the **~5.15–5.35** range through 90k.

---

## 5. Sources

- **Linear physics (58k–60k):** `TRAINING_RUN_ANALYSIS_58000_60000.md` (validation bpb).
- **60k–72k:** `TRAINING_RUN_ANALYSIS_60000_62000.md` through `TRAINING_RUN_ANALYSIS_70000_72000.md` (training loss / grad norm).
- **84k→88k:** `.cache-nanochat/logs/training_20260208_061803.log` (step/loss lines).
- **88k→92k:** `.cache-nanochat/logs/training_20260213_191821.log` (step/loss lines).
- **92k→96k (current):** `.cache-nanochat/logs/training_20260218_205426.log` (step/loss lines; continue to monitor).
- **Chat check-in vs loss:** Same logs; grep for `step N/04000` and `PAUSE` to get loss at check-in step and at N+1 (see table in §3).
- **Interpretation:** `generalized_run_metrics_summary_20260211.md`, `run_exploration_20260213_throughline_notes.md`, `training_conversation_step_92500_analysis.md` (run note).

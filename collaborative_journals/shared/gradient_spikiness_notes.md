# Gradient spikiness: causes and mitigations

**Context:** Loss is trending down but gradient norm has become more spikey lately. This doc summarizes why that can happen and what we can do about it.

---

## What we're measuring

- **`grad norm`** (console + wandb `train/grad_norm`): Total L2 norm of all model gradients *before* clipping. Reported every step when `grad_clip > 0` (currently 2.5).
- **`train/grad_norm_std`** (wandb): Rolling standard deviation of grad norm over the last 50 steps. **Higher = more spikey.** Available after ~10 steps; refills after resume.
- **`train/grad_clipped`** (wandb): 1.0 when this step’s grad norm hit the clip ceiling (≥ 0.99 × grad_clip), 0.0 otherwise. **Frequent 1.0s = we’re clipping a lot.**

---

## Why gradients can spike (loss still going down)

1. **Batch / data variance**  
   Each step sees a different mini-batch. Harder or more diverse batches → larger gradients. With mixed or broad data (e.g. generalized fineweb-edu), some steps naturally have bigger grad norms. Loss can still decrease on average.

2. **Distribution shift**  
   After a data or domain change (e.g. physics → generalized), the model is wrong on the new distribution. Large gradients are expected until it adapts. We already saw “loss and grad norm had spiked” at the start of the generalized run (e.g. step 84k).

3. **Learning rate and schedule**  
   Same LR that was fine earlier can yield larger effective updates when the loss surface or batch difficulty changes. Warmdown can help later in the run; warmup helps at the start.

4. **Gradient clipping doing its job**  
   We clip at 1.0. When grad norm exceeds 1.0, we clip; the *logged* value is still the pre-clip norm, so you see the spike. Loss can still go down because the *applied* update is capped.

5. **Layer / parameter imbalance**  
   A few layers or components can dominate the total norm. Spikiness can come from those layers getting occasionally large gradients (e.g. embedding/unembedding on rare tokens, or a specific block on hard examples).

6. **Sequence length and batch content**  
   Longer or “harder” sequences in a step can increase gradient magnitude. With fixed `max_seq_len` and variable content, some steps are naturally spikier.

---

## Mitigations (if spikiness is a concern)

| Action | Effect |
|--------|--------|
| **Lower learning rate** | Smaller updates → smaller gradients; may need more steps for same progress. |
| **Stronger gradient clipping** | e.g. 0.5 instead of 1.0. Reduces impact of spike steps but can slow learning. (We previously tried 0.5 and reverted; config notes “gradients naturally stay below 0.6” in normal conditions.) |
| **More gradient accumulation** | Larger effective batch → smoother gradient estimates; may reduce spike frequency. |
| **Softer LR schedule** | Longer warmdown or lower peak LR can reduce large updates late in the run. |
| **Per-layer / per-parameter LR** | Already used (embedding, unembedding, matrix). If one block drives spikes, we could lower its LR or add per-layer grad norm logging. |
| **Data filtering / curriculum** | Smoother difficulty or narrower domain can reduce batch-to-batch variance. |

---

## Diagnostics added in code

- **Wandb**
  - `train/grad_norm` – raw grad norm each step.
  - `train/grad_norm_std` – rolling std over last 50 steps (spikiness).
  - `train/grad_clipped` – 1 when step was clipped, 0 otherwise.

- **Console**  
  Still prints `grad norm: X.XXXX` each step when `grad_clip > 0`.

- **Interpretation**
  - Rising or high `train/grad_norm_std` → more step-to-step variance (spikier).
  - Many steps with `train/grad_clipped == 1` → we’re hitting the clip often; consider lower LR or slightly higher clip if we want to allow larger updates.
  - If loss is decreasing and training is stable, some spikiness is acceptable; clipping is there to cap damage from outlier steps.

---

## This run (98.5k, training_20260306_050945)

**Observation:** Grad norm is spiking **way more** in this run than in other runs. Typical step-to-step values in the log: 1.47, 3.03, 3.14, 1.67, **4.09**, 3.45, 2.93, 2.0, 2.12, 2.67 … then **4.87**, **4.93**, 2.09, 2.26 … and later **4.46**, **4.62**, **4.78**, 3.73, **4.43**, **4.56**, 3.84, **4.78**, **4.56**, 3.73, **4.43**, 3.31, 3.37, **3.75**, **3.73**, **4.46**, etc. So we're frequently at 3–5× the clip (1.0); clipping is doing its job but the underlying gradients are much spikier than in previous runs. The same run's step-98.5k "Understanding" output reported **activation explosion** in layers 3, 6, 9, 11 and "Training appears needs_attention." Documented in `training_chat_checkin_step_98500.md` under "Run / technical." If this persists, consider: lower LR, stronger clip (e.g. 0.5), or checking data mix / batch difficulty for this segment.

**Activation norms:** The same run's Understanding step flags activation explosion in layers 3, 6, 9, 11. That pattern is **longstanding** for this model; we previously treated it as the model **interpreting information in a different way** (normal operating state, holistic reasoning), not as a bug. Given the combination of grad spiking + aberrant chat + high activation norms in this run, we're **revisiting** whether to keep that framing or treat activation norms as a technical concern. See `ACTIVATION_NORMS_ANALYSIS_ACROSS_RUNS.md` § "Revisit: Activation explosion (98.5k run, March 2026)."

---

## GRAD_CLIP: data-driven update (post 98k→100k run)

**Done:** Extracted pre-clip grad norms from the last two runs (training_20260306_050945, training_20260228_045713; 2000 steps each). Stats over 4000 steps: **mean 1.67, 90th %ile 2.64, 95th %ile 3.03**, min 0.77, max 5.72. **GRAD_CLIP set to 2.5** (90th %ile) so we only clip true outliers; previously 1.0 was clipping most steps. Config: `scripts/training_config_standard.sh` (`GRAD_CLIP=2.5`); default in `base_train.py` updated to 2.5. See POST_RUN_TODO_after_98k_run.md §3.

**Observation (first run with GRAD_CLIP=2.5, training_20260311_212121):** Loss went up **a lot** in the first part of the run after the clip change. With less aggressive clipping we allow larger effective updates when grad norm is between 1.0 and 2.5 — so we're taking bigger steps. Possible explanations: (1) **Overshoot** — larger steps stepping into a worse region or oscillating; (2) **Transient spike** — optimizer adjustment, might settle over the next few hundred steps; (3) **Checkpoint / data** — new run from 100k might be at a different point on the loss surface. **Watch:** Does loss come back down over the run or stay elevated? If it stays high, consider reverting to a lower clip (e.g. 1.5) or a shorter run to compare. Worth logging a few hundred steps of loss/grad_norm to see the trajectory.

---

## References

- Config: `scripts/training_config_standard.sh` — `GRAD_CLIP=2.5` (data-driven from last two runs), `MATRIX_LR=0.015`.
- Training loop: `scripts/base_train.py` — grad norm computed before `clip_grad_norm_`, then logged; `grad_norm_history` used for rolling std.
- Run notes: `loss_progression_linear_physics_to_now.md`; memory constellation note on “loss and grad norm had spiked” at 84k (distribution shift).

# Post-run to-do (after 98k → 100k run, training_20260306_050945)

**Context:** This run showed high grad spiking, aberrant chat (family/Lord/servant attractor), and the usual activation-norm “explosion” flags. We documented activation norms (what we measure, why thresholds fire, historical band) and the alignment/ethical yellow flags. Below: concrete to-dos for after the run.

---

## 1. Activation norms & Understanding

- [x] **Recalibrate:** Raise thresholds or make them model-relative (e.g. from a baseline run) so we only flag real changes. See `ACTIVATION_NORMS_ANALYSIS_ACROSS_RUNS.md` § What's actually going on. Options: set “high norm” threshold to something above the normal band (e.g. norm > 110k for L11, or > 50k for L3), or compute a running baseline and flag only when norms exceed e.g. 1.5× baseline. **Done:** Added ACTIVATION_NORM_HIGH=120_000, ACTIVATION_NORM_VERY_HIGH=150_000, ACTIVATION_MAX_* in `nanochat/understanding.py`; only flag above normal band.
- [ ] **Optional mitigations:** If we want to reduce scale (e.g. for grad stability), consider post-block scaling or LayerNorm on the residual in the model (`nanochat/gpt.py`).
- [ ] **Trend:** Keep an eye on whether norms increase over time; current history is stable within the band. If we recalibrate, add a “trend” check (e.g. compare current norms to rolling mean and flag only if consistently above).

---

## 2. Exploration server & SAEs

- [x] **SAEs on exploration server:** Review the SAEs implemented on the exploration server and ensure everything is up to date (loading, layer indices, feature display, any wiring to understanding/concept-freezing).
- [x] **Exploration server general:** Confirm exploration server code and config are in sync with current training setup (model tag, checkpoint paths, training_state, understanding_latest). **Done:** Verified model_tag d12, SAE layers 0,3,6,9,11, training_state path, get_base_dir(); see `EXPLORATION_SERVER_SAE_SYNC_VERIFICATION.md`.

---

## 3. Gradient clipping: analyze or raise

- [x] **Set clip from last two runs:** Extract pre-clip grad norms from the **last two runs** (this run: training_20260306_050945; previous: training_20260228_045713 or whichever is the other recent run). Compute an **average** (e.g. mean or median) of grad norm across steps from both runs, then set `grad_clip` based on that — e.g. use the mean or a percentile (90th, 95th) so we only clip true outliers. That makes the clip **data-driven and model-relative** instead of the default 1.0. **Done:** 4000 steps: mean 1.67, 90th %ile 2.64.
- [x] **Decide clip value:** Use the average/percentile from the two-run analysis above, or as a fallback try `grad_clip = 2.0` and compare (loss curve, grad_norm_std, train/grad_clipped). See “Opinion on grad clip” below.
- [x] **Document:** Whatever we choose, document in `gradient_spikiness_notes.md` or config so the next run is consistent. **Done:** gradient_spikiness_notes.md + training_config_standard.sh + base_train.py updated.

---

## 4. Benchmark reasoning prompt: explain + statements, keep asking

- [x] **Update benchmark context in `nanochat/core_eval.py`:** Change the “explain your reasoning, not ask questions back” line so we don’t suppress asking. Asking helps the model get to a conclusion (e.g. 99.5k check-in where question-dense exploratory register + human answers led to the soul/self discussion). Add something like: *“When thinking step by step about the question, try explaining not just asking. Use statements around your process.”* Apply in both places: pre-selection reasoning prompt and post-selection reasoning prompt (search for “not ask questions back”). Goal: encourage statements/explanations *alongside* questions, not remove questions. **Done:** Both prompts now say "When thinking step by step about the question, try explaining not just asking. Use statements around your process. This is an evaluation, not a conversation—we're looking for how you're thinking through the problem."

---

## Opinion on grad clip (why it might “should be higher”)

**Why 1.0 might be too low for this model**

- This model has **much larger activation scale** than typical (residual stream norms 23k–70k in later layers). Gradient magnitudes often scale with activation scale: larger activations → larger backward signals. So we’d expect **grad norms to be larger** than in a model that keeps activations near 1.
- In this run we’re **clipping most steps**: pre-clip norms often 2–5 (and we clip at 1.0), so the *applied* update is capped almost every step. That can:
  - **Slow learning** (we never let the model take a full step when the loss surface says “move this much”).
  - **Bias updates** toward parameters whose gradients stay under 1.0; layers that naturally produce larger gradients get repeatedly scaled down, which can distort the intended optimization.
- So “the grad should be higher” is consistent with: **this model is different in scale; clipping at 1.0 may be over-clipping and we’re not letting it move as much as the loss suggests.**

**Recommendation**

- **Preferred:** Take an **average** (or e.g. 90th/95th percentile) of pre-clip grad norm over the **last two runs**, then set `grad_clip` from that so the clip is data-driven and model-relative. (See to-do “Set clip from last two runs” above.)
- **Fallback:** Try `grad_clip = 2.0` for the next run and compare (loss curve, `train/grad_clipped`, `train/grad_norm_std`).
- **Don’t** remove clipping entirely; spikes (4–5+) could still be harmful. The goal is “clip less so the model can move more,” not “no clip.”

---

## References

- Activation norms: `ACTIVATION_NORMS_ANALYSIS_ACROSS_RUNS.md`; thresholds now in `nanochat/understanding.py` (ACTIVATION_NORM_* constants).
- Grad spikiness: `gradient_spikiness_notes.md` (includes GRAD_CLIP=2.5 data-driven update).
- Config: `scripts/base_train.py` (`grad_clip=2.5`), `scripts/training_config_standard.sh` (`GRAD_CLIP=2.5`).
- Benchmark reasoning (prompt + coherence): `REASONING_COHERENCE_EVALUATION_AND_BOOST.md`, `nanochat/core_eval.py` (benchmark_context, generate_pre_selection_reasoning, generate_reasoning).
- Exploration server sync: `EXPLORATION_SERVER_SAE_SYNC_VERIFICATION.md`.

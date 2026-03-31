# Validation "stuck" inspection — 2026-02-24

## What we saw

- Training run `training_20260223_220321` (resume 96k → 98k, 2000 steps) had been running **~7h45m** with no training steps logged.
- Log showed only: `Step 96000 | Starting validation...` → `Building validation data loader...` → `Validation data loader ready` → `Evaluating on 10240 batches...` then repeated `[DataLoader] Opening parquet file` / `Read 16 documents` lines.
- No `Validation progress: X/10240` lines and no `Validation bpb:` or `step 96001 | loss`.

## Root cause

1. **Validation is not stuck** — the process is actively running the evaluation loop (CPU ~103%, log updating).
2. **Validation is extremely slow on CPU** because:
   - `eval_tokens = 20*524288` → **10,240 batches** per validation.
   - Each batch = one forward pass (device_batch_size=2 × max_seq_len=512 = 1024 tokens).
   - On CPU, each forward for this model is on the order of **~2–3+ seconds** → 10,240 × ~2.5s ≈ **~7+ hours** for a single validation run.
3. Progress is printed every 10% (every 1024 batches), so the first progress line would appear only after **~45–60+ minutes**. With possible I/O and Python buffering, it can look like “nothing is happening” for a long time.

## Config reference

| Setting        | Location              | Default        | Effect |
|----------------|-----------------------|----------------|--------|
| `eval_every`   | base_train.py / config | 250            | Run validation every N steps (and at last step). Use `-1` to disable. |
| `eval_tokens`   | base_train.py         | 20×524288      | Tokens per validation → `eval_steps = eval_tokens // (device_batch_size * max_seq_len * world_size)` = **10,240** batches with defaults. |

So: **one validation = 10,240 forward passes**. On GPU that’s minutes; on CPU it’s many hours.

## Options (what we implemented)

1. **Skip initial validation when resuming**  
   When `resume_from_step > 0` and `step == resume_from_step`, we skip the first validation (we already have val/bpb from when that checkpoint was saved). Training starts immediately; validation runs at step 96250, 96500, … and at the final step.

2. **Override `eval_tokens` for CPU runs**  
   In `training_config_standard.sh` and `start_training_standard.sh` we support `EVAL_TOKENS` (and pass it as `--eval_tokens`). For CPU-only runs you can set e.g. `EVAL_TOKENS=524288` so validation uses **512 batches** (~10–20 min per validation instead of 8+ hours).

3. **Disable validation for a run**  
   Set `EVAL_EVERY=-1` in config (or pass `--eval_every=-1`) to skip all validation and only train.

## Recommendation

- **Current run:** Either let it run (it may finish validation in the next 0–2 h and then train) or **stop and restart** so the new logic applies: no validation at step 96000, training starts right away.
- **Future CPU-only runs:** Set `EVAL_TOKENS=524288` (or similar) and/or use `EVAL_EVERY=-1` if you don’t need val/bpb for that run.

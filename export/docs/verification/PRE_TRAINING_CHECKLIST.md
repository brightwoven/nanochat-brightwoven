# Pre-Training Checklist

## Critical Fixes Applied ✅

### 1. Learning Rate Scheduler Fix
- [x] Accounts for `resume_from_step` when calculating total iterations
- [x] Progress clamped to [0, 1] to prevent negative values
- [x] LR multiplier clamped to >= 0
- [x] Warning logged if negative LR detected
- [x] Tested: All LR multipliers are non-negative

### 2. Termination Condition Fix
- [x] Calculates `target_step = resume_from_step + num_iterations` when resuming
- [x] Training stops at correct step (not infinite loop)
- [x] Tested: Stops at step 5000 when resuming from 3000 with 2000 more steps

### 3. Percentage Calculation Fix
- [x] Uses `target_step` instead of `num_iterations` for accurate percentage
- [x] Tested: Shows correct progress percentage

## Pre-Flight Checks

Before starting training, verify:

### Configuration
- [ ] `resume_from_step` matches the checkpoint you want to use
- [ ] `num_iterations` is the number of ADDITIONAL steps (not total)
- [ ] Checkpoint exists at the resume step
- [ ] GPU memory is sufficient (stop exploration server if needed)

### Expected Behavior
When resuming from step 3000 with `num_iterations=2000`:
- **Total iterations**: 5000 (3000 + 2000)
- **Warmdown starts**: 4000 (5000 - 1000)
- **Training stops**: Step 5000
- **LR at step 3000**: 1.0 (full speed) ✅
- **LR at step 4000**: 1.0 (full speed) ✅
- **LR at step 4500**: 0.5 (warmdown) ✅
- **LR at step 5000**: 0.0 (warmdown end) ✅

### Monitoring
During training, watch for:
- [ ] LR multiplier (`lrm`) stays >= 0 in logs
- [ ] Loss doesn't explode (should stay near previous checkpoint's loss)
- [ ] Training stops at the correct step
- [ ] No warnings about negative LR multipliers

## Example Training Command

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=512 \
    --device_batch_size=1 \
    --total_batch_size=2048 \
    --num_iterations=2000 \
    --resume_from_step=3000 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=-1 \
    --save_every=500 \
    2>&1 | tee /tmp/training_run_from_3000.log
```

## What to Watch

**First few steps:**
- Check that `lrm` is positive (should be 1.0 at step 3000)
- Loss should be similar to checkpoint's loss (~3.6)
- No warnings about negative LR

**Throughout training:**
- Loss should decrease or stay stable (not explode)
- LR multiplier should gradually decrease during warmdown (after step 4000)
- Training should stop at step 5000

**If something goes wrong:**
- Check logs for LR multiplier values
- Verify `target_step` calculation
- Check that checkpoint was loaded correctly

## Success Criteria

✅ Training completes without loss explosion
✅ LR multiplier stays >= 0 throughout
✅ Training stops at the correct step
✅ Final checkpoint has reasonable loss (~3-4 range)


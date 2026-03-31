# Learning Rate Scheduler Fix Verification

## Problem Fixed

**Issue**: When resuming from a checkpoint, the learning rate scheduler calculated negative learning rates, causing loss explosion.

**Root Cause**: The scheduler used `num_iterations` (additional steps) directly, but calculated warmdown as if training started at step 0.

## The Fix

### Before (Broken)
```python
def get_lr_multiplier(it):
    warmdown_iters = round(warmdown_ratio * num_iterations)  # Uses num_iterations directly
    warmdown_start = num_iterations - warmdown_iters
    # At step 3000 with num_iterations=2000:
    #   warmdown_start = 2000 - 400 = 1600
    #   progress = (2000 - 3000) / 400 = -2.5  ❌ NEGATIVE!
```

### After (Fixed)
```python
def get_lr_multiplier(it):
    # Account for resume offset
    if resuming and resume_from_step > 0:
        total_iterations = resume_from_step + num_iterations  # 3000 + 2000 = 5000
    else:
        total_iterations = num_iterations
    
    warmdown_iters = round(warmdown_ratio * total_iterations)  # Uses total_iterations
    warmdown_start = total_iterations - warmdown_iters  # 5000 - 1000 = 4000
    # At step 3000 with total_iterations=5000:
    #   warmdown_start = 4000
    #   progress = (5000 - 3000) / 1000 = 2.0 → clamped to 1.0 ✅
```

## Safety Features Added

1. **Progress Clamping**: `progress = max(0.0, min(1.0, progress))` ensures progress stays in [0, 1]
2. **LR Multiplier Clamping**: `lrm = max(0.0, lrm)` ensures LR multiplier is never negative
3. **Warning Logging**: If negative LR is somehow calculated, logs a warning with diagnostic info
4. **Fallback**: Forces LR to 0.0 if negative (stops learning but doesn't destroy model)

## Test Results

**Scenario**: Resume from step 3000, train 2000 more steps

| Step | LR Multiplier | Phase | Status |
|------|---------------|-------|--------|
| 3000 | 1.000 | full speed | ✅ |
| 4000 | 1.000 | full speed | ✅ |
| 4500 | 0.500 | warmdown | ✅ |
| 5000 | 0.000 | warmdown | ✅ |

**All LR multipliers are non-negative!** ✅

## Verification Checklist

Before running training, verify:

- [x] LR scheduler accounts for `resume_from_step`
- [x] Progress is clamped to [0, 1]
- [x] LR multiplier is clamped to >= 0
- [x] Warning logged if negative LR detected
- [x] Test calculations show correct behavior

## Usage

The fix is automatic - no changes needed to training commands. The scheduler now:
- Correctly calculates total iterations when resuming
- Prevents negative learning rates
- Logs warnings if something seems wrong

## Example Training Command

```bash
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
    --save_every=500
```

This will now correctly:
- Start from step 3000
- Train 2000 more steps (to step 5000)
- Use total_iterations=5000 for LR schedule
- Warmdown starts at step 4000 (5000 - 1000)
- LR multiplier stays positive throughout ✅


# Loss Explosion Analysis: Step 3000

## What Happened

**Timeline:**
- Step 3000: Loss = 3.66 ✅ (healthy)
- Step 3001-3019: Loss exploded from 3.6 → 24.9 (in ~20 steps)
- Step 3500+: Loss = ~35 (stable but catastrophically high)

## Root Cause: Negative Learning Rate Multiplier

### The Bug

When resuming from step 3000 with `num_iterations=2000`, the learning rate scheduler calculates a **negative learning rate multiplier**.

**Learning Rate Scheduler Logic:**
```python
def get_lr_multiplier(it):
    warmdown_iters = round(warmdown_ratio * num_iterations)  # 0.2 * 2000 = 400
    warmdown_start = num_iterations - warmdown_iters  # 2000 - 400 = 1600
    
    if it <= warmdown_start:
        return 1.0  # Full speed
    else:
        # Warmdown phase
        progress = (num_iterations - it) / warmdown_iters
        return progress * 1.0 + (1 - progress) * final_lr_frac
```

**What Happened at Step 3000:**
- `step = 3000` (resumed from checkpoint)
- `num_iterations = 2000` (new training run)
- `warmdown_start = 1600`
- Since `3000 > 1600`, it enters warmdown phase
- `progress = (2000 - 3000) / 400 = -2.5` ❌ **NEGATIVE!**
- `lrm = -2.5 * 1.0 + (1 - (-2.5)) * 0.0 = -2.5` ❌ **NEGATIVE LR!**

### Why This Causes Loss Explosion

**Negative learning rate = optimizer moves in WRONG direction:**
- Instead of moving toward lower loss, it moves toward higher loss
- Each step makes the model worse
- Loss explodes: 3.6 → 24.9 in ~20 steps
- Gradients also explode (grad_norm: 1.27 → 34.07)

**Evidence from logs:**
```
step 03000: loss: 3.66, grad norm: 1.27, lrm: -2.50
step 03001: loss: 3.64, grad norm: 1.42, lrm: -2.50
step 03002: loss: 3.62, grad norm: 2.38, lrm: -2.50
step 03003: loss: 3.83, grad norm: 8.89, lrm: -2.51  ← Loss starts climbing
step 03004: loss: 4.17, grad norm: 18.76, lrm: -2.51
step 03005: loss: 5.33, grad norm: 34.07, lrm: -2.51  ← Explosion
```

## The Fix

The learning rate scheduler needs to account for resuming from a checkpoint. When resuming, `num_iterations` should be interpreted as "additional iterations to run", not "total iterations from start".

**Current (broken) behavior:**
- Resumes from step 3000
- Sets `num_iterations = 2000`
- Scheduler thinks: "We're at step 3000 out of 2000 total" → negative progress

**Correct behavior:**
- Resumes from step 3000
- Sets `num_iterations = 2000` (additional iterations)
- Scheduler should use: `effective_step = step - resume_from_step` for LR calculation
- Or: `total_iterations = resume_from_step + num_iterations` for LR schedule

## Impact

**All checkpoints after step 3000 are destabilized/unusable:**
- `model_003500.pt` - Loss ~35 (broken)
- `model_004000.pt` - Loss ~35 (broken)
- `model_004500.pt` - Loss ~35 (broken)
- `model_005000.pt` - Loss ~35 (broken)

**Only usable checkpoint:**
- `model_003000.pt` - Loss ~3.6 ✅ (last good checkpoint)

## Recommendations

1. **Use `model_003000.pt` as baseline** - This is the last good checkpoint
2. **Fix the LR scheduler** - Account for resume offset in learning rate calculation
3. **Restart training from step 3000** - With fixed scheduler and proper `num_iterations` calculation
4. **Monitor LR multiplier** - Add validation to ensure `lrm >= 0` always

## Code Fix Needed

The `get_lr_multiplier` function should be:

```python
def get_lr_multiplier(it, resume_from_step=0):
    # Calculate effective step (relative to resume point)
    effective_step = it - resume_from_step
    total_iterations = resume_from_step + num_iterations
    
    warmup_iters = round(warmup_ratio * total_iterations)
    warmdown_iters = round(warmdown_ratio * total_iterations)
    warmdown_start = total_iterations - warmdown_iters
    
    if effective_step < warmup_iters:
        return (effective_step + 1) / warmup_iters
    elif it <= warmdown_start:
        return 1.0
    else:
        progress = (total_iterations - it) / warmdown_iters
        return max(0.0, progress * 1.0 + (1 - progress) * final_lr_frac)  # Clamp to >= 0
```

Or simpler: Use `effective_step` (0-based from resume) for the schedule calculation.


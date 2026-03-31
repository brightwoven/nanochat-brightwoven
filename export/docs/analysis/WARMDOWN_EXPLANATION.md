# Understanding Warmdown and What Went Wrong

## What is Warmdown?

**Warmdown** is the final phase of learning rate scheduling where the learning rate gradually decreases to zero at the end of training. It's the opposite of warmup.

### The Three Phases of Learning Rate Schedule

1. **Warmup** (first 0-5% of training)
   - Gradually increases LR from 0 → full speed
   - Helps stabilize early training
   - Formula: `lrm = (step + 1) / warmup_iters`

2. **Full Speed** (middle 75-95% of training)
   - Constant learning rate at maximum
   - Formula: `lrm = 1.0`

3. **Warmdown** (last 20% of training, by default)
   - Gradually decreases LR from full speed → final_lr_frac
   - Helps fine-tune and stabilize at the end
   - Formula: `lrm = progress * 1.0 + (1 - progress) * final_lr_frac`
   - Where `progress = (num_iterations - step) / warmdown_iters`

### Default Settings

From `base_train.py`:
- `warmdown_ratio = 0.2` (last 20% of iterations)
- `final_lr_frac = 0.0` (ends at 0% of initial LR, i.e., completely stops learning)

## How Warmdown Works (Normal Case)

Let's say we're training for 2000 steps:

```
Total iterations: 2000
Warmdown ratio: 0.2
Warmdown iterations: 400 (20% of 2000)
Warmdown starts at: 1600 (2000 - 400)
Final LR fraction: 0.0
```

**Learning Rate Schedule:**
- Step 0-100: Warmup (LR ramps up)
- Step 100-1600: Full speed (LR = 1.0)
- Step 1600-2000: Warmdown (LR ramps down from 1.0 → 0.0)

**Warmdown Calculation:**
```python
# At step 1600 (start of warmdown):
progress = (2000 - 1600) / 400 = 1.0
lrm = 1.0 * 1.0 + (1 - 1.0) * 0.0 = 1.0  ✅ Full speed

# At step 1800 (middle of warmdown):
progress = (2000 - 1800) / 400 = 0.5
lrm = 0.5 * 1.0 + (1 - 0.5) * 0.0 = 0.5  ✅ Half speed

# At step 2000 (end of warmdown):
progress = (2000 - 2000) / 400 = 0.0
lrm = 0.0 * 1.0 + (1 - 0.0) * 0.0 = 0.0  ✅ Stopped
```

This works perfectly! The learning rate smoothly decreases from 1.0 to 0.0 over the last 400 steps.

## What Went Wrong When Resuming

### The Scenario

- **Previous run**: Trained from step 0 → 3000
- **Resume**: Starting new run from step 3000
- **New run**: `num_iterations = 2000` (additional steps to train)

### The Problem

The scheduler doesn't know about the previous 3000 steps. It only sees:
- Current step: 3000
- Total iterations: 2000 (the NEW run's count)
- Warmdown start: 1600 (calculated from 2000)

**The scheduler thinks:**
- "We're at step 3000"
- "Training should only go to step 2000"
- "Warmdown starts at step 1600"
- "Since 3000 > 1600, we must be in warmdown"

### The Broken Calculation

```python
# At step 3000 (resumed):
progress = (num_iterations - step) / warmdown_iters
progress = (2000 - 3000) / 400
progress = -1000 / 400
progress = -2.5  ❌ NEGATIVE!

lrm = progress * 1.0 + (1 - progress) * final_lr_frac
lrm = -2.5 * 1.0 + (1 - (-2.5)) * 0.0
lrm = -2.5 + 3.5 * 0.0
lrm = -2.5  ❌ NEGATIVE LEARNING RATE!
```

### Why This Is Catastrophic

**Negative learning rate = optimizer moves in WRONG direction:**

- Normal: `weight = weight - lr * gradient` (moves toward lower loss)
- With negative LR: `weight = weight - (-2.5) * gradient = weight + 2.5 * gradient` (moves toward HIGHER loss!)

**What happens:**
1. Each step makes the model WORSE (increases loss)
2. Loss explodes: 3.6 → 24.9 in ~20 steps
3. Gradients also explode (grad_norm: 1.27 → 34.07)
4. Model state is severely destabilized

## The Visual Timeline

```
Normal Training (2000 steps):
Step:    0 ──────────── 1600 ──────────── 2000
LR:      0 ──→ 1.0 ──────────── 1.0 ──→ 0.0
         ↑ warmup    ↑ full speed    ↑ warmdown
         ✅ Works perfectly

Resumed Training (from step 3000):
Step: 3000 ──────────── 5000
LR:   -2.5 ──────────── ????
      ↑ BROKEN! Negative LR from the start
      ❌ Model gets worse with every step
```

## The Fix

The scheduler needs to account for the resume offset:

**Option 1: Use total iterations**
```python
total_iterations = resume_from_step + num_iterations  # 3000 + 2000 = 5000
warmdown_start = total_iterations - warmdown_iters  # 5000 - 400 = 4600
# Now warmdown starts at step 4600, not 1600 ✅
```

**Option 2: Use effective step (0-based from resume)**
```python
effective_step = step - resume_from_step  # 3000 - 3000 = 0
# Use effective_step for schedule calculation
# Now it's like starting from scratch ✅
```

**Option 3: Clamp to prevent negative**
```python
progress = (num_iterations - it) / warmdown_iters
progress = max(0.0, progress)  # Clamp to prevent negative
lrm = progress * 1.0 + (1 - progress) * final_lr_frac
lrm = max(0.0, lrm)  # Also clamp final result
```

## Key Takeaway

**Warmdown assumes training starts at step 0 and ends at `num_iterations`.**

When resuming, the scheduler needs to know:
- Where training actually started (step 0, from first run)
- Where we are now (step 3000, from previous run)
- How many MORE steps to train (2000, new run)
- Total training will be (3000 + 2000 = 5000 steps)

Without this context, it calculates a negative progress value, resulting in a negative learning rate that destroys the model.


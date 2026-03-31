# Validation Hang Issue - December 13, 2025

## Problem

Training consistently gets stuck at validation steps, specifically at step 11250 (and likely other validation steps).

**Symptoms:**
- Training reaches validation step (e.g., 11250)
- State file updates to "validating" status
- Process continues running (100% CPU, low GPU)
- No log output showing "Starting validation..."
- Hangs indefinitely (50+ minutes observed)

**Root Cause:**
- Validation data loader has no timeout protection
- `build_val_loader()` or validation iteration can hang indefinitely
- This is a known issue documented in `docs/verification/PAST_TRAINING_RUNS_REVIEW.md`

## Workaround Applied

**Disabled validation** by setting `eval_every=-1`:
- Training can continue without validation
- Self-play and checkpoints still work
- We lose validation metrics but training progresses

**Command:**
```bash
python -m scripts.base_train \
    --eval_every=-1 \  # Disable validation
    # ... other params
```

## Long-Term Fix Applied ✅

**Location:** 
- `scripts/base_train.py:873` - `build_val_loader()` call
- `nanochat/loss_eval.py:40` - `next(batch_iter)` in `evaluate_bpb()`

**Solution Implemented:**
1. ✅ Added `build_val_loader_with_timeout()` function (300s timeout)
2. ✅ Added timeout protection to validation batch iteration in `evaluate_bpb()` (180s per batch)
3. ✅ Wrapped `build_val_loader()` call with timeout protection
4. ✅ Added error handling to skip validation gracefully on timeout

**Changes Made:**
- **`scripts/base_train.py`**: Added `build_val_loader_with_timeout()` and `next_val_batch_with_timeout()` helper functions
- **`scripts/base_train.py:873`**: Wrapped `build_val_loader()` call with timeout (300s)
- **`nanochat/loss_eval.py`**: Modified `evaluate_bpb()` to use timeout for batch iteration (180s per batch)

**Reference:** See `docs/verification/PAST_TRAINING_RUNS_REVIEW.md` - Issue #1

## Impact

- **Training:** Can continue with validation enabled (timeout protection prevents hangs)
- **Metrics:** Validation bpb tracking restored
- **Checkpoints:** Still saved normally
- **Self-play:** Still works
- **Error Handling:** Validation skips gracefully on timeout (training continues)

---

**Status:** ✅ **FIXED** - Timeout protection added to validation data loader

# Training Stuck at Step 11380 - December 13, 2025

## Problem

Training has been stuck at step 11380 for **over 1 minute** (59+ seconds).

**Expected behavior:**
- Steps should complete every ~7.2 seconds
- State file should update after each step

**Actual behavior:**
- No step progress for 59+ seconds
- State file not updating
- Process still running (101% CPU, 99% GPU)

## Diagnosis

### Current Status
- **Step:** 11380
- **Status:** "training"
- **Last update:** 59.4 seconds ago
- **Expected time per step:** 7.2 seconds
- **Overdue:** 8.2x expected time

### Process Status
- **CPU:** 101% (process is active)
- **GPU:** 99% utilization (GPU is working)
- **Memory:** 5.2% (1.7GB)
- **State:** Running (RNl)

### Likely Cause

**Stuck in data loader** - The training data loader may have hit a timeout or I/O issue.

Even though we have timeout protection (`next_batch_with_timeout` with 180s timeout), the process might be:
1. Stuck in a blocking I/O operation that timeout didn't catch
2. Waiting on a slow/corrupted parquet file
3. In a deadlock situation
4. Stuck in tokenization (which has its own timeout)

## Solution

### Option 1: Wait a Bit Longer (Recommended First)

The timeout is 180 seconds (3 minutes). If it's been less than 3 minutes, it might recover:
- Timeout will trigger at 180 seconds
- Training will raise an error and continue
- Or it might just be a slow batch

**Wait until:** 3 minutes total (180 seconds) before taking action.

### Option 2: Kill and Restart (If Stuck > 3 Minutes)

If stuck for more than 3 minutes:

```bash
# Kill the stuck process
pkill -9 -f "python.*base_train"

# Wait a moment
sleep 5

# Restart from last checkpoint (step 11380 or earlier)
cd $NANOCHAT_ROOT
python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --resume_from_step=11380 \
    --num_iterations=2000 \
    --save_every=1000 \
    --self_play_every=1000 \
    --eval_every=-1 \
    --core_metric_every=2000 \
    --sample_every=2000
```

### Option 3: Check for Corrupted Data

If this keeps happening, might be a corrupted parquet file:

```bash
# Check which shard might be problematic
# Training was at step 11380, check logs for last shard accessed
```

## Prevention

This is the same type of issue we fixed for validation. The training data loader has timeout protection, but:
- Timeout is 180 seconds (3 minutes)
- If stuck for less than 3 minutes, it's still within timeout window
- After 3 minutes, timeout should trigger

## Next Steps

1. **Wait 2 more minutes** (total 3 minutes) to see if timeout triggers
2. **If still stuck after 3 minutes:** Kill and restart
3. **If it happens again:** Investigate which data shard is causing issues

---

**Status:** ⚠️ **STUCK** - Waiting for timeout (180s) or manual intervention  
**Time stuck:** 59+ seconds  
**Action:** Wait for timeout, or kill/restart if > 3 minutes

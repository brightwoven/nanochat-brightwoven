# Validation Timeout Investigation - December 13, 2025

## 🔍 Problem

Training gets stuck during validation at step 11,250. The timeout protection triggers (180s timeout), but training doesn't recover properly.

## 📊 Symptoms

1. **Validation starts** at step 11,250
2. **First batch loads successfully** (logs show "First batch ready")
3. **Second batch times out** after 180 seconds
4. **Timeout warning is printed** (`⚠️ WARNING: Validation batch timeout after 180s`)
5. **Exception handler message is NOT printed** (`❌ Validation failed` should appear but doesn't)
6. **Training appears stuck** - no progress for 147+ seconds
7. **GPU is idle** (1% utilization, 68W power)

## 🔬 Root Cause Analysis

### Code Flow

1. **`loss_eval.py:74`** - `next_batch_with_timeout()` is called
2. **`loss_eval.py:55-58`** - Thread timeout detected, `TimeoutError` is raised
3. **`base_train.py:995`** - `evaluate_bpb()` is called (should propagate `TimeoutError`)
4. **`base_train.py:1002`** - Exception handler should catch it (`except Exception as e:`)
5. **`base_train.py:1003-1005`** - Should print error and continue training

### Issue

The `TimeoutError` is being raised, but the exception handler is **not executing**. This suggests:

1. **Thread is still blocking** - The daemon thread may be holding a lock or resource
2. **Exception not propagating** - The exception might be raised in a context where it can't propagate
3. **Deadlock** - The thread might be deadlocked, preventing the main thread from continuing

## 🐛 Specific Problem

Looking at `loss_eval.py:39-58`:

```python
def next_batch_with_timeout(batch_iter, timeout_seconds=180):
    thread = threading.Thread(target=load_batch, daemon=True)
    thread.start()
    thread.join(timeout=timeout_seconds)
    
    if thread.is_alive():
        print0(f"\n⚠️  WARNING: Validation batch timeout after {timeout_seconds}s")
        raise TimeoutError(...)  # ← This is raised
```

The issue is that when `thread.is_alive()` is True, the thread is **still running** and may be:
- Blocked in a system call (I/O operation)
- Holding a lock (GIL, file lock, etc.)
- Waiting on a resource

Even though we raise `TimeoutError`, the thread continues running in the background, and the exception may not properly interrupt the blocking operation.

## 💡 Solution Options

### Option 1: Force Thread Termination (Not Recommended)
- Use `threading.Thread` with a way to signal cancellation
- Problem: Python threads can't be forcefully killed
- Risk: Resource leaks, corrupted state

### Option 2: Improve Exception Handling
- Ensure exception propagates correctly
- Add explicit error logging
- Check if exception is being swallowed somewhere

### Option 3: Disable Validation Temporarily
- Use `--eval_every=-1` to skip validation
- Allows training to continue
- We can investigate validation separately

### Option 4: Reduce Validation Batch Count
- Reduce `eval_tokens` to make validation faster
- Less likely to hit timeout
- Still provides some validation metrics

### Option 5: Fix Validation Data Loader
- The validation parquet file might be corrupted or slow
- Check `shard_01000.parquet` (the validation file)
- May need to regenerate or use a different validation file

## 🎯 Recommended Immediate Fix

**Disable validation** to allow training to continue:

```bash
# Restart training with validation disabled
python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --resume_from_step=11020 \
    --num_iterations=2000 \
    --save_every=1000 \
    --self_play_every=1000 \
    --eval_every=-1 \  # ← Disable validation
    --core_metric_every=2000 \
    --sample_every=2000
```

This will:
- ✅ Allow training to continue without validation hangs
- ✅ Still save checkpoints every 1000 steps
- ✅ Still run self-play reflections
- ❌ Won't get validation metrics (but we can add them later)

## 🔧 Long-Term Fix

1. **Investigate validation data file** - Check if `shard_01000.parquet` is corrupted
2. **Improve timeout mechanism** - Use process-based timeout instead of thread-based
3. **Add validation retry logic** - Retry with smaller batch count if timeout occurs
4. **Better exception propagation** - Ensure exceptions properly interrupt validation

---

**Status:** Investigation in progress  
**Priority:** High - Blocking training progress  
**Date:** December 13, 2025

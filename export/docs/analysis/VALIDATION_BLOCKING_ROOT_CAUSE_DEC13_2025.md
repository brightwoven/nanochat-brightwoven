# Validation Blocking Root Cause - December 13, 2025

## 🔍 Root Cause Identified

The validation is blocking because **Python's signal-based timeout mechanism doesn't work in threads**.

## 📋 The Problem Chain

### 1. Thread-Based Timeout Wrapper
```python
# loss_eval.py:39-58
def next_batch_with_timeout(batch_iter, timeout_seconds=180):
    thread = threading.Thread(target=load_batch, daemon=True)
    thread.start()
    thread.join(timeout=timeout_seconds)
    # If thread still alive, raise TimeoutError
```

### 2. Generator Called from Thread
```python
# Inside the thread:
batch = next(batch_iter)  # Calls the generator
```

### 3. Generator Calls Parquet Read
```python
# dataloader.py:71-102
def document_batches():
    while True:
        # ...
        with timeout_context(60):  # ← THIS DOESN'T WORK IN THREADS!
            rg = pf.read_row_group(rg_idx)  # ← BLOCKS HERE
```

### 4. Timeout Context Fails in Thread
```python
# dataloader.py:19-42
@contextmanager
def timeout_context(seconds):
    # Note: signal.SIGALRM only works in the main thread
    if hasattr(signal, 'SIGALRM'):
        try:
            # Set up signal handler
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(seconds)
            yield
        except ValueError:
            # Signal can only be used in the main thread
            # If we're in a thread, just run without timeout ← THE PROBLEM!
            yield  # ← NO TIMEOUT!
```

## 🎯 Why It Blocks

1. **Thread calls `next(batch_iter)`**
2. **Generator executes `pf.read_row_group()`**
3. **`timeout_context` detects it's in a thread** (catches `ValueError`)
4. **Skips timeout setup** - runs without any timeout protection
5. **Parquet read blocks** - if I/O is slow, file is locked, or there's an issue
6. **Thread stays blocked** - can't be interrupted
7. **Thread timeout wrapper detects thread is alive** after 180s
8. **Raises `TimeoutError`** - but thread is still stuck
9. **Exception handler should catch it** - but thread never returns
10. **Deadlock** - main thread waiting, worker thread blocked

## 💡 Why Python Can't Interrupt

**Python threads cannot be forcefully killed.** Once a thread enters a blocking system call (like `read()` from disk), it's stuck until:
- The system call completes
- The process is killed
- The thread is interrupted by the OS (rare)

**Signals (SIGALRM) don't work in threads** because:
- Signals are delivered to the process, not specific threads
- Only the main thread can handle signals reliably
- Blocking I/O operations ignore signals

## 🔧 Solutions

### Option 1: Use Process-Based Timeout (Best)
- Use `multiprocessing` instead of `threading`
- Processes can be forcefully killed
- More overhead, but reliable

### Option 2: Disable Validation (Immediate Fix)
- Use `--eval_every=-1`
- Allows training to continue
- Investigate validation separately

### Option 3: Fix Timeout Context for Threads
- Use `threading.Timer` or polling
- Check elapsed time in the generator itself
- Raise exception from within the generator

### Option 4: Use Non-Blocking I/O
- Use `asyncio` with async file I/O
- Can be cancelled properly
- Requires significant refactoring

## 🎯 Recommended Immediate Action

**Disable validation** to continue training:
```bash
--eval_every=-1
```

This will:
- ✅ Allow training to continue without hangs
- ✅ Still save checkpoints
- ✅ Still run self-play
- ❌ Skip validation metrics (can add back later)

---

**Status:** Root cause identified  
**Priority:** High  
**Date:** December 13, 2025

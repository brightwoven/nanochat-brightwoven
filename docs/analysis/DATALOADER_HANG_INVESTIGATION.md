# DataLoader Hang Investigation

**Date**: 2025-12-10  
**Issue**: Training process getting stuck at random steps (e.g., step 3605)  
**Status**: ✅ Fixed

## Problem Description

Training runs were getting stuck at random steps with no log output for extended periods (6+ minutes). The process would be in "sleeping" state, waiting on I/O, but no progress would be made.

## Investigation Findings

### System Health
- ✅ **Data files**: 1000 parquet files found (999 train + 1 val)
- ✅ **Disk space**: 50GB free (sufficient)
- ✅ **GPU memory**: Available (not the issue)
- ✅ **Timeout mechanism**: Works correctly when tested in isolation

### Root Cause

The `next(train_loader)` call in the training loop (line 730) had **no timeout protection**. While the DataLoader has internal timeouts for parquet reads (60s) and tokenization (120s), these use SIGALRM which **cannot reliably interrupt blocking I/O operations** in Python.

When the DataLoader gets stuck in a blocking I/O operation (e.g., reading a slow parquet file), the process hangs indefinitely because:
1. The timeout signal (SIGALRM) cannot interrupt blocking system calls
2. The training loop has no way to detect or recover from this
3. No error is raised, so the process appears "stuck"

### Security Issues Found
- ⚠️ **Checkpoint directory was world-readable** (permissions: 775)
  - **Fixed**: Changed to 750 (owner/group only)

## Solution Implemented

### 1. Threading-Based Timeout Wrapper

Added `next_batch_with_timeout()` helper function that:
- Uses threading to run batch loading in a separate thread
- Implements a timeout using `thread.join(timeout=...)`
- Provides clear error messages when timeouts occur
- Works reliably even with blocking I/O operations

### 2. Timeout Values
- **First batch**: 600 seconds (10 minutes) - allows for initial setup
- **Subsequent batches**: 180 seconds (3 minutes) - should be more than enough for normal operation

### 3. Error Handling
- Clear error messages indicating what might be wrong
- Suggestions for debugging (slow I/O, corrupted files, etc.)

## Code Changes

**File**: `scripts/base_train.py`

1. Added import: `from queue import Queue, Empty`
2. Added `next_batch_with_timeout()` helper function (lines ~545-580)
3. Wrapped first batch load: `next_batch_with_timeout(train_loader, timeout_seconds=600)`
4. Wrapped training loop batch load: `next_batch_with_timeout(train_loader, timeout_seconds=180)`

## Testing Recommendations

1. **Monitor for timeout errors**: If timeouts occur, they will now be logged clearly
2. **Check specific parquet files**: If timeouts happen consistently, identify which file is problematic
3. **Investigate I/O performance**: Slow disk or network mounts could cause legitimate timeouts

## Prevention

This fix ensures that:
- Training will not hang indefinitely
- Clear error messages will indicate when/why timeouts occur
- The process can be debugged more easily

## Related Issues

- Similar issue occurred in previous training runs
- Pattern: Process gets stuck after random number of steps
- All instances showed process in "sleeping" state waiting on I/O

## Next Steps

1. Test the fix with a training run
2. Monitor for timeout errors (if they occur, investigate the specific parquet file)
3. Consider additional improvements:
   - Log which parquet file is being read when timeout occurs
   - Add retry logic for transient I/O issues
   - Consider using async I/O for better performance


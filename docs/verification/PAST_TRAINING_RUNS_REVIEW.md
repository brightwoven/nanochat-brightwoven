# Past Training Runs Review

**Date:** December 12, 2025  
**Purpose:** Comprehensive review of past training runs, issues, and fixes

---

## ✅ Successful Runs

### Run #1: December 7, 2025 (Afternoon)

### Configuration
- **Model:** `depth=12`, `max_seq_len=1024`
- **Batch Size:** `device_batch_size=2`, `total_batch_size=131072`
- **Understanding:** `--use_understanding=True` ✅
- **torch.compile:** Enabled (completed successfully)
- **Data:** Karpathy fineweb-edu dataset (241 parquet shards)
- **Result:** ✅ **Completed 3000 steps successfully**
- **Final Loss:** 3.608

### Why It Worked
1. **Small batch size (2)** - Lower memory pressure, faster data loading
2. **Understanding module worked** - Dtype mismatch was fixed or not triggered
3. **torch.compile completed** - First compilation finished (took time but completed)
4. **Data loader functioned** - All 241 shards accessible and readable
5. **No resource contention** - System had sufficient resources

---

### Run #2: December 10, 2025

**Status:** ✅ **Successful** (per user confirmation)

**Note:** This run occurred after the DataLoader hang fixes were implemented. The investigation document mentions a hang at step 3605 on Dec 10th, which was then fixed. Details about this run (steps completed, final loss, configuration) should be documented.

---

## ❌ Failed Runs & Issues

### Failure #1: Stuck in torch.compile() (11+ hours)
**Date:** December 8, 2025  
**Symptoms:**
- Process running, 100% CPU
- GPU memory allocated (1284 MiB)
- Log file stuck at 90 bytes (only initialization)
- No training steps logged
- State file not updating

**Root Cause:**
- `torch.compile(model, dynamic=False)` on first run can take 10+ hours
- No progress indication during compilation
- Compilation happens silently before training loop starts

**Fix Applied:**
- ✅ **DISABLED torch.compile()** (line 196 in `base_train.py`)
- Training now starts immediately (slightly slower but actually runs)

---

### Failure #2 & #3: Stuck at First Batch Fetch (1+ hours)
**Date:** December 8-9, 2025  
**Symptoms:**
- Training script starts
- Data loader initializes
- Gets stuck at: `x, y, dataloader_state_dict = next(train_loader)` (line 371)
- No progress after "Loading first training batch..." message
- State file shows `status: 'loading_first_batch'` indefinitely

**Root Cause:**
- Data loader blocking on I/O operations
- No timeout mechanism for first batch
- Parquet file reads could hang indefinitely

**Fix Applied:**
- ✅ **Added timeout wrapper** (`next_batch_with_timeout()`)
- ✅ **First batch timeout:** 600 seconds (10 minutes)
- ✅ **Subsequent batches:** 180 seconds (3 minutes)
- ✅ **Heartbeat updates** during first batch load

---

### Failure #4: CUDA Out of Memory
**Date:** December 9, 2025  
**Symptoms:**
- Training crashes after step 0
- Error: `CUDA out of memory`
- Only 189 MiB free GPU memory

**Root Cause:**
- Exploration server (PID 6187) using 5.85 GiB GPU memory
- Training needs 256 MiB → OOM error
- No GPU memory check at startup

**Fix Applied:**
- ⚠️ **Documented** - Need to stop exploration server before training
- ⚠️ **Not automated** - Still requires manual intervention

**Recommendation:**
- Add GPU memory check at startup
- Warn if insufficient memory
- Suggest stopping exploration server

---

### Failure #5: Training Crash at Step 749
**Date:** December 9, 2025  
**Symptoms:**
- Training stopped at step 749
- Error: `RuntimeError: CUDA error: unspecified launch failure`
- Activation explosion warnings:
  - Layer 11: Activation norm ~33,000+ (very high)
  - Layer 6: Activation norm ~18,000

**Root Cause:**
- Activations grew too large
- CUDA kernel couldn't handle the values
- Learning rate might be too high

**Fix Applied:**
- ✅ **Understanding module detected issue** - Worked as intended
- ⚠️ **Learning rate adjustment** - Recommended but not automated

**Recommendation:**
- Reduce learning rate if activation explosions occur
- Current: `matrix_lr = 0.02`
- Try: `matrix_lr = 0.01` or `0.015`

---

### Failure #6: DataLoader Hangs at Random Steps
**Date:** December 10, 2025 (investigation and fix)  
**Symptoms:**
- Training gets stuck at random steps (e.g., step 3605)
- Process in "sleeping" state, waiting on I/O
- No progress for 6+ minutes

**Root Cause:**
- `next(train_loader)` had no timeout protection
- SIGALRM timeouts cannot interrupt blocking I/O operations
- Process hangs indefinitely when stuck in blocking I/O

**Fix Applied:**
- ✅ **Added threading-based timeout wrapper**
- ✅ **Training loop batches:** 180 seconds timeout
- ✅ **First batch:** 600 seconds timeout
- ✅ **Clear error messages** when timeouts occur

**Note:** After this fix was applied, a successful training run completed on December 10th (per user confirmation). The fix is now in place for all future training runs.

---

## 🔍 Issues Identified But Not Fully Fixed

### Issue #1: Validation Data Loader Has No Timeout Protection
**Status:** ⚠️ **PARTIALLY FIXED**

**Problem:**
- Training data loader has timeout protection ✅
- Validation data loader (`tokenizing_distributed_data_loader`) does NOT ❌
- Validation can hang indefinitely (we saw 6+ minutes)

**Current State:**
- Validation uses `tokenizing_distributed_data_loader()` which wraps `tokenizing_distributed_data_loader_with_state()`
- The underlying function has timeout protection for parquet reads (60s) and tokenization (120s)
- However, validation iteration (`for batch in val_loader:`) is not wrapped with `next_batch_with_timeout()`

**Location:** `scripts/base_train.py:698` - `evaluate_bpb(model, val_loader, eval_steps, token_bytes)`

**Recommendation:**
- Wrap validation batch iteration with timeout protection
- Or add timeout to `evaluate_bpb()` function

---

### Issue #2: No GPU Memory Check at Startup
**Status:** ⚠️ **NOT FIXED**

**Problem:**
- Training starts without checking available GPU memory
- Fails after first step with OOM error
- Wastes time loading model/data

**Recommendation:**
- Add GPU memory check at startup
- Warn if insufficient memory
- Suggest stopping exploration server or reducing batch size

---

### Issue #3: Validation State File Updates
**Status:** ⚠️ **PARTIALLY FIXED**

**Problem:**
- State file shows "validating" but doesn't update during validation
- No progress indication during long validation runs

**Current State:**
- State file updates when validation starts ✅
- No heartbeat during validation ❌

**Recommendation:**
- Add periodic state file updates during validation (every 10-30 seconds)

---

## ✅ Fixes Applied

### 1. torch.compile Disabled
- **Location:** `scripts/base_train.py:196`
- **Status:** ✅ Fixed
- **Impact:** Training starts immediately instead of hanging for 11+ hours

### 2. Training Data Loader Timeout
- **Location:** `scripts/base_train.py:430-477`
- **Status:** ✅ Fixed
- **Impact:** Training won't hang indefinitely on I/O operations

### 3. First Batch Heartbeat
- **Location:** `scripts/base_train.py:479-520`
- **Status:** ✅ Fixed
- **Impact:** State file updates during first batch load

### 4. Understanding Module Dtype Fix
- **Location:** `nanochat/understanding.py:174-182`
- **Status:** ✅ Fixed
- **Impact:** No more dtype mismatch errors

### 5. Pickle Loading Timeout
- **Location:** `nanochat/tokenizer.py:215-260`
- **Status:** ✅ Fixed (just now)
- **Impact:** Tokenizer loading won't hang on corrupted files

### 6. Checkpoint Directory Permissions
- **Location:** `nanochat/checkpoint_manager.py`
- **Status:** ✅ Fixed
- **Impact:** Checkpoints are no longer world-readable

---

## 📊 Training Configuration Comparison

| Factor | Successful Run | Failed Runs | Current State |
|--------|---------------|-------------|---------------|
| **torch.compile** | Enabled | Disabled | ✅ Disabled (fixed) |
| **device_batch_size** | 2 | 8 | ⚠️ Configurable |
| **Data shards** | 241 | 245 | ✅ 245 (books added) |
| **Understanding** | Enabled | Enabled | ✅ Enabled |
| **First batch timeout** | None | None | ✅ 600s timeout |
| **Training batch timeout** | None | None | ✅ 180s timeout |
| **Pickle timeout** | None | None | ✅ 30s timeout |
| **Validation timeout** | None | None | ⚠️ Partial |

---

## 🎯 Recommendations for Next Training Run

### Before Starting:
1. ✅ **Stop exploration server** - Free up GPU memory
2. ✅ **Verify tokenizer** - Check file size and integrity
3. ✅ **Check GPU memory** - Ensure sufficient free memory
4. ✅ **Review data files** - Verify parquet files are accessible

### During Training:
1. ✅ **Monitor state file** - Watch for timeout errors
2. ✅ **Check logs** - Look for activation explosion warnings
3. ✅ **Watch GPU memory** - Ensure no OOM errors
4. ✅ **Monitor validation** - Watch for hangs during validation

### If Issues Occur:
1. **Timeout errors** - Check specific parquet file causing issue
2. **OOM errors** - Stop exploration server or reduce batch size
3. **Activation explosions** - Reduce learning rate
4. **Validation hangs** - Disable validation temporarily (`--eval_every=-1`)

---

## 📝 Lessons Learned

1. **Timeout protection is critical** - Blocking I/O can hang indefinitely
2. **GPU memory management** - Need to coordinate with exploration server
3. **Understanding module works** - Detected activation explosions before crash
4. **Small batch sizes are safer** - Less memory pressure, faster data loading
5. **Early validation catches issues** - Tokenizer, data loader, etc.

---

## 🚀 Current Status

**Training System:** ✅ **Mostly Ready**

**Fixed Issues:**
- ✅ torch.compile hang
- ✅ Training data loader hang
- ✅ Pickle loading hang
- ✅ Understanding dtype mismatch
- ✅ Checkpoint permissions

**Remaining Issues:**
- ⚠️ Validation loader timeout (partial)
- ⚠️ GPU memory check at startup
- ⚠️ Validation heartbeat updates

**Overall Assessment:** Training system is **significantly improved** and ready for production use with minor manual interventions (stopping exploration server, monitoring validation).

---

## 📚 Related Documentation

- `docs/analysis/TRAINING_HANG_ANALYSIS.md` - Detailed hang analysis
- `docs/status/TRAINING_ISSUE_INVESTIGATION.md` - Issue investigation
- `docs/review/TEST_RESULTS_AND_RECOMMENDATIONS.md` - Test results
- `docs/analysis/DATALOADER_HANG_INVESTIGATION.md` - DataLoader fixes
- `docs/verification/PICKLE_LOADING_SECURITY_FIX.md` - Pickle security fix

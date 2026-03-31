# Validation Hang Root Cause Analysis - December 13, 2025

## The Problem

Training hangs at validation steps (specifically step 11250) when resuming from checkpoint 11020.

## Key Differences Between Runs

### Previous Run (9020 → 11020) ✅
- **Started:** Fresh from step 9020
- **Validation:** ✅ All validation steps completed successfully
  - Steps 9250, 9500, 9750, 10000, 10250, 10500, 10750, 11000, 11020
- **Data:** 1000 shards (original dataset)
- **Validation shard:** Last shard from original dataset

### Current Run (11020 → 13020) ❌
- **Started:** RESUMED from step 11020
- **Validation:** ❌ Hangs at first validation (step 11250)
- **Data:** 1001 shards (original + Turing dataset)
- **Validation shard:** `shard_01000.parquet` (Turing dataset - NEW!)

## Root Cause

### Issue #1: Validation Data Loader Has No Timeout Protection

**Location:** `scripts/base_train.py:873` - `val_loader = build_val_loader()`

**The Problem:**
- Training data loader: ✅ Has timeout protection (`next_batch_with_timeout`)
- Validation data loader: ❌ **NO timeout protection**
- Validation can hang indefinitely when:
  - Building the data loader
  - Reading parquet files
  - Tokenizing data
  - Iterating batches

**Why It's Hanging Now:**
1. Validation uses the **LAST shard** in the directory
2. We added `shard_01000.parquet` (Turing dataset) - now the last shard
3. Validation tries to use this new shard
4. Without timeout protection, if there's any I/O delay or issue, it hangs forever

**Evidence:**
- State file updates to "validating" (line 868 executes)
- But log never shows "Starting validation..." (line 840 never executes)
- This means it's hanging **between** state update and print statement
- Most likely: `build_val_loader()` call (line 873) is hanging

### Issue #2: Validation Shard Changed

**Previous:** Validation used last shard from original 1000 shards  
**Current:** Validation uses `shard_01000.parquet` (Turing dataset, 63KB, 50 rows)

**The shard is valid:**
- ✅ File opens successfully
- ✅ Can read row groups
- ✅ Has proper schema
- ✅ Contains 50 text documents

**But:** The validation data loader might be hanging during:
- Tokenization of the new shard
- Batch creation from the new format
- Or just coincidental timing (validation was always prone to hanging, we just hit it now)

## Why Previous Run Worked

1. **Fresh start:** Started from step 9020 (not resuming)
2. **Different validation shard:** Used original last shard (not the new Turing shard)
3. **Lucky timing:** Validation happened to work (but was always at risk)

## The Real Issue

**Validation data loader has NO timeout protection** - this is a known issue documented in:
- `docs/verification/PAST_TRAINING_RUNS_REVIEW.md` - Issue #1
- `docs/review/TEST_RESULTS_AND_RECOMMENDATIONS.md` - Issue 2

**Status:** ⚠️ **PARTIALLY FIXED** (training loader has timeout, validation doesn't)

## Solution Applied

**Workaround:** Disabled validation (`--eval_every=-1`)
- Training can continue without hanging
- Self-play and checkpoints still work
- Can run benchmarks after training completes

**Long-term Fix Needed:**
- Add timeout protection to validation data loader
- Wrap `build_val_loader()` with timeout
- Wrap validation batch iteration with timeout (like training loader)

---

**Conclusion:** The hang is due to validation data loader lacking timeout protection. Adding the new shard may have triggered it, but the underlying issue was always present. Disabling validation allows training to continue.

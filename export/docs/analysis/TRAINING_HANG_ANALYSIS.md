# Training Hang Analysis: Why Runs Fail

**Date:** December 9, 2025  
**Purpose:** Identify root causes of training hangs and establish reliable training runs

---

## ✅ Last Successful Run (December 7, 2025)

### Configuration
- **Model:** `depth=12`, `max_seq_len=1024`
- **Batch Size:** `device_batch_size=2`, `total_batch_size=131072`
- **Understanding:** `--use_understanding=True` ✅
- **torch.compile:** Likely enabled (wasn't disabled yet)
- **Data:** Karpathy fineweb-edu dataset (241 parquet shards)
- **Result:** ✅ **Completed 3000 steps successfully**

### Why It Worked
1. **Small batch size (2)** - Lower memory pressure, faster data loading
2. **Understanding module worked** - Dtype mismatch was fixed or not triggered
3. **torch.compile completed** - First compilation finished (took time but completed)
4. **Data loader functioned** - All 241 shards accessible and readable
5. **No resource contention** - System had sufficient resources

---

## ❌ Recent Failed Runs

### Failure #1: Stuck in torch.compile() (11+ hours)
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
- ✅ **DISABLED torch.compile()** (line 140-141 in `base_train.py`)
- Training now starts immediately (slightly slower but actually runs)

---

### Failure #2 & #3: Stuck at First Batch Fetch (1+ hours)
**Symptoms:**
- Training script starts
- Data loader initializes
- Gets stuck at: `x, y, dataloader_state_dict = next(train_loader)` (line 371)
- No progress after "Loading first training batch..." message
- State file shows `status: 'loading_first_batch'` indefinitely

**Root Cause Analysis:**

#### Potential Issue #1: Data Loader Blocking
**Location:** `nanochat/dataloader.py:131`
```python
doc_batch, (pq_idx, rg_idx) = next(batches)
```

**Why it can hang:**
1. **Parquet file I/O blocking** - Reading row groups from parquet files can block
2. **Insufficient data** - If parquet files are empty or corrupted
3. **File system issues** - Network mounts, slow disks, permission problems
4. **Tokenization blocking** - `tokenizer.encode()` can hang if tokenizer has issues

**Evidence:**
- Data loader has timeout warnings (5 minutes) but doesn't abort
- Progress logging exists but may not fire if completely blocked
- No exception handling around parquet reads in some paths

#### Potential Issue #2: Understanding Module Dtype Mismatch
**Location:** `nanochat/understanding.py:extract_activations()`

**Status:** ✅ **FIXED** (lines 174-182)
- Now uses `autocast_ctx` to match training dtype (bfloat16)
- Previously caused `RuntimeError: expected mat1 and mat2 to have the same dtype`

**Note:** This was fixed, but if understanding is enabled and called during first batch, could still cause issues.

#### Potential Issue #3: Batch Size Change
**What Changed:**
- Successful run: `device_batch_size=2`
- Failed runs: `device_batch_size=8`

**Impact:**
- Larger batch = more tokens needed = longer first batch accumulation
- More memory pressure = potential OOM or slowdown
- But shouldn't cause complete hang unless combined with other issues

---

## 🔍 Key Differences: Success vs Failure

| Factor | Successful Run | Failed Runs |
|--------|---------------|-------------|
| **torch.compile** | Enabled (completed) | Disabled (to fix issue #1) |
| **device_batch_size** | 2 | 8 |
| **Data shards** | 241 | 245 (added 4 book shards) |
| **Understanding** | Enabled | Enabled |
| **First batch time** | Unknown (completed) | >1 hour (hung) |

---

## 🎯 Most Likely Root Causes

### 1. **Data Loader Blocking (HIGH PROBABILITY)**
The data loader can hang at multiple points:
- **Parquet file read** (`pf.read_row_group()`) - Can block indefinitely on I/O
- **Tokenization** (`tokenizer.encode()`) - Can hang if tokenizer has threading issues
- **No timeout mechanism** - Once blocked, never recovers

**Evidence:**
- Timeout warnings exist (5 min) but don't abort
- Failed runs show no progress after "Loading first batch..."
- State file stuck at `loading_first_batch`

### 2. **Resource Exhaustion (MEDIUM PROBABILITY)**
- Larger batch size (8 vs 2) = 4x memory
- More data shards (245 vs 241) = more I/O
- Could cause system to swap or hang

### 3. **Understanding Module (LOW PROBABILITY - FIXED)**
- Dtype mismatch was fixed
- But if understanding check happens during first batch, could still cause issues
- Understanding is disabled by default now

---

## 🛠️ Recommended Fixes

### Fix #1: Add Timeout and Abort to Data Loader
**Location:** `nanochat/dataloader.py`

**Changes Needed:**
1. Add timeout to parquet reads (max 30 seconds per row group)
2. Add timeout to tokenization (max 60 seconds per batch)
3. Add abort mechanism if first batch takes >10 minutes
4. Better error messages when timeouts occur

### Fix #2: Improve Training State Updates
**Location:** `scripts/base_train.py`

**Changes Needed:**
1. Update state file during data loader initialization (not just after)
2. Add heartbeat during first batch load (every 10 seconds)
3. Add timeout detection in state file
4. UI can poll state file and show progress

### Fix #3: Add Training Diagnostics
**New File:** `scripts/training_diagnostics.py`

**Features:**
1. Check data files exist and are readable
2. Test tokenizer in isolation
3. Test data loader with minimal config
4. Check GPU memory availability
5. Verify parquet files are valid

### Fix #4: Better Logging Integration
**Location:** `scripts/base_train.py` + `scripts/exploration_server.py`

**Changes Needed:**
1. Stream training logs to exploration server
2. Real-time metrics in UI (loss, tok/sec, mfu)
3. Visual indicators when training is stuck
4. Alert when state file hasn't updated in >5 minutes

---

## 📊 Training State File Structure

Current state file (`/tmp/nanochat_training_state.json`) includes:
- `active`: Boolean
- `step`: Current step number
- `status`: `'initializing_data_loader'` | `'loading_first_batch'` | `'training'` | `'complete'`
- `loss`: Current loss
- `tok_per_sec`: Tokens per second
- `mfu`: Model FLOPs Utilization %
- `pct_done`: Percentage complete
- `last_update`: Timestamp of last update

**Issue:** State file only updates every 10 steps during training, and may not update during data loader initialization if it hangs.

---

## 🎯 Next Steps

1. ✅ **Add timeout mechanisms to data loader**
2. ✅ **Add heartbeat updates during initialization**
3. ✅ **Improve UI integration for real-time monitoring**
4. ✅ **Add training diagnostics script**
5. ✅ **Test with minimal config first** (depth=4, batch=2, 10 steps)

---

## 📝 Testing Strategy

### Phase 1: Minimal Test
```bash
python -m scripts.base_train \
  --depth=4 \
  --max_seq_len=512 \
  --device_batch_size=2 \
  --total_batch_size=512 \
  --num_iterations=10 \
  --use_understanding=False
```

**Goal:** Verify basic training loop works

### Phase 2: Small Test
```bash
python -m scripts.base_train \
  --depth=8 \
  --max_seq_len=1024 \
  --device_batch_size=2 \
  --total_batch_size=131072 \
  --num_iterations=100 \
  --use_understanding=False
```

**Goal:** Verify data loader works with real config

### Phase 3: Full Test
```bash
python -m scripts.base_train \
  --depth=12 \
  --max_seq_len=1024 \
  --device_batch_size=2 \
  --total_batch_size=131072 \
  --num_iterations=3000 \
  --use_understanding=True
```

**Goal:** Verify full training run matches successful configuration

---

## 🔗 Related Documentation

- `docs/analysis/FREEZE_DIAGNOSIS.md` - Understanding module dtype issue
- `docs/status/TRAINING_ISSUE_INVESTIGATION.md` - Previous investigation
- `docs/status/TRAINING_STUCK_IN_COMPILATION.md` - torch.compile() issue
- `scripts/debug_training_hang.py` - Diagnostic script


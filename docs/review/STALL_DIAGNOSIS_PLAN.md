# Stall Diagnosis Plan

**If training stalls for 5-10 minutes, here's what to check:**

## Step 1: Identify Where It's Stuck

### Check State File
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

**Look for:**
- `status`: What stage is it in?
  - `"validating"` → Stuck in validation
  - `"loading_first_batch"` → Stuck loading data
  - `"training"` → Should be training (check step number)
  - `"ready"` → Stuck after first batch load

### Check Process Status
```bash
ps aux | grep base_train | grep -v grep
```

**Look for:**
- CPU usage: 100% = working, 0% = hung
- Memory usage: Growing = working, static = possibly hung
- Runtime: How long has it been running?

### Check Log File
```bash
tail -50 /tmp/test_training_phase1.log
```

**Look for:**
- Last message: What was the last thing printed?
- Validation messages: Did we see "Building validation data loader"?
- Progress messages: Any "Validation progress: X/Y batches"?

## Step 2: Diagnose Based on Status

### If Status = "validating"

**Possible causes:**
1. **Stuck building validation data loader**
   - Validation data might be slow to load/tokenize
   - Check: Did we see "Building validation data loader..." message?
   - Fix: Add timeout to validation data loader (similar to training loader)

2. **Stuck in evaluation loop**
   - `evaluate_bpb()` might be hanging on a batch
   - Check: Did we see "Evaluating on X batches..." message?
   - Check: Did we see any "Validation progress" messages?
   - Fix: Add timeout or better error handling in `evaluate_bpb()`

3. **Data loader hanging**
   - Validation data loader might have same issues as training loader
   - Check: Is it stuck at first batch fetch?
   - Fix: Apply same timeout mechanisms to validation loader

### If Status = "loading_first_batch"

**Possible causes:**
1. **Data loader timeout not working**
   - Check: How long has `batch_load_elapsed_seconds` been?
   - If >10 minutes: Timeout should have triggered
   - Fix: Check timeout logic in `dataloader.py`

2. **Parquet file I/O issue**
   - Check: Are parquet files accessible?
   - Fix: Verify data files exist and are readable

### If Status = "ready" but no training steps

**Possible causes:**
1. **Stuck in validation at step 0**
   - This is what we're seeing now
   - Fix: Already added progress messages, but might need timeout

2. **Stuck in training loop initialization**
   - Check: Did we see any training step output?
   - Fix: Add more logging in training loop

## Step 3: Quick Fixes to Try

### Option 1: Skip Validation for Test
```bash
# Kill current process
pkill -f "base_train.*depth=4"

# Restart with validation disabled
python -m scripts.base_train \
  --depth=4 \
  --max_seq_len=512 \
  --device_batch_size=2 \
  --total_batch_size=1024 \
  --num_iterations=10 \
  --use_understanding=False \
  --eval_every=-1  # Disable validation
```

### Option 2: Add Timeout to Validation

If stuck in validation, we can add a timeout mechanism similar to training data loader.

### Option 3: Check Validation Data

```bash
# Check if validation data exists
python3 -c "from nanochat.dataset import list_parquet_files; files=list_parquet_files(); print(f'Total files: {len(files)}'); print(f'Val file: {files[-1] if files else \"None\"}')"
```

## Step 4: If Still Stuck After 10 Minutes

**Action plan:**
1. **Kill the process** (it's clearly hung)
2. **Check the last state file** to see where it got stuck
3. **Review the log** for any error messages
4. **Apply fix** based on diagnosis
5. **Restart with fix** or skip validation for this test

## Expected Timeline

- **0-1 min**: Initialization, model loading
- **1-2 min**: First batch load (with heartbeat updates)
- **2-3 min**: Validation data loader build
- **3-5 min**: Validation evaluation (with progress messages)
- **5+ min**: Should see first training step

**If >10 minutes with no progress → Definitely stuck**


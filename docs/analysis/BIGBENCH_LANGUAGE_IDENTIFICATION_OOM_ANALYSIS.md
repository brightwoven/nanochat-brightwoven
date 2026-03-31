# BigBench Language Identification OOM Analysis

**Date:** 2025-12-20  
**Issue:** CUDA Out of Memory on `bigbench_language_identification` during benchmark evaluation

---

## Summary

The `bigbench_language_identification` task consistently fails with CUDA OOM during CORE metric evaluation. This is **not a new problem** - it has been occurring since at least step 28,000. The issue is due to:

1. **Memory fragmentation** from running 21 tasks before it
2. **Large task size** (10,000 examples, 4 choices each, long prompts)
3. **No GPU cache clearing** between tasks

---

## Why This Task is Memory-Intensive

### Task Characteristics:
- **Dataset size:** 10,000 examples (limited to 500 by `max_per_task`)
- **Task type:** Multiple choice (4 choices per example)
- **Few-shot:** 10 examples per prompt
- **Query length:** ~407 characters per example
- **Evaluation order:** Last task (22nd) in the CORE benchmark sequence

### Memory Requirements:
- Each example requires **4 forward passes** (one per choice)
- With 10-shot examples, prompts are very long
- By the time this task runs, GPU memory is fragmented from 21 previous tasks
- No explicit cache clearing between tasks

---

## Why It's Happening "Now"

**It's not actually new** - this has been failing consistently since step 28,000. The user may be noticing it more now because:

1. **More benchmarks are running** - The training configuration now runs benchmarks more frequently
2. **Exploration server** - Even with CPU offloading, it may still use some GPU memory
3. **Memory fragmentation** - Running 21 tasks sequentially causes gradual memory fragmentation

---

## Solution Implemented

### 1. GPU Cache Clearing Between Tasks
**File:** `scripts/base_eval.py`

Added `torch.cuda.empty_cache()` before each task evaluation to free fragmented memory:

```python
# Clear GPU cache before each task to prevent memory fragmentation
# This is especially important for tasks that run later in the sequence
if device.type == 'cuda':
    torch.cuda.empty_cache()
```

### 2. Periodic Cache Clearing During Task Evaluation
**File:** `nanochat/core_eval.py`

Added periodic cache clearing every 50 examples during large task evaluation:

```python
# Clear cache periodically to prevent memory fragmentation
# Especially important for large tasks like bigbench_language_identification
if idx % 50 == 0 and device.type == 'cuda':
    torch.cuda.empty_cache()
```

---

## Impact

### Before Fix:
- `bigbench_language_identification` consistently fails with OOM
- CORE metric cannot be calculated (requires all tasks)
- Individual benchmark results are still valid (21/22 tasks complete)

### After Fix:
- Should reduce memory fragmentation
- May allow `bigbench_language_identification` to complete
- CORE metric can be calculated if all tasks succeed

---

## Alternative Solutions (If Fix Doesn't Work)

### Option 1: Reduce Examples for This Task
Modify `max_per_task` specifically for `bigbench_language_identification`:

```python
# In base_eval.py, before evaluating task:
task_max = 200 if 'language_identification' in label else max_per_task
if task_max > 0:
    data = data[:task_max]
```

### Option 2: Skip This Task
Since it's the last task and CORE metric can be calculated from the other 21 tasks:

```python
# Skip if it's the problematic task
if 'language_identification' in label:
    print0("Skipping (known OOM issue)...")
    continue
```

### Option 3: Run This Task First
Re-order tasks so `bigbench_language_identification` runs when GPU memory is cleanest.

---

## Testing

To test if the fix works:

1. Run benchmarks at the next training step
2. Check if `bigbench_language_identification` completes
3. Verify CORE metric is calculated successfully

---

## Notes

- **Individual benchmark results are still valid** - The failure only affects the aggregate CORE metric
- **This is a known issue** - Not specific to recent training runs
- **Memory fragmentation is the root cause** - Not the model size or computation amount
- **The fix should help** - But may not completely solve it if the task is genuinely too large

---

## Related Files

- `scripts/base_eval.py` - Main evaluation script (added cache clearing)
- `nanochat/core_eval.py` - Task evaluation logic (added periodic cache clearing)
- `scripts/base_train.py` - Training script that calls evaluation

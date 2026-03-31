# Generator Infinite Loop Bug Discovery - December 13, 2025

## 🐛 Potential Bug Found!

After investigating why validation blocks, we discovered a **potential bug in the generator's infinite loop logic**.

## 📋 The Code Structure

```python
# dataloader.py:71-119
def document_batches():
    pq_idx = resume_pq_idx  # starts at 0
    while True:  # iterate infinitely (multi-epoch)
        while pq_idx < len(parquet_paths):  # iterate over all parquet files
            # ... read file, yield batches ...
            pq_idx += 1  # advance to next file
    batches = document_batches()
```

## 🔍 The Problem

**`pq_idx` never resets!**

1. **Start:** `pq_idx = 0`
2. **Read all files:** `pq_idx` increments to `len(parquet_paths)`
3. **Inner loop exits:** `pq_idx >= len(parquet_paths)` → condition False
4. **Outer loop continues:** `while True` keeps going
5. **Inner loop check:** `pq_idx < len(parquet_paths)` → **ALWAYS FALSE**
6. **Inner loop never runs again!**
7. **Generator can't yield anymore** (no code executes in inner loop)
8. **But doesn't raise StopIteration** (outer loop still running)

## ⚠️ What This Means

When `next(batches)` is called after all files are read:
- Outer `while True` continues
- Inner `while pq_idx < len(parquet_paths)` is False
- No code executes
- Generator is **stuck in an infinite loop doing nothing**
- **Blocks waiting for... nothing to happen!**

## 🎯 Connection to Validation Blocking

**This could be the root cause!**

1. First batch: Works fine (pq_idx = 0, reads file)
2. After ~26 batches: All data from file consumed
3. Second batch attempt: Generator tries to continue
4. `pq_idx` is now 1 (or len(parquet_paths))
5. Inner loop condition is False
6. Generator enters infinite wait state
7. `next(batches)` blocks forever
8. Timeout wrapper detects timeout (180s)
9. But generator is stuck in infinite loop, can't be interrupted

## 💡 Why It's "Tricky and Hacky"

The comment on line 86 says: *"I know this state resumption is a little bit tricky and a little bit hacky... sigh."*

This suggests the author **knew** there were issues with the state management, but the infinite loop bug might not have been noticed!

## 🔧 The Fix

The generator needs to reset `pq_idx` when it wraps around:

```python
while True:  # iterate infinitely (multi-epoch)
    while pq_idx < len(parquet_paths):
        # ... read files ...
        pq_idx += 1
    # ADD THIS:
    pq_idx = 0  # Reset for next epoch
    rg_idx = ddp_rank  # Reset row group index
```

## 🎯 Intriguing Parallel

**The model's self-play shows it getting stuck in repetition loops** ("stars in the night sky"), and **the data loader has a bug where it gets stuck in an infinite loop** that can't yield. Both involve getting "stuck" in a loop!

---

**Status:** Potential root cause identified  
**Priority:** Critical - This would explain the blocking!  
**Date:** December 13, 2025

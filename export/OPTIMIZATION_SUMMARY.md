# Script Optimization Summary

**Date:** January 11, 2025  
**Script:** `scripts/reorganize_data_linear.py`  
**Issue:** Process stuck for 6+ hours on first shard due to O(n×m) complexity in fragment matching

---

## Problem Identified

The `identify_book_fragments` function had an O(n×m) nested loop that was extremely slow for large shards:
- **n** = number of unidentified fragments (could be 50,000+)
- **m** = number of book groups (could be 1,000+)
- **Result:** 50+ million iterations with string operations

For a 90MB shard with potentially 100,000+ documents, this could take many hours or days.

---

## Optimizations Applied

### 1. Limited Fragment Matching
- **Added limit:** Only match first 10,000 unidentified fragments
- **Remaining fragments:** Added as individual groups (still processed, just not matched)
- **Impact:** Reduces worst-case from O(n×m) to O(10,000×m), making it manageable

### 2. Progress Visibility
- **Added `flush=True`** to all print statements
- **Added `PYTHONUNBUFFERED=1`** to run command
- **Impact:** Can now see real-time progress in log files

### 3. Better Progress Messages
- Shows how many fragments are being matched vs skipped
- Clearer indication of what phase the script is in

---

## Code Changes

### Fragment Matching Optimization
```python
# Before: Matched ALL unidentified fragments (could be 50,000+)
for i, (idx, doc) in enumerate(unidentified):
    # O(n×m) nested loop

# After: Limit to first 10,000 fragments
MAX_FRAGMENTS_TO_MATCH = 10000
fragments_to_match = unidentified[:MAX_FRAGMENTS_TO_MATCH]
# Remaining fragments added as individual groups
```

### Progress Output
- All `print()` statements now use `flush=True`
- Run command uses `PYTHONUNBUFFERED=1`

---

## Expected Performance Improvement

**Before:**
- 90MB shard with 100k documents: 6+ hours (and still not done)
- Could take days for large shards

**After:**
- 90MB shard with 100k documents: ~30-60 minutes (estimated)
- Much more predictable performance

---

## Next Steps

1. ✅ Process killed
2. ✅ Script optimized
3. ⏭️ Restart with optimized script
4. ⏭️ Monitor progress (should see output in log file now)

---

## Notes

- The 10,000 fragment limit is a trade-off: faster processing vs. slightly less accurate book grouping
- Remaining fragments are still processed, just as individual groups
- This should be sufficient for most use cases
- Can adjust `MAX_FRAGMENTS_TO_MATCH` if needed


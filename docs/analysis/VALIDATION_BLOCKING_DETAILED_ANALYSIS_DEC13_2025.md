# Validation Blocking - Detailed Analysis

## 🔍 Investigation Results

### File Health ✅
- **File is healthy**: No corruption, reads fine in isolation
- **No file locks**: No processes holding the file
- **Fast reads**: Both first and second reads complete in <2ms
- **Generator works**: Iterator works fine when tested directly
- **Thread-based reads work**: Even when called from a thread, reads complete quickly

### The Real Issue

The blocking **isn't happening in the parquet read itself**. The file reads fine. The issue is:

1. **Validation needs 5,120 batches** (from `eval_tokens = 20*524288`)
2. **Validation file only has 50 documents** → ~53,229 tokens → ~26 batches
3. **After 26 batches, iterator loops back** to read the same row group again
4. **When called from the timeout wrapper thread**, something in the **full data loader chain** is blocking

### What's Actually Blocking?

Looking at the data loader code, after the first batch is consumed, the second batch needs to:
1. Call `next(batches)` - this works fine in isolation
2. But the **full data loader** does more:
   - Accumulates tokens in a buffer
   - Tokenizes documents
   - Creates tensors
   - Yields the batch

The blocking might be happening in:
- **Tokenization step** (line 196: `tokenizer.encode()`)
- **Tensor creation** (line 239-240: `.to(device=...)`)
- **Memory allocation** (if GPU memory is fragmented)
- **GIL contention** (if tokenization is CPU-bound and blocking)

### Why Thread Timeout Doesn't Work

Even though the timeout wrapper detects the timeout, the thread is stuck in one of these operations:
- Tokenization (CPU-bound, might be waiting on GIL)
- Tensor operations (GPU operations, might be waiting on CUDA)
- Memory allocation (might be waiting on memory pool)

These operations can't be interrupted by Python exceptions once they're in progress.

## 💡 Hypothesis

The blocking is likely in the **tokenization or tensor creation** step, not the parquet read. When the iterator loops back for the second batch, it needs to:
1. Read parquet (fast ✅)
2. Tokenize documents (might block if GIL contention or slow)
3. Create tensors and move to GPU (might block if memory issues)

The timeout wrapper can't interrupt these operations.

## 🔧 Solutions

### Option 1: Reduce Validation Batch Count
- Reduce `eval_tokens` to something smaller
- Less likely to hit the blocking point
- Still get validation metrics

### Option 2: Use Process-Based Timeout
- Use `multiprocessing` instead of `threading`
- Processes can be forcefully killed
- More reliable for interrupting blocking operations

### Option 3: Add Timeout to Tokenization
- Wrap tokenization in a timeout
- But same issue - signals don't work in threads

### Option 4: Disable Validation (Immediate)
- Use `--eval_every=-1`
- Continue training without validation
- Fix validation separately

---

**Status:** Root cause narrowed down  
**Date:** December 13, 2025

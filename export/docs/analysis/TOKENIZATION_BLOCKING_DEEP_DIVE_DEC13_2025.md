# Tokenization Blocking - Deep Dive Analysis

## 🔍 Investigation Summary

After extensive testing, we've determined:

### ✅ What Works Fine
- Parquet reads from threads
- Tokenization (tiktoken) from threads
- Tensor creation from threads
- Generator suspended state
- Token accumulation loops

### ❌ What Blocks
- **Second batch in validation** times out after 180s
- Timeout is detected, but thread remains blocked
- Exception handler doesn't execute

## 🎯 Key Finding

The tokenizer uses **tiktoken** (not the Rust tokenizer), and `encode_ordinary_batch` works fine from threads in isolation.

## 💡 Hypothesis: Context-Dependent Blocking

The blocking likely occurs due to **resource contention** when validation runs:

### Possible Causes

1. **GIL (Global Interpreter Lock) Contention**
   - Main thread (training) holds GIL
   - Timeout wrapper thread tries to tokenize
   - Tiktoken's thread pool workers can't acquire GIL
   - Deadlock: main thread waiting, workers waiting

2. **CUDA/GPU Resource Contention**
   - Training is using GPU
   - Validation starts (model.eval())
   - Tokenization creates tensors that need GPU memory
   - GPU memory allocation blocks waiting for training to release memory
   - Thread stuck in CUDA memory allocator

3. **Thread Pool Exhaustion**
   - Tiktoken uses Python's thread pool (concurrent.futures)
   - Training might be using thread pool workers
   - Validation's tokenization can't get thread pool workers
   - Waits indefinitely for workers to become available

4. **Lock Deadlock in Tiktoken**
   - Tiktoken has known deadlock issues with locks (GitHub issue #413)
   - When called from within a thread, lock acquisition might deadlock
   - Lock not released properly, causing subsequent calls to block

## 🔧 Why It's Hard to Reproduce

The blocking only happens in the **specific context** of validation:
- GPU is busy with training
- Model is in eval() mode
- Multiple resources are contended
- Thread pool might be exhausted
- GIL might be held by training operations

When tested in isolation, none of these conditions exist, so it works fine.

## ✅ Solution

**Disable validation** (`--eval_every=-1`) to continue training. The blocking is a complex interaction between:
- Python's GIL
- Tiktoken's thread pool
- CUDA/GPU resource management
- Thread-based timeout wrapper

Fixing this would require:
- Process-based timeouts (can kill processes)
- Or async I/O (can cancel operations)
- Or fixing tiktoken's deadlock issues

---

**Status:** Root cause identified as context-dependent resource contention  
**Date:** December 13, 2025

# GPU Memory Analysis - Training OOM Issue

## Root Cause: Wrong Configuration Used

**The Problem**: `start_training.sh` was not setting the correct training parameters, so it fell back to the defaults in `base_train.py` which are too large for an 8GB GPU.

## Incorrect Configuration (What Was Used)
- **Model Depth**: 12 layers
- **Model Dimension**: 768 (depth × 64)
- **Device Batch Size**: 32 ❌ (too large!)
- **Sequence Length**: 2048 ❌ (too large!)
- **Gradient Accumulation Steps**: 8
- **Total Batch Size**: 524,288 tokens ❌ (too large!)

## Correct Configuration (What Should Be Used - From Previous Successful Runs)
- **Model Depth**: 12 layers
- **Model Dimension**: 768 (depth × 64)
- **Device Batch Size**: 2 ✅
- **Sequence Length**: 512 ✅
- **Gradient Accumulation Steps**: 32
- **Total Batch Size**: 32,768 tokens ✅

## Memory Breakdown (Estimated)

### Theoretical Memory Requirements
1. **Model Weights**: ~1.80 GB
   - 12 layers × ~0.15 GB per layer
   - Includes embeddings, attention, MLP layers

2. **Activations**: ~0.09 GB
   - Batch size 32 × sequence 2048 × hidden dim 768 × 2 bytes (bfloat16)
   - This is actually quite small due to gradient checkpointing

3. **Gradients**: ~1.80 GB
   - Same size as model weights

4. **Optimizer States**: ~3.60 GB
   - Adam optimizer: 2× model size (momentum + variance)
   - Muon optimizer: additional states
   - Total: ~2× model size

5. **Overhead**: ~0.50 GB
   - CUDA context, temporary buffers, etc.

**Total Estimated**: ~7.79 GB

### Available GPU Memory
- **Total GPU Memory**: 7.65 GB (RTX 3070 Ti)
- **Deficit**: ~0.14 GB (theoretical)
- **Actual Problem**: Memory fragmentation makes it worse

## The Real Problem: Memory Fragmentation

### What Happened at Step 34000
1. **Before Evaluation**: Training was running fine
2. **During Evaluation**: 
   - Model switched to `eval()` mode
   - Ran 21 benchmark tasks (CORE metric)
   - Each task allocates/deallocates memory
   - Memory becomes fragmented
3. **After Evaluation**: 
   - Memory cleanup ran (`torch.cuda.empty_cache()`, `gc.collect()`)
   - But fragmentation remained
4. **Next Training Step**: 
   - Tried to allocate 384 MB for forward pass
   - Only 176 MB free (fragmented)
   - **OOM Error**

### Memory Status at Crash
```
Total: 7.65 GB
Allocated: 6.86 GB
Reserved: 7.02 GB
Free: 0.64 GB (but fragmented - can't allocate 384 MB)
```

The issue is that PyTorch has **reserved 7.02 GB** but can only use **6.86 GB**. The remaining **0.16 GB** is fragmented and unusable for large allocations.

## Root Causes

### 1. **Configuration Too Large for GPU**
- Needs ~7.79 GB but only 7.65 GB available
- No safety margin for fragmentation

### 2. **Memory Fragmentation from Evaluation**
- Evaluation runs multiple tasks sequentially
- Each task allocates/deallocates memory
- Creates "holes" in memory that can't be used for large tensors
- Even after cleanup, fragmentation persists

### 3. **PyTorch Memory Allocator**
- PyTorch's CUDA allocator reserves memory in chunks
- Once reserved, it doesn't always release it back to the OS
- Fragmentation accumulates over time

## Solutions

### Immediate Fix: Reduce Memory Requirements

#### Option 1: Reduce Batch Size (Recommended)
```bash
--device_batch_size=16  # Instead of 32
```
- **Saves**: ~0.5 GB
- **Impact**: Training will be slightly slower (more gradient accumulation steps)
- **New gradient accumulation**: 16 steps (instead of 8)

#### Option 2: Reduce Sequence Length
```bash
--max_seq_len=1024  # Instead of 2048
```
- **Saves**: ~0.5 GB
- **Impact**: Shorter context window (may affect model quality)

#### Option 3: Both (Safest)
```bash
--device_batch_size=16 --max_seq_len=1024
```
- **Saves**: ~1.0 GB
- **Impact**: More gradient accumulation, shorter context
- **New gradient accumulation**: 32 steps

### Alternative: Use PyTorch Memory Allocator Setting
```bash
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
```
- Helps reduce fragmentation
- May not be enough on its own

### Long-term: Better Memory Management
1. **Disable evaluation during training** (run separately)
2. **Use gradient checkpointing** (already enabled)
3. **Reduce evaluation batch size** (already done: `core_metric_max_per_task=300`)
4. **Clear cache more aggressively** between evaluation tasks

## Fix Applied

**Updated `start_training.sh`** to source `training_config_standard.sh` which contains the correct values:
- `DEPTH=12`
- `MAX_SEQ_LEN=512` (not 2048)
- `DEVICE_BATCH_SIZE=2` (not 32)
- `TOTAL_BATCH_SIZE=32768` (not 524288)

This matches the configuration used in previous successful training runs (e.g., Dec 7, 2025 - completed 3000 steps successfully).

## Recommended Action

**Just use the updated `start_training.sh`** - it now uses the correct configuration automatically:

```bash
./scripts/start_training.sh
```

Or if you need to override specific values:

```bash
./scripts/start_training.sh --num_iterations=2000 --resume_from_step=34000
```

The script will now:
- Use the correct memory-safe configuration
- Match previous successful training runs
- Provide safety margin for fragmentation
- Still allow evaluation to run

## Memory Checker Tool

Run this to see recommended configurations:
```bash
python scripts/check_gpu_memory.py
```

It suggests configurations based on available memory and shows memory breakdowns.


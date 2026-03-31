# Freeze Issue Diagnosis

## Problem Summary

Training freezes when `--use_understanding=True` is enabled.

## Root Cause Identified

**Dtype Mismatch in `extract_activations()`**

The issue is NOT the hooks or recompilation (those work fine in isolation).

The actual problem:
1. Training uses `autocast_ctx` (bfloat16) for forward passes
2. `extract_activations()` does a manual forward pass WITHOUT autocast
3. This causes dtype mismatch: model weights are bfloat16, but operations happen in float32
4. Results in: `RuntimeError: expected mat1 and mat2 to have the same dtype, but got: c10::BFloat16 != float`

## Evidence

### ✅ What Works:
- Hooks registration (Test 2, 4, 5, 6 all pass)
- Compiled model forward passes (Test 3, 4, 6 all pass)
- Understanding module in isolation (Test 2, 5, 6 all pass)
- Training loop simulation (works fine)

### ❌ What Fails:
- Understanding check during actual training
- Error: `RuntimeError: expected mat1 and mat2 to have the same dtype`

### Diagnostic Test Results:

```
[TEST] First forward pass (compilation phase)...
✅ First forward pass completed: 6.963s

[TEST] Understanding check at step 0...
❌ Error: expected mat1 and mat2 to have the same dtype, but got: c10::BFloat16 != float
```

## The Fix Needed

The `extract_activations()` method needs to:
1. Use the same autocast context as training
2. OR ensure dtype consistency manually
3. OR use `torch.inference_mode()` with proper dtype handling

## Current Code Issue

In `nanochat/understanding.py`, `extract_activations()`:
- Uses `torch.inference_mode()` ✅
- But doesn't use autocast context ❌
- Model weights are bfloat16, but operations default to float32 ❌

## Solution Options

1. **Pass autocast context to extract_activations** (cleanest)
2. **Manually ensure bfloat16 dtype** (simpler)
3. **Use model's forward method with proper context** (might trigger recompilation)

## Next Steps

Fix the dtype mismatch in `extract_activations()` to match training's autocast context.


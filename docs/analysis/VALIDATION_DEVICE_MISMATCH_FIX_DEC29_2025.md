# Validation Device Mismatch Fix - December 29, 2025

## Problem

Validation was failing with the error:
```
❌ Validation failed: indices should be either on cpu or on the same device as the indexed tensor (cpu)
```

This occurred at steps 36000 and 36250, causing validation to be skipped.

## Root Cause

**Location:** `nanochat/loss_eval.py` - `evaluate_bpb()` function

**Issue:**
1. `token_bytes` tensor was loaded on CPU: `token_bytes = get_token_bytes(device="cpu")` (in `base_train.py:158`)
2. Target tokens `y` are on the model's device (GPU)
3. When indexing `token_bytes[y]` (line 93) or `token_bytes[y_safe]` (line 86), PyTorch raises a device mismatch error because the tensors are on different devices

**Code Location:**
- `nanochat/loss_eval.py:93` - `num_bytes2d = token_bytes[y]`
- `nanochat/loss_eval.py:86` - `token_bytes[y_safe]` (in the ignore_index path)

## Solution

**Fix Applied:** Move `token_bytes` to the model's device before indexing.

**Changes Made:**
- `nanochat/loss_eval.py:30-33` - Added device check and move `token_bytes` to model device if needed

```python
# Ensure token_bytes is on the same device as the model to avoid device mismatch errors
model_device = model.get_device()
if token_bytes.device != model_device:
    token_bytes = token_bytes.to(device=model_device)
```

## Impact

- **Before:** Validation failed and was skipped, losing validation metrics
- **After:** Validation should work correctly, providing validation metrics during training

## Testing

This fix should be tested on the next validation step (likely step 36500 or when `eval_every` triggers).

## Related Issues

- This is similar to other device mismatch issues that can occur when tensors are on different devices
- The original code loaded `token_bytes` on CPU to avoid OOM (out of memory) issues, but this caused the device mismatch
- The fix moves `token_bytes` to GPU only when needed for validation, which should be fine since validation runs with limited batches

## Notes

- `token_bytes` is a small tensor (vocab_size elements), so moving it to GPU should not cause memory issues
- The fix is minimal and only moves the tensor if it's not already on the correct device
- This maintains the original intent of loading on CPU initially (to avoid OOM during model loading) while fixing the validation issue


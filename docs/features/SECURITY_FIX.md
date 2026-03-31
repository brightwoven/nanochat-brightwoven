# Security Fix: torch.load weights_only

## Issue
PyTorch's `torch.load()` by default uses `weights_only=False`, which allows arbitrary Python code execution during unpickling. This is a security vulnerability if loading untrusted files.

## Fix Applied
All `torch.load()` calls have been updated to use `weights_only=True` to prevent code injection attacks.

## Files Modified

1. **nanochat/tokenizer.py** (line 398)
   - `get_token_bytes()`: Loading token bytes tensor
   - Safe to use `weights_only=True` (just a tensor)

2. **nanochat/checkpoint_manager.py** (lines 44, 49)
   - `load_checkpoint()`: Loading model state dict and optimizer state
   - Safe to use `weights_only=True` (state dicts contain only tensors and simple objects)

## Security Benefits
- Prevents arbitrary code execution via malicious pickle files
- Protects against code injection attacks
- Aligns with PyTorch's future default behavior

## Testing
If any checkpoint files fail to load with `weights_only=True`, it means they contain non-tensor objects that need to be reviewed for security implications.


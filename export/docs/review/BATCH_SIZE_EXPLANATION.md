# Batch Size Constraint Explanation

## The Issue

The training script has a constraint:
```python
assert total_batch_size % world_tokens_per_fwdbwd == 0
```

Where:
- `world_tokens_per_fwdbwd = device_batch_size * max_seq_len * ddp_world_size`

## Why This Constraint Exists

The total batch size needs to be evenly divisible by the tokens processed per forward/backward pass. This ensures gradient accumulation works correctly.

## For Your Test Parameters

- `device_batch_size = 2`
- `max_seq_len = 512`
- `ddp_world_size = 1` (single GPU)
- `world_tokens_per_fwdbwd = 2 * 512 * 1 = 1024`

**So `total_batch_size` must be a multiple of 1024.**

## Corrected Test Commands

### Phase 1: Minimal Test
```bash
python -m scripts.base_train \
  --depth=4 \
  --max_seq_len=512 \
  --device_batch_size=2 \
  --total_batch_size=1024 \  # Changed from 512 to 1024
  --num_iterations=10 \
  --use_understanding=False
```

### Alternative: Smaller Config
```bash
python -m scripts.base_train \
  --depth=4 \
  --max_seq_len=256 \  # Smaller sequence length
  --device_batch_size=2 \
  --total_batch_size=512 \  # Now works: 2 * 256 * 1 = 512
  --num_iterations=10 \
  --use_understanding=False
```

## What Happened

1. State file was written early (during initialization)
2. Script hit assertion error before training started
3. Script exited, atexit handler marked it as "complete"
4. Training never actually started

**This is normal** - the assertion catches configuration errors early, before wasting time on training.


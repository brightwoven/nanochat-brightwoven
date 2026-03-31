# Training Restart Guide

Quick reference for starting/resuming training runs.

---

## Pre-flight Checklist

```bash
# 1. Check disk space (need ~50GB free)
df -h $EXTERNAL_DRIVE

# 2. Verify cache location (should be on bowie)
python3 -c "from nanochat.common import get_base_dir; print(get_base_dir())"
# Expected: $EXTERNAL_DRIVE/.../nanoChat-Brightwoven/.cache-nanochat

# 3. Check for latest checkpoint
ls -la .cache-nanochat/base_checkpoints/d12/ | tail -5

# 4. Check GPU availability
nvidia-smi
```

---

## Starting Training

### Resume from Latest Checkpoint

```bash
# Find latest step
LATEST=$(ls .cache-nanochat/base_checkpoints/d12/model_*.pt | sort -V | tail -1 | grep -oP '\d{5}')
echo "Latest checkpoint: $LATEST"

# Start training (2000 additional steps)
bash scripts/start_training.sh \
  --depth=12 \
  --max_seq_len=512 \
  --device_batch_size=2 \
  --num_iterations=2000 \
  --save_every=500 \
  --resume_from_step=$LATEST
```

### Fresh Training (New Model)

```bash
bash scripts/start_training.sh \
  --depth=12 \
  --max_seq_len=512 \
  --device_batch_size=2 \
  --num_iterations=10000 \
  --save_every=1000
```

---

## Monitoring Training

### Watch Logs (Real-time)

```bash
tail -f /tmp/base_training.log
```

### Check Status

```bash
python3 -c "import json; s=json.load(open('/tmp/nanochat_training_state.json')); print(f'Step: {s.get(\"step\")} | Active: {s.get(\"active\")} | {s.get(\"message\", \"\")}')"
```

### Start Exploration UI

```bash
bash scripts/start_exploration.sh
# Open http://localhost:7865
```

---

## Stopping Training

### Graceful Stop (Saves Checkpoint)

```bash
bash scripts/stop_training.sh
```

### Force Stop (If Graceful Doesn't Work)

```bash
bash scripts/stop_training.sh force
```

---

## Common Issues

### Disk Full
```bash
# Check space
df -h $EXTERNAL_DRIVE

# Delete old checkpoints (keep latest 3-5)
ls .cache-nanochat/base_checkpoints/d12/model_*.pt | sort -V | head -n -5 | xargs rm -f
```

### JSON Serialization Error
- Usually numpy types not converted to Python types
- Check `nanochat/understanding.py` for `numpy.bool_` or `numpy.float64` issues
- Fix: wrap with `bool()` or `float()`

### Training Not Stopping
- Graceful stop relies on `understanding_every` interval (default 100 steps)
- If urgent, use `bash scripts/stop_training.sh force`

### Wrong Resume Step
- Always explicitly pass `--resume_from_step=XXXXX`
- Without it, training starts from scratch (step 0)

---

## Key Paths

| Item | Path |
|------|------|
| Training log | `/tmp/base_training.log` |
| Training state | `/tmp/nanochat_training_state.json` |
| Checkpoints | `.cache-nanochat/base_checkpoints/d12/` |
| Training data | `.cache-nanochat/base_data/` |
| Shimmer history | `.cache-nanochat/shimmer_history.jsonl` |

---

## Quick Commands

```bash
# Start training (resume)
bash scripts/start_training.sh --depth=12 --max_seq_len=512 --device_batch_size=2 --num_iterations=2000 --save_every=500 --resume_from_step=21020

# Watch logs
tail -f /tmp/base_training.log

# Check status
cat /tmp/nanochat_training_state.json | python3 -m json.tool | head -20

# Stop training
bash scripts/stop_training.sh

# Start exploration UI
bash scripts/start_exploration.sh
```

---

**Last Updated:** December 16, 2025  
**Latest Checkpoint:** Step 21,020

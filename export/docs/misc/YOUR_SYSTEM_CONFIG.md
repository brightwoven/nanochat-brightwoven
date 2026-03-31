# Your System Configuration

## Hardware
- **GPU**: NVIDIA GeForce RTX 3070 Ti (8GB VRAM)
- **RAM**: 31GB total, 24GB available
- **Data**: 16 shards (~1.5GB)

## Recommended Configuration

Given your 8GB VRAM, here's the optimal setup:

### Medium Model Training
```bash
--depth=12              # 12 layers (768 dims, ~200M params) - fits in 8GB!
--max_seq_len=1024      # Reduced from 2048 to save memory
--device_batch_size=2   # Small batch to avoid OOM
--total_batch_size=131072  # Effective batch via gradient accumulation
--num_iterations=3000   # Good training length
```

**Why these settings:**
- `depth=12`: Medium model that fits in 8GB (depth=20 would OOM)
- `device_batch_size=2`: Conservative to avoid memory issues
- `max_seq_len=1024`: Half of default to save VRAM
- `total_batch_size=131072`: Still good effective batch size via accumulation

### What This Will Train
- **Model size**: ~200M parameters (good medium model)
- **Training tokens**: ~393B tokens (3000 steps × 131K batch)
- **Expected time**: Several hours (depends on your system)
- **Memory usage**: Should stay under 7GB VRAM

## If You Want to Push It

**More aggressive (might OOM, but try it):**
```bash
--depth=16              # Larger model
--device_batch_size=2   # Keep batch small
--max_seq_len=1024      # Keep seq len reduced
```

**Or more conservative (guaranteed to work):**
```bash
--depth=10              # Smaller but still medium
--device_batch_size=2
--max_seq_len=512       # Even smaller context
```

## Quick Start

I've created `START_MEDIUM_TRAINING.sh` with the recommended config. Just run:

```bash
cd $NANOCHAT_ROOT
./START_MEDIUM_TRAINING.sh
```

Or manually:
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --device_type=cuda \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --num_iterations=3000 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=250 \
    --sample_every=500 \
    --save_every=1000
```

## Monitoring

While training, you can:
1. **Check GPU usage**: `watch -n 1 nvidia-smi`
2. **Check training state**: `tail -f /tmp/nanochat_training_state.json`
3. **Start exploration server**: `python -m scripts.exploration_server --port 8001`

## If You Get OOM Errors

Reduce one of these:
- `--device_batch_size=1` (from 2)
- `--max_seq_len=512` (from 1024)
- `--depth=10` (from 12)

## Next Steps After Training

1. Model will be saved in `checkpoints/base/`
2. Load it in exploration server: `--source base --step <latest_step>`
3. Start integrating your custom books
4. Train SAEs on the trained model

Your system is perfect for this! The 8GB VRAM is enough for a good medium model with careful configuration. 🚀


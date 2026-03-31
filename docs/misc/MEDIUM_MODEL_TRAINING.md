# Medium Model Training - Recommended Setup

## Current Status
- ✅ 16 shards downloaded (~1.5GB)
- ✅ Small model (d4) tested successfully
- ✅ Exploration server ready
- ✅ Understanding module working

## Recommendation: Start Medium Model Training

**Why start now:**
1. Training can run while you're away
2. When you return, you can immediately use the exploration server
3. More data = better foundation for your custom books
4. You can monitor progress remotely via the exploration server

## Recommended Configuration

### Step 1: Download More Data (Optional but Recommended)

You have 16 shards. For a medium model, 50-100 shards is ideal:

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

# Download 50 more shards (total ~66 shards, ~6GB)
python -m nanochat.dataset -n 50
```

**Or start with what you have** - 16 shards will work, just might loop through data more.

### Step 2: Start Medium Model Training

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

# Medium model (depth=20) with understanding module
python -m scripts.base_train \
    --device_type=cuda \
    --depth=20 \
    --max_seq_len=2048 \
    --device_batch_size=8 \
    --total_batch_size=524288 \
    --num_iterations=5000 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=250 \
    --sample_every=500 \
    --save_every=1000
```

**Configuration breakdown:**
- `depth=20`: Medium model (1280 dims, ~561M params)
- `device_batch_size=8`: Reduced from 32 to avoid OOM (adjust if needed)
- `total_batch_size=524288`: Standard batch size
- `num_iterations=5000`: Good training length (~2.6B tokens)
- `understanding_every=100`: Check understanding every 100 steps
- `save_every=1000`: Save checkpoints every 1000 steps

### Step 3: Start Exploration Server (Separate Terminal)

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

# Start exploration server
python -m scripts.exploration_server \
    --port 8001 \
    --source base \
    --step 0  # Will load latest checkpoint
```

**Then open:** `http://localhost:8001`

## What Will Happen

1. **Training starts** - Model begins learning
2. **Understanding checks** - Every 100 steps, insights are written to state file
3. **Exploration server** - Reads state file and displays insights
4. **You return** - Open browser, see what it's learned!

## Monitoring While Away

The exploration server will:
- Show current training step
- Display understanding insights
- Show loss progression
- Allow you to chat with the model (as it trains!)

## If Training Finishes Before You Return

No problem! The exploration server will:
- Load the latest checkpoint
- Show final training state
- Let you chat with the trained model
- You can resume training if needed

## Adjustments Based on Your GPU

**If you have 80GB+ VRAM:**
- Use `--device_batch_size=16` or `32`

**If you have 40GB VRAM:**
- Use `--device_batch_size=8` (recommended)

**If you have 24GB VRAM:**
- Use `--device_batch_size=4`
- Consider `--depth=16` instead of 20

**If you have 16GB VRAM:**
- Use `--device_batch_size=2`
- Use `--depth=12` or `--depth=16`
- Reduce `--max_seq_len=1024`

## Alternative: Smaller Medium Model

If you want to be more conservative:

```bash
python -m scripts.base_train \
    --device_type=cuda \
    --depth=16 \
    --max_seq_len=1024 \
    --device_batch_size=8 \
    --total_batch_size=262144 \
    --num_iterations=3000 \
    --use_understanding=True \
    --understanding_every=100
```

## When You Return

1. Check training progress: `tail -f /tmp/nanochat_training_state.json`
2. Open exploration server: `http://localhost:8001`
3. See what it's learned in the Understanding tab
4. Chat with the model in the Chat area
5. Review checkpoints: `ls -lh checkpoints/base/`

## Next Steps After Training

1. **Integrate your custom books** (Odyssey, etc.)
2. **Train SAEs** on the trained model
3. **Use exploration interface** to see feature visualizations
4. **Continue training** with your curated data

## Recommendation

**Start the medium model training now!** 

When you return:
- Training will have progressed significantly
- You can immediately explore what it's learned
- You'll have a solid foundation for adding your custom books
- The exploration server will show you everything in real-time

The understanding module will keep you informed about what's happening, and you can always check in via the exploration server even if you're away.

Good luck! 🚀


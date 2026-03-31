# ⚠️ Important: GPU Memory for Training

## The Issue

The exploration server and training both need GPU memory. They **cannot run simultaneously** on the same GPU.

## Solution Options

### Option 1: Stop Exploration Server Before Training (Recommended)
```bash
# Stop exploration server
./scripts/stop_exploration.sh

# Start training
./scripts/start_training.sh

# Training will use all GPU memory
# You can restart exploration server after training completes
```

### Option 2: Use UI Toggle (But Stop Server First)
1. **Stop exploration server first:**
   ```bash
   ./scripts/stop_exploration.sh
   ```

2. Then use the UI toggle to start training

3. **Note:** The exploration server won't be available during training, but:
   - Training will log to `/tmp/base_training.log`
   - You can check progress: `tail -f /tmp/base_training.log`
   - Journal entries will be saved when you restart the server

### Option 3: Train on CPU (Slower)
If you want to keep the exploration server running, you can train on CPU:
```bash
./scripts/start_training.sh --device-type=cpu
```
(But this will be much slower)

## Recommended Workflow

**For overnight training:**
1. Stop exploration server: `./scripts/stop_exploration.sh`
2. Start training: `./scripts/start_training.sh`
3. Training runs overnight
4. In the morning, stop training: `./scripts/stop_training.sh`
5. Restart exploration server: `./scripts/start_exploration.sh`
6. Check journal entries that were saved during training

## Why This Happens

- **Exploration server**: Loads model + SAEs on GPU (~6-7GB)
- **Training**: Needs full GPU for model + gradients (~7-8GB)
- **Your GPU**: 8GB total (RTX 3070 Ti)

They both need the GPU, so only one can run at a time.

## Quick Check

```bash
# Check GPU memory usage
nvidia-smi

# Check if exploration server is running
pgrep -f "exploration_server"

# Check if training is running
pgrep -f "base_train"
```


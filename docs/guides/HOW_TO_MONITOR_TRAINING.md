# How to Monitor Your Training Progress

## 🔍 The Issue: Buffered Output

The training output is being **buffered**, which means:
- Output goes to `/tmp/base_training.log` but is held in memory
- It only gets written when the buffer fills or the process flushes
- This is why the log file appears empty/small

**But don't worry!** The training is definitely running - we can see it in other ways.

## ✅ Ways to Monitor Training

### Method 1: Check Training State File (Best Option)

The training state file is updated regularly and shows current progress:

```bash
# Quick check
cat /tmp/nanochat_training_state.json | python3 -m json.tool

# Watch it update (refreshes every 5 seconds)
watch -n 5 'cat /tmp/nanochat_training_state.json | python3 -m json.tool | head -10'
```

**What you'll see:**
- `step`: Current training step
- `loss`: Current loss value
- `active`: Whether training is active
- `understanding`: Understanding insights (when available)

### Method 2: Use the Monitoring Script

I've created a monitoring script for you:

```bash
# Run the monitor
./scripts/monitor_training.sh
```

This will:
- Show current step
- Show current loss
- Show if training is active
- Update every 5 seconds
- Press Ctrl+C to stop

### Method 3: Check Process Status

```bash
# See if training is running
pgrep -f "base_train" && echo "✅ Training is running" || echo "❌ Training stopped"

# See CPU/GPU usage
ps aux | grep "base_train" | grep -v grep

# Check GPU usage (if you have nvidia-smi)
nvidia-smi
```

### Method 4: Check for New Checkpoints

```bash
# Watch for new checkpoint files
watch -n 10 'ls -lht ~/.cache/nanochat/base_checkpoints/d12/*.pt | head -5'

# Or check manually
ls -lht ~/.cache/nanochat/base_checkpoints/d12/*.pt
```

**Note**: With `save_every = -1`, checkpoints only save at the END of training.

### Method 5: Force Log Flush (Advanced)

If you want to see the actual log output, you can:

```bash
# Send a signal to flush buffers (won't stop training)
kill -USR1 $(pgrep -f "base_train") 2>/dev/null || echo "Can't flush (process might not support it)"

# Then check the log
tail -50 /tmp/base_training.log
```

## 📊 Understanding the Training State

The training state file (`/tmp/nanochat_training_state.json`) contains:

```json
{
  "active": true/false,      // Is training currently active?
  "step": 1234,              // Current training step
  "loss": 3.456789,          // Current loss value
  "understanding": {...},    // Understanding insights (when available)
  "last_update": 1234567890  // Timestamp of last update
}
```

**When it updates:**
- Every understanding check (every 100 steps by default)
- When training completes
- When training is paused/stopped

## 🎯 Quick Status Check

Run this one-liner to see current status:

```bash
python3 -c "
import json
from datetime import datetime
try:
    with open('/tmp/nanochat_training_state.json') as f:
        state = json.load(f)
    print(f\"Step: {state.get('step', 'N/A')}\")
    print(f\"Loss: {state.get('loss', 'N/A'):.6f}\" if state.get('loss') else 'Loss: N/A')
    print(f\"Active: {'✅ Yes' if state.get('active') else '⏸️  No'}\")
    if state.get('last_update'):
        dt = datetime.fromtimestamp(state['last_update'])
        print(f\"Last Update: {dt.strftime('%Y-%m-%d %H:%M:%S')}\")
except:
    print('Training state file not found or invalid')
"
```

## ⏱️ Estimating Time Remaining

**Hard to estimate without knowing:**
- Total number of steps (`num_iterations`)
- Current step (check state file)

**But you can estimate based on:**
- Afternoon run: 3000 steps in ~3 hours
- Overnight run: Started at 21:55, still running
- If same config: Could be many more steps

**Training will finish when:**
- Reaches `num_iterations` steps
- Or you stop it manually

## 🛑 How to Stop Training

If you need to stop:

```bash
# Graceful stop (waits for current step to finish)
./scripts/stop_training.sh

# Or create stop file
touch /tmp/nanochat_stop

# Force stop (immediate)
pkill -f "base_train"
```

## 📝 Summary

**Best way to monitor**: Use the monitoring script or check the state file:

```bash
# Quick check
cat /tmp/nanochat_training_state.json | python3 -m json.tool

# Continuous monitoring
./scripts/monitor_training.sh
```

**The training IS running** - the output is just buffered. The state file is the best way to see progress!


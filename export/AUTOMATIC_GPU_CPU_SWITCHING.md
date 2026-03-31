# Automatic GPU/CPU Switching for Exploration Server

**Purpose:** Exploration server automatically switches to CPU when training is running, freeing GPU for training

---

## How It Works

### The System

1. **When Training is NOT Running:**
   - Exploration server uses GPU (fast inference)
   - Model stays on GPU for quick responses

2. **When Training IS Running:**
   - Exploration server **automatically detects** training
   - **Automatically switches** model to CPU
   - Frees GPU for training
   - Model still works, just slower (on CPU)

3. **When Training Stops:**
   - Exploration server **automatically detects** training stopped
   - Can use GPU again (if CPU offloading is enabled)

---

## Implementation Details

### Automatic Detection

**Function:** `auto_offload_when_training_task()`
- Runs in background, checks every 2 seconds
- Uses `verify_training_running()` to detect training
- Checks for:
  - `base_train.py` process running
  - `collaborative_train.py` process running
  - Recent training state file updates

### When Training Detected

1. **Logs message:**
   ```
   🔄 Training detected - exploration server automatically switching to CPU to free GPU for training
   ```

2. **Offloads all worker models to CPU:**
   - Moves model from GPU → CPU
   - Updates engine to use CPU model
   - Clears GPU cache
   - Model continues working on CPU

3. **Prevents GPU use:**
   - `ensure_on_gpu()` checks training status
   - Won't move model to GPU if training is running
   - Keeps model on CPU during training

### When Training Stops

1. **Logs message:**
   ```
   ✅ Training stopped - exploration server can use GPU again
   ```

2. **Allows GPU use:**
   - `ensure_on_gpu()` can move model to GPU again
   - CPU offloading mode handles GPU movement when needed

---

## Usage

### Starting Exploration Server

**Option 1: With CPU Offloading (Recommended)**
```bash
./scripts/start_exploration.sh 8001 d12 "" true
```

This enables:
- CPU offloading mode (model on CPU by default)
- Automatic detection of training
- Automatic switching when training starts/stops

**Option 2: Without CPU Offloading**
```bash
./scripts/start_exploration.sh 8001 d12
```

This still has:
- Automatic detection of training
- Automatic switching to CPU when training starts
- But model starts on GPU (moves to CPU when training detected)

### How It Behaves

1. **Server starts:**
   - Loads model (on GPU or CPU depending on `--cpu-offload`)
   - Starts monitoring for training

2. **You chat:**
   - If training not running → uses GPU (fast)
   - If training running → uses CPU (slower but works)

3. **Training starts:**
   - Server detects training
   - Automatically moves model to CPU
   - Logs the switch

4. **Training stops:**
   - Server detects training stopped
   - Can use GPU again (if CPU offloading enabled)
   - Logs the switch

---

## Benefits

### ✅ No Manual Intervention
- No need to stop/start exploration server
- No need to manually switch modes
- Everything happens automatically

### ✅ GPU Resource Management
- Training gets full GPU when running
- Exploration server uses CPU when training active
- No conflicts, no memory issues

### ✅ Seamless Experience
- You can still chat during training (on CPU)
- Server automatically optimizes resource usage
- Transparent to the user

---

## Technical Details

### Detection Method

**Checks:**
1. Process check: `pgrep -f "base_train"` or `pgrep -f "collaborative_train"`
2. Training state file: Checks if `training_state.json` was recently updated (within 5 minutes)

**Frequency:** Every 2 seconds

### Offloading Process

1. **Detect training running**
2. **For each worker:**
   - If model is on GPU → move to CPU
   - Update engine to use CPU model
   - Clear GPU cache
3. **Prevent GPU use:**
   - `ensure_on_gpu()` checks training status first
   - Won't move to GPU if training is running

### CPU Performance

- **Inference on CPU:** Slower but still functional
- **Acceptable for chat:** Response time increases but still usable
- **Training gets priority:** GPU fully available for training

---

## Verification

### Check if Auto-Switching is Working

**Watch logs:**
```bash
tail -f /tmp/exploration_server.log | grep -E "Training detected|Training stopped|Auto-offloading"
```

**Expected output:**
```
🔄 Training detected - exploration server automatically switching to CPU to free GPU for training
[Worker 0] Auto-offloading to CPU (training is running)...
[Worker 0] Model offloaded to CPU for training
```

**When training stops:**
```
✅ Training stopped - exploration server can use GPU again
```

### Check GPU Usage

**During training:**
```bash
nvidia-smi
# Should show training using GPU, exploration server using CPU (0GB GPU)
```

**When training stops:**
```bash
nvidia-smi
# Exploration server can use GPU again (if CPU offloading enabled)
```

---

## Configuration

### Enable CPU Offloading Mode

**In start script:**
```bash
./scripts/start_exploration.sh 8001 d12 "" true
```

**Or manually:**
```bash
python -m scripts.exploration_server \
    --port 8001 \
    --source base \
    --model-tag d12 \
    --cpu-offload
```

### Idle Timeout

**Default:** 30 seconds
- After 30 seconds of no chat, model moves back to CPU (if CPU offloading enabled)
- Can be adjusted with `--idle-timeout` flag

---

## Summary

✅ **Automatic detection** - Server detects when training starts/stops  
✅ **Automatic switching** - Moves to CPU when training runs, GPU when training stops  
✅ **No conflicts** - Training gets full GPU, exploration server uses CPU  
✅ **Seamless** - You can still chat during training (just slower on CPU)  
✅ **Transparent** - Everything happens automatically, no manual intervention needed

**The exploration server and training work together seamlessly!**


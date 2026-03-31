# Reduce Exploration Server GPU Usage

**Issue:** Exploration server is using 7.4GB of GPU memory, leaving almost none for training.

**Solution:** Enable CPU offloading mode - model stays on CPU and only moves to GPU when actively chatting.

---

## Quick Fix: Enable CPU Offloading

### Option 1: Restart with CPU Offloading (Recommended)

**Stop current server:**
```bash
./scripts/stop_exploration.sh
```

**Start with CPU offloading:**
```bash
./scripts/start_exploration.sh 8001 d12 "" true
```

Or manually:
```bash
python -m scripts.exploration_server \
    --port 8001 \
    --source base \
    --model-tag d12 \
    --cpu-offload
```

**What this does:**
- Model loads on CPU (uses ~0GB GPU)
- SAEs load on CPU (uses ~0GB GPU)
- When you chat, model moves to GPU temporarily
- After 30 seconds idle, model moves back to CPU
- **Result:** ~0GB GPU usage when idle, ~7GB only during active chat

---

### Option 2: Run Entirely on CPU

**For maximum GPU savings (slower but zero GPU usage):**
```bash
python -m scripts.exploration_server \
    --port 8001 \
    --source base \
    --model-tag d12 \
    --device-type cpu
```

**What this does:**
- Everything runs on CPU
- Zero GPU usage
- Slower inference (but acceptable for chat)
- Training gets full GPU access

---

## Current GPU Usage Breakdown

**Before (Current):**
```
Total GPU: 8192 MiB
├── Exploration Server: 7384 MiB (90%) ⚠️
├── Training: ~500 MiB (6%)
└── Available: ~308 MiB (4%)
```

**After CPU Offloading (Idle):**
```
Total GPU: 8192 MiB
├── Exploration Server: ~0 MiB (0%) ✅
├── Training: ~500 MiB (6%)
└── Available: ~7692 MiB (94%) ✅
```

**After CPU Offloading (Active Chat):**
```
Total GPU: 8192 MiB
├── Exploration Server: ~7384 MiB (90%) (temporary)
├── Training: ~500 MiB (6%)
└── Available: ~308 MiB (4%)
```

---

## How CPU Offloading Works

1. **Startup:** Model and SAEs load on CPU
2. **Chat Request:** Model moves to GPU automatically
3. **Inference:** Runs on GPU (fast)
4. **Idle Timeout:** After 30 seconds idle, model moves back to CPU
5. **Result:** GPU only used during active chat

**Benefits:**
- ✅ Training gets full GPU when exploration server is idle
- ✅ Chat still fast (uses GPU when active)
- ✅ Automatic memory management
- ✅ No manual intervention needed

---

## Restart Instructions

**To enable CPU offloading on existing server:**

1. **Stop current server:**
   ```bash
   ./scripts/stop_exploration.sh
   ```

2. **Wait for GPU memory to free:**
   ```bash
   nvidia-smi  # Check memory is freed
   ```

3. **Start with CPU offloading:**
   ```bash
   ./scripts/start_exploration.sh 8001 d12 "" true
   ```

4. **Verify it's working:**
   ```bash
   nvidia-smi  # Should show ~0GB for exploration server
   ```

---

## Performance Impact

**CPU Offloading Mode:**
- **Inference Speed:** Same as GPU (uses GPU when active)
- **Startup Time:** Slightly slower (loads to CPU first)
- **Memory Transfer:** ~1-2 seconds to move model GPU↔CPU
- **Idle GPU Usage:** ~0GB (vs 7.4GB before)

**Full CPU Mode:**
- **Inference Speed:** 5-10x slower than GPU
- **Startup Time:** Faster (no GPU allocation)
- **Memory Transfer:** None (always CPU)
- **Idle GPU Usage:** 0GB

---

## Recommendation

**Use CPU Offloading Mode** - Best of both worlds:
- Training gets full GPU when server is idle
- Chat is still fast (uses GPU when active)
- Automatic memory management
- No performance penalty during active use

---

## Troubleshooting

**If GPU memory doesn't free:**
```bash
# Check if server stopped
pgrep -f exploration_server

# Force kill if needed
pkill -9 -f exploration_server

# Clear GPU cache
python -c "import torch; torch.cuda.empty_cache()"
```

**If chat is slow:**
- First request after idle will be slower (model moving to GPU)
- Subsequent requests are fast (model already on GPU)
- This is normal behavior

---

## Related

- [Exploration Server GPU Optimization Guide](../guides/EXPLORATION_SERVER_GPU_OPTIMIZATION.md)
- [GPU Usage Analysis](../status/GPU_USAGE_ANALYSIS.md)

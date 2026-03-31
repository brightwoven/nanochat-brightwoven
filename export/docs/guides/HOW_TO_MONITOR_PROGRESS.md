# How to Monitor Training Progress

I've created scripts to help you monitor training progress in real-time!

## 🚀 Quick Progress Check

For a one-time status check:

```bash
./scripts/quick_progress.sh
```

This shows:
- ✅ If process is running
- 📄 Log file size and status
- 📊 Latest step information (if training has started)
- 📋 State file information

---

## 📺 Continuous Real-Time Monitor

For a live, updating display:

```bash
python3 scripts/monitor_progress.py
```

This will:
- ✅ Show process status (CPU, memory, runtime)
- 🎮 Show GPU usage
- 📈 Show training progress (steps, loss, speed)
- 📊 Show validation results
- 📜 Show recent step history
- 💾 Save progress to `/tmp/training_progress.json`

**Features:**
- Updates every 2 seconds
- Automatically detects when compilation finishes
- Parses step output from logs
- Shows nice formatted display
- Press Ctrl+C to exit

---

## 📊 What You'll See

### During Compilation:
```
⚠️  COMPILATION PHASE
Log file: 90 bytes (very small = still compiling)
💡 torch.compile() is running...
This can take many hours on first run.
```

### When Training Starts:
```
✅ Training started (log: 15,234 bytes)
📍 LATEST STEP:
   Step: 1 / 10000
   Progress: 0.01%
   Loss: 2.345678
   Speed: 1,234 tok/sec
   MFU: 12.34%
```

---

## 🔍 Progress File

The monitor saves progress to `/tmp/training_progress.json` which you can check anytime:

```bash
cat /tmp/training_progress.json | python3 -m json.tool
```

This file contains:
- Latest step information
- Latest validation results
- Step history (last 50 steps)
- Statistics (steps per minute, etc.)

---

## 💡 Tips

1. **Run the monitor in a separate terminal** so you can still use your main terminal
2. **Watch the log file size** - when it grows beyond 90 bytes, compilation finished!
3. **The monitor auto-detects** when training starts and switches display modes
4. **Progress is saved** so you can check it even when monitor isn't running

---

## 🎯 Quick Commands

```bash
# One-time check
./scripts/quick_progress.sh

# Continuous monitor
python3 scripts/monitor_progress.py

# Watch log file directly
tail -f /tmp/base_training.log

# Check progress file
cat /tmp/training_progress.json | python3 -m json.tool
```

---

## 📝 What to Look For

**Signs compilation finished:**
- ✅ Log file size increases (from 90 bytes to several KB)
- ✅ Step output appears in log
- ✅ Monitor shows "Training started"

**Signs training is progressing:**
- ✅ Step numbers increasing
- ✅ Loss values changing
- ✅ GPU utilization consistent
- ✅ Log file growing regularly

---

Enjoy your real-time progress monitoring! 🎉


# 🌙 Overnight Training Checklist

## ✅ Before You Sleep

1. **Training started** - Running in background
2. **All 245 shards loaded** - Including your 126 books
3. **Understanding module active** - Will add journal entries automatically
4. **Checkpoints will save** - Every 1000 steps

## 📊 Quick Status Check

```bash
# Is training running?
pgrep -f "base_train" && echo "✅ Training is running" || echo "❌ Not running"

# Check progress
tail -20 /tmp/base_training.log

# Check current step
grep "Step" /tmp/base_training.log | tail -1
```

## 🌅 When You Wake Up

### 1. Check Training Status
```bash
# See if it's still running
pgrep -f "base_train"

# Check the last log entries
tail -50 /tmp/base_training.log

# See what step it reached
grep "^Step" /tmp/base_training.log | tail -5
```

### 2. Check Training State
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

### 3. Restart Exploration Server
```bash
cd nanoChat-Brightwoven
./scripts/start_exploration.sh
```

### 4. Check Journal Entries
- Open http://localhost:8001
- Go to "Journal" tab
- See all the automatic entries the model made during training!

## 📝 What to Look For

**Good signs:**
- Loss decreasing over time
- Training completing steps without errors
- Journal entries appearing (when server restarted)

**If training stopped:**
- Check `/tmp/base_training.log` for errors
- Look for OOM (out of memory) errors
- Check if it completed successfully

## 🎯 Expected Behavior

- **Training runs in background** - You can close Cursor, terminal, everything
- **Logs to `/tmp/base_training.log`** - All output saved there
- **Checkpoints saved** - Every 1000 steps in `~/.cache/nanochat/checkpoints/`
- **Journal entries** - Saved in training state, will appear when you restart server

## 🛑 To Stop Training

```bash
./scripts/stop_training.sh
```

## 💡 Pro Tips

- Training is **completely independent** - runs in background
- You can close everything - training continues
- Check logs in the morning to see progress
- Journal entries are saved even if server is off

Sweet dreams! The model will be learning all night. 🌙✨


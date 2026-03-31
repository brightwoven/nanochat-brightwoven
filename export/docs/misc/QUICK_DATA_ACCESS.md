# Quick Data Access Guide

## Your Current Training Run (d12, Step 3000)

### 📁 Checkpoints (Model Weights)
```bash
# Find your checkpoints
ls -lh ~/.cache/nanochat/checkpoints/base_checkpoints/d12/

# Checkpoints saved at:
# - step_001000/ (step 1000)
# - step_002000/ (step 2000)  
# - step_003000/ (step 3000 - final)
```

### 📝 Training Logs
```bash
# Latest log file
ls -t /tmp/medium_training_restart_*.log | head -1

# View last 50 lines
tail -50 $(ls -t /tmp/medium_training_restart_*.log | head -1)

# Search for understanding insights
grep -A 20 "Understanding" $(ls -t /tmp/medium_training_restart_*.log | head -1) | tail -50
```

### 🔍 Extract Understanding Insights
```bash
# Extract all insights to JSON
python3 scripts/extract_understanding_insights.py \
    $(ls -t /tmp/medium_training_restart_*.log | head -1) \
    ~/understanding_insights_d12_step3000.json
```

### 📊 Training State
```bash
# Current training state (may be empty if training complete)
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

## What's Preserved

✅ **Model Checkpoints** - All saved in `~/.cache/nanochat/checkpoints/`
✅ **Training Logs** - Complete step-by-step output in `/tmp/`
✅ **Training Metrics** - Loss, gradients, throughput in logs
⚠️ **Understanding Insights** - In logs, can be extracted with script

## Quick Commands

### View Training Progress
```bash
# Last 10 steps
tail -10 $(ls -t /tmp/medium_training_restart_*.log | head -1) | grep "step"

# Loss progression
grep "loss:" $(ls -t /tmp/medium_training_restart_*.log | head -1) | tail -20
```

### Backup Everything
```bash
# Create backup directory
mkdir -p ~/nanochat_backup_d12_$(date +%Y%m%d)

# Backup checkpoints
cp -r ~/.cache/nanochat/checkpoints/base_checkpoints/d12 ~/nanochat_backup_d12_$(date +%Y%m%d)/

# Backup logs
cp $(ls -t /tmp/medium_training_restart_*.log | head -1) ~/nanochat_backup_d12_$(date +%Y%m%d)/

# Extract and backup insights
python3 scripts/extract_understanding_insights.py \
    $(ls -t /tmp/medium_training_restart_*.log | head -1) \
    ~/nanochat_backup_d12_$(date +%Y%m%d)/understanding_insights.json
```

## Next Steps

1. **Extract insights** - Run the extraction script to get all understanding data
2. **Review checkpoints** - Your model is saved at steps 1000, 2000, 3000
3. **Analyze logs** - All training details are in the log file
4. **Backup data** - Save everything to a permanent location

All your data is safe! 🎯


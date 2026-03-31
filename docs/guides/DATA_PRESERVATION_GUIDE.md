# Data Preservation Guide

## Overview

This guide documents **all data that's being saved** during training and how to access it. This ensures you don't lose any insights or important information.

## What Gets Saved

### 1. Model Checkpoints ✅

**Location:** `~/.cache/nanochat/checkpoints/{model_tag}/`

**What's saved:**
- Model weights (state_dict)
- Optimizer states
- Training metadata (step, loss, config, etc.)
- Dataloader state (for resuming)

**Checkpoint frequency:**
- Every `save_every` steps (default: 1000)
- At the end of training (final checkpoint)

**Your current model:**
- Model tag: `d12` (depth=12)
- Checkpoints saved at steps: 1000, 2000, 3000 (final)

**To find your checkpoints:**
```bash
ls -lh ~/.cache/nanochat/checkpoints/d12/
```

### 2. Training Logs ✅

**Location:** `/tmp/medium_training_restart_*.log`

**What's saved:**
- Every training step output
- Loss values
- Gradient norms
- Learning rates
- Token throughput
- MFU (Model FLOPs Utilization)
- Understanding module insights (when enabled)

**To view logs:**
```bash
tail -100 /tmp/medium_training_restart_*.log
# Or find the latest:
ls -t /tmp/medium_training_restart_*.log | head -1
```

### 3. Training State JSON ✅

**Location:** `/tmp/nanochat_training_state.json`

**What's saved:**
- Current step
- Current loss
- Understanding insights (when available)
- Features data (when SAEs are trained)
- Last update timestamp

**Note:** This file is updated during training but gets cleared when training completes. We've fixed this to preserve the last understanding data.

**To view:**
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

### 4. Understanding Module Insights ⚠️

**Current Status:**
- Understanding insights are logged to console during training
- They're written to training state JSON during training
- **They get cleared when training completes** (we've fixed this for future runs)

**What's captured:**
- Learning patterns (early/late focused, etc.)
- Layer activation norms
- Concerns (activation explosions, etc.)
- Bias checks
- Health assessments
- Security pattern detection

**How to preserve:**
1. **During training:** Insights are in the training log file
2. **After training:** Check the log file for the last understanding check
3. **Future runs:** Last understanding data will be preserved in state file

**To extract from logs:**
```bash
grep -A 50 "Understanding" /tmp/medium_training_restart_*.log | tail -100
```

### 5. Evaluation Results ✅

**Location:** Checkpoint metadata (in checkpoint JSON files)

**What's saved:**
- Validation loss (bpb)
- Evaluation metrics
- Sample outputs

### 6. Model Configuration ✅

**Location:** Checkpoint metadata

**What's saved:**
- Model architecture (depth, width, etc.)
- Training hyperparameters
- User config overrides
- Device batch size, sequence length, etc.

## Data That's NOT Automatically Saved (But Can Be)

### Understanding Insights History

**Issue:** Understanding insights are only in logs, not saved separately.

**Solution:** We can create a script to extract all understanding insights from logs and save them to a JSON file.

### Feature Visualizations

**Status:** Not yet available (requires SAE training - Phase 1)

**Future:** Will be saved when SAEs are trained.

## How to Preserve Everything

### 1. Save Training Logs

```bash
# Copy logs to a permanent location
mkdir -p ~/nanochat_training_data/run_$(date +%Y%m%d)
cp /tmp/medium_training_restart_*.log ~/nanochat_training_data/run_$(date +%Y%m%d)/
```

### 2. Extract Understanding Insights

Create a script to extract all understanding insights from logs:

```python
# scripts/extract_understanding_insights.py
import re
import json
from pathlib import Path

def extract_understanding_from_logs(log_file):
    """Extract all understanding insights from training logs."""
    insights = []
    with open(log_file, 'r') as f:
        content = f.read()
        # Pattern to find understanding sections
        # (adjust based on actual log format)
        ...
    return insights
```

### 3. Backup Checkpoints

```bash
# Backup your trained model
cp -r ~/.cache/nanochat/checkpoints/d12 ~/nanochat_training_data/run_$(date +%Y%m%d)/checkpoints/
```

### 4. Save Training Configuration

```bash
# Save the training script/command
cat START_MEDIUM_TRAINING.sh > ~/nanochat_training_data/run_$(date +%Y%m%d)/training_config.sh
```

## Current Training Run Data

### Your d12 Model (Step 3000)

**Checkpoints:**
- Step 1000: `~/.cache/nanochat/checkpoints/d12/step_1000/`
- Step 2000: `~/.cache/nanochat/checkpoints/d12/step_2000/`
- Step 3000: `~/.cache/nanochat/checkpoints/d12/step_3000/` (final)

**Logs:**
- `/tmp/medium_training_restart_*.log` (contains all step-by-step output)

**Understanding Insights:**
- In the log file (last check was around step 2900)
- Can be extracted with a script

**Training Config:**
- `START_MEDIUM_TRAINING.sh` (your training command)

## Recommendations

### For This Run

1. **Save the logs:**
   ```bash
   mkdir -p ~/nanochat_training_data/d12_run_3000
   cp /tmp/medium_training_restart_*.log ~/nanochat_training_data/d12_run_3000/
   ```

2. **Extract understanding insights:**
   - We can create a script to parse the logs and extract all understanding insights
   - Save them as JSON for easy review

3. **Document key findings:**
   - Loss progression
   - Activation patterns observed
   - Any concerns flagged
   - Learning patterns identified

### For Future Runs

1. **Understanding data will be preserved** (we fixed this)
2. **Logs are always saved** to `/tmp/`
3. **Checkpoints are always saved** to `~/.cache/nanochat/checkpoints/`
4. **Consider creating a data extraction script** to automatically preserve insights

## Quick Commands

### View Latest Training State
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

### View Latest Logs
```bash
tail -50 $(ls -t /tmp/medium_training_restart_*.log | head -1)
```

### Find All Checkpoints
```bash
find ~/.cache/nanochat/checkpoints -name "step_*" -type d
```

### Extract Understanding from Logs
```bash
grep -B 5 -A 30 "Understanding" /tmp/medium_training_restart_*.log | tail -100
```

## Next Steps

1. ✅ **Checkpoints are safe** - saved in `~/.cache/nanochat/checkpoints/d12/`
2. ✅ **Logs are safe** - in `/tmp/medium_training_restart_*.log`
3. ⚠️ **Understanding insights** - in logs, can be extracted
4. 🔄 **Future runs** - understanding data will be preserved automatically

Would you like me to create a script to extract all understanding insights from your training logs and save them to a JSON file?


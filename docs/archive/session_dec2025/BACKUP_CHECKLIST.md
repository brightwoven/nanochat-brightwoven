# Complete Backup Checklist

## ✅ What to Backup

### 1. Project Directory (5.4GB)
**Location:** `$NANOCHAT_ROOT/`

**Contains:**
- ✅ All source code (Python, Rust, scripts)
- ✅ All documentation (80+ markdown files)
- ✅ Configuration files (`pyproject.toml`, `uv.lock`)
- ✅ Shell scripts (`.sh` files)
- ⚠️ `.venv/` directory (virtual environment - can be regenerated, but large)

**What to backup:**
```bash
# Full backup (includes .venv - large but complete)
cp -r nanoChat-Brightwoven /backup/location/

# Or exclude .venv (can regenerate):
rsync -av --exclude='.venv' nanoChat-Brightwoven /backup/location/
```

### 2. Cache Directory (Models, Data, Tokenizer) ⚠️ **OUTSIDE PROJECT**
**Location:** `~/.cache/nanochat/`

**Contains:**
- ✅ **Model checkpoints** (`checkpoints/base_checkpoints/d12/`)
  - Model weights (`.pt` files)
  - Optimizer states
  - Metadata (`.json` files)
- ✅ **Training data** (`base_data/`)
  - Parquet files (your training dataset)
  - Book shards you added
- ✅ **Tokenizer** (`tokenizer/`)
  - Trained tokenizer files
- ✅ **SAE models** (`sae_models/`) - if you trained any
  - SAE weights and metadata

**Size:** Can be several GB depending on:
- Number of checkpoints
- Size of training data
- Number of SAE models

**To backup:**
```bash
# Backup entire cache directory
cp -r ~/.cache/nanochat /backup/location/nanochat_cache/

# Or just essential parts:
mkdir -p /backup/location/nanochat_cache/
cp -r ~/.cache/nanochat/checkpoints /backup/location/nanochat_cache/
cp -r ~/.cache/nanochat/base_data /backup/location/nanochat_cache/
cp -r ~/.cache/nanochat/tokenizer /backup/location/nanochat_cache/
```

### 3. Training Logs (Temporary - Optional)
**Location:** `/tmp/`

**Contains:**
- Training log files (`medium_training_restart_*.log`)
- Training state JSON (`nanochat_training_state.json`)
- Extracted understanding insights (if you created any)

**Note:** These are in `/tmp/` which may be cleared on reboot. If you want to preserve them:

```bash
# Find and backup training logs
mkdir -p /backup/location/training_logs/
cp /tmp/medium_training_restart_*.log /backup/location/training_logs/ 2>/dev/null
cp /tmp/nanochat_training_state.json /backup/location/training_logs/ 2>/dev/null
```

## 📊 What's Essential vs Regeneratable

### ✅ **ESSENTIAL - Must Backup**
1. **Source code** - Your custom code and modifications
2. **Model checkpoints** - Trained models (can't regenerate without retraining)
3. **Training data** - Your parquet files (especially custom book shards)
4. **Tokenizer** - Trained tokenizer (can retrain but takes time)
5. **SAE models** - If you trained any (can retrain but takes time)
6. **Documentation** - Your notes and guides

### ⚠️ **CAN REGENERATE** (but convenient to backup)
1. **`.venv/`** - Virtual environment (can recreate with `uv sync`)
2. **Training logs** - Nice to have but can retrain
3. **Temporary state files** - Not critical

## 🔍 Quick Check Commands

### Check what you have:
```bash
# Project size
du -sh $NANOCHAT_ROOT

# Cache directory size
du -sh ~/.cache/nanochat

# Model checkpoints
ls -lh ~/.cache/nanochat/checkpoints/base_checkpoints/*/

# Training data
ls -lh ~/.cache/nanochat/base_data/*.parquet | wc -l

# Tokenizer
ls -lh ~/.cache/nanochat/tokenizer/
```

## 📦 Complete Backup Script

```bash
#!/bin/bash
# Complete backup script

BACKUP_DIR="/path/to/backup/drive/nanochat_backup_$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"

echo "Backing up project directory..."
cp -r $NANOCHAT_ROOT "$BACKUP_DIR/"

echo "Backing up cache directory..."
cp -r ~/.cache/nanochat "$BACKUP_DIR/nanochat_cache"

echo "Backing up training logs..."
mkdir -p "$BACKUP_DIR/training_logs"
cp /tmp/medium_training_restart_*.log "$BACKUP_DIR/training_logs/" 2>/dev/null
cp /tmp/nanochat_training_state.json "$BACKUP_DIR/training_logs/" 2>/dev/null

echo "Backup complete: $BACKUP_DIR"
du -sh "$BACKUP_DIR"
```

## ⚠️ Important Notes

1. **Cache directory is OUTSIDE project folder** - Make sure to backup `~/.cache/nanochat/` separately
2. **Training data can be large** - Your parquet files might be several GB
3. **Model checkpoints are essential** - These represent hours of training
4. **Virtual environment is large** - Consider excluding `.venv/` to save space (can regenerate)

## ✅ Verification

After backup, verify:
```bash
# Check backup structure
ls -lh /backup/location/

# Verify checkpoints
ls -lh /backup/location/nanochat_cache/checkpoints/base_checkpoints/*/

# Verify data files
ls -lh /backup/location/nanochat_cache/base_data/*.parquet | head -5
```

## 🎯 Minimum Essential Backup

If space is limited, backup at minimum:
1. Project directory (excluding `.venv/`)
2. Model checkpoints (`~/.cache/nanochat/checkpoints/`)
3. Tokenizer (`~/.cache/nanochat/tokenizer/`)
4. Custom training data (if you added books)

Total: ~1-2GB (depending on model size and data)


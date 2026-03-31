# Root Disk Space Analysis - December 13, 2025

## Problem

Root disk is **90% full** (179G/211G used, only 22G free).

## Root Cause: nanoChat Training Data & Checkpoints

**NOT Hugging Face datasets** - Those are only 276MB.

### Space Usage Breakdown

| Location | Size | What It Is |
|----------|------|------------|
| **`~/.cache/nanochat`** | **110GB** | **Main culprit!** |
| ├─ `base_data` | 68GB | Training data (parquet files) |
| ├─ `base_checkpoints` | 42GB | Model checkpoints |
| │  ├─ `d12` | 37GB | Depth 12 model checkpoints |
| │  └─ `d6` | 3.6GB | Depth 6 model checkpoints |
| `~/.local` | 37GB | User-installed software |
| `~/.cache/uv` | 6GB | Python package cache (uv) |
| `/var/cache/apt` | 3.3GB | APT package cache |
| `~/.cache/huggingface` | 276MB | Hugging Face datasets (small!) |
| **Total Cache** | **117GB** | |

## Analysis

### nanoChat Data (110GB)

**Training Data (`base_data`): 68GB**
- Parquet shards for training
- Currently on root disk (should be on data drive!)

**Model Checkpoints (`base_checkpoints`): 42GB**
- `d12` checkpoints: 37GB (depth 12 model)
- `d6` checkpoints: 3.6GB (depth 6 model)
- Multiple checkpoint files per model

### Other Large Directories

**`~/.local` (37GB)**
- User-installed Python packages
- Application data
- Could potentially be cleaned

**`~/.cache/uv` (6GB)**
- Python package manager cache
- Can be safely cleaned

## Solutions

### Option 1: Move nanoChat Data to Data Drive (RECOMMENDED)

Your data drive has **436GB free** - plenty of space!

```bash
# Stop training first!
# Then move the data
mv ~/.cache/nanochat $NANOCHAT_ROOT/.cache-nanochat

# Create symlink
ln -s $NANOCHAT_ROOT/.cache-nanochat ~/.cache/nanochat
```

**Benefits:**
- Frees up 110GB on root disk
- Data stays with project
- More space for future checkpoints

### Option 2: Clean Old Checkpoints

Keep only recent checkpoints:

```bash
# Check what checkpoints exist
ls -lh ~/.cache/nanochat/base_checkpoints/d12/

# Remove old checkpoints (keep last 2-3)
# Be careful - only remove if you're sure!
```

### Option 3: Clean Package Caches

```bash
# Clean APT cache
sudo apt clean

# Clean uv cache (optional)
rm -rf ~/.cache/uv/archive-v0/*

# Clean journal logs
sudo journalctl --vacuum-time=7d
```

**Frees:** ~9GB (3.3GB + 6GB)

### Option 4: Configure nanoChat to Use Data Drive

Modify nanoChat to store data on data drive by default:

```bash
# Set environment variable
export NANOCHAT_CACHE_DIR=$NANOCHAT_ROOT/.cache-nanochat

# Or modify nanochat/common.py to use data drive
```

## Immediate Actions

### Quick Win (Free ~9GB)

```bash
# Clean package caches
sudo apt clean
sudo journalctl --vacuum-time=7d

# Optional: Clean uv cache
rm -rf ~/.cache/uv/archive-v0/*
```

### Best Solution (Free ~110GB)

**Move nanoChat data to data drive:**

1. **Stop training** (if running)
2. **Move the data:**
   ```bash
   mv ~/.cache/nanochat $NANOCHAT_ROOT/.cache-nanochat
   ```
3. **Create symlink:**
   ```bash
   ln -s $NANOCHAT_ROOT/.cache-nanochat ~/.cache/nanochat
   ```
4. **Verify:**
   ```bash
   ls -la ~/.cache/nanochat
   # Should show symlink
   ```

## Space After Fixes

| Action | Space Freed | New Free Space |
|--------|-------------|----------------|
| Current | - | 22GB |
| Clean caches | +9GB | 31GB |
| Move nanoChat | +110GB | **141GB** |

## Recommendation

**Priority 1:** Move nanoChat data to data drive (frees 110GB)  
**Priority 2:** Clean package caches (frees 9GB)  
**Priority 3:** Review old checkpoints (optional)

---

**Status:** ⚠️ **Action Needed** - Root disk 90% full  
**Main Cause:** nanoChat training data (110GB) on root disk  
**Solution:** Move to data drive (436GB free available)

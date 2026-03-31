# Moving Cache to bowie Drive - Next Run Setup

## Current Situation

**Current cache location:** `~/.cache/nanochat` (on root drive)  
**Current cache size:** ~95 GB (68GB parquet + 27GB checkpoints)  
**Root drive:** 163G / 211G (82% full, 38GB free)

**Recommended setup:**
- **bowie (internal 1TB):** 419 GB free - **Use for cache** (fast I/O, project lives here)
- **portableCAERWEN_ (external 4TB):** 3.8 TB free - **Use for backups** (safe storage)

---

## How Cache Location Works

The cache directory is determined by `get_base_dir()` in `nanochat/common.py`:

**Priority order:**
1. `NANOCHAT_BASE_DIR` environment variable (if set)
2. Project `.cache-nanochat/` directory (if project folder detected)
3. `~/.cache/nanochat` (fallback)

---

## Option 1: Set Environment Variable (Recommended)

**For a single training run:**
```bash
export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat
./scripts/start_training.sh
```

**To make it permanent (add to `~/.bashrc` or `~/.profile`):**
```bash
echo 'export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat' >> ~/.bashrc
source ~/.bashrc
```

---

## Option 2: Modify Training Script

Edit `scripts/start_training.sh` to set the variable:

```bash
# Add near the top, after PROJECT_DIR
export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat
```

**Note:** Actually, if you don't set `NANOCHAT_BASE_DIR`, it will automatically use `.cache-nanochat` in the project root (which is on bowie) - so you might not need to set it at all!

---

## Option 3: Move Existing Cache (After Current Run)

**After current training completes:**

1. **Stop training** (if still running)
2. **Move existing cache to bowie (project directory):**
   ```bash
   mkdir -p $NANOCHAT_ROOT/.cache-nanochat
   mv ~/.cache/nanochat/* $NANOCHAT_ROOT/.cache-nanochat/
   ```
3. **Set environment variable** (optional - see Option 1, or it will auto-detect project location)
4. **Start next training run**

---

## What Gets Moved

When you set `NANOCHAT_BASE_DIR`, all cache goes there:
- `base_checkpoints/` - Model checkpoints
- `base_data/` - Training data (parquet files)
- `sae_models/` - SAE models
- `tokenizer/` - Tokenizer files
- `eval_bundle/` - Evaluation data

---

## Verification

After setting `NANOCHAT_BASE_DIR` (or if using auto-detection), verify it's being used:

```bash
python3 -c "from nanochat.common import get_base_dir; print('Cache dir:', get_base_dir())"
```

Should output: `$NANOCHAT_ROOT/.cache-nanochat`

---

## Notes

- **Current run:** Will continue using `~/.cache/nanochat` (don't change mid-run)
- **Next run:** Will use new location if `NANOCHAT_BASE_DIR` is set
- **Exploration server:** Also respects `NANOCHAT_BASE_DIR` (update it too if needed)
- **Backup:** Your backup is already on the portable drive, so new cache will be nearby!

---

## Quick Start for Next Run

**Option A: Auto-detect (easiest - uses project .cache-nanochat):**
```bash
# No setup needed! Just start training
# It will automatically use .cache-nanochat in project root (on bowie)
./scripts/start_training.sh
```

**Option B: Explicitly set (if you want to be sure):**
```bash
# Set cache location to bowie
export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat

# Verify
python3 -c "from nanochat.common import get_base_dir; print('Cache:', get_base_dir())"

# Start training (will use new location)
./scripts/start_training.sh
```

## Why This Setup?

- **bowie (internal):** Fast I/O for cache during training, project lives here anyway
- **portableCAERWEN_ (external):** Tons of space for backups, safe separate storage
- **Result:** Fast training + safe backups!

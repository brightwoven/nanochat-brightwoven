# Migrate nanoChat Cache to Project Folder - Step by Step

## ✅ Code Updated!

I've modified `nanochat/common.py` to automatically use the project folder (`.cache-nanochat`) instead of `~/.cache/nanochat`.

## Migration Steps

### Step 1: Verify New Location

```bash
cd $NANOCHAT_ROOT
python3 -c "from nanochat.common import get_base_dir; print(get_base_dir())"
# Should show: $NANOCHAT_ROOT/.cache-nanochat
```

### Step 2: Stop Training (When Ready)

```bash
# Check if training is running
ps aux | grep "python.*base_train" | grep -v grep

# Stop training (when you're ready)
pkill -f "python.*base_train"

# Wait for it to stop
sleep 5
```

### Step 3: Move the Data

```bash
# Move cache from ~/.cache/nanochat to project folder
mv ~/.cache/nanochat $NANOCHAT_ROOT/.cache-nanochat

# Verify it moved
ls -lh $NANOCHAT_ROOT/.cache-nanochat/
```

### Step 4: Verify Everything Works

```bash
# Check nanoChat finds the new location
python3 -c "from nanochat.common import get_base_dir; print('Cache dir:', get_base_dir())"

# Check disk space (should free up 110GB on root)
df -h / $EXTERNAL_DRIVE
```

### Step 5: Restart Training

Training will now automatically use the project folder location!

```bash
# Your normal training command will work
python -m scripts.base_train --depth=12 ...
```

## What Changed

**Before:**
- Cache: `~/.cache/nanochat` (on root disk)
- 110GB on root disk

**After:**
- Cache: `./.cache-nanochat` (in project folder)
- 110GB on data drive (436GB free)
- Root disk freed up!

## Benefits

✅ **Automatic** - No environment variables needed  
✅ **Project-based** - All data with the project  
✅ **More space** - Data drive has 436GB free  
✅ **Better organization** - Everything in one place

## If Something Goes Wrong

If you need to revert:

```bash
# Move back to old location
mv $NANOCHAT_ROOT/.cache-nanochat ~/.cache/nanochat

# Or set environment variable to override
export NANOCHAT_BASE_DIR=~/.cache/nanochat
```

---

**Status:** ✅ Code updated, ready to migrate  
**Next:** Stop training and move the data when convenient

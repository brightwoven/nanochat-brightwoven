# Fix Cache Symlinks - Move to bowie

## The Problem

The project `.cache-nanochat/` directory exists, but has **symlinks** pointing to root drive:
- `base_data -> ~/.cache/nanochat/base_data` (68GB on root)
- `sae_models -> ~/.cache/nanochat/sae_models` (on root)

That's why cache is on root drive - it's following the symlinks!

---

## Solution: Remove Symlinks and Move Data

**After current training completes:**

### Step 1: Remove Symlinks

```bash
cd $NANOCHAT_ROOT/.cache-nanochat
rm base_data sae_models  # Remove symlinks
```

### Step 2: Move Actual Data from Root to bowie

```bash
# Move training data (68GB)
mv ~/.cache/nanochat/base_data $NANOCHAT_ROOT/.cache-nanochat/

# Move SAE models
mv ~/.cache/nanochat/sae_models $NANOCHAT_ROOT/.cache-nanochat/

# Move checkpoints (if not already there)
mv ~/.cache/nanochat/base_checkpoints $NANOCHAT_ROOT/.cache-nanochat/

# Move other items
mv ~/.cache/nanochat/tokenizer $NANOCHAT_ROOT/.cache-nanochat/
```

### Step 3: Verify

```bash
ls -la $NANOCHAT_ROOT/.cache-nanochat/
# Should show actual directories, not symlinks
```

---

## Alternative: Fresh Start (If You Have Backups)

If you have everything backed up, you can:

1. **Remove symlinks:**
   ```bash
   cd $NANOCHAT_ROOT/.cache-nanochat
   rm base_data sae_models
   ```

2. **Copy from backup** (if you want to start fresh on bowie):
   ```bash
   # Copy from your backup on portableCAERWEN_
   cp -r $BACKUP_MOUNT/nano_brightwoven_backupdec16/nanochat/base_data \
         $NANOCHAT_ROOT/.cache-nanochat/
   ```

---

## Why This Happened

The symlinks were probably created during an earlier attempt to organize cache, but they point to the wrong location (root drive instead of bowie).

---

## After Fix

Once symlinks are removed and data is moved:
- Cache will be on bowie (fast internal drive)
- No more root drive usage
- Training will be faster

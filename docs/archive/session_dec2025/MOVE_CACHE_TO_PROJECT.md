# Move nanoChat Cache to Project Folder

## Current Situation

- **Training is running** (step 11310)
- **Cache location:** `~/.cache/nanochat` (110GB on root disk)
- **Project folder:** `$NANOCHAT_ROOT/`
- **Data drive:** 436GB free

## Solution: Use Project Folder for Cache

nanoChat checks `NANOCHAT_BASE_DIR` environment variable first, then defaults to `~/.cache/nanochat`.

## Option 1: Move After Training Completes (SAFEST)

### Step 1: Set Environment Variable (Do Now)

Add to your `~/.bashrc` or `~/.profile`:

```bash
export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat
```

Then reload:
```bash
source ~/.bashrc
```

### Step 2: After Training Completes

```bash
# Stop training
# Then move the data
mv ~/.cache/nanochat $NANOCHAT_ROOT/.cache-nanochat

# Verify it moved
ls -la $NANOCHAT_ROOT/.cache-nanochat/
```

Future training runs will automatically use the new location!

---

## Option 2: Move Now (If Training Can Be Stopped)

**⚠️ Only do this if you can stop training!**

```bash
# 1. Stop training
pkill -f "python.*base_train"

# 2. Wait a moment for processes to stop
sleep 5

# 3. Move the data
mv ~/.cache/nanochat $NANOCHAT_ROOT/.cache-nanochat

# 4. Set environment variable
export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat

# 5. Add to ~/.bashrc for persistence
echo 'export NANOCHAT_BASE_DIR=$NANOCHAT_ROOT/.cache-nanochat' >> ~/.bashrc

# 6. Verify
python3 -c "from nanochat.common import get_base_dir; print(get_base_dir())"
# Should show: $NANOCHAT_ROOT/.cache-nanochat

# 7. Restart training with new location
```

---

## Option 3: Modify Code to Default to Project Folder

We can modify `nanochat/common.py` to automatically use the project folder:

```python
def get_base_dir():
    # Check for environment variable first
    if os.environ.get("NANOCHAT_BASE_DIR"):
        nanochat_dir = os.environ.get("NANOCHAT_BASE_DIR")
    else:
        # Try to find project folder
        import inspect
        try:
            # Get the directory of the nanochat package
            nanochat_package_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            # Use .cache-nanochat in project root
            nanochat_dir = os.path.join(nanochat_package_dir, ".cache-nanochat")
        except:
            # Fallback to ~/.cache/nanochat
            home_dir = os.path.expanduser("~")
            cache_dir = os.path.join(home_dir, ".cache")
            nanochat_dir = os.path.join(cache_dir, "nanochat")
    os.makedirs(nanochat_dir, exist_ok=True)
    return nanochat_dir
```

---

## Recommended Approach

**Use Option 1** (move after training completes):
1. Set environment variable now
2. Move data after training finishes
3. Future runs automatically use project folder
4. Safest - no risk to current training

---

## Benefits

✅ **Frees 110GB on root disk**  
✅ **Data stays with project** (easier to backup/manage)  
✅ **More space available** (436GB free on data drive)  
✅ **Better organization** (all project data in one place)

---

## Verification

After moving, verify:

```bash
# Check new location
ls -lh $NANOCHAT_ROOT/.cache-nanochat/

# Check nanoChat finds it
python3 -c "from nanochat.common import get_base_dir; print('Cache dir:', get_base_dir())"

# Check disk space
df -h / $EXTERNAL_DRIVE
```

---

**Status:** Ready to implement  
**Recommendation:** Option 1 (set env var now, move after training)

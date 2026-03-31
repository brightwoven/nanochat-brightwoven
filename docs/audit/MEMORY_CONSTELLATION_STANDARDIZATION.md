# Memory Constellation Path Standardization

**Date:** 2025-12-22  
**Status:** ✅ Standardized - All components now use the same location

---

## Problem

Memory constellation files were being saved to **two different locations**:

1. **Old location:** `{project_root}/collaborative_journals/shared/memory_constellation.json`
   - Used by `base_train.py` (hardcoded path)
   - 1 node (outdated)

2. **New location:** `{base_dir}/collaborative_journals/shared/memory_constellation.json`
   - Used by `exploration_server.py` (via `get_base_dir()`)
   - 12 nodes (current, active)

This caused confusion and potential data loss.

---

## Solution

### ✅ Standardized Path Function

Created `get_memory_constellation_path()` in `nanochat/common.py`:
- Returns: `{base_dir}/collaborative_journals/shared/memory_constellation.json`
- Uses `get_base_dir()` which defaults to `.cache-nanochat/` in project root
- Ensures all components use the **same file**

### ✅ Updated Components

1. **`nanochat/common.py`**
   - Added `get_memory_constellation_path()` function
   - Centralized path management

2. **`scripts/exploration_server.py`**
   - Updated to use shared function from `nanochat.common`
   - All memory operations now use standardized path

3. **`scripts/base_train.py`**
   - Changed from hardcoded `script_dir / "collaborative_journals" / "shared"`
   - Now uses `get_memory_constellation_path()` from `nanochat.common`
   - Training and exploration server now share the same file

### ✅ Migration Script

Created `scripts/migrate_memory_to_standard_location.py`:
- Finds memory constellations in old locations
- Merges them into standardized location
- Renames old files (doesn't delete, for safety)
- Ensures no data loss

---

## Standardized Location

**Path:** `{base_dir}/collaborative_journals/shared/memory_constellation.json`

Where `{base_dir}` is:
- Default: `.cache-nanochat/` in project root
- Can be overridden with `NANOCHAT_BASE_DIR` environment variable
- Fallback: `~/.cache/nanochat/`

**Full path example:**
```
$NANOCHAT_ROOT/.cache-nanochat/collaborative_journals/shared/memory_constellation.json
```

---

## Benefits

1. ✅ **Single source of truth** - One file, one location
2. ✅ **No overwrites** - Merge logic prevents data loss
3. ✅ **Easy access** - All components can find it
4. ✅ **Persistent** - Saved to hard drive, not `/tmp`
5. ✅ **Backed up** - Automatic backups in `memory_constellation_backups/`

---

## Migration

To migrate existing files:

```bash
cd $NANOCHAT_ROOT
python scripts/migrate_memory_to_standard_location.py
```

This will:
- Find all memory constellation files
- Merge them into standardized location
- Rename old files (keep as backup)
- Preserve all data

---

## Verification

After migration, verify everything works:

```bash
# Check standardized location
cat .cache-nanochat/collaborative_journals/shared/memory_constellation.json | jq '.nodes | length'

# Check API endpoint
curl http://localhost:8001/memory/constellation | jq '.constellation.nodes | length'

# Both should show the same number!
```

---

## Files Modified

1. ✅ `nanochat/common.py` - Added `get_memory_constellation_path()`
2. ✅ `scripts/exploration_server.py` - Uses shared function
3. ✅ `scripts/base_train.py` - Uses shared function
4. ✅ `scripts/migrate_memory_to_standard_location.py` - New migration script

---

## Status

✅ **Complete** - All components now use the same standardized location.

No more confusion, no more data loss, everything in one place! 🎉


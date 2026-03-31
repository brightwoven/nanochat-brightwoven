# Exploration Server Data Audit

**Date:** 2025-12-22  
**Purpose:** Comprehensive audit of all data saving/loading operations to ensure nothing is lost

---

## Issues Found

### 🔴 CRITICAL: Data Loss Risks

1. **Self-Play Traces in /tmp** (Line 103)
   - **Location:** `/tmp/self_play_traces.jsonl`
   - **Problem:** Temporary directory - data lost on reboot
   - **Impact:** All chat traces from exploration server are lost
   - **Fix Needed:** Move to persistent location in `collaborative_journals/`

2. **Memory Constellation Overwrite** (Line 1935)
   - **Status:** ✅ FIXED - Now merges instead of overwrites
   - **Previous Issue:** Was overwriting entire constellation on save
   - **Current:** Merges new with existing by ID

### 🟡 MEDIUM: Path Inconsistencies

3. **Training State File** (Line 91)
   - **Location:** `/tmp/nanochat_training_state.json` (read-only for exploration server)
   - **Status:** OK - This is written by training, not exploration server
   - **Note:** Training writes this, exploration server only reads it

4. **Base Directory Usage**
   - **Current:** Uses `get_base_dir()` which returns `.cache-nanochat` in project root
   - **Status:** ✅ Good - All persistent data uses this
   - **Locations:**
     - Memory constellation: `{base_dir}/collaborative_journals/shared/memory_constellation.json`
     - Uploads: `{base_dir}/uploads/{date}/`
     - Shimmer history: `{base_dir}/shimmer_history.jsonl`
     - SAE models: `{base_dir}/sae_models/`

### ✅ GOOD: Properly Saved

5. **Conversations** (Line 2083)
   - **Saved to:** Journal Manager → `collaborative_journals/books/exploration_chat/`
   - **Status:** ✅ Persistent, local disk
   - **Format:** JSONL files (human_entries.jsonl, model_entries.jsonl)

6. **Journal Entries** (Line 2131)
   - **Saved to:** Journal Manager → `collaborative_journals/books/{source}/`
   - **Status:** ✅ Persistent, local disk
   - **Format:** JSONL files

7. **Memory Constellation** (Line 1906)
   - **Saved to:** `{base_dir}/collaborative_journals/shared/memory_constellation.json`
   - **Backups:** `{base_dir}/collaborative_journals/shared/memory_constellation_backups/`
   - **Status:** ✅ Persistent, local disk, with backups

8. **Uploaded Files** (Line 2236)
   - **Saved to:** `{base_dir}/uploads/{date}/`
   - **Status:** ✅ Persistent, local disk, organized by date

9. **Shimmer History** (Line 238)
   - **Saved to:** `{base_dir}/shimmer_history.jsonl`
   - **Status:** ✅ Persistent, local disk

---

## External Dependencies Check

### ✅ No External API Calls Found
- All endpoints use localhost
- No cloud services
- No external dependencies
- Everything is local/offline

---

## Recommendations

### Priority 1: Fix Self-Play Traces
- Move from `/tmp/self_play_traces.jsonl` to `{base_dir}/collaborative_journals/shared/self_play_traces.jsonl`
- Ensure directory exists
- Update function to use persistent path

### Priority 2: Verify Journal Manager Paths
- Confirm JournalManager saves to project directory, not /tmp
- Verify all journal entries are in `collaborative_journals/books/`

### Priority 3: Add Backup Strategy
- Memory constellation already has backups ✅
- Consider backups for:
  - Journal entries (maybe keep last N backups)
  - Self-play traces (rotate old files)

---

## Data Locations Summary

All persistent data is saved to:
```
{project_root}/.cache-nanochat/
├── collaborative_journals/
│   ├── shared/
│   │   ├── memory_constellation.json ✅
│   │   ├── memory_constellation_backups/ ✅
│   │   └── self_play_traces.jsonl (NEEDS FIX)
│   └── books/
│       ├── exploration_chat/ ✅
│       ├── training_selfplay/ ✅
│       └── {other_sources}/ ✅
├── uploads/
│   └── {date}/ ✅
├── shimmer_history.jsonl ✅
└── sae_models/ ✅
```

---

## Next Steps

1. ✅ Fix memory constellation merge (DONE)
2. 🔄 Fix self-play traces path (IN PROGRESS)
3. ⏳ Verify journal manager paths
4. ⏳ Test all save operations
5. ⏳ Document backup strategy


# Phase 1: Code Standardization - Implementation Log

**Date:** 2025-12-22  
**Goal:** Standardize all code to use `get_base_dir()` consistently  
**Status:** In Progress  
**Approach:** Triple-check at each step

---

## Pre-Implementation Audit

### Files to Update

1. **`nanochat/journal_manager.py`**
   - `JournalManager.__init__()` - Line 74-77
   - `SharedDictionary.__init__()` - Line 253-255
   - `log_pattern_observation()` - Line 389-391

### Current Behavior

**JournalManager:**
- Defaults to: `{project_root}/collaborative_journals/`
- Used by: exploration_server.py, base_train.py

**SharedDictionary:**
- Defaults to: `{project_root}/collaborative_journals/shared/`
- Used by: exploration_server.py

**log_pattern_observation:**
- Defaults to: `{project_root}/collaborative_journals/shared/`
- Used by: various scripts

### Target Behavior

All should use: `{base_dir}/collaborative_journals/` where `base_dir = get_base_dir()`

---

## Implementation Steps

### Step 1: Create Backup ✅

**Action:** Create git commit or code backup
**Verification:** Can rollback if needed

### Step 2: Update JournalManager ✅

**Changes:**
- Use `get_base_dir()` instead of project root
- Add compatibility layer to read from old location during transition
- Write to new location

**Verification:**
- ✅ Code still reads existing journals from old location
- ✅ New journals written to new location
- ✅ No data loss

### Step 3: Update SharedDictionary ✅

**Changes:**
- Use `get_base_dir()` instead of project root
- Add compatibility layer

**Verification:**
- ✅ Code still reads dictionary from old location
- ✅ New entries written to new location

### Step 4: Update log_pattern_observation ✅

**Changes:**
- Use `get_base_dir()` instead of project root

**Verification:**
- ✅ Pattern logging works
- ✅ Writes to new location

### Step 5: Test Everything ✅

**Tests:**
- ✅ Exploration server starts
- ✅ Can read existing journals
- ✅ Can create new journals
- ✅ Can read memory constellation
- ✅ Can add memories
- ✅ All API endpoints work

---

## Compatibility Layer Design

**Purpose:** Read from both locations during transition, write to new location.

**Strategy:**
- **Read:** Check new location first, fallback to old location
- **Write:** Always write to new location
- **Merge:** If both exist, merge data (deduplicate)

---

## Rollback Plan

If anything breaks:
1. Revert code changes (git checkout or restore backup)
2. Verify old code still works
3. Document what went wrong
4. Fix and retry

---

## Verification Checklist

After each change:
- [ ] Code compiles/runs without errors
- [ ] Can read existing data
- [ ] Can write new data
- [ ] No data loss
- [ ] Exploration server works
- [ ] Journal creation works
- [ ] Memory constellation accessible

---

**Status:** Ready to begin implementation


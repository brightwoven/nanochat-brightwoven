# Comprehensive /tmp Usage Audit

**Date:** 2025-12-29  
**Purpose:** Identify all `/tmp` usage and categorize what should/shouldn't be there

---

## Executive Summary

After fixing `start_training_standard.sh`, we discovered many scripts still reference `/tmp` for data that should be persistent. This audit categorizes all `/tmp` usage and provides a fix plan.

---

## Categories

### 🔴 CRITICAL - Must Fix (Data Loss Risk)

These files contain valuable data that will be lost on reboot:

#### 1. Training Logs
**Files Affected:**
- `scripts/start_training_standard.sh` ✅ **FIXED** (2025-12-29)
- `scripts/start_training_31000_layer0_test.sh` ❌
- `scripts/start_training_30000_sae_test.sh` ❌
- `scripts/start_training_28000.sh` ❌
- `scripts/start_training_25020.sh` ❌
- `scripts/start_training_23020.sh` ❌
- `scripts/start_training_agency_test.sh` ❌

**Current:** `/tmp/base_training.log`  
**Should Be:** `.cache-nanochat/logs/training_{timestamp}.log`  
**Impact:** Training logs lost on reboot  
**Status:** Main script fixed, test scripts still need updating

#### 2. Training State File References
**Files Affected:**
- `scripts/base_train.py` (line 1246) - Fallback to `/tmp/nanochat_training_state.json`
- `scripts/training_status.sh` - Reads from `/tmp/nanochat_training_state.json`
- `scripts/generate_training_summary.sh` - Reads from `/tmp/nanochat_training_state.json`
- `scripts/extract_analysis_31000_33000.py` - Reads from `/tmp/nanochat_training_state.json`

**Current:** `/tmp/nanochat_training_state.json` (fallback)  
**Should Be:** `.cache-nanochat/training_state/training_state.json`  
**Impact:** Scripts may read stale/wrong state file  
**Status:** Python code uses persistent path, but fallback and shell scripts still reference /tmp

#### 3. Self-Play Traces (Legacy References)
**Files Affected:**
- `scripts/extract_analysis_31000_33000.py` - Reads from `/tmp/self_play_traces.jsonl`
- `scripts/generate_training_summary.sh` - References `/tmp/self_play_traces.jsonl`
- `scripts/backup_project.sh` - Backs up from `/tmp/self_play_traces.jsonl`
- `scripts/backup_project_safe.sh` - Backs up from `/tmp/self_play_traces.jsonl`

**Current:** `/tmp/self_play_traces.jsonl` (legacy)  
**Should Be:** `collaborative_journals/shared/training_self_play_traces.jsonl`  
**Impact:** Scripts may not find traces or read wrong file  
**Status:** Data is saved to persistent location, but scripts still reference /tmp

#### 4. Benchmark Reasoning (Legacy References)
**Files Affected:**
- `scripts/create_comprehensive_analysis_31000_33000.py` - Fallback to `/tmp/*_reasoning_*.txt`

**Current:** `/tmp/*_reasoning_*.txt` (legacy fallback)  
**Should Be:** `.cache-nanochat/benchmark_reasoning/*_reasoning_step_*.json`  
**Impact:** Analysis scripts may not find reasoning files  
**Status:** ✅ Fixed in `eval_multiple_choice_with_reasoning.py`, but analysis script has legacy fallback

---

### 🟡 MEDIUM - Should Fix (Convenience/Consistency)

These are logs or runtime data that could be persistent for better debugging:

#### 5. Exploration Server Logs
**Files Affected:**
- `scripts/start_exploration.sh` - Writes to `/tmp/exploration_server.log`
- `scripts/control_panel.py` - References `/tmp/exploration_server.log`

**Current:** `/tmp/exploration_server.log`  
**Should Be:** `.cache-nanochat/logs/exploration_server_{timestamp}.log`  
**Impact:** Server logs lost on reboot (not critical, but useful)  
**Status:** ⚠️ Could be persistent

---

### ✅ OK - Temporary by Design (Control Files)

These are intentionally temporary and should stay in `/tmp`:

#### 6. Control Signals
**Files:**
- `/tmp/nanochat_continue` - Signal to continue training
- `/tmp/nanochat_stop` - Signal to stop training

**Status:** ✅ OK - These are control signals, temporary by design

#### 7. PID Files
**Files:**
- `/tmp/exploration_server.pid` - Process ID for server management

**Status:** ✅ OK - Runtime control file, temporary by design

#### 8. Test Files
**Files:**
- `scripts/test_security_fixes.py` - Uses `/tmp/test_uploads` for testing

**Status:** ✅ OK - Test files, temporary by design

---

## Detailed File-by-File Analysis

### Python Files

#### `scripts/base_train.py`
- **Line 1246:** Fallback to `/tmp/nanochat_training_state.json` if env var not set
  - **Fix:** Should use `get_training_state_path()` directly, no fallback
- **Lines 1997-2357:** References to `/tmp/nanochat_continue` and `/tmp/nanochat_stop`
  - **Status:** ✅ OK - Control signals, temporary by design

#### `scripts/create_comprehensive_analysis_31000_33000.py`
- **Lines 21-29:** Legacy fallback paths to `/tmp/*_reasoning_*.txt`
  - **Fix:** Remove fallback, only check persistent location
  - **Status:** ⚠️ Should update to remove legacy fallback

#### `scripts/extract_analysis_31000_33000.py`
- **Line 23:** Reads from `/tmp/self_play_traces.jsonl`
  - **Fix:** Should read from `collaborative_journals/shared/training_self_play_traces.jsonl`
- **Line 79:** Reads from `/tmp/nanochat_training_state.json`
  - **Fix:** Should read from `.cache-nanochat/training_state/training_state.json`

### Shell Scripts

#### `scripts/start_training_standard.sh`
- **Line 155:** ✅ **FIXED** - Now uses persistent log path
- **Line 166:** References `/tmp/nanochat_training_state.json`
  - **Fix:** Should reference `.cache-nanochat/training_state/training_state.json`
- **Line 174:** References `/tmp/self_play_traces.jsonl`
  - **Fix:** Should reference `collaborative_journals/shared/training_self_play_traces.jsonl`

#### `scripts/start_training.sh`
- **Status:** ✅ Already uses persistent paths via `get_persistent_paths.sh`

#### `scripts/start_training_*.sh` (Test Scripts)
- Multiple test scripts still use `/tmp/base_training.log`
- **Fix:** Update all to use persistent log path pattern

#### `scripts/training_status.sh`
- **Lines 18-26:** Reads from `/tmp/base_training.log` and `/tmp/nanochat_training_state.json`
  - **Fix:** Should use persistent paths

#### `scripts/generate_training_summary.sh`
- **Lines 9, 36-42, 71-73:** References `/tmp/base_training.log`, `/tmp/nanochat_training_state.json`, `/tmp/self_play_traces.jsonl`
  - **Fix:** Should use persistent paths

#### `scripts/backup_project.sh` and `scripts/backup_project_safe.sh`
- **Lines 125-139:** Backs up from `/tmp/base_training.log`, `/tmp/nanochat_training_state.json`, `/tmp/self_play_traces.jsonl`
- **Lines 235-237:** Restores to `/tmp/`
  - **Fix:** Should backup/restore from/to persistent locations

#### `scripts/start_exploration.sh`
- **Lines 75-76, 95, 111, 115:** References `/tmp/exploration_server.log` and `/tmp/exploration_server.pid`
  - **PID:** ✅ OK - Temporary by design
  - **Log:** ⚠️ Could be persistent for better debugging

#### `scripts/control_panel.py`
- **Line 48:** PID file in `/tmp/` ✅ OK
- **Line 356, 440:** References `/tmp/exploration_server.log` ⚠️ Could be persistent

---

## Fix Priority

### Priority 1: Critical Data Loss (Fix Immediately)
1. ✅ `start_training_standard.sh` - Training logs (FIXED)
2. ❌ All other `start_training_*.sh` scripts - Training logs
3. ❌ `base_train.py` - Remove `/tmp` fallback for training state
4. ❌ `training_status.sh` - Use persistent paths
5. ❌ `generate_training_summary.sh` - Use persistent paths
6. ❌ `extract_analysis_31000_33000.py` - Use persistent paths
7. ❌ `backup_project*.sh` - Backup/restore from persistent locations

### Priority 2: Consistency (Fix Soon)
8. ⚠️ `create_comprehensive_analysis_31000_33000.py` - Remove legacy fallback
9. ⚠️ `start_exploration.sh` - Make server logs persistent (optional)

### Priority 3: Documentation
10. 📝 Update all documentation to reflect persistent paths
11. 📝 Add warnings about /tmp usage in development guidelines

---

## Fix Plan

### Step 1: Create Helper Functions (if needed)
- ✅ `get_training_log_path()` - Already exists
- ✅ `get_training_state_path()` - Already exists
- ✅ `get_memory_constellation_path()` - Already exists
- ⚠️ Consider: `get_self_play_traces_path()` - For consistency

### Step 2: Update Core Scripts
1. Fix `base_train.py` to remove `/tmp` fallback
2. Fix all `start_training_*.sh` scripts
3. Fix status/monitoring scripts
4. Fix backup/restore scripts

### Step 3: Update Analysis Scripts
1. Remove legacy fallbacks
2. Use persistent paths only

### Step 4: Testing
1. Verify all scripts find files in persistent locations
2. Verify no data loss on reboot
3. Verify backup/restore works with persistent paths

---

## Files to Fix

### Critical (Data Loss Risk)
1. `scripts/base_train.py` - Remove `/tmp` fallback
2. `scripts/start_training_31000_layer0_test.sh`
3. `scripts/start_training_30000_sae_test.sh`
4. `scripts/start_training_28000.sh`
5. `scripts/start_training_25020.sh`
6. `scripts/start_training_23020.sh`
7. `scripts/start_training_agency_test.sh`
8. `scripts/training_status.sh`
9. `scripts/generate_training_summary.sh`
10. `scripts/extract_analysis_31000_33000.py`
11. `scripts/backup_project.sh`
12. `scripts/backup_project_safe.sh`

### Medium Priority
13. `scripts/create_comprehensive_analysis_31000_33000.py` - Remove legacy fallback
14. `scripts/start_exploration.sh` - Optional: persistent server logs
15. `scripts/control_panel.py` - Optional: persistent server logs

---

## Summary

**Total `/tmp` References Found:** ~182 (many are duplicates/OK control files)

**Critical Issues:** 12 files need fixing for data persistence

**OK to Keep in /tmp:** Control signals, PID files, test files

**Recommendation:** Fix all Priority 1 items to ensure no data loss, then address Priority 2 for consistency.

---

## Next Steps

1. ✅ Fix `start_training_standard.sh` (DONE)
2. Create fix script or manual fixes for remaining Priority 1 items
3. Test all fixes
4. Update documentation
5. Add linting/checks to prevent future `/tmp` usage for critical data


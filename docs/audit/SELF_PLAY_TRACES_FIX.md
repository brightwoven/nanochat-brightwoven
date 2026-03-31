# Self-Play Traces Fix - CRITICAL DATA LOSS PREVENTION

**Date:** 2025-12-22  
**Severity:** 🔴 CRITICAL - Training data was being lost!

---

## The Problem

**OH NO!** Self-play traces (training data!) were being saved to `/tmp/self_play_traces.jsonl` which:
- Gets cleared on reboot
- Gets cleared by system cleanup
- Is temporary storage
- **TRAINING DATA WAS BEING LOST!** 😱

---

## What Was Happening

### Training Self-Play Traces
- **Location:** `/tmp/self_play_traces.jsonl` ❌
- **Contains:** Full self-play reflections, context, commands, step info
- **Status:** LOST ON REBOOT

### Exploration Server Self-Play Traces  
- **Location:** `/tmp/self_play_traces.jsonl` ❌
- **Contains:** Chat conversations with model responses
- **Status:** LOST ON REBOOT

---

## The Good News

✅ **Journal entries ARE being saved!**
- Training self-play journal entries go to: `collaborative_journals/books/training_selfplay/`
- These are persistent and safe ✅
- But the raw trace files with full context were being lost ❌

---

## Fixes Applied

### 1. Training Self-Play Traces (base_train.py)
- **Old:** `/tmp/self_play_traces.jsonl`
- **New:** `collaborative_journals/shared/training_self_play_traces.jsonl`
- **Status:** ✅ FIXED

### 2. Exploration Server Self-Play Traces (exploration_server.py)
- **Old:** `/tmp/self_play_traces.jsonl`
- **New:** `collaborative_journals/shared/self_play_traces.jsonl`
- **Status:** ✅ FIXED

### 3. BRB Detection (base_train.py)
- **Old:** Read from `/tmp/self_play_traces.jsonl`
- **New:** Read from `collaborative_journals/shared/training_self_play_traces.jsonl`
- **Status:** ✅ FIXED

---

## What's Saved Now

### Training Self-Play Data:
1. ✅ **Journal Entries** → `collaborative_journals/books/training_selfplay/`
   - `model_entries.jsonl` - All journal entries from self-play
   - `conversation_log.jsonl` - Full conversation logs
   - **Status:** Already persistent ✅

2. ✅ **Raw Traces** → `collaborative_journals/shared/training_self_play_traces.jsonl`
   - Full reflections with context
   - Commands parsed
   - Step information
   - **Status:** NOW persistent ✅

### Exploration Server Self-Play Data:
1. ✅ **Raw Traces** → `collaborative_journals/shared/self_play_traces.jsonl`
   - Chat messages + model responses
   - **Status:** NOW persistent ✅

---

## Migration Needed?

If you have existing traces in `/tmp/self_play_traces.jsonl`, you should:
1. Check if file exists: `ls -lah /tmp/self_play_traces.jsonl`
2. If it exists, copy to persistent location:
   ```bash
   mkdir -p collaborative_journals/shared/
   cp /tmp/self_play_traces.jsonl collaborative_journals/shared/training_self_play_traces.jsonl
   ```

---

## Impact

**Before Fix:**
- ❌ Training self-play traces: LOST on reboot
- ❌ Exploration server traces: LOST on reboot
- ✅ Journal entries: SAFE (already persistent)

**After Fix:**
- ✅ Training self-play traces: PERSISTENT
- ✅ Exploration server traces: PERSISTENT
- ✅ Journal entries: SAFE (already persistent)

---

## Files Modified

1. `scripts/base_train.py`
   - Line 509: Changed default trace_path to None, uses persistent location
   - Line 1826: Updated BRB detection to read from persistent location

2. `scripts/exploration_server.py`
   - Line 103: Changed default trace_path to None, uses persistent location

---

**All training data is now safely persisted! 🎉**


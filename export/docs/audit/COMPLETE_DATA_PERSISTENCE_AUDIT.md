# Complete Data Persistence Audit

**Date:** 2025-12-22  
**Question:** Why would training data go to /tmp? What about benchmarks?

---

## The Shocking Truth 😱

You're **absolutely right** - it's crazy that training data was going to `/tmp`! Here's what I found:

---

## 🔴 CRITICAL: What Was Being Lost

### 1. Self-Play Traces (TRAINING DATA!)
- **Location:** `/tmp/self_play_traces.jsonl`
- **Contains:** Full training reflections, context, commands, step info
- **Status:** ✅ **FIXED** - Now saves to `collaborative_journals/shared/training_self_play_traces.jsonl`
- **Impact:** This was **actual training data** being lost on reboot!

---

## 🟡 MEDIUM: What's Temporary (But Could Be Persistent)

### 2. Training Logs
- **Location:** `/tmp/base_training.log`
- **Contains:** Step-by-step training output, loss values, metrics
- **Status:** ⚠️ Still in /tmp
- **Why:** Standard practice for logs, but these are valuable
- **Recommendation:** Should save to `logs/training_{timestamp}.log`

### 3. Training State File
- **Location:** `/tmp/nanochat_training_state.json`
- **Contains:** Current step, loss, understanding insights (runtime state)
- **Status:** ⚠️ Temporary but OK
- **Why:** It's runtime state for exploration server
- **Note:** Understanding insights ARE saved to journal entries (persistent)
- **Recommendation:** Could be persistent, but journal entries capture important parts

---

## ✅ SAFE: What's Already Persistent

### 4. Benchmark Results ✅
- **Base Eval:** `{base_dir}/base_eval/{model_slug}.csv` ✅
- **Chat Eval (via exploration server):** `benchmark_results/{model_tag}_step_{step}_{timestamp}/output.log` ✅
- **Chat Eval (direct):** Only prints to stdout ⚠️ (but exploration server captures it)
- **Status:** ✅ Safe when run via exploration server, ⚠️ only stdout if run directly

### 5. Report System ✅
- **Location:** `{base_dir}/report/`
- **Contains:** Training reports, evaluation results
- **Status:** ✅ Persistent
- **Files:** `base-model-evaluation.md`, `chat-evaluation-*.md`, etc.

### 6. Journal Entries ✅
- **Location:** `collaborative_journals/books/training_selfplay/`
- **Contains:** All self-play journal entries, reflections
- **Status:** ✅ Persistent (97 entries found!)
- **Files:** `model_entries.jsonl`, `conversation_log.jsonl`

### 7. Memory Constellation ✅
- **Location:** `collaborative_journals/shared/memory_constellation.json`
- **Backups:** `collaborative_journals/shared/memory_constellation_backups/`
- **Status:** ✅ Persistent (with backups)

### 8. Model Checkpoints ✅
- **Location:** `~/.cache/nanochat/base_checkpoints/{model_tag}/`
- **Contains:** Model weights, optimizer state, metadata
- **Status:** ✅ Persistent

### 9. Conversations ✅
- **Location:** `collaborative_journals/books/exploration_chat/`
- **Status:** ✅ Persistent

---

## Why /tmp Was Used (The History)

Looking at the code, it seems like:
1. **Quick prototyping** - `/tmp` is convenient during development
2. **Standard practice** - Many scripts use `/tmp` for logs (but not data!)
3. **Copy-paste** - Code was probably copied from examples
4. **Not thinking about persistence** - Focus was on functionality, not data preservation
5. **"It's just traces"** - Probably thought traces were temporary debugging info, not training data

**But you're absolutely right** - training data should NEVER go to /tmp!

---

## What's Fixed

### ✅ Fixed Issues:
1. **Self-play traces** → Now persistent
2. **Memory constellation** → Now merges instead of overwrites
3. **Path errors** → Fixed string/Path type issues

### ⚠️ Still Temporary (But Less Critical):
1. **Training logs** → Still in /tmp (valuable but less critical than traces)
2. **Training state** → Still in /tmp (but journal entries capture important parts)

---

## Recommendations

### Priority 1: Already Fixed ✅
- Self-play traces → Persistent

### Priority 2: Should Fix
- **Training logs** → Should save to `logs/training_{timestamp}.log`
  - These contain valuable step-by-step history
  - Could be useful for analysis later

### Priority 3: Nice to Have
- **Training state file** → Could be persistent
  - But journal entries already capture important insights
  - This is just runtime state for exploration server

---

## The Real Issue

The problem wasn't just `/tmp` - it was **not treating training data as valuable**. During development, it's easy to use `/tmp` for "temporary" files, but:
- Self-play traces are **training data**
- Training logs are **valuable history**
- Everything should be persistent by default

**Good news:** The important stuff (journal entries, checkpoints, benchmarks) was already being saved properly. The self-play traces were the main casualty.

---

## Summary

**What was lost:**
- ❌ Self-play trace files (full reflections with context) - **FIXED NOW**

**What was safe:**
- ✅ Journal entries (already persistent - 97 entries found!)
- ✅ Model checkpoints (already persistent)
- ✅ Benchmark results (already persistent when run via exploration server)
- ✅ Memory constellation (already persistent)
- ✅ Report system (already persistent)

**What's temporary (but OK):**
- 🟡 Training logs (could be persistent but less critical)
- 🟡 Training state file (runtime state, journal entries capture important parts)

---

## The Fix

**All training data is now saved to persistent locations!** 🎉

The self-play traces (the actual training data) are now safe. Training logs are still in /tmp, but those are less critical - the important insights are in journal entries.

**No more training data to /tmp!** ✅


# /tmp Usage Audit - What's Actually Critical?

**Date:** 2025-12-22  
**Question:** Why is training data going to /tmp? What else is there?

---

## The Problem

**You're absolutely right** - it's crazy that training data would go to /tmp! Let me break down what's actually happening:

---

## What's in /tmp (and why it's there)

### 🔴 CRITICAL DATA (Should NOT be in /tmp)

1. **Self-Play Traces** ❌
   - **Location:** `/tmp/self_play_traces.jsonl`
   - **Contains:** Full training reflections, context, commands
   - **Status:** ✅ FIXED - Now saves to `collaborative_journals/shared/training_self_play_traces.jsonl`
   - **Why it was there:** Probably copied from a quick prototype/example

### 🟡 RUNTIME STATE (OK to be temporary, but could be persistent)

2. **Training State File** 🟡
   - **Location:** `/tmp/nanochat_training_state.json`
   - **Contains:** Current step, loss, understanding insights (runtime state)
   - **Status:** ⚠️ Temporary but OK - This is just runtime state for the exploration server
   - **Why it's there:** It's meant to be temporary - shows current training status
   - **Note:** Understanding insights ARE saved to journal entries (persistent)
   - **Recommendation:** Could save to persistent location, but not critical since journal entries capture the important parts

3. **Training Logs** 🟡
   - **Location:** `/tmp/base_training.log`
   - **Contains:** Training output, step progress, loss values
   - **Status:** ⚠️ Temporary but could be persistent
   - **Why it's there:** Standard practice for logs, but these are valuable
   - **Recommendation:** Should probably save to persistent location

### ✅ SAFE (Not critical data)

4. **Control Files** ✅
   - **Location:** `/tmp/nanochat_continue`, `/tmp/nanochat_stop`
   - **Contains:** Just control signals (file existence = command)
   - **Status:** ✅ OK - These are just signals, not data

5. **PID Files** ✅
   - **Location:** `/tmp/exploration_server.pid`
   - **Contains:** Process ID for server management
   - **Status:** ✅ OK - Just runtime info

6. **Server Logs** ✅
   - **Location:** `/tmp/exploration_server.log`
   - **Contains:** Server startup/shutdown logs
   - **Status:** ✅ OK - Just logs, not critical data

---

## What's Actually Saved Persistently (The Good News!)

### ✅ Benchmark Results
- **Location:** `benchmark_results/{model_tag}_step_{step}_{timestamp}/`
- **Status:** ✅ Persistent, organized by step
- **Files:** `output.log` with full benchmark results

### ✅ Base Evaluation Results
- **Location:** `{base_dir}/base_eval/{model_slug}.csv`
- **Status:** ✅ Persistent
- **Contains:** CORE metric, task accuracies

### ✅ Journal Entries
- **Location:** `collaborative_journals/books/training_selfplay/`
- **Status:** ✅ Persistent
- **Contains:** All self-play journal entries, reflections

### ✅ Memory Constellation
- **Location:** `collaborative_journals/shared/memory_constellation.json`
- **Status:** ✅ Persistent (with backups)

### ✅ Model Checkpoints
- **Location:** `~/.cache/nanochat/base_checkpoints/{model_tag}/`
- **Status:** ✅ Persistent
- **Contains:** Model weights, optimizer state, metadata

---

## Why /tmp Was Used (The History)

Looking at the code, it seems like:
1. **Quick prototyping** - `/tmp` is convenient for development
2. **Standard practice** - Many scripts use `/tmp` for logs
3. **Copy-paste** - Some code was probably copied from examples
4. **Not thinking about persistence** - Focus was on functionality, not data preservation

**But you're right** - training data should NEVER go to /tmp!

---

## Recommendations

### Priority 1: Already Fixed ✅
- Self-play traces → Now persistent

### Priority 2: Should Fix
- Training logs → Should save to `logs/training_{timestamp}.log` or similar
- Training state → Could save to persistent location (but journal entries already capture important parts)

### Priority 3: Nice to Have
- Server logs → Could be persistent
- PID files → Fine in /tmp (just runtime)

---

## The Real Issue

The problem wasn't just `/tmp` - it was **not thinking about data persistence** during development. Training data is valuable and should be treated as such!

**Good news:** The important stuff (journal entries, checkpoints, benchmarks) was already being saved properly. The self-play traces were the main casualty.

---

## Summary

**What was lost:**
- ❌ Self-play trace files (full reflections with context) - FIXED NOW

**What was safe:**
- ✅ Journal entries (already persistent)
- ✅ Model checkpoints (already persistent)
- ✅ Benchmark results (already persistent)
- ✅ Memory constellation (already persistent)

**What's temporary (but OK):**
- 🟡 Training state file (runtime state, journal entries capture important parts)
- 🟡 Training logs (could be persistent but less critical)

---

**The fix is in place - no more training data to /tmp!** 🎉


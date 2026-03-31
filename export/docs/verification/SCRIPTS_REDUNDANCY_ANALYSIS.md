# Scripts Redundancy Analysis

**Date:** December 12, 2025  
**Purpose:** Identify redundant or overlapping scripts in the `scripts/` directory

---

## 📊 Script Inventory

**Total Scripts:** 35 files
- **Python scripts:** 24
- **Shell scripts:** 11

---

## 🔍 Redundancy Analysis

### 1. Monitoring Scripts (7 scripts) ⚠️ **SIGNIFICANT OVERLAP**

#### Core Monitoring:
- **`monitor_progress.py`** ✅ **PRIMARY** - Full-featured monitor with live refresh, log parsing, GPU info, process info
- **`simple_monitor.py`** ⚠️ **WRAPPER** - Just calls `monitor_progress.py --simple`

#### Health/Status Checks:
- **`health_check.py`** ✅ **UNIQUE** - One-shot health check focused on state file and process status
- **`quick_progress.sh`** ⚠️ **OVERLAP** - Quick one-shot check (similar to health_check.py but bash-based)

#### Verification:
- **`verify_training_progress.sh`** ✅ **UNIQUE** - Comprehensive verification (process, GPU, log, errors, state, file access)
- **`monitor_training.sh`** ⚠️ **SIMPLE** - Very basic bash script that just polls state file

#### Testing:
- **`test_monitor.sh`** ✅ **UNIQUE** - Test script for monitor functionality

**Recommendation:**
- Keep: `monitor_progress.py`, `health_check.py`, `verify_training_progress.sh`, `test_monitor.sh`
- Consider consolidating: `simple_monitor.py` (wrapper), `quick_progress.sh` (overlaps with health_check), `monitor_training.sh` (very basic)

---

### 2. Understanding Extraction (3 scripts) ⚠️ **WRAPPER REDUNDANCY**

- **`extract_understanding.py`** ✅ **PRIMARY** - Unified extraction (supports `--last` and `--all`)
- **`extract_last_understanding.py`** ⚠️ **WRAPPER** - Just calls `extract_understanding.py --last`
- **`extract_understanding_insights.py`** ⚠️ **WRAPPER** - Just calls `extract_understanding.py --all`

**Recommendation:**
- Keep: `extract_understanding.py` (primary)
- Consider: Keep wrappers for backward compatibility, or document that they're wrappers and users can use primary directly

---

### 3. Diagnostic Scripts (3 scripts) ✅ **MOSTLY UNIQUE**

- **`debug_training_hang.py`** ✅ **UNIQUE** - Tests components individually (imports, data files, tokenizer, data loader, GPU) to diagnose hangs
- **`diagnose_training_setup.py`** ✅ **UNIQUE** - Pre-training setup check (data files, tokenizer, GPU, training state)
- **`check_gpu_memory.py`** ✅ **UNIQUE** - GPU memory checker with config suggestions

**Recommendation:**
- Keep all three - they serve different purposes:
  - `debug_training_hang.py` - Post-mortem diagnosis when training hangs
  - `diagnose_training_setup.py` - Pre-flight check before training
  - `check_gpu_memory.py` - Memory analysis and config suggestions

---

### 4. Training Start Scripts (2 scripts) ⚠️ **SPECIFIC VS GENERAL**

- **`start_training.sh`** ✅ **GENERAL** - Starts base training with configurable options
- **`start_training_from_3000.sh`** ⚠️ **SPECIFIC** - Hardcoded script to resume from step 3000

**Recommendation:**
- Keep: `start_training.sh` (general purpose)
- Consider: `start_training_from_3000.sh` could be replaced with `start_training.sh --resume_from_step=3000` or documented as example

---

### 5. Book Processing (2 scripts) ✅ **COMPLEMENTARY**

- **`add_books_to_training.py`** ✅ **UNIQUE** - Adds individual books or directories of books
- **`process_all_books.py`** ✅ **UNIQUE** - Processes all books from directory, handles ZIM files

**Recommendation:**
- Keep both - they serve different use cases:
  - `add_books_to_training.py` - For adding specific books
  - `process_all_books.py` - For batch processing with ZIM support

---

### 6. Chat/Web Interfaces (2 scripts) ✅ **CONFIRMED REDUNDANT**

- **`chat_web.py`** ❌ **SUPERSEDED** - Basic chat web interface (from original nanoChat)
- **`exploration_server.py`** ✅ **FULL-FEATURED** - Full exploration server with features, understanding, self-play, etc.

**Feature Comparison:**
- **`chat_web.py`**: Basic chat only, uses `nanochat/ui.html`, endpoints: `/`, `/chat/completions`, `/health`, `/stats`
- **`exploration_server.py`**: Chat + training monitoring + understanding insights + feature visualization + feature exploration + self-play + journal + shimmer layer, uses `nanochat/exploration_ui.html`, all endpoints from `chat_web.py` plus many more

**References Found:**
- `README.md` - Getting started guide (line 48)
- `run1000.sh` - Active reference (line 94)
- `speedrun.sh` - Commented out (line 117)
- `dev/runcpu.sh` - Commented out (line 75)

**Recommendation:**
- ✅ **`exploration_server.py` has ALL features of `chat_web.py` plus many more**
- ❌ **`chat_web.py` is redundant and can be removed**
- **Action:** Update references in README.md and run1000.sh to use `exploration_server.py` instead

---

### 7. Stop Scripts (2 scripts) ✅ **COMPLEMENTARY**

- **`stop_training.sh`** ✅ **UNIQUE** - Stops training (graceful or force)
- **`stop_exploration.sh`** ✅ **UNIQUE** - Stops exploration server

**Recommendation:**
- Keep both - they stop different processes

---

### 8. Core Training Scripts (5 scripts) ✅ **ALL UNIQUE**

- **`base_train.py`** ✅ - Base training
- **`mid_train.py`** ✅ - Mid-training
- **`chat_sft.py`** ✅ - SFT
- **`base_eval.py`** ✅ - Base model evaluation (CORE metric)
- **`base_loss.py`** ✅ - Base model loss evaluation and sampling

**Recommendation:**
- Keep all - core training pipeline

---

### 9. Chat/Evaluation Scripts (4 scripts) ✅ **ALL UNIQUE**

- **`chat_cli.py`** ✅ - CLI chat interface
- **`chat_eval.py`** ✅ - Chat model evaluation
- **`chat_rl.py`** ✅ - Reinforcement learning
- **`chat_web.py`** ⚠️ - See section 6 above

**Recommendation:**
- Keep all (except `chat_web.py` - see section 6)

---

### 10. Tokenizer Scripts (2 scripts) ✅ **ALL UNIQUE**

- **`tok_train.py`** ✅ - Train tokenizer
- **`tok_eval.py`** ✅ - Evaluate tokenizer

**Recommendation:**
- Keep both

---

### 11. SAE Scripts (1 script) ✅ **UNIQUE**

- **`train_sae.py`** ✅ - Train SAEs on model activations

**Recommendation:**
- Keep

---

### 12. Utility Scripts (2 scripts) ✅ **UNIQUE**

- **`download_more_shards.sh`** ✅ - Downloads more data shards
- **`test_exploration_features.py`** ✅ - Tests exploration server features

**Recommendation:**
- Keep both

---

### 13. Test Scripts (1 script) ✅ **UNIQUE**

- **`test_minimal_training.sh`** ✅ - Minimal test run for diagnosis

**Recommendation:**
- Keep

---

## 📋 Summary by Category

### ✅ Keep (No Redundancy)
- Core training: `base_train.py`, `mid_train.py`, `chat_sft.py`, `base_eval.py`, `base_loss.py`
- Chat: `chat_cli.py`, `chat_eval.py`, `chat_rl.py`
- Tokenizer: `tok_train.py`, `tok_eval.py`
- SAE: `train_sae.py`
- Books: `add_books_to_training.py`, `process_all_books.py`
- Diagnostics: `debug_training_hang.py`, `diagnose_training_setup.py`, `check_gpu_memory.py`
- Stop scripts: `stop_training.sh`, `stop_exploration.sh`
- Utilities: `download_more_shards.sh`, `test_exploration_features.py`, `test_minimal_training.sh`
- Primary monitors: `monitor_progress.py`, `health_check.py`, `verify_training_progress.sh`, `test_monitor.sh`
- Primary extraction: `extract_understanding.py`
- Start scripts: `start_training.sh`, `start_exploration.sh`

### ⚠️ Redundant/Wrapper Scripts (Consider Consolidating)
1. **`chat_web.py`** ❌ **CONFIRMED REDUNDANT** - Superseded by `exploration_server.py` (has all features plus more)
2. **`simple_monitor.py`** - Wrapper around `monitor_progress.py --simple`
3. **`extract_last_understanding.py`** - Wrapper around `extract_understanding.py --last`
4. **`extract_understanding_insights.py`** - Wrapper around `extract_understanding.py --all`
5. **`quick_progress.sh`** - Overlaps with `health_check.py` (bash vs Python)
6. **`monitor_training.sh`** - Very basic, overlaps with `monitor_progress.py`
7. **`start_training_from_3000.sh`** - Specific use case, could be example/documentation

---

## 🎯 Recommendations

### High Priority (Clear Redundancy)
1. **Understanding Extraction Wrappers:**
   - `extract_last_understanding.py` and `extract_understanding_insights.py` are just wrappers
   - **Option A:** Keep for backward compatibility, document they're wrappers
   - **Option B:** Remove and update any docs/scripts that reference them

2. **Simple Monitor:**
   - `simple_monitor.py` is just a wrapper
   - **Option A:** Keep for convenience
   - **Option B:** Document that users can call `monitor_progress.py --simple` directly

### Medium Priority (Functional Overlap)
3. **Quick Progress vs Health Check:**
   - `quick_progress.sh` (bash) and `health_check.py` (Python) do similar things
   - **Recommendation:** Keep both if bash version is faster/simpler, or consolidate to one

4. **Monitor Training vs Monitor Progress:**
   - `monitor_training.sh` is very basic compared to `monitor_progress.py`
   - **Recommendation:** Consider removing `monitor_training.sh` or enhancing it

5. **Chat Web vs Exploration Server:**
   - Need to verify if `chat_web.py` is still used
   - **Recommendation:** If `exploration_server.py` has all features, consider deprecating `chat_web.py`

### Low Priority (Specific Use Cases)
6. **Start Training from 3000:**
   - `start_training_from_3000.sh` is a specific use case
   - **Recommendation:** Keep as example, or document how to use `start_training.sh` with resume

---

## 📝 Detailed Comparison

### Monitoring Scripts Comparison

| Script | Type | Features | Use Case |
|--------|------|----------|----------|
| `monitor_progress.py` | Python | Full-featured, live refresh, log parsing, GPU, process | Primary monitoring tool |
| `simple_monitor.py` | Python | Wrapper for `--simple` mode | Convenience wrapper |
| `health_check.py` | Python | One-shot, state file focused | Quick health check |
| `quick_progress.sh` | Bash | One-shot, basic info | Quick bash check |
| `verify_training_progress.sh` | Bash | Comprehensive verification | Detailed diagnosis |
| `monitor_training.sh` | Bash | Very basic, just polls state | Minimal monitoring |
| `test_monitor.sh` | Bash | Tests monitor functionality | Testing/debugging |

**Overlap:**
- `simple_monitor.py` = wrapper
- `quick_progress.sh` ≈ `health_check.py` (different implementations, similar purpose)
- `monitor_training.sh` ≈ subset of `monitor_progress.py`

### Understanding Extraction Comparison

| Script | Purpose | Implementation |
|--------|---------|----------------|
| `extract_understanding.py` | Primary extraction tool | Full implementation, supports `--last` and `--all` |
| `extract_last_understanding.py` | Extract last understanding | Wrapper: calls `extract_understanding.py --last` |
| `extract_understanding_insights.py` | Extract all insights | Wrapper: calls `extract_understanding.py --all` |

**Overlap:**
- Last two are just wrappers around the first

---

## 🔍 Questions to Answer

1. ✅ **Is `chat_web.py` still used?** - **ANSWERED: NO**
   - `exploration_server.py` has ALL features of `chat_web.py` plus many more
   - Can be safely removed after updating references in README.md and run1000.sh

2. **Are the wrapper scripts referenced elsewhere?**
   - Check docs, other scripts, or workflows that might use them
   - If referenced, keep for backward compatibility
   - If not, consider removing

3. **Is `start_training_from_3000.sh` a one-off or pattern?**
   - If it's a pattern, consider making `start_training.sh` more flexible
   - If it's a one-off, keep as example/documentation

---

## 💡 Suggested Actions

### Immediate (Safe to Do)
1. ✅ **Remove `chat_web.py`** - Confirmed redundant, superseded by `exploration_server.py`
   - Update `README.md` line 48: change `chat_web` to `exploration_server`
   - Update `run1000.sh` line 94: change `chat_web` to `exploration_server`
2. **Document wrapper scripts** - Add comments/headers explaining they're wrappers

### After Verification
3. **Consider consolidating:**
   - `quick_progress.sh` → use `health_check.py` or enhance one
   - `monitor_training.sh` → use `monitor_progress.py` or remove
   - Understanding wrappers → document or remove if not referenced

### Keep for Now
- All core training scripts
- All diagnostic scripts (they serve different purposes)
- Book processing scripts (complementary)
- Stop scripts (different targets)

---

## 📊 Statistics

**Total Scripts:** 35
- **Core/Unique:** ~25 scripts
- **Wrappers:** 3 scripts
- **Confirmed Redundant:** 1 script (`chat_web.py`)
- **Potential Redundancy:** 6 scripts

**Estimated Redundancy:** ~20-30% (7-10 scripts could potentially be consolidated)

---

## 🎯 Conclusion

**Most scripts are unique and serve specific purposes.** The main redundancies are:

1. **Chat web** (1) - ✅ **CONFIRMED REDUNDANT** - `chat_web.py` superseded by `exploration_server.py`
2. **Wrapper scripts** (3) - Convenience wrappers that could be documented or removed
3. **Monitoring overlap** (3-4) - Multiple ways to do similar monitoring tasks

**Recommendation:** 
- ✅ **Remove `chat_web.py`** - Confirmed redundant, update references first
- Keep wrapper scripts for now (backward compatibility)
- Document wrapper scripts clearly
- Consider consolidating monitoring scripts in future refactor

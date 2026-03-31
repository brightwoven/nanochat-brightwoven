# Project Tidy-Up & Fix List

This document lists items that need attention for tidying, fixing, or improving the codebase. **Nothing will be deleted** - this is just a review list for discussion.

---

## 🔴 High Priority Issues

### 1. **Hardcoded Log File Path in `extract_last_understanding.py`**
   - **Location**: `scripts/extract_last_understanding.py:127`
   - **Issue**: Hardcoded log file path `/tmp/medium_training_restart_1765129957.log` with timestamp
   - **Impact**: Script won't work for future training runs without manual editing
   - **Fix**: Make it a required argument or use pattern matching to find latest log

### 2. **Hardcoded `/tmp/` Paths Throughout Codebase**
   - **Locations**:
     - `scripts/exploration_server.py:78` - `--training-state-file` default
     - `scripts/extract_last_understanding.py:99` - state file default
     - `scripts/base_train.py:418, 544` - state file paths
     - `scripts/start_training.sh` - log paths
     - `scripts/stop_training.sh` - stop flag paths
     - `scripts/start_exploration.sh` - log paths
   - **Issue**: All use `/tmp/` which may not be appropriate for all systems
   - **Fix**: Consider using environment variables or configurable paths, or at least document the assumption

### 3. **Duplicate Understanding Extraction Scripts**
   - **Files**:
     - `scripts/extract_last_understanding.py` - Extracts last understanding from log
     - `scripts/extract_understanding_insights.py` - Extracts all understanding insights
   - **Issue**: Two scripts with similar purposes, unclear which to use when
   - **Fix**: Consolidate or clearly document when to use each, or merge functionality

### 4. **Hardcoded Books Directory Path**
   - **Location**: `scripts/process_all_books.py:7` (in docstring)
   - **Issue**: Example shows hardcoded path `$BRIGHTWOVEN_WORKSPACE/books`
   - **Fix**: Update docstring to use relative path or environment variable example

---

## 🟡 Medium Priority Issues

### 5. **TODO Comments That Need Addressing**
   - **Location**: `scripts/exploration_server.py:736`
     - `# TODO: Make feature_top_words layer-aware`
   - **Location**: `scripts/exploration_server.py:937`
     - `'topWords': []  # TODO: Add top words when we have feature analysis`
   - **Location**: `scripts/exploration_server.py:949`
     - `# TODO: Load from memory/co-occurrence data when SAEs are integrated`
   - **Location**: `scripts/base_train.py:327`
     - `# termination conditions (TODO: possibly also add loss explosions etc.)`
   - **Location**: `scripts/chat_eval.py:109`
     - `# TODO: remake the way this works`
   - **Location**: `scripts/chat_rl.py:40, 312`
     - `top_k = 50 # TODO: try None?`
     - `# TODO nicer` (config dict access)
   - **Location**: `scripts/chat_sft.py:256`
     - `# TODO nicer` (config dict access)
   - **Location**: `scripts/mid_train.py:216`
     - `# TODO: make sure saving across ranks is done correctly`
   - **Fix**: Either implement, document why deferred, or create GitHub issues

### 6. **Test Files in Root Directory**
   - **Files**:
     - `test_actual_training_progress.py`
     - `test_base_train_short.py`
     - `test_detailed_diagnosis.py`
     - `test_first_step_diagnosis.py`
     - `test_freeze_diagnosis.py`
     - `test_training_loop_diagnosis.py`
     - `test_understanding_diagnostic.py`
     - `test_understanding_gpu.py`
   - **Issue**: Test files scattered in root, should be in `tests/` directory
   - **Fix**: Move to `tests/` directory or create `tests/diagnostics/` subdirectory

### 7. **Inconsistent Error Handling**
   - **Location**: Multiple files
   - **Issue**: Some places use `logger.debug()` for errors, others use `print()`, some use `logger.warning()`
   - **Fix**: Standardize error handling approach (prefer logging over print for errors)

### 8. **Feature Top Words Cache Not Layer-Aware**
   - **Location**: `scripts/exploration_server.py:736-743`
   - **Issue**: Cache only works for layer 0, but features exist for layers 0, 6, 11
   - **Impact**: Performance issue - features for layers 6 and 11 always analyzed on-demand
   - **Fix**: Make cache layer-aware (use `(layer, feature_id)` as key)

---

## 🟢 Low Priority / Documentation Issues

### 9. **Many Status/Documentation Files**
   - **Files**: 
     - `CURRENT_STATUS.md`
     - `CURRENT_STATUS_AND_NEXT_STEPS.md`
     - `PHASE_0_STATUS.md`
     - `PHASE_0_RESULTS.md`
     - `SESSION_SUMMARY.md`
     - And many more...
   - **Issue**: Multiple status files that may be outdated or redundant
   - **Fix**: Consolidate or clearly mark which is the "current" status document

### 10. **Documentation File Organization**
   - **Issue**: 50+ markdown files in root directory, hard to navigate
   - **Suggestion**: Consider organizing into subdirectories:
     - `docs/guides/` - for guide files
     - `docs/status/` - for status/current state files
     - `docs/features/` - for feature documentation
   - **Note**: This is just organization, not deletion

### 11. **Outdated References in Documentation**
   - **Location**: `WORKSPACE_CLEANUP_PLAN.md` (if it exists in workspace root)
   - **Issue**: References `nanochat-master/` which has been renamed to `nanoChat-Brightwoven/`
   - **Fix**: Update references or mark file as historical

### 12. **Missing Type Hints**
   - **Location**: Various Python files
   - **Issue**: Some functions lack type hints, making code harder to understand
   - **Fix**: Add type hints gradually (low priority, code quality improvement)

### 13. **Inconsistent String Formatting**
   - **Location**: Multiple files
   - **Issue**: Mix of f-strings, `.format()`, and `%` formatting
   - **Fix**: Standardize on f-strings (Python 3.6+)

### 14. **Unused Imports**
   - **Location**: Various files
   - **Issue**: Some files may have unused imports
   - **Fix**: Run a linter or use `pyflakes`/`pylint` to identify and remove

---

## 📁 File Organization

### 15. **Python Cache Files (`__pycache__/`)**
   - **Location**: Multiple directories
   - **Issue**: Python bytecode cache files (should be in `.gitignore`)
   - **Status**: Likely already ignored, but visible in directory listings
   - **Note**: These are auto-generated, safe to ignore

### 16. **Test Script Organization**
   - **Issue**: Mix of diagnostic test scripts and actual unit tests
   - **Suggestion**: 
     - Keep unit tests in `tests/`
     - Move diagnostic scripts to `scripts/diagnostics/` or `dev/diagnostics/`

---

## 🔍 Code Quality

### 17. **Magic Numbers**
   - **Location**: Various files
   - **Issue**: Hardcoded numbers without explanation (e.g., `5000`, `20`, `100`)
   - **Fix**: Extract to named constants with comments

### 18. **Long Functions**
   - **Location**: `scripts/exploration_server.py` (1142 lines total)
   - **Issue**: Some functions may be too long
   - **Fix**: Consider breaking into smaller, focused functions

### 19. **Error Messages Could Be More Helpful**
   - **Location**: Various files
   - **Issue**: Some error messages are generic or don't suggest fixes
   - **Fix**: Add actionable error messages with suggestions

---

## 🚀 Future Improvements (Not Urgent)

### 20. **Configuration Management**
   - **Issue**: Configuration scattered across files, environment variables, and hardcoded values
   - **Suggestion**: Consider a centralized config system (but keep it simple per project philosophy)

### 21. **Logging Standardization**
   - **Issue**: Mix of `print()`, `logger.info()`, `logger.debug()`, `logger.warning()`
   - **Suggestion**: Establish logging guidelines and apply consistently

### 22. **API Documentation**
   - **Location**: `scripts/exploration_server.py`
   - **Issue**: FastAPI endpoints could benefit from OpenAPI/Swagger docs
   - **Suggestion**: FastAPI auto-generates these, just need to ensure endpoints are well-documented

---

## 📝 Notes

- **Nothing will be deleted** - this is just a review list
- Items are prioritized by impact and urgency
- Some items are "nice to have" improvements rather than bugs
- The project is functional - these are mostly polish and maintainability improvements

---

## Summary by Category

- **Critical Path Issues**: 4 items (hardcoded paths, duplicate scripts)
- **Code Quality**: 8 items (TODOs, organization, consistency)
- **Documentation**: 3 items (organization, outdated refs)
- **Future Improvements**: 3 items (config, logging, API docs)

**Total Items**: 22

---

## Recommended Order of Work

1. **Start with High Priority**: Fix hardcoded paths and consolidate duplicate scripts
2. **Then Medium Priority**: Address TODOs that block features, organize test files
3. **Finally Low Priority**: Documentation organization, code quality improvements

---

*Generated: Review of entire project structure and codebase*


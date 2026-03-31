# Project Cleanup Plan

## Overview
This plan organizes the project without deleting anything important. Files will be moved to organized directories, not deleted.

## Current State
- **80+ markdown files** in root directory
- **8 test files** in root directory (should be in `tests/`)
- Many status/troubleshooting documents that may be outdated
- Documentation scattered and hard to navigate

## Proposed Organization

### Keep in Root (Essential Documentation)
These are the main entry points and guides:
- `README.md` - Main project readme
- `PROJECT_GOALS_AND_APPROACH.md` - Core philosophy
- `QUICK_START_GUIDE.md` - Getting started
- `QUICK_REFERENCE.md` - Quick command reference
- `TRAINING_IMPROVEMENTS_SUMMARY.md` - Recent improvements
- `COMPREHENSIVE_REVIEW_SUMMARY.md` - Full review summary
- `TIDY_UP_LIST.md` - Known issues list
- `LICENSE` - License file

### Move to `docs/guides/` (User Guides)
- `BASE_TRAINING_EXPLAINED.md`
- `INTUITIVE_GUIDE.md`
- `HOW_CHAT_AND_TRAINING_WORK.md`
- `PHASE0_GUIDE.md`
- `SAE_TRAINING_GUIDE.md`
- `CONCEPT_FREEZING_GUIDE.md`
- `EXPLORATION_SERVER_GUIDE.md`
- `UNDERSTANDING_INTEGRATION_GUIDE.md`
- `CPU_TRAINING_SETUP.md`
- `DATA_PRESERVATION_GUIDE.md`
- `HOW_TO_MONITOR_PROGRESS.md`
- `HOW_TO_MONITOR_TRAINING.md`

### Move to `docs/features/` (Feature Documentation)
- `BIAS_CHECK_FEATURE.md`
- `BIAS_DETECTION_WITH_SAES.md`
- `CONSENT_CHECK_FEATURE.md`
- `CONSENT_CHECK_ENHANCED.md`
- `SECURITY_DETECTION_FEATURE.md`
- `SECURITY_AUDIT.md`
- `SECURITY_FIX.md`
- `JOURNAL_FEATURE.md`
- `FEATURE_CLICK_INTERACTION.md`
- `FEATURES_EXPLORER_STATUS.md`

### Move to `docs/status/` (Status & Troubleshooting - Historical)
These are snapshots of past states, useful for reference:
- `CURRENT_STATUS.md`
- `CURRENT_STATUS_AND_NEXT_STEPS.md`
- `CURRENT_TRAINING_STATUS.md`
- `PHASE_0_STATUS.md`
- `PHASE_0_RESULTS.md`
- `PHASE_0_START.md`
- `PHASE_0_TRAINING_STARTED.md`
- `TRAINING_STARTED.md`
- `TRAINING_RESTARTED.md`
- `TRAINING_ACTIVITY_CHECK.md`
- `TRAINING_LOGGING_EXPLAINED.md`
- `TRAINING_RUNS_ANALYSIS.md`
- `TRAINING_SITUATION_CLARIFIED.md`
- `TRAINING_STUCK_IN_COMPILATION.md`
- `TRAINING_VERIFICATION_RESULTS.md`
- `TRAINING_ISSUE_INVESTIGATION.md`
- `TRAINING_CRASH_ANALYSIS.md`
- `TRAINING_REVIEW.md`
- `TRAINING_GPU_MEMORY_NOTE.md`
- `EXPLORATION_SERVER_STOPPED.md`
- `GPU_USAGE_ANALYSIS.md`
- `MORNING_CHECK.md`
- `WHY_STATE_FILE_NOT_UPDATING.md`
- `VIEW_UNDERSTANDING_FROM_OVERNIGHT_RUN.md`
- `UNDERSTANDING_NEEDS_ATTENTION_INVESTIGATION.md`

### Move to `docs/analysis/` (Analysis & Results)
- `MODEL_BEHAVIOR_ANALYSIS.md`
- `MODEL_LEARNING_PATTERNS.md`
- `PATTERN_LEARNING_ANALYSIS.md`
- `UNDERSTANDING_INSIGHTS_ANALYSIS.md`
- `UNDERSTANDING_MODEL_BEHAVIOR.md`
- `INSIGHTS_WALKTHROUGH.md`
- `BEAUTIFUL_PATTERNS.md`
- `SAE_TEST_RESULTS.md`
- `TEST_RESULTS.md`
- `FREEZE_DIAGNOSIS.md`

### Move to `docs/plans/` (Planning Documents)
- `SAE_DURING_TRAINING_IDEAS.md`
- `SAE_FULL_TRAINING_PLAN.md`
- `SAE_QCF_ADAPTATION_PLAN.md`
- `TRAINING_WORKFLOW_PLAN.md`
- `DATA_DOWNLOAD_PLAN.md`
- `NEXT_STEPS_GUIDE.md`
- `NEXT_STEPS_ROADMAP.md`
- `OVERNIGHT_TRAINING_CHECKLIST.md`
- `START_TRAINING_NOW.md`
- `HYBRID_APPROACH_START.md`
- `PAUSE_AND_REVIEW.md`

### Move to `docs/technical/` (Technical Deep Dives)
- `TRAINING_CODE_WALKTHROUGH.md`
- `COMPLETE_PROJECT_OVERVIEW.md`
- `UNDERSTANDING_VS_SAES.md`
- `BIAS_DETECTION_WITH_SAES.md`
- `MONITOR_TROUBLESHOOTING.md`

### Move to `docs/misc/` (Miscellaneous)
- `SESSION_SUMMARY.md`
- `RECENT_CHANGES_REVIEW.md`
- `QUICK_DATA_ACCESS.md`
- `YOUR_SYSTEM_CONFIG.md`
- `YOUR_TRAINING_DATA.md`
- `POSITIVE_TRAINING_PHILOSOPHY.md`
- `COMPLETE_PROJECT_OVERVIEW.md` (if not in technical)

### Move to `tests/` (Test Files)
- `test_actual_training_progress.py`
- `test_base_train_short.py`
- `test_detailed_diagnosis.py`
- `test_first_step_diagnosis.py`
- `test_freeze_diagnosis.py`
- `test_training_loop_diagnosis.py`
- `test_understanding_diagnostic.py`
- `test_understanding_gpu.py`

### Move to `docs/ui/` (UI Documentation)
- `UI_IMPROVEMENTS_PLAN.md`
- `UI_IMPROVEMENTS_ADDED.md`
- `UI_TEST_PLAN.md`
- `UI_TEST_RESULTS.md`
- `SAE_UI_INTEGRATION_TEST.md`

### Keep as-is (Scripts & Config)
- All `.sh` scripts in root (they're meant to be there)
- `pyproject.toml`
- `uv.lock`

## Cleanup Script

I'll create a script that:
1. Creates the directory structure
2. Moves files to appropriate locations
3. Creates a `docs/README.md` explaining the organization
4. Does NOT delete anything

## Safety Measures

1. **Backup first**: We can create a backup before moving
2. **Dry run**: Show what would be moved before doing it
3. **Git friendly**: All moves are tracked by git
4. **Reversible**: Easy to undo if needed

## Questions to Answer

1. **Keep status files?** Some are clearly outdated - should we archive them or keep accessible?
2. **Test files**: Move all to `tests/` or create `tests/diagnostics/` subdirectory?
3. **Documentation depth**: Some docs might be redundant - should we consolidate?

## Next Steps

1. Review this plan
2. Approve or modify the organization
3. Run the cleanup script
4. Update any hardcoded paths in code that reference moved files


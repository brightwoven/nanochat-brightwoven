#!/bin/bash
# Organize documentation files into a clean structure
# This script MOVES files, it does NOT delete anything

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Create directory structure
echo "📁 Creating directory structure..."
mkdir -p docs/{guides,features,status,analysis,plans,technical,misc,ui}
mkdir -p tests/diagnostics

# Function to safely move a file
move_file() {
    local src="$1"
    local dest="$2"
    if [ -f "$src" ]; then
        echo "  Moving: $src -> $dest"
        mkdir -p "$(dirname "$dest")"
        mv "$src" "$dest"
    else
        echo "  ⚠️  Not found: $src"
    fi
}

echo ""
echo "📚 Moving documentation files..."
echo ""

# User Guides
echo "→ docs/guides/ (User Guides)"
for file in \
    BASE_TRAINING_EXPLAINED.md \
    INTUITIVE_GUIDE.md \
    HOW_CHAT_AND_TRAINING_WORK.md \
    PHASE0_GUIDE.md \
    SAE_TRAINING_GUIDE.md \
    CONCEPT_FREEZING_GUIDE.md \
    EXPLORATION_SERVER_GUIDE.md \
    UNDERSTANDING_INTEGRATION_GUIDE.md \
    CPU_TRAINING_SETUP.md \
    DATA_PRESERVATION_GUIDE.md \
    HOW_TO_MONITOR_PROGRESS.md \
    HOW_TO_MONITOR_TRAINING.md; do
    move_file "$file" "docs/guides/$file"
done

# Features
echo ""
echo "→ docs/features/ (Feature Documentation)"
for file in \
    BIAS_CHECK_FEATURE.md \
    BIAS_DETECTION_WITH_SAES.md \
    CONSENT_CHECK_FEATURE.md \
    CONSENT_CHECK_ENHANCED.md \
    SECURITY_DETECTION_FEATURE.md \
    SECURITY_AUDIT.md \
    SECURITY_FIX.md \
    JOURNAL_FEATURE.md \
    FEATURE_CLICK_INTERACTION.md \
    FEATURES_EXPLORER_STATUS.md; do
    move_file "$file" "docs/features/$file"
done

# Status & Troubleshooting (Historical)
echo ""
echo "→ docs/status/ (Status & Troubleshooting - Historical)"
for file in \
    CURRENT_STATUS.md \
    CURRENT_STATUS_AND_NEXT_STEPS.md \
    CURRENT_TRAINING_STATUS.md \
    PHASE_0_STATUS.md \
    PHASE_0_RESULTS.md \
    PHASE_0_START.md \
    PHASE_0_TRAINING_STARTED.md \
    TRAINING_STARTED.md \
    TRAINING_RESTARTED.md \
    TRAINING_ACTIVITY_CHECK.md \
    TRAINING_LOGGING_EXPLAINED.md \
    TRAINING_RUNS_ANALYSIS.md \
    TRAINING_SITUATION_CLARIFIED.md \
    TRAINING_STUCK_IN_COMPILATION.md \
    TRAINING_VERIFICATION_RESULTS.md \
    TRAINING_ISSUE_INVESTIGATION.md \
    TRAINING_CRASH_ANALYSIS.md \
    TRAINING_REVIEW.md \
    TRAINING_GPU_MEMORY_NOTE.md \
    EXPLORATION_SERVER_STOPPED.md \
    GPU_USAGE_ANALYSIS.md \
    MORNING_CHECK.md \
    WHY_STATE_FILE_NOT_UPDATING.md \
    VIEW_UNDERSTANDING_FROM_OVERNIGHT_RUN.md \
    UNDERSTANDING_NEEDS_ATTENTION_INVESTIGATION.md; do
    move_file "$file" "docs/status/$file"
done

# Analysis & Results
echo ""
echo "→ docs/analysis/ (Analysis & Results)"
for file in \
    MODEL_BEHAVIOR_ANALYSIS.md \
    MODEL_LEARNING_PATTERNS.md \
    PATTERN_LEARNING_ANALYSIS.md \
    UNDERSTANDING_INSIGHTS_ANALYSIS.md \
    UNDERSTANDING_MODEL_BEHAVIOR.md \
    INSIGHTS_WALKTHROUGH.md \
    BEAUTIFUL_PATTERNS.md \
    SAE_TEST_RESULTS.md \
    TEST_RESULTS.md \
    FREEZE_DIAGNOSIS.md; do
    move_file "$file" "docs/analysis/$file"
done

# Planning Documents
echo ""
echo "→ docs/plans/ (Planning Documents)"
for file in \
    SAE_DURING_TRAINING_IDEAS.md \
    SAE_FULL_TRAINING_PLAN.md \
    SAE_QCF_ADAPTATION_PLAN.md \
    TRAINING_WORKFLOW_PLAN.md \
    DATA_DOWNLOAD_PLAN.md \
    NEXT_STEPS_GUIDE.md \
    NEXT_STEPS_ROADMAP.md \
    OVERNIGHT_TRAINING_CHECKLIST.md \
    START_TRAINING_NOW.md \
    HYBRID_APPROACH_START.md \
    PAUSE_AND_REVIEW.md; do
    move_file "$file" "docs/plans/$file"
done

# Technical Deep Dives
echo ""
echo "→ docs/technical/ (Technical Deep Dives)"
for file in \
    TRAINING_CODE_WALKTHROUGH.md \
    COMPLETE_PROJECT_OVERVIEW.md \
    UNDERSTANDING_VS_SAES.md \
    MONITOR_TROUBLESHOOTING.md; do
    move_file "$file" "docs/technical/$file"
done

# UI Documentation
echo ""
echo "→ docs/ui/ (UI Documentation)"
for file in \
    UI_IMPROVEMENTS_PLAN.md \
    UI_IMPROVEMENTS_ADDED.md \
    UI_TEST_PLAN.md \
    UI_TEST_RESULTS.md \
    SAE_UI_INTEGRATION_TEST.md; do
    move_file "$file" "docs/ui/$file"
done

# Miscellaneous
echo ""
echo "→ docs/misc/ (Miscellaneous)"
for file in \
    SESSION_SUMMARY.md \
    RECENT_CHANGES_REVIEW.md \
    QUICK_DATA_ACCESS.md \
    YOUR_SYSTEM_CONFIG.md \
    YOUR_TRAINING_DATA.md \
    POSITIVE_TRAINING_PHILOSOPHY.md; do
    move_file "$file" "docs/misc/$file"
done

# Test Files
echo ""
echo "→ tests/diagnostics/ (Diagnostic Test Files)"
for file in \
    test_actual_training_progress.py \
    test_base_train_short.py \
    test_detailed_diagnosis.py \
    test_first_step_diagnosis.py \
    test_freeze_diagnosis.py \
    test_training_loop_diagnosis.py \
    test_understanding_diagnostic.py \
    test_understanding_gpu.py; do
    move_file "$file" "tests/diagnostics/$file"
done

# Create docs README
echo ""
echo "📝 Creating docs/README.md..."
cat > docs/README.md << 'EOF'
# Documentation Index

This directory contains organized documentation for the nanoChat-Brightwoven project.

## Structure

- **`guides/`** - User guides and tutorials
- **`features/`** - Feature documentation
- **`status/`** - Historical status and troubleshooting notes
- **`analysis/`** - Analysis and results
- **`plans/`** - Planning documents
- **`technical/`** - Technical deep dives
- **`misc/`** - Miscellaneous documentation
- **`ui/`** - UI-related documentation

## Quick Links

- **Getting Started**: See `../QUICK_START_GUIDE.md` in project root
- **Project Goals**: See `../PROJECT_GOALS_AND_APPROACH.md` in project root
- **Quick Reference**: See `../QUICK_REFERENCE.md` in project root

## Finding Documentation

- **How to train**: `guides/BASE_TRAINING_EXPLAINED.md`
- **Understanding module**: `guides/UNDERSTANDING_INTEGRATION_GUIDE.md`
- **SAE training**: `guides/SAE_TRAINING_GUIDE.md`
- **Exploration server**: `guides/EXPLORATION_SERVER_GUIDE.md`
- **Recent improvements**: See `../TRAINING_IMPROVEMENTS_SUMMARY.md` in project root

## Note

Files in `status/` are historical snapshots and may be outdated. They're kept for reference.
EOF

echo ""
echo "✅ Documentation organization complete!"
echo ""
echo "📊 Summary:"
echo "   - Created docs/ directory structure"
echo "   - Moved documentation files to organized locations"
echo "   - Moved test files to tests/diagnostics/"
echo "   - Created docs/README.md index"
echo ""
echo "📌 Important files kept in root:"
echo "   - README.md"
echo "   - PROJECT_GOALS_AND_APPROACH.md"
echo "   - QUICK_START_GUIDE.md"
echo "   - QUICK_REFERENCE.md"
echo "   - TRAINING_IMPROVEMENTS_SUMMARY.md"
echo "   - COMPREHENSIVE_REVIEW_SUMMARY.md"
echo "   - TIDY_UP_LIST.md"
echo "   - CLEANUP_PLAN.md"
echo ""


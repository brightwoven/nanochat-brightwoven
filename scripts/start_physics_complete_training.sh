#!/bin/bash
# Start Physics Complete Training Run
#
# This script runs physics training with the complete dataset:
# - Linear Pass 1: 4000 steps (settling / re-anchoring after mixed runs)
# - Linear Pass 2: 2000 steps
# - Linear Pass 3: 2000 steps
# - Fragmented Pass: typically 2000 steps (run via start_physics_complete_fragmented.sh)
#
# Usage:
#   ./scripts/start_physics_complete_training.sh [RESUME_FROM] [PASS]
#   PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh [RESUME_FROM] [PASS]   # use contamination-free data
#
# Example:
#   ./scripts/start_physics_complete_training.sh 74000 1
#   ./scripts/start_physics_complete_training.sh 78000 2
#   ./scripts/start_physics_complete_training.sh 80000 3
#   PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 80000 3   # third pass on clean data

set -e

# Get resume step from argument
RESUME_FROM="${1:-74000}"
PASS="${2:-1}"  # 1|2|3 (linear passes)

# Per-pass step schedule (can be overridden via env if needed)
PASS1_STEPS="${PASS1_STEPS:-4000}"
PASS2_STEPS="${PASS2_STEPS:-2000}"
PASS3_STEPS="${PASS3_STEPS:-4000}"
FRAGMENTED_STEPS="${FRAGMENTED_STEPS:-2000}"

if [[ "$PASS" != "1" && "$PASS" != "2" && "$PASS" != "3" ]]; then
    echo "❌ Error: PASS must be 1, 2, or 3 (linear passes)."
    echo "   Usage: ./scripts/start_physics_complete_training.sh [RESUME_FROM] [PASS]"
    exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

# Use clean (contamination-free) physics data when PHYSICS_CLEAN is set (recommended for pass 3+)
USE_CLEAN="${PHYSICS_CLEAN:-0}"
if [ -n "${PHYSICS_CLEAN:-}" ] && [ "$PHYSICS_CLEAN" != "0" ]; then
    USE_CLEAN=1
fi

echo "🔬 Starting Physics Training Run"
if [ "$USE_CLEAN" = "1" ]; then
    echo "   Using CLEAN physics dataset (contamination-free, ~2.4k files)"
else
    echo "   Using complete physics dataset (physics_complete)"
fi
echo "   Strategy: Linear(4000) → Linear(2000) → Linear(4000) → Fragmented(2000)"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Check if training is already running
if pgrep -f "base_train" > /dev/null; then
    echo "⚠️  Training is already running!"
    echo "   Stop it first with: ./scripts/stop_training.sh"
    exit 1
fi

# Define data directories (physics_clean when PHYSICS_CLEAN=1, else physics_complete)
if [ "$USE_CLEAN" = "1" ]; then
    LINEAR_DATA_DIR="$PROJECT_DIR/.cache-nanochat/linear_data/physics_clean"
else
    LINEAR_DATA_DIR="$PROJECT_DIR/.cache-nanochat/linear_data/physics_complete"
fi
FRAGMENTED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/communication_physics_fiction"

# Check if linear data exists
if [ ! -d "$LINEAR_DATA_DIR" ]; then
    echo "❌ Error: Physics data not found: $LINEAR_DATA_DIR"
    echo ""
    if [ "$USE_CLEAN" = "1" ]; then
        echo "   Run this first to create clean dataset:"
        echo "   ./scripts/create_clean_physics_data.sh"
    else
        echo "   Run this first to create complete dataset:"
        echo "   ./scripts/create_complete_physics_data.sh"
    fi
    exit 1
fi

# Count files
LINEAR_FILE_COUNT=$(find "$LINEAR_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📁 Linear Physics Data: $LINEAR_DATA_DIR"
echo "   Files: $LINEAR_FILE_COUNT"
echo ""

# Check fragmented data for final pass
if [ ! -d "$FRAGMENTED_DATA_DIR" ]; then
    echo "⚠️  Warning: Fragmented physics data not found: $FRAGMENTED_DATA_DIR"
    echo "   The fragmented pass will need to be set up separately"
    echo ""
else
    FRAGMENTED_FILE_COUNT=$(find "$FRAGMENTED_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
    echo "📁 Fragmented Physics Data: $FRAGMENTED_DATA_DIR"
    echo "   Files: $FRAGMENTED_FILE_COUNT"
    echo ""
fi

# Calculate training steps
# Pass 1: Linear (PASS1_STEPS)
# Pass 2: Linear (PASS2_STEPS)
# Pass 3: Linear (PASS3_STEPS)
# Pass 4: Fragmented (FRAGMENTED_STEPS) (run via start_physics_complete_fragmented.sh)

# Infer base start step from PASS (assumes you're following the standard schedule)
BASE_START_STEP="$RESUME_FROM"
if [[ "$PASS" == "2" ]]; then
    BASE_START_STEP=$((RESUME_FROM - PASS1_STEPS))
elif [[ "$PASS" == "3" ]]; then
    BASE_START_STEP=$((RESUME_FROM - PASS1_STEPS - PASS2_STEPS))
fi

PASS1_END=$((BASE_START_STEP + PASS1_STEPS))
PASS2_END=$((PASS1_END + PASS2_STEPS))
PASS3_END=$((PASS2_END + PASS3_STEPS))
PASS4_END=$((PASS3_END + FRAGMENTED_STEPS))

# Current pass step budget
PASS_STEPS="$PASS1_STEPS"
if [[ "$PASS" == "2" ]]; then
    PASS_STEPS="$PASS2_STEPS"
elif [[ "$PASS" == "3" ]]; then
    PASS_STEPS="$PASS3_STEPS"
fi

echo "📊 Training Plan:"
echo "   Base start step:     $BASE_START_STEP"
echo "   Pass 1 (Linear):     Steps $BASE_START_STEP → $PASS1_END  (${PASS1_STEPS} steps)"
echo "   Pass 2 (Linear):     Steps $PASS1_END → $PASS2_END  (${PASS2_STEPS} steps)"
echo "   Pass 3 (Linear):     Steps $PASS2_END → $PASS3_END  (${PASS3_STEPS} steps)"
echo "   Pass 4 (Fragmented): Steps $PASS3_END → $PASS4_END  (${FRAGMENTED_STEPS} steps)"
echo ""

# Set physics-focused benchmarks
export BENCHMARK_FILTER="piqa,arc_easy,arc_challenge"
echo "🎯 Physics-focused benchmarks: $BENCHMARK_FILTER"
echo ""

# Set training data directory to complete linear data
export TRAINING_DATA_DIR="$LINEAR_DATA_DIR"

echo "💭 Training Goals:"
echo "   - Build foundational knowledge with complete concepts"
echo "   - 3x linear passes for deep comprehension"
echo "   - 1x fragmented pass for generalization"
echo "   - Target: Improve mastery from 58.11% to 85%+"
echo ""

# Start training
echo "🚀 Starting Pass $PASS (Linear) from step $RESUME_FROM for $PASS_STEPS steps..."
echo ""

# Use the standard training script
# Ensure PYTHONPATH is set for the background process
export PYTHONPATH="$PROJECT_DIR:$PYTHONPATH"

# Generate run name with timestamp (include "clean" when using physics_clean)
if [ "$USE_CLEAN" = "1" ]; then
    RUN_NAME="physics_clean_linear_pass${PASS}_$(date +%Y%m%d_%H%M%S)"
else
    RUN_NAME="physics_complete_linear_pass${PASS}_$(date +%Y%m%d_%H%M%S)"
fi

nohup python3 scripts/base_train.py \
    --depth=12 \
    --max_seq_len=512 \
    --device_batch_size=2 \
    --total_batch_size=32768 \
    --resume_from_step="$RESUME_FROM" \
    --num_iterations="$PASS_STEPS" \
    --run="$RUN_NAME" \
    --use_understanding=True \
    --understanding_every=250 \
    --understanding_layers=0,3,6,9,11 \
    --understanding_require_consent=True \
    --self_play_every=1000 \
    --self_play_max_tokens=1000 \
    --matrix_lr=0.015 \
    --grad_clip=1.0 \
    --eval_every=250 \
    --core_metric_every=2000 \
    --core_metric_max_per_task=500 \
    --save_every=500 \
    --model_tag=d12 \
    > "$PROJECT_DIR/.cache-nanochat/logs/$RUN_NAME.log" 2>&1 &

TRAINING_PID=$!
LOG_PATH="$PROJECT_DIR/.cache-nanochat/logs/$RUN_NAME.log"
echo "Training started! PID: $TRAINING_PID"
echo ""
echo "📝 Monitor training (copy-paste to follow the log):"
echo "   tail -f \"$LOG_PATH\""
echo ""
echo "   Log file: $LOG_PATH"
echo ""
echo "📋 Next Steps:"
echo "   - If you just ran Pass 1: next is Pass 2 at step $PASS1_END"
echo "       ./scripts/start_physics_complete_training.sh $PASS1_END 2"
echo "   - If you just ran Pass 2: next is Pass 3 at step $PASS2_END"
if [ "$USE_CLEAN" != "1" ]; then
    echo "       ./scripts/start_physics_complete_training.sh $PASS2_END 3"
    echo "   - Or run Pass 3 on CLEAN (contamination-free) data:"
    echo "       PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh $PASS2_END 3"
else
    echo "       PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh $PASS2_END 3"
fi
echo "   - After Pass 3: run fragmented pass from step $PASS3_END (default $FRAGMENTED_STEPS steps)"
echo "       ./scripts/start_physics_complete_fragmented.sh $PASS3_END $FRAGMENTED_STEPS"
echo ""


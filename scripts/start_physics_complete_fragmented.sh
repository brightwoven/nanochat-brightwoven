#!/bin/bash
# Start Physics Complete Training - Fragmented Pass
#
# This script runs the final fragmented pass for physics complete training.
# Use this after completing the 3 linear passes.
#
# Usage:
#   ./scripts/start_physics_complete_fragmented.sh [RESUME_FROM] [NUM_ITERATIONS]
#
# Example:
#   ./scripts/start_physics_complete_fragmented.sh 80000 2000

set -e

# Get resume step from argument
RESUME_FROM="${1:-80000}"
NUM_ITERATIONS="${2:-2000}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🔬 Starting Physics Complete Training - Fragmented Pass"
echo "   Final pass: Testing generalization with fragmented data"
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

# Define fragmented data directory
FRAGMENTED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/communication_physics_fiction"

# Check if fragmented data exists
if [ ! -d "$FRAGMENTED_DATA_DIR" ]; then
    echo "❌ Error: Fragmented physics data not found: $FRAGMENTED_DATA_DIR"
    echo ""
    echo "   You may need to create fragmented data from the complete dataset."
    echo "   Or use the existing fragmented data if available."
    exit 1
fi

# Count files
FRAGMENTED_FILE_COUNT=$(find "$FRAGMENTED_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📁 Fragmented Physics Data: $FRAGMENTED_DATA_DIR"
echo "   Files: $FRAGMENTED_FILE_COUNT"
echo ""

# Calculate final step
FINAL_STEP=$((RESUME_FROM + NUM_ITERATIONS))

echo "📊 Training Plan:"
echo "   Fragmented Pass: Steps $RESUME_FROM → $FINAL_STEP (${NUM_ITERATIONS} steps)"
echo ""

# Set physics-focused benchmarks
export BENCHMARK_FILTER="piqa,arc_easy,arc_challenge"
echo "🎯 Physics-focused benchmarks: $BENCHMARK_FILTER"
echo ""

# Set training data directory to fragmented data
export TRAINING_DATA_DIR="$FRAGMENTED_DATA_DIR"

echo "💭 Training Goals:"
echo "   - Test generalization with fragmented format"
echo "   - Apply complete physics knowledge in non-linear context"
echo "   - Final validation before mastery test"
echo ""

# Start training
echo "🚀 Starting Fragmented Pass from step $RESUME_FROM..."
echo ""

# Use the standard training script
# Ensure PYTHONPATH is set for the background process
export PYTHONPATH="$PROJECT_DIR:$PYTHONPATH"

# Generate run name with timestamp
RUN_NAME="physics_complete_fragmented_$(date +%Y%m%d_%H%M%S)"

nohup python3 scripts/base_train.py \
    --depth=12 \
    --max_seq_len=512 \
    --device_batch_size=2 \
    --total_batch_size=32768 \
    --resume_from_step="$RESUME_FROM" \
    --num_iterations="$NUM_ITERATIONS" \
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
echo "Training started! PID: $TRAINING_PID"
echo ""
echo "📝 Training Log: .cache-nanochat/logs/$RUN_NAME.log"
echo "   Monitor with: tail -f .cache-nanochat/logs/$RUN_NAME.log"
echo ""
echo "📋 After Training Completes:"
echo "   1. Run mastery test at step $FINAL_STEP"
echo "   2. Compare to previous mastery scores (58.11% at step 74000)"
echo "   3. Validate improvement with complete dataset"
echo ""


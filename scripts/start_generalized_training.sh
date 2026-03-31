#!/bin/bash
# Start Generalized Data Training Run
#
# Returns to broad, unfiltered base_data (fineweb-edu) after focused/linear runs.
# Use when: loss is low but grad is high, model shows physics contamination,
# or exploration chat suggests "back to generalized data."
#
# Usage:
#   ./scripts/start_generalized_training.sh [RESUME_FROM] [NUM_ITERATIONS]
#
# Examples:
#   ./scripts/start_generalized_training.sh 92000 4000   # Next run: 4000 steps from 92000 → 96000
#   ./scripts/start_generalized_training.sh 88000 4000   # 4000 steps from 88000 → 92000
#   ./scripts/start_generalized_training.sh 92000       # Default 4000 steps from 92000
#
# Convenience: ./scripts/start_next_generalized_run.sh   # Uses step from training_state.json, then 4000 steps

set -e

RESUME_FROM="${1:-92000}"
NUM_ITERATIONS="${2:-4000}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

# Generalized data = base_data (raw fineweb-edu, unfiltered)
GENERALIZED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/base_data"

if [ ! -d "$GENERALIZED_DATA_DIR" ]; then
    echo "❌ Error: Base data not found: $GENERALIZED_DATA_DIR"
    echo "   Run: ./scripts/download_all_datasets.sh (or similar) to fetch base_data"
    exit 1
fi

FILE_COUNT=$(find "$GENERALIZED_DATA_DIR" -name "*.parquet" -maxdepth 1 2>/dev/null | wc -l)
echo "📚 Starting Generalized Data Training"
echo "   Data: $GENERALIZED_DATA_DIR"
echo "   Parquet files: $FILE_COUNT"
echo "   Resume from: $RESUME_FROM"
echo "   Steps: $NUM_ITERATIONS"
echo "   Final step: $((RESUME_FROM + NUM_ITERATIONS))"
echo ""

# Set generalized data and run standard training
export TRAINING_DATA_DIR="$GENERALIZED_DATA_DIR"
export WANDB_RUN="generalized_${RESUME_FROM}_$((RESUME_FROM + NUM_ITERATIONS))_$(date +%Y%m%d_%H%M%S)"

exec ./scripts/start_training_standard.sh "$RESUME_FROM" "$NUM_ITERATIONS"

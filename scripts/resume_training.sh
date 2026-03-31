#!/bin/bash
# Resume Training from Latest Checkpoint
# Usage: ./scripts/resume_training.sh [NUM_ITERATIONS]
#
# Automatically finds the latest checkpoint and resumes training

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Check if training is already running
if pgrep -f "base_train" > /dev/null; then
    echo "⚠️  Training is already running!"
    echo "   Stop it first with: ./scripts/stop_training.sh"
    exit 1
fi

# Find latest checkpoint
CHECKPOINT_DIR="$HOME/.cache/nanochat/base_checkpoints/d12"
if [ ! -d "$CHECKPOINT_DIR" ]; then
    echo "❌ No checkpoint directory found at $CHECKPOINT_DIR"
    echo "   Cannot resume - no checkpoints available"
    exit 1
fi

LATEST_CHECKPOINT=$(ls -t "$CHECKPOINT_DIR"/model_*.pt 2>/dev/null | head -1)

if [ -z "$LATEST_CHECKPOINT" ]; then
    echo "❌ No checkpoints found in $CHECKPOINT_DIR"
    echo "   Cannot resume - start fresh training instead"
    exit 1
fi

# Extract step number from checkpoint filename
STEP=$(basename "$LATEST_CHECKPOINT" | grep -oE "[0-9]+")
NUM_ITERATIONS=${1:-2000}  # Default: 2000 steps
FINAL_STEP=$((STEP + NUM_ITERATIONS))

echo "============================================================"
echo "Resume Training"
echo "============================================================"
echo ""
echo "Latest checkpoint: Step $STEP"
echo "Resuming for: $NUM_ITERATIONS steps"
echo "Final step: $FINAL_STEP"
echo ""
echo "Checkpoint file: $LATEST_CHECKPOINT"
echo ""

# Confirm
read -p "Continue? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled"
    exit 0
fi

echo ""
echo "Starting training..."
echo ""

# Use standard training script with resume step
./scripts/start_training_standard.sh "$STEP" "$NUM_ITERATIONS"

#!/bin/bash
# Start the next standard training run from the last completed step (100,000).
# Uses standard config: understanding, self-play, SAEs, check-ins every 500 steps.
#
# Usage (run from nanoChat-Brightwoven project root):
#   cd nanoChat-Brightwoven && ./scripts/start_next_standard_run.sh           # 100k → 102k
#   cd nanoChat-Brightwoven && ./scripts/start_next_standard_run.sh 4000      # 100k → 104k
# From workspace root: ./nanoChat-Brightwoven/scripts/start_next_standard_run.sh
#
# If you hit CUDA OOM (e.g. 8 GB GPU with exploration server or after CORE eval):
#   ./scripts/stop_exploration.sh   # free ~5 GB GPU before training
#   # Or use smaller batch (same total tokens, more grad accum):
#   DEVICE_BATCH_SIZE=1 TOTAL_BATCH_SIZE=16384 ./scripts/start_next_standard_run.sh
#
# Prerequisites:
#   - No other training running (./scripts/stop_training.sh if needed)
#   - Checkpoint model_100000.pt present in .cache-nanochat/base_checkpoints/d12/
#   - For ~8 GB GPU: stop exploration server first or use DEVICE_BATCH_SIZE=1

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Ensure we're running from project root (script may be invoked from workspace root)
if [ ! -d "$PROJECT_DIR/.venv" ] || [ ! -f "$PROJECT_DIR/scripts/start_training_standard.sh" ]; then
    echo "❌ Run from nanoChat-Brightwoven project root:"
    echo "   cd nanoChat-Brightwoven && ./scripts/start_next_standard_run.sh $*"
    exit 1
fi
cd "$PROJECT_DIR"

RESUME_FROM=100000
NUM_ITERATIONS="${1:-2000}"

# Run naming: training_YYYYMMDD_HHMMSS (same as previous runs; used for log file and wandb)
RUN_NAME="training_$(date +%Y%m%d_%H%M%S)"
export WANDB_RUN="$RUN_NAME"

# Warn if exploration server might be using GPU (common OOM cause on 8 GB)
if pgrep -f "exploration_server" >/dev/null 2>&1; then
    echo "⚠️  Exploration server is running and may be using GPU memory."
    echo "   If you hit OOM, stop it first: ./scripts/stop_exploration.sh"
    echo "   Or run with: DEVICE_BATCH_SIZE=1 TOTAL_BATCH_SIZE=16384 $0 $*"
    echo ""
fi

FINAL_STEP=$((RESUME_FROM + NUM_ITERATIONS))
echo "Next run: step $RESUME_FROM + $NUM_ITERATIONS → $FINAL_STEP"
echo "Run name: $RUN_NAME"
echo ""

exec "$SCRIPT_DIR/start_training_standard.sh" "$RESUME_FROM" "$NUM_ITERATIONS"

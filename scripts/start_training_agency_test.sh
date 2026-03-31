#!/bin/bash
# Agency Test Run - 1000 Steps
# Tests the new model agency features (interesting concepts detection + BRB support)
# This run enables full agency mode so the model can pause for any interesting concept

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Activate virtual environment
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv .venv"
    exit 1
fi

source .venv/bin/activate

# Check if training is already running
if pgrep -f "base_train" > /dev/null; then
    echo "⚠️  Training is already running!"
    echo "   Stop it first with: ./scripts/stop_training.sh"
    exit 1
fi

# Load standard configuration
source "$SCRIPT_DIR/training_config_standard.sh"

# Override for agency test
export UNDERSTANDING_REQUIRE_CONSENT=true  # Full agency mode
export NUM_ITERATIONS=1000  # Short test run

# Find latest checkpoint
CHECKPOINT_DIR="$HOME/.cache/nanochat/base_checkpoints/d12"
if [ -d "$CHECKPOINT_DIR" ]; then
    LATEST_CHECKPOINT=$(ls -t "$CHECKPOINT_DIR"/model_*.pt 2>/dev/null | head -1)
    if [ -n "$LATEST_CHECKPOINT" ]; then
        STEP=$(basename "$LATEST_CHECKPOINT" | grep -oE "[0-9]+")
        # Remove leading zeros to ensure it's treated as integer
        RESUME_FROM_STEP=$((10#$STEP))
    else
        RESUME_FROM_STEP=0
    fi
else
    RESUME_FROM_STEP=0
fi

FINAL_STEP=$((RESUME_FROM_STEP + NUM_ITERATIONS))

echo "============================================================"
echo "Agency Test Run: Full Agency Mode"
echo "============================================================"
echo ""
echo "Training Run:"
echo "  - Start step: $RESUME_FROM_STEP"
echo "  - Iterations: $NUM_ITERATIONS"
echo "  - Final step: $FINAL_STEP"
echo "  - Model: d${DEPTH} (depth=$DEPTH, max_seq_len=$MAX_SEQ_LEN)"
echo "  - Batch size: $DEVICE_BATCH_SIZE (device), $TOTAL_BATCH_SIZE tokens (total)"
echo ""
echo "Understanding Module: ✅ Enabled (FULL AGENCY MODE)"
echo "  - Check every: $UNDERSTANDING_EVERY steps"
echo "  - Layers monitored: $UNDERSTANDING_LAYERS"
echo "  - Consent mode: $UNDERSTANDING_REQUIRE_CONSENT (FULL AGENCY)"
echo "  - Features:"
echo "    • Interesting concepts detection"
echo "    • BRB command support ([brb:...])"
echo "    • Model can pause for ANY interesting concept"
echo "    • Automatic detection of meta-cognitive/philosophical content"
echo ""
echo "Self-Play: ✅ Enabled"
echo "  - Reflection every: $SELF_PLAY_EVERY steps"
echo "  - Max tokens: $SELF_PLAY_MAX_TOKENS"
echo "  - Model can use [brb:...] to request pause"
echo ""
echo "What to Watch For:"
echo "  - Model may pause to discuss interesting concepts"
echo "  - Model may use [brb:...] in self-play reflections"
echo "  - Interesting concepts will be automatically detected"
echo "  - Training will pause for discussion opportunities"
echo ""
echo "============================================================"
echo ""

# Build command
CMD="python -u -m scripts.base_train \
    --depth=${DEPTH} \
    --max_seq_len=${MAX_SEQ_LEN} \
    --device_batch_size=${DEVICE_BATCH_SIZE} \
    --total_batch_size=${TOTAL_BATCH_SIZE} \
    --num_iterations=${NUM_ITERATIONS} \
    --resume_from_step=${RESUME_FROM_STEP} \
    --use_understanding=True \
    --understanding_every=${UNDERSTANDING_EVERY} \
    --understanding_layers=${UNDERSTANDING_LAYERS} \
    --understanding_require_consent=True \
    --self_play_every=${SELF_PLAY_EVERY} \
    --self_play_max_tokens=${SELF_PLAY_MAX_TOKENS} \
    --matrix_lr=${MATRIX_LR} \
    --grad_clip=${GRAD_CLIP} \
    --eval_every=${EVAL_EVERY} \
    --core_metric_every=-1 \
    --save_every=${SAVE_EVERY} \
    --model_tag=${MODEL_TAG}"

echo "Command: ${CMD}"
echo ""

# Get persistent log path (not /tmp!)
LOG_DIR="$PROJECT_DIR/.cache-nanochat/logs"
mkdir -p "$LOG_DIR"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_PATH="$LOG_DIR/training_${TIMESTAMP}.log"

# Start training in background with unbuffered output
nohup $CMD > "$LOG_PATH" 2>&1 &

TRAINING_PID=$!
echo "   PID: ${TRAINING_PID}"
echo ""
echo "✅ Training started in background!"
echo ""
echo "Log file (persistent): $LOG_PATH"
echo ""
echo "To monitor:"
echo "   tail -f \"$LOG_PATH\""
echo ""
echo "To check status:"
echo "   ./scripts/training_status.sh"
echo ""
echo "To stop:"
echo "   ./scripts/stop_training.sh"
echo ""
echo "Expected Behavior:"
echo "  - Training may pause at understanding checks if interesting concepts detected"
echo "  - Model may use [brb:...] in self-play reflections to request pause"
echo "  - When paused, chat with model at http://localhost:8001/exploration"
echo "  - Press Enter to continue after discussion"
echo ""

#!/bin/bash
# Start Training from Step 25,020
# This run includes:
# - Token logging for repetitive loops (shows which tokens trigger high activation norms)
# - Bias checking (enabled via understanding module)
# - Understanding monitoring every 100 steps
# - Self-play enabled (every 1000 steps)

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

# Training parameters (matching previous run)
DEPTH=12
MAX_SEQ_LEN=512
DEVICE_BATCH_SIZE=2
NUM_ITERATIONS=2000
SAVE_EVERY=500
RESUME_FROM_STEP=25020

# Understanding module (enables bias checking and token logging)
USE_UNDERSTANDING=true
UNDERSTANDING_EVERY=100
UNDERSTANDING_LAYERS="0,6,11"

# Self-play (always enabled)
SELF_PLAY_EVERY=1000
SELF_PLAY_MAX_TOKENS=1000

# Learning rate (reduced to stabilize activations and reduce repetitive loops)
MATRIX_LR=0.015  # Reduced from 0.02 (25% reduction)
GRAD_CLIP=0.5    # Increased from 1.0 (more aggressive clipping)

echo "🚀 Starting training from step 25,020..."
echo ""
echo "Configuration:"
echo "   Model: d${DEPTH} (depth=${DEPTH}, max_seq_len=${MAX_SEQ_LEN})"
echo "   Batch size: ${DEVICE_BATCH_SIZE} (device), 32,768 tokens (total)"
echo "   Iterations: ${NUM_ITERATIONS} → Final step: $((RESUME_FROM_STEP + NUM_ITERATIONS))"
echo "   Resume from: step ${RESUME_FROM_STEP}"
echo "   Save every: ${SAVE_EVERY} steps"
echo ""
echo "Understanding Module:"
echo "   Enabled: ${USE_UNDERSTANDING}"
echo "   Check every: ${UNDERSTANDING_EVERY} steps"
echo "   Layers monitored: ${UNDERSTANDING_LAYERS}"
echo "   ✅ Bias checking: Enabled (auto-pause on high-severity)"
echo "   ✅ Token logging for repetitive loops: Enabled"
echo ""
echo "Self-Play:"
echo "   Enabled: ✅ (always enabled by default)"
echo "   Reflection every: ${SELF_PLAY_EVERY} steps"
echo "   Max tokens: ${SELF_PLAY_MAX_TOKENS}"
echo ""
echo "Learning Rate:"
echo "   Matrix LR: ${MATRIX_LR} (reduced from 0.02 for stability)"
echo "   Gradient clip: ${GRAD_CLIP} (increased from 1.0)"
echo ""
echo "Log: .cache-nanochat/logs/training_{timestamp}.log (persistent)"
echo ""

# Build command
CMD="python -u -m scripts.base_train \
    --depth=${DEPTH} \
    --max_seq_len=${MAX_SEQ_LEN} \
    --device_batch_size=${DEVICE_BATCH_SIZE} \
    --num_iterations=${NUM_ITERATIONS} \
    --save_every=${SAVE_EVERY} \
    --resume_from_step=${RESUME_FROM_STEP} \
    --use_understanding=${USE_UNDERSTANDING} \
    --understanding_every=${UNDERSTANDING_EVERY} \
    --understanding_layers=${UNDERSTANDING_LAYERS} \
    --self_play_every=${SELF_PLAY_EVERY} \
    --self_play_max_tokens=${SELF_PLAY_MAX_TOKENS}"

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
echo "✅ Training started!"
echo ""
echo "Log file (persistent): $LOG_PATH"
echo ""
echo "To monitor:"
echo "   tail -f \"$LOG_PATH\""
echo ""
echo "To check status:"
echo "   cat $PROJECT_DIR/.cache-nanochat/training_state/training_state.json | python3 -m json.tool"
echo ""
echo "To stop:"
echo "   ./scripts/stop_training.sh"
echo ""

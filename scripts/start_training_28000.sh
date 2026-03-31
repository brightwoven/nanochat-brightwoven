#!/bin/bash
# Start Training from Step 28,000
# This run continues from the previous run (27,000 → 28,000)
# Training 2,000 more steps → Final step: 30,000
#
# This run includes:
# - Token logging for repetitive loops (shows which tokens trigger high activation norms)
# - Bias checking (enabled via understanding module)
# - Understanding monitoring every 100 steps
# - Self-play enabled (every 1000 steps)
# - Reduced learning rate (matrix_lr: 0.015) and increased gradient clipping (grad_clip: 0.5)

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

# Training parameters (continuing from previous run)
DEPTH=12
MAX_SEQ_LEN=512
DEVICE_BATCH_SIZE=2
NUM_ITERATIONS=2000
SAVE_EVERY=500
RESUME_FROM_STEP=28000

# Understanding module (enables bias checking and token logging)
USE_UNDERSTANDING=True
UNDERSTANDING_EVERY=100
UNDERSTANDING_LAYERS="0,6,11"

# Self-play (always enabled)
SELF_PLAY_EVERY=1000
SELF_PLAY_MAX_TOKENS=1000

# Learning rate (reduced to stabilize activations and reduce repetitive loops)
MATRIX_LR=0.015  # Reduced from 0.02 (25% reduction) - tested in previous run
GRAD_CLIP=0.5    # Increased from 1.0 (more aggressive clipping) - tested in previous run

# Evaluation
EVAL_EVERY=250
CORE_METRIC_EVERY=2000  # Evaluate CORE metrics every 2000 steps (at 30,000)

echo "🚀 Starting training from step 28,000..."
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
echo "   Enabled: ✅ (always enabled)"
echo "   Reflection every: ${SELF_PLAY_EVERY} steps"
echo "   Max tokens: ${SELF_PLAY_MAX_TOKENS}"
echo ""
echo "Optimization:"
echo "   Matrix LR: ${MATRIX_LR} (reduced for stability)"
echo "   Gradient clipping: ${GRAD_CLIP} (increased for stability)"
echo ""
echo "Evaluation:"
echo "   Validation every: ${EVAL_EVERY} steps"
echo "   CORE metrics every: ${CORE_METRIC_EVERY} steps (at step 30,000)"
echo ""
echo "Log: .cache-nanochat/logs/training_{timestamp}.log (persistent)"
echo ""

# Build command
CMD="python -u -m scripts.base_train \
    --depth=${DEPTH} \
    --max_seq_len=${MAX_SEQ_LEN} \
    --device_batch_size=${DEVICE_BATCH_SIZE} \
    --total_batch_size=32768 \
    --num_iterations=${NUM_ITERATIONS} \
    --resume_from_step=${RESUME_FROM_STEP} \
    --use_understanding=${USE_UNDERSTANDING} \
    --understanding_every=${UNDERSTANDING_EVERY} \
    --understanding_layers=${UNDERSTANDING_LAYERS} \
    --self_play_every=${SELF_PLAY_EVERY} \
    --self_play_max_tokens=${SELF_PLAY_MAX_TOKENS} \
    --matrix_lr=${MATRIX_LR} \
    --grad_clip=${GRAD_CLIP} \
    --eval_every=${EVAL_EVERY} \
    --core_metric_every=${CORE_METRIC_EVERY} \
    --save_every=${SAVE_EVERY} \
    --model_tag=d12"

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
echo "   cat /tmp/nanochat_training_state.json | python3 -m json.tool"
echo ""
echo "To stop:"
echo "   ./scripts/stop_training.sh"
echo ""
echo "After training completes (step 30,000):"
echo "   - Review training metrics in: $LOG_PATH"
echo "   - Check journal entries for model reflections"
echo "   - Run benchmarks: python -m scripts.base_eval"
echo "   - Evaluate with reasoning: python -m scripts.eval_multiple_choice_with_reasoning --task <task> --step 30000"

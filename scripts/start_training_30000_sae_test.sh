#!/bin/bash
# Start Training from Step 30,000 - SAE Integration Test
# This is a test run to verify SAE-based feature freezing detection
# Training 1,000 steps → Final step: 31,000
#
# This run includes:
# - SAE integration for feature-level concept freezing detection
# - Understanding monitoring every 100 steps (with SAE feature tracking)
# - Self-play enabled (every 1000 steps)
# - Same learning rate and gradient clipping as previous run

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

# Training parameters (continuing from step 30,000)
DEPTH=12
MAX_SEQ_LEN=512
DEVICE_BATCH_SIZE=2
NUM_ITERATIONS=1000
SAVE_EVERY=500
RESUME_FROM_STEP=30000

# Understanding module (with SAE integration for feature freezing)
USE_UNDERSTANDING=True
UNDERSTANDING_EVERY=100
UNDERSTANDING_LAYERS="0,3,6,9,11"  # Monitor layers with SAEs available

# Self-play (always enabled)
SELF_PLAY_EVERY=1000
SELF_PLAY_MAX_TOKENS=1000

# Learning rate (same as previous run)
MATRIX_LR=0.015
GRAD_CLIP=0.5

# Evaluation
EVAL_EVERY=250
CORE_METRIC_EVERY=1000  # Evaluate CORE metrics at end (step 31,000)

echo "🚀 Starting SAE Integration Test Run from step 30,000..."
echo ""
echo "Configuration:"
echo "   Model: d${DEPTH} (depth=${DEPTH}, max_seq_len=${MAX_SEQ_LEN})"
echo "   Batch size: ${DEVICE_BATCH_SIZE} (device), 32,768 tokens (total)"
echo "   Iterations: ${NUM_ITERATIONS} → Final step: $((RESUME_FROM_STEP + NUM_ITERATIONS))"
echo "   Resume from: step ${RESUME_FROM_STEP}"
echo "   Save every: ${SAVE_EVERY} steps"
echo ""
echo "Understanding Module (with SAE Integration):"
echo "   Enabled: ${USE_UNDERSTANDING}"
echo "   Check every: ${UNDERSTANDING_EVERY} steps"
echo "   Layers monitored: ${UNDERSTANDING_LAYERS}"
echo "   ✅ SAE feature tracking: Enabled (layers 0, 3, 6, 9, 11)"
echo "   ✅ Feature-level freezing detection: Enabled"
echo "   ✅ Layer-level fallback: Enabled"
echo ""
echo "Self-Play:"
echo "   Enabled: ✅ (always enabled)"
echo "   Reflection every: ${SELF_PLAY_EVERY} steps"
echo "   Max tokens: ${SELF_PLAY_MAX_TOKENS}"
echo ""
echo "Optimization:"
echo "   Matrix LR: ${MATRIX_LR}"
echo "   Gradient clipping: ${GRAD_CLIP}"
echo ""
echo "Evaluation:"
echo "   Validation every: ${EVAL_EVERY} steps"
echo "   CORE metrics every: ${CORE_METRIC_EVERY} steps (at step 31,000)"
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
echo "   cat $PROJECT_DIR/.cache-nanochat/training_state/training_state.json | python3 -m json.tool"
echo ""
echo "To stop:"
echo "   ./scripts/stop_training.sh"
echo ""
echo "After training completes (step 31,000):"
echo "   - Review training metrics in: $LOG_PATH"
echo "   - Check journal entries for model reflections"
echo "   - Review concept freezing suggestions (feature-level detection)"
echo "   - Run benchmarks: python -m scripts.base_eval"
echo "   - Evaluate with reasoning: python -m scripts.eval_multiple_choice_with_reasoning --task <task> --step 31000"
echo ""
echo "🔍 SAE Integration Features:"
echo "   - Feature-level stability tracking"
echo "   - Feature-specific freezing suggestions"
echo "   - Layer-level fallback for layers without SAEs"
echo "   - Concept freezing check at final step"

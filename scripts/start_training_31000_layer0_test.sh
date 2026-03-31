#!/bin/bash
# Start Training from Step 31,000 - Layer 0 SAE Integration Test
# This run tests layer 0 SAE integration for foundational concept freezing
# Training 2,000 steps → Final step: 33,000
#
# This run includes:
# - Layer 0 SAE integration (now fixed to include layer 0)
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

# Training parameters (continuing from step 31,000)
DEPTH=12
MAX_SEQ_LEN=512
DEVICE_BATCH_SIZE=2
NUM_ITERATIONS=2000
SAVE_EVERY=500
RESUME_FROM_STEP=31000

# Understanding module (with SAE integration for feature freezing)
# Now includes layer 0 for foundational concepts
USE_UNDERSTANDING=True
UNDERSTANDING_EVERY=100
UNDERSTANDING_LAYERS="0,3,6,9,11"  # Monitor layers with SAEs available (now includes layer 0)

# Self-play (always enabled)
SELF_PLAY_EVERY=1000
SELF_PLAY_MAX_TOKENS=1000

# Optimization (same as previous run)
MATRIX_LR=0.015
GRAD_CLIP=0.5

# Evaluation
EVAL_EVERY=250
CORE_METRIC_EVERY=2000  # Evaluate at end (step 33,000)

echo "============================================================"
echo "Starting Training: Step 31,000 → 33,000 (2,000 steps)"
echo "============================================================"
echo ""
echo "Configuration:"
echo "  - Model: d12 (depth=$DEPTH, max_seq_len=$MAX_SEQ_LEN)"
echo "  - Batch size: $DEVICE_BATCH_SIZE (device), 32,768 tokens (total)"
echo "  - Iterations: $NUM_ITERATIONS steps"
echo "  - Resume from: Step $RESUME_FROM_STEP"
echo "  - Save every: $SAVE_EVERY steps"
echo ""
echo "Understanding Module:"
echo "  - Enabled: $USE_UNDERSTANDING"
echo "  - Check every: $UNDERSTANDING_EVERY steps"
echo "  - Layers monitored: $UNDERSTANDING_LAYERS"
echo "  - ✅ Layer 0 SAE now included for foundational concepts"
echo ""
echo "Self-Play:"
echo "  - Reflection every: $SELF_PLAY_EVERY steps"
echo "  - Max tokens: $SELF_PLAY_MAX_TOKENS"
echo ""
echo "Optimization:"
echo "  - Matrix LR: $MATRIX_LR"
echo "  - Gradient clipping: $GRAD_CLIP"
echo ""
echo "Evaluation:"
echo "  - Validation every: $VAL_EVERY steps"
echo "  - CORE metrics at: Step 33,000 (end)"
echo ""
echo "Expected Duration: ~4 hours (2,000 steps × ~7 seconds/step)"
echo ""
echo "============================================================"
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
echo "✅ Training started in background!"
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
echo "After training completes (step 33,000):"
echo "   - Review training metrics in: $LOG_PATH"
echo "   - Check journal entries for model reflections"
echo "   - Review concept freezing suggestions (feature-level detection)"
echo "   - Check if layer 0 foundational concepts are ready to freeze"
echo "   - Evaluate with reasoning: python -m scripts.eval_multiple_choice_with_reasoning --task <task> --step 33000"
echo ""
echo "🔍 Layer 0 SAE Integration:"
echo "   - Layer 0 SAE loaded for foundational concepts"
echo "   - Feature-level stability tracking for layer 0"
echo "   - Feature-specific freezing suggestions"
echo "   - Layer-level fallback for layers without SAEs"
echo ""

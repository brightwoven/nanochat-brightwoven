#!/bin/bash
# Test Learning Rate Reduction - 1000 Step Run
# Tests reduced learning rate (0.015) to stabilize activations and reduce repetitive loops
# Usage: ./scripts/test_lr_reduction.sh [resume_from_step]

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

# Check if training is already running (only check for actual python process, not tail)
if pgrep -f "python.*base_train" > /dev/null; then
    echo "⚠️  Training is already running!"
    echo "   Stop it first with: ./scripts/stop_training.sh"
    exit 1
fi

# Test parameters
RESUME_FROM_STEP=${1:-27000}  # Default to step 27,000, or pass as argument
NUM_ITERATIONS=1000
DEPTH=12
MAX_SEQ_LEN=512
DEVICE_BATCH_SIZE=2
SAVE_EVERY=500

# Learning rate reduction (25% reduction from 0.02)
MATRIX_LR=0.015
GRAD_CLIP=0.5  # Slightly more aggressive clipping for safety

# Understanding module
USE_UNDERSTANDING=true
UNDERSTANDING_EVERY=100
UNDERSTANDING_LAYERS="0,6,11"

# Self-play
SELF_PLAY_EVERY=1000
SELF_PLAY_MAX_TOKENS=1000

echo "🧪 Testing Learning Rate Reduction"
echo "=================================="
echo ""
echo "Configuration:"
echo "   Model: d${DEPTH} (depth=${DEPTH}, max_seq_len=${MAX_SEQ_LEN})"
echo "   Batch size: ${DEVICE_BATCH_SIZE} (device), 32,768 tokens (total)"
echo "   Iterations: ${NUM_ITERATIONS} → Final step: $((RESUME_FROM_STEP + NUM_ITERATIONS))"
echo "   Resume from: step ${RESUME_FROM_STEP}"
echo "   Save every: ${SAVE_EVERY} steps"
echo ""
echo "Learning Rate Changes:"
echo "   Matrix LR: ${MATRIX_LR} (reduced from 0.02, 25% reduction)"
echo "   Gradient clip: ${GRAD_CLIP} (increased from 1.0)"
echo "   Goal: Stabilize activations and reduce repetitive loops"
echo ""
echo "Understanding Module:"
echo "   Enabled: ${USE_UNDERSTANDING}"
echo "   Check every: ${UNDERSTANDING_EVERY} steps"
echo "   Layers monitored: ${UNDERSTANDING_LAYERS}"
echo ""
echo "Self-Play:"
echo "   Enabled: ✅"
echo "   Reflection every: ${SELF_PLAY_EVERY} steps"
echo "   Max tokens: ${SELF_PLAY_MAX_TOKENS}"
echo ""
echo "Log: /tmp/test_lr_reduction.log"
echo ""

# Build command
CMD="python -u -m scripts.base_train \
    --depth=${DEPTH} \
    --max_seq_len=${MAX_SEQ_LEN} \
    --device_batch_size=${DEVICE_BATCH_SIZE} \
    --num_iterations=${NUM_ITERATIONS} \
    --save_every=${SAVE_EVERY} \
    --resume_from_step=${RESUME_FROM_STEP} \
    --matrix_lr=${MATRIX_LR} \
    --grad_clip=${GRAD_CLIP} \
    --use_understanding=True \
    --understanding_every=${UNDERSTANDING_EVERY} \
    --understanding_layers=${UNDERSTANDING_LAYERS} \
    --self_play_every=${SELF_PLAY_EVERY} \
    --self_play_max_tokens=${SELF_PLAY_MAX_TOKENS}"

echo "Command: ${CMD}"
echo ""

# Start training in background with unbuffered output
nohup $CMD > /tmp/test_lr_reduction.log 2>&1 &

TRAINING_PID=$!
echo "   PID: ${TRAINING_PID}"
echo ""
echo "✅ Test training started!"
echo ""
echo "To monitor:"
echo "   tail -f /tmp/test_lr_reduction.log"
echo ""
echo "To check activation norms:"
echo "   grep -i 'norm\|activation' /tmp/test_lr_reduction.log | tail -20"
echo ""
echo "To check for repetitive loops:"
echo "   grep -i 'repetitive\|loop' /tmp/test_lr_reduction.log | tail -20"
echo ""
echo "To check status:"
echo "   cat /tmp/nanochat_training_state.json | python3 -m json.tool"
echo ""
echo "To stop:"
echo "   ./scripts/stop_training.sh"
echo ""
echo "Expected outcomes:"
echo "   ✅ Lower activation norms (should be more stable)"
echo "   ✅ Fewer repetitive loop detections"
echo "   ✅ Stable loss progression"
echo "   ⚠️  Slightly slower learning (acceptable trade-off)"

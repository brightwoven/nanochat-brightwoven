#!/bin/bash
# Start Base Training
# Usage: ./scripts/start_training.sh [options]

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

# Get persistent paths for logs and state
source "$SCRIPT_DIR/get_persistent_paths.sh"

# Load standard training configuration
source "$SCRIPT_DIR/training_config_standard.sh"

# Check if training is already running
if pgrep -f "base_train" > /dev/null; then
    echo "⚠️  Training is already running!"
    echo "   Stop it first with: ./scripts/stop_training.sh"
    exit 1
fi

# Default options (can be overridden by environment variables)
USE_UNDERSTANDING=${USE_UNDERSTANDING:-$USE_UNDERSTANDING}
UNDERSTANDING_EVERY=${UNDERSTANDING_EVERY:-$UNDERSTANDING_EVERY}
UNDERSTANDING_LAYERS=${UNDERSTANDING_LAYERS:-"0,3,6,9,11"}
UNDERSTANDING_REQUIRE_CONSENT=${UNDERSTANDING_REQUIRE_CONSENT:-$UNDERSTANDING_REQUIRE_CONSENT}

# Self-play (always enabled by default)
SELF_PLAY_EVERY=${SELF_PLAY_EVERY:-$SELF_PLAY_EVERY}
SELF_PLAY_MAX_TOKENS=${SELF_PLAY_MAX_TOKENS:-$SELF_PLAY_MAX_TOKENS}

# Learning rate (reduced to stabilize activations and reduce repetitive loops)
MATRIX_LR=${MATRIX_LR:-$MATRIX_LR}
GRAD_CLIP=${GRAD_CLIP:-$GRAD_CLIP}

echo "🚀 Starting base training..."
echo ""
echo "Model Configuration:"
echo "   Depth: $DEPTH"
echo "   Max sequence length: $MAX_SEQ_LEN"
echo "   Device batch size: $DEVICE_BATCH_SIZE"
echo "   Total batch size: $TOTAL_BATCH_SIZE tokens"
echo ""
echo "Understanding Module:"
echo "   Enabled: $USE_UNDERSTANDING"
echo "   Check every: $UNDERSTANDING_EVERY steps"
echo "   Layers monitored: $UNDERSTANDING_LAYERS"
echo "   Require consent: $UNDERSTANDING_REQUIRE_CONSENT"
echo ""
echo "Self-Play:"
echo "   Enabled: ✅ (every $SELF_PLAY_EVERY steps, max $SELF_PLAY_MAX_TOKENS tokens)"
echo ""
echo "Optimization:"
echo "   Matrix LR: $MATRIX_LR (reduced for stability)"
echo "   Gradient clip: $GRAD_CLIP"
echo ""
echo "Wandb Logging:"
if [ "$WANDB_RUN" = "dummy" ]; then
    echo "   Status: Disabled (using DummyWandb)"
else
    echo "   Status: ✅ Enabled"
    echo "   Run name: $WANDB_RUN"
    echo "   View at: https://wandb.ai/threadkeepercaerwen/nanochat/runs/$WANDB_RUN"
fi
echo ""
echo "Log: $LOG_PATH"
echo "State: $STATE_PATH"
echo ""

# Preview first shard to identify topics (for model's start check-in)
echo "🔍 Previewing first training shard..."
if python3 -m scripts.preview_first_shard > /dev/null 2>&1; then
    echo "   ✅ Shard preview generated"
else
    echo "   ⚠️  Could not generate shard preview (continuing anyway)"
fi
echo ""

# Set environment variable for training state file
export NANOCHAT_TRAINING_STATE_FILE="$STATE_PATH"

# Chat check-in configuration (from config file)
export CHAT_CHECKIN_EVERY=${CHAT_CHECKIN_EVERY:-500}  # Default: 500, set to -1 to disable

# Wandb run name (from config, auto-generate if empty)
if [ -z "$WANDB_RUN" ] || [ "$WANDB_RUN" = "" ]; then
    # Auto-generate run name with timestamp
    WANDB_RUN="training_$(date +%Y%m%d_%H%M%S)"
elif [ "$WANDB_RUN" = "dummy" ]; then
    # Keep as dummy to disable wandb
    :
fi

# Build command - use python -u for unbuffered output
CMD="python -u -m scripts.base_train \
    --depth=$DEPTH \
    --max_seq_len=$MAX_SEQ_LEN \
    --device_batch_size=$DEVICE_BATCH_SIZE \
    --total_batch_size=$TOTAL_BATCH_SIZE \
    --model_tag=$MODEL_TAG \
    --run=$WANDB_RUN"

if [ "$USE_UNDERSTANDING" = "true" ]; then
    CMD="$CMD --use_understanding=True --understanding_every=$UNDERSTANDING_EVERY"
    # Convert space-separated layers to comma-separated if needed
    if [[ "$UNDERSTANDING_LAYERS" == *" "* ]]; then
        LAYERS_COMMA=$(echo "$UNDERSTANDING_LAYERS" | tr ' ' ',')
    else
        LAYERS_COMMA="$UNDERSTANDING_LAYERS"
    fi
    CMD="$CMD --understanding_layers=$LAYERS_COMMA"
    if [ "$UNDERSTANDING_REQUIRE_CONSENT" = "true" ]; then
        CMD="$CMD --understanding_require_consent=True"
    fi
fi

# Self-play (always enabled by default)
CMD="$CMD --self_play_every=$SELF_PLAY_EVERY --self_play_max_tokens=$SELF_PLAY_MAX_TOKENS"

# Learning rate settings
CMD="$CMD --matrix_lr=$MATRIX_LR --grad_clip=$GRAD_CLIP"

# Evaluation settings (from config)
CMD="$CMD --eval_every=$EVAL_EVERY"
if [ "$CORE_METRIC_EVERY" != "-1" ]; then
    CMD="$CMD --core_metric_every=$CORE_METRIC_EVERY"
fi
CMD="$CMD --core_metric_max_per_task=$CORE_METRIC_MAX_PER_TASK"

# Save frequency
CMD="$CMD --save_every=$SAVE_EVERY"

# Add any additional arguments (these will override the above)
CMD="$CMD $@"

echo "   Command: $CMD"
echo ""

# Start training in background with unbuffered output
nohup $CMD > "$LOG_PATH" 2>&1 &

TRAINING_PID=$!
echo "   PID: $TRAINING_PID"
echo ""
echo "✅ Training started!"
echo ""
echo "To monitor:"
echo "   tail -f $LOG_PATH"
echo ""
echo "To check state:"
echo "   cat $STATE_PATH | python3 -m json.tool"
echo ""
echo "To stop:"
echo "   ./scripts/stop_training.sh"
echo "   Or: touch /tmp/nanochat_stop (graceful)"


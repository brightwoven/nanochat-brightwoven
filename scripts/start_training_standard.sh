#!/bin/bash
# Standard Training Start Script
# This script uses the standard training configuration for consistent training runs
#
# ⚠️  CRITICAL: DO NOT redirect training output to /tmp/ - use persistent log paths!
# All training data is important and must survive reboots.
# See: docs/guides/DEVELOPMENT_GUIDELINES.md
#
# Usage:
#   ./scripts/start_training_standard.sh [RESUME_FROM_STEP] [NUM_ITERATIONS]
#
# Examples:
#   ./scripts/start_training_standard.sh 33000 2000    # Train from step 33,000 for 2,000 steps
#   ./scripts/start_training_standard.sh 35000        # Train from step 35,000 (default: 2,000 steps)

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

# Ensure PyTorch will use GPU (avoid accidental multi-hour CPU validation)
if [ "${ALLOW_CPU_TRAINING:-}" != "1" ]; then
    echo "Checking GPU availability for PyTorch..."
    if ! "$PROJECT_DIR/.venv/bin/python" -c "import torch; exit(0 if torch.cuda.is_available() else 1)" 2>/dev/null; then
        echo "❌ PyTorch cannot see a GPU (torch.cuda.is_available() is False)."
        echo "   Training would run on CPU and validation would take many hours."
        echo "   Run this script from a terminal where: nvidia-smi works and scripts/check_gpu.py shows cuda.is_available() = True"
        echo "   To allow CPU training anyway: ALLOW_CPU_TRAINING=1 $0 $*"
        exit 1
    fi
    echo "  ✅ GPU available to PyTorch"
fi

# GPU/CPU Efficiency Check
echo "Checking GPU/CPU resources..."
if command -v nvidia-smi &> /dev/null; then
    GPU_MEMORY=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits | awk -F', ' '{print $2-$1}')
    echo "  GPU Memory Available: ${GPU_MEMORY} MB"
    
    # Check if exploration server is using GPU
    if pgrep -f "exploration_server" > /dev/null; then
        EXPLORATION_GPU=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader | grep -E "$(pgrep -f exploration_server | tr '\n' '|')" | awk '{sum+=$2} END {print sum}')
        if [ -n "$EXPLORATION_GPU" ] && [ "$EXPLORATION_GPU" -gt 1000 ]; then
            echo "  ⚠️  Exploration server is using ${EXPLORATION_GPU} MB GPU memory"
            echo "  💡 Recommendation: Enable CPU offloading: ./scripts/start_exploration.sh 8001 d12 \"\" true"
            echo "  💡 Or stop exploration server: ./scripts/stop_exploration.sh"
        else
            echo "  ✅ Exploration server using CPU offloading (minimal GPU usage)"
        fi
    fi
else
    echo "  ℹ️  nvidia-smi not available (CPU-only or no GPU)"
fi
echo ""

# Load standard configuration
source "$SCRIPT_DIR/training_config_standard.sh"

# Export chat check-in configuration (from config file)
export CHAT_CHECKIN_EVERY=${CHAT_CHECKIN_EVERY:-500}  # Default: 500, set to -1 to disable

# Parse arguments
RESUME_FROM_STEP=${1:-${RESUME_FROM_STEP:-0}}
NUM_ITERATIONS=${2:-${NUM_ITERATIONS:-2000}}

# Calculate final step
FINAL_STEP=$((RESUME_FROM_STEP + NUM_ITERATIONS))

# Preview first shard to identify topics (for model's start check-in)
if [ "$RESUME_FROM_STEP" = "0" ] || [ -z "$RESUME_FROM_STEP" ]; then
    echo "🔍 Previewing first training shard..."
    if python3 -m scripts.preview_first_shard > /dev/null 2>&1; then
        echo "   ✅ Shard preview generated"
    else
        echo "   ⚠️  Could not generate shard preview (continuing anyway)"
    fi
    echo ""
fi

echo "============================================================"
echo "Standard Training Configuration"
echo "============================================================"
echo ""
echo "Training Run:"
echo "  - Start step: $RESUME_FROM_STEP"
echo "  - Iterations: $NUM_ITERATIONS"
echo "  - Final step: $FINAL_STEP"
echo "  - Model: d${DEPTH} (depth=$DEPTH, max_seq_len=$MAX_SEQ_LEN)"
echo "  - Batch size: $DEVICE_BATCH_SIZE (device), $TOTAL_BATCH_SIZE tokens (total)"
echo "  - Save every: $SAVE_EVERY steps"
echo ""
echo "Understanding Module: ✅ Enabled"
echo "  - Check every: $UNDERSTANDING_EVERY steps"
echo "  - Layers monitored: $UNDERSTANDING_LAYERS"
echo "  - Features:"
echo "    • SAE-based feature tracking (layers: $SAE_LAYERS)"
echo "    • Concept freezing detection"
echo "    • Bias detection and monitoring"
echo "    • Activation pattern analysis"
echo ""
echo "Self-Play: ✅ Enabled"
echo "  - Reflection every: $SELF_PLAY_EVERY steps"
echo "  - Max tokens: $SELF_PLAY_MAX_TOKENS"
echo "  - Features:"
echo "    • Self-reflection on learning"
echo "    • Journal entry generation"
echo "    • Feature exploration commands"
echo ""
echo "Optimization:"
echo "  - Matrix LR: $MATRIX_LR (stabilized)"
echo "  - Gradient clipping: $GRAD_CLIP"
echo ""
echo "Evaluation:"
echo "  - Validation every: $EVAL_EVERY steps"
echo "  - CORE metrics every: $CORE_METRIC_EVERY steps"
echo ""
echo "Wandb Logging:"
if [ "$WANDB_RUN" = "dummy" ]; then
    echo "  - Status: Disabled (using DummyWandb)"
else
    echo "  - Status: ✅ Enabled"
    echo "  - Run name: $WANDB_RUN"
    echo "  - View at: https://wandb.ai/threadkeepercaerwen/nanochat/runs/$WANDB_RUN"
fi
echo ""
echo "GPU/CPU Efficiency:"
echo "  - Training device: $TRAINING_DEVICE"
echo "  - Exploration CPU offload: $EXPLORATION_CPU_OFFLOAD"
echo "  - 💡 Ensure exploration server uses CPU offloading for best GPU availability"
echo ""
echo "============================================================"
echo ""

# Wandb run name (from config, auto-generate if empty)
if [ -z "$WANDB_RUN" ] || [ "$WANDB_RUN" = "" ]; then
    # Auto-generate run name with timestamp
    WANDB_RUN="training_$(date +%Y%m%d_%H%M%S)"
elif [ "$WANDB_RUN" = "dummy" ]; then
    # Keep as dummy to disable wandb
    :
fi

# Convert boolean values to Python literals
USE_UNDERSTANDING_PYTHON=$( [ "$USE_UNDERSTANDING" = "true" ] && echo "True" || echo "False" )
UNDERSTANDING_REQUIRE_CONSENT_PYTHON=$( [ "$UNDERSTANDING_REQUIRE_CONSENT" = "true" ] && echo "True" || echo "False" )

# Use python from venv (full path to ensure it works in nohup)
PYTHON_CMD="$PROJECT_DIR/.venv/bin/python"
if [ ! -f "$PYTHON_CMD" ]; then
    # Fallback to system python if venv python not found
    PYTHON_CMD="python3"
    echo "⚠️  Warning: Using system python instead of venv python"
fi

# Build command
CMD="$PYTHON_CMD -u -m scripts.base_train \
    --depth=${DEPTH} \
    --max_seq_len=${MAX_SEQ_LEN} \
    --device_batch_size=${DEVICE_BATCH_SIZE} \
    --total_batch_size=${TOTAL_BATCH_SIZE} \
    --num_iterations=${NUM_ITERATIONS} \
    --resume_from_step=${RESUME_FROM_STEP} \
    --run=${WANDB_RUN} \
    --use_understanding=${USE_UNDERSTANDING_PYTHON} \
    --understanding_every=${UNDERSTANDING_EVERY} \
    --understanding_layers=${UNDERSTANDING_LAYERS}"
    
# Add understanding_require_consent if it's set
if [ -n "$UNDERSTANDING_REQUIRE_CONSENT" ]; then
    CMD="$CMD --understanding_require_consent=${UNDERSTANDING_REQUIRE_CONSENT_PYTHON}"
fi

CMD="$CMD \
    --self_play_every=${SELF_PLAY_EVERY} \
    --self_play_max_tokens=${SELF_PLAY_MAX_TOKENS} \
    --matrix_lr=${MATRIX_LR} \
    --grad_clip=${GRAD_CLIP} \
    --eval_every=${EVAL_EVERY} \
    --core_metric_every=${CORE_METRIC_EVERY} \
    --core_metric_max_per_task=${CORE_METRIC_MAX_PER_TASK} \
    --save_every=${SAVE_EVERY} \
    --model_tag=${MODEL_TAG}"

echo "Command: ${CMD}"
echo ""

# Set environment variables to prevent writing to /tmp/ (root drive is full!)
# Wandb cache/artifacts
export WANDB_DIR="$PROJECT_DIR/.cache-nanochat/wandb"
export WANDB_CACHE_DIR="$PROJECT_DIR/.cache-nanochat/wandb_cache"
mkdir -p "$WANDB_DIR"
mkdir -p "$WANDB_CACHE_DIR"

# Set filtered data directory if it exists (for focused training)
# But only if TRAINING_DATA_DIR is not already set
if [ -z "$TRAINING_DATA_DIR" ]; then
    FILTERED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/communication_physics_fiction"
    if [ -d "$FILTERED_DATA_DIR" ]; then
        export TRAINING_DATA_DIR="$FILTERED_DATA_DIR"
        echo "✅ Using filtered training data: $TRAINING_DATA_DIR"
    else
        echo "ℹ️  Using standard training data (filtered data not found)"
    fi
else
    echo "✅ Using custom training data: $TRAINING_DATA_DIR"
fi

# PyTorch inductor cache (compiled kernels)
export TORCH_INDUCTOR_CACHE_DIR="$PROJECT_DIR/.cache-nanochat/torch_inductor_cache"
mkdir -p "$TORCH_INDUCTOR_CACHE_DIR"

# Get persistent log path (not /tmp!). Use WANDB_RUN when set so log name matches run name (e.g. training_YYYYMMDD_HHMMSS).
LOG_DIR="$PROJECT_DIR/.cache-nanochat/logs"
mkdir -p "$LOG_DIR"
if [ -n "$WANDB_RUN" ] && [ "$WANDB_RUN" != "dummy" ]; then
  LOG_PATH="$LOG_DIR/${WANDB_RUN}.log"
  TIMESTAMP="${WANDB_RUN#training_}"  # for diagnostic filename
else
  TIMESTAMP=$(date +%Y%m%d_%H%M%S)
  LOG_PATH="$LOG_DIR/training_${TIMESTAMP}.log"
fi

# Diagnostic: capture launch context (helps debug tail/streaming issues)
DIAG_DIR="$PROJECT_DIR/.cache-nanochat/diagnostics"
mkdir -p "$DIAG_DIR"
{
  echo "timestamp=$(date -Iseconds)"
  echo "log_path=$LOG_PATH"
  echo "cwd=$(pwd)"
  echo "ppid=$PPID"
  echo "parent_cmd=$(ps -o comm= -p $PPID 2>/dev/null || echo 'unknown')"
  echo "invoked_from=$0"
} > "$DIAG_DIR/training_launch_${TIMESTAMP}.txt"

# Start training in background with unbuffered output
# stdbuf -o0 -e0 forces unbuffered I/O so tail -f sees output in real-time
# (when stdout is redirected to a file, libc defaults to full buffering)
if command -v stdbuf >/dev/null 2>&1; then
  stdbuf -o0 -e0 nohup $CMD > "$LOG_PATH" 2>&1 &
else
  nohup $CMD > "$LOG_PATH" 2>&1 &
fi

TRAINING_PID=$!
echo "   PID: ${TRAINING_PID}"
echo "training_pid=$TRAINING_PID" >> "$DIAG_DIR/training_launch_${TIMESTAMP}.txt"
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
echo "After training completes (step $FINAL_STEP):"
echo "   - Review training metrics in: $LOG_PATH"
echo "   - Check journal entries: collaborative_journals/shared/journal_entries.jsonl"
echo "   - Review self-play traces: collaborative_journals/shared/training_self_play_traces.jsonl"
echo "   - Check concept freezing suggestions (feature-level detection)"
echo "   - Evaluate benchmarks: python -m scripts.base_eval --step $FINAL_STEP"
echo ""

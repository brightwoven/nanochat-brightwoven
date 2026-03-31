#!/bin/bash
# Quick Training Status Check
# Usage: ./scripts/training_status.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Get persistent paths
BASE_DIR="${PROJECT_DIR}/.cache-nanochat"
STATE_FILE="${BASE_DIR}/training_state/training_state.json"

echo "============================================================"
echo "Training Status Check"
echo "============================================================"
echo ""

# Check if training is running
if pgrep -f "base_train" > /dev/null; then
    TRAINING_PID=$(pgrep -f "base_train" | head -1)
    echo "✅ Training: RUNNING (PID: $TRAINING_PID)"
    
    # Find most recent training log (prioritize persistent location)
    LOG_FILE=""
    if [ -d "${BASE_DIR}/logs" ]; then
        LOG_FILE=$(ls -t "${BASE_DIR}/logs"/training_*.log 2>/dev/null | head -1)
    fi
    # Fallback to /tmp only if no persistent log exists (for backwards compatibility)
    if [ -z "$LOG_FILE" ] || [ ! -f "$LOG_FILE" ]; then
        if [ -f /tmp/base_training.log ]; then
            LOG_FILE="/tmp/base_training.log"
        fi
    fi
    
    if [ -n "$LOG_FILE" ] && [ -f "$LOG_FILE" ]; then
        LAST_STEP=$(grep -E "^Step [0-9]+|^step [0-9]+" "$LOG_FILE" | tail -1 | grep -oE "[0-9]+" | head -1 || echo "unknown")
        LAST_LOSS=$(grep -E "^Step [0-9]+|^step [0-9]+" "$LOG_FILE" | tail -1 | grep -oE "loss: [0-9.]+" | grep -oE "[0-9.]+" || echo "unknown")
        echo "   Current step: $LAST_STEP"
        echo "   Current loss: $LAST_LOSS"
        echo "   Log: $LOG_FILE"
        
        # Check training state file (persistent location)
        if [ -f "$STATE_FILE" ]; then
            PCT_DONE=$(cat "$STATE_FILE" 2>/dev/null | python3 -c "import sys, json; d=json.load(sys.stdin); print(f\"{d.get('pct_done', 0):.1f}%\")" 2>/dev/null || echo "unknown")
            echo "   Progress: $PCT_DONE"
        fi
    fi
else
    echo "❌ Training: NOT RUNNING"
    
    # Check if there's a recent checkpoint
    CHECKPOINT_DIR="$HOME/.cache/nanochat/base_checkpoints/d12"
    if [ -d "$CHECKPOINT_DIR" ]; then
        LATEST_CHECKPOINT=$(ls -t "$CHECKPOINT_DIR"/model_*.pt 2>/dev/null | head -1)
        if [ -n "$LATEST_CHECKPOINT" ]; then
            STEP=$(basename "$LATEST_CHECKPOINT" | grep -oE "[0-9]+")
            echo "   Latest checkpoint: Step $STEP"
            echo "   Resume with: ./scripts/start_training_standard.sh $STEP 2000"
        fi
    fi
fi

echo ""

# Check exploration server
if pgrep -f "exploration_server" > /dev/null; then
    EXPLORATION_PID=$(pgrep -f "exploration_server" | head -1)
    echo "✅ Exploration Server: RUNNING (PID: $EXPLORATION_PID)"
    
    # Check GPU usage
    if command -v nvidia-smi &> /dev/null; then
        EXPLORATION_GPU=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null | grep "$EXPLORATION_PID" | awk -F', ' '{print $2}' || echo "0")
        if [ -n "$EXPLORATION_GPU" ] && [ "$EXPLORATION_GPU" -gt 1000 ]; then
            echo "   ⚠️  Using ${EXPLORATION_GPU} MB GPU (consider CPU offloading)"
        else
            echo "   ✅ Using CPU offloading (minimal GPU usage)"
        fi
    fi
else
    echo "❌ Exploration Server: NOT RUNNING"
fi

echo ""

# Check GPU memory
if command -v nvidia-smi &> /dev/null; then
    echo "GPU Memory:"
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader | \
        awk -F', ' '{printf "   Used: %d MB / %d MB (%.1f%%)\n", $1, $2, ($1/$2)*100}'
else
    echo "GPU: nvidia-smi not available"
fi

echo ""

# Recent log entries (prioritize persistent location)
LOG_FILE=""
if [ -d "${BASE_DIR}/logs" ]; then
    LOG_FILE=$(ls -t "${BASE_DIR}/logs"/training_*.log 2>/dev/null | head -1)
fi
# Fallback to /tmp only if no persistent log exists
if [ -z "$LOG_FILE" ] || [ ! -f "$LOG_FILE" ]; then
    if [ -f /tmp/base_training.log ]; then
        LOG_FILE="/tmp/base_training.log"
    fi
fi

if [ -n "$LOG_FILE" ] && [ -f "$LOG_FILE" ]; then
    echo "Recent Log Entries:"
    tail -3 "$LOG_FILE" | sed 's/^/   /'
else
    echo "Log file: No training log found (check ${BASE_DIR}/logs/)"
fi

echo ""
echo "============================================================"

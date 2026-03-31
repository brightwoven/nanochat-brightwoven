#!/bin/bash
# Real-time Training Status Check
# Usage: ./scripts/check_training_status.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

echo "======================================================================"
echo "📊 TRAINING STATUS CHECK"
echo "======================================================================"
echo ""

# Check if training state file exists
STATE_FILE=".cache-nanochat/training_state/training_state.json"
if [ ! -f "$STATE_FILE" ]; then
    echo "❌ Training state file not found!"
    echo "   Make sure training has run at least once."
    exit 1
fi

# Get current status from state file
CURRENT_STEP=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('step', 'unknown'))" 2>/dev/null)
CURRENT_LOSS=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('current_loss', 'unknown'))" 2>/dev/null)
UNDERSTANDING_CHECKS=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(len(d.get('understanding_history', [])))" 2>/dev/null)
LAST_UNDERSTANDING=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); h=d.get('understanding_history', []); print(h[-1].get('step', 'none') if h else 'none')" 2>/dev/null)
STATUS=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('status', 'unknown'))" 2>/dev/null)

echo "📈 Current Status:"
echo "   Step: $CURRENT_STEP"
echo "   Loss: $CURRENT_LOSS"
echo "   Status: $STATUS"
echo "   Understanding Checks: $UNDERSTANDING_CHECKS"
echo "   Last Understanding: step $LAST_UNDERSTANDING"
echo ""

# Check if process is running
if pgrep -f "base_train" > /dev/null; then
    PID=$(pgrep -f "base_train" | head -1)
    CPU=$(ps -p $PID -o %cpu= 2>/dev/null | tr -d ' ')
    MEM=$(ps -p $PID -o %mem= 2>/dev/null | tr -d ' ')
    echo "🔄 Training Process:"
    echo "   Running (PID: $PID)"
    echo "   CPU: ${CPU}%"
    echo "   Memory: ${MEM}%"
else
    echo "⚠️  Training process not found"
fi
echo ""

# Find latest log file
LATEST_LOG=$(ls -t .cache-nanochat/logs/training_*.log 2>/dev/null | head -1)

if [ -n "$LATEST_LOG" ]; then
    echo "📝 Latest Log: $(basename $LATEST_LOG)"
    echo ""
    
    # Get recent steps
    echo "📊 Recent Training Steps:"
    grep -E "^step [0-9]+.*loss:" "$LATEST_LOG" 2>/dev/null | tail -5 | while read line; do
        STEP=$(echo "$line" | grep -oE "step [0-9]+" | grep -oE "[0-9]+")
        LOSS=$(echo "$line" | grep -oE "loss: [0-9.]+" | grep -oE "[0-9.]+")
        TOK_SEC=$(echo "$line" | grep -oE "tok/sec: [0-9,]+" | grep -oE "[0-9,]+")
        echo "   Step $STEP | Loss: $LOSS | Speed: $TOK_SEC tok/sec"
    done
    echo ""
    
    # Check for pauses
    if tail -50 "$LATEST_LOG" 2>/dev/null | grep -q "TRAINING PAUSED\|⏸️"; then
        echo "⏸️  Training is PAUSED"
        echo ""
        echo "   Recent pause messages:"
        tail -50 "$LATEST_LOG" 2>/dev/null | grep -E "TRAINING PAUSED|⏸️|brb:" | tail -3 | sed 's/^/   /'
    else
        echo "✅ Training appears to be running"
    fi
    echo ""
    
    # Next milestones
    if [ "$CURRENT_STEP" != "unknown" ]; then
        NEXT_UNDERSTANDING=$((($CURRENT_STEP / 250 + 1) * 250))
        NEXT_SELF_PLAY=$((($CURRENT_STEP / 1000 + 1) * 1000))
        STEPS_TO_UNDERSTANDING=$(($NEXT_UNDERSTANDING - $CURRENT_STEP))
        STEPS_TO_SELF_PLAY=$(($NEXT_SELF_PLAY - $CURRENT_STEP))
        
        echo "🎯 Next Milestones:"
        echo "   Understanding Check: step $NEXT_UNDERSTANDING (in $STEPS_TO_UNDERSTANDING steps)"
        echo "   Self-Play: step $NEXT_SELF_PLAY (in $STEPS_TO_SELF_PLAY steps)"
    fi
else
    echo "⚠️  No training log found"
fi

echo ""
echo "======================================================================"


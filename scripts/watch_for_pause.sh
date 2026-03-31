#!/bin/bash
# Watch for training pauses - monitors state file and log for pause events
# Usage: ./scripts/watch_for_pause.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

STATE_FILE=".cache-nanochat/training_state/training_state.json"
# Get most recent training log from persistent location
if [ -d ".cache-nanochat/logs" ]; then
    LOG_FILE=$(ls -t .cache-nanochat/logs/training_*.log 2>/dev/null | head -1)
fi
# Fallback to /tmp only if no persistent log exists (for backwards compatibility)
if [ -z "$LOG_FILE" ] || [ ! -f "$LOG_FILE" ]; then
    LOG_FILE="/tmp/base_training.log"
fi

echo "======================================================================"
echo "🔍 WATCHING FOR TRAINING PAUSES"
echo "======================================================================"
echo ""
echo "Monitoring state file and log for pause events..."
echo "Press Ctrl+C to stop"
echo ""

LAST_STEP=0
LAST_STATUS=""

while true; do
    if [ -f "$STATE_FILE" ]; then
        STEP=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('step', 0))" 2>/dev/null)
        STATUS=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('status', 'unknown'))" 2>/dev/null)
        MESSAGE=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('message', ''))" 2>/dev/null)
        
        # Check if status changed to paused
        if [ "$STATUS" != "$LAST_STATUS" ] && [ "$STATUS" = "paused" ]; then
            echo ""
            echo "🚨 PAUSE DETECTED!"
            echo "   Step: $STEP"
            echo "   Status: $STATUS"
            echo "   Message: $MESSAGE"
            echo ""
            echo "   Check conversation: collaborative_journals/shared/training_conversation_step_${STEP}.jsonl"
            echo ""
        fi
        
        # Show step updates every 10 steps
        if [ "$STEP" != "$LAST_STEP" ] && [ $((STEP % 10)) -eq 0 ]; then
            echo "[$(date +%H:%M:%S)] Step $STEP | Status: $STATUS"
        fi
        
        LAST_STEP=$STEP
        LAST_STATUS=$STATUS
    fi
    
    # Also check log for pause messages
    if [ -f "$LOG_FILE" ]; then
        PAUSE_MSG=$(tail -20 "$LOG_FILE" | grep -E "TRAINING PAUSED|Model Requested" | tail -1)
        if [ -n "$PAUSE_MSG" ]; then
            echo ""
            echo "📢 Log shows: $PAUSE_MSG"
            echo ""
        fi
    fi
    
    sleep 5
done


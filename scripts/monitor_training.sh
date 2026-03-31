#!/bin/bash
# Monitor Training Progress
# This script watches the training state file and displays current progress

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Use persistent location (new) with fallback to /tmp (old)
BASE_DIR="${PROJECT_DIR}/.cache-nanochat"
STATE_FILE="${BASE_DIR}/training_state/training_state.json"

# Fallback to old location if new one doesn't exist
if [ ! -f "$STATE_FILE" ]; then
    STATE_FILE="/tmp/nanochat_training_state.json"
fi

CHECK_INTERVAL=5  # Check every 5 seconds

echo "🔍 Monitoring training progress..."
echo "   State file: $STATE_FILE"
echo "   Checking every $CHECK_INTERVAL seconds"
echo "   Press Ctrl+C to stop"
echo ""

while true; do
    if [ -f "$STATE_FILE" ]; then
        # Extract current step and loss
        STEP=$(python3 -c "import json; data = json.load(open('$STATE_FILE')); print(data.get('step', 'N/A'))" 2>/dev/null)
        LOSS=$(python3 -c "import json; data = json.load(open('$STATE_FILE')); print(f\"{data.get('loss', 'N/A'):.6f}\" if data.get('loss') else 'N/A')" 2>/dev/null)
        ACTIVE=$(python3 -c "import json; data = json.load(open('$STATE_FILE')); print('✅ Active' if data.get('active') else '⏸️  Paused')" 2>/dev/null)
        LAST_UPDATE=$(stat -c "%y" "$STATE_FILE" 2>/dev/null | cut -d'.' -f1)
        
        # Clear line and print status
        printf "\r%s | Step: %s | Loss: %s | Last Update: %s" "$ACTIVE" "$STEP" "$LOSS" "$LAST_UPDATE"
    else
        printf "\r⏳ Waiting for training state file..."
    fi
    
    sleep $CHECK_INTERVAL
done


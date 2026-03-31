#!/bin/bash
# Watch Training Progress - Shows step, loss, understanding checks, and self-play
# Usage: ./scripts/watch_training.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Find latest log file
LATEST_LOG=$(ls -t .cache-nanochat/logs/training_*.log 2>/dev/null | head -1)

if [ -z "$LATEST_LOG" ]; then
    echo "❌ No training log found!"
    echo "   Make sure training is running"
    exit 1
fi

echo "📊 Watching training progress..."
echo "   Log: $LATEST_LOG"
echo "   Press Ctrl+C to stop"
echo ""

# Show recent matching lines first (last 20)
echo "=== Recent activity ==="
grep -E 'step [0-9]|Step [0-9]|loss:|Understanding|Self-play|TRAINING PAUSED|brb:|Understanding insights added' "$LATEST_LOG" | tail -20
echo ""
echo "=== Watching for new updates... ==="
echo ""

# Watch the log with filtered output
tail -f "$LATEST_LOG" | grep --line-buffered -E 'step [0-9]|Step [0-9]|loss:|Understanding|Self-play|TRAINING PAUSED|brb:|Understanding insights added'

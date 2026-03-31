#!/bin/bash
# Follow the most recent reorganize log file

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

LOG_DIR="${LOG_DIR:-.cache-nanochat/logs}"

# Find most recent log file
LOG_FILE=$(ls -t "$LOG_DIR"/reorganize_linear_*.log 2>/dev/null | head -1)

if [ -z "$LOG_FILE" ]; then
    echo "❌ No log file found in $LOG_DIR"
    echo ""
    echo "Start a background process first:"
    echo "   ./scripts/run_reorganize_background.sh"
    exit 1
fi

echo "📋 Following log: $LOG_FILE"
echo "   (Press Ctrl+C to stop)"
echo ""
echo "----------------------------------------"
echo ""

tail -f "$LOG_FILE"


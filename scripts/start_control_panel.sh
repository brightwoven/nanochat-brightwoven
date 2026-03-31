#!/bin/bash
# Start Control Panel
# Usage: ./scripts/start_control_panel.sh [port]

set -e

PORT=${1:-8000}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Activate virtual environment
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv .venv"
    exit 1
fi

source .venv/bin/activate

# Check if control panel is already running
if pgrep -f "control_panel" > /dev/null; then
    echo "⚠️  Control panel is already running!"
    echo "   Stop it first or use a different port"
    exit 1
fi

# Start control panel
echo "🚀 Starting control panel..."
echo "   Port: $PORT"
echo "   URL: http://localhost:$PORT"

python -m scripts.control_panel --port "$PORT" &

CONTROL_PID=$!
echo "   PID: $CONTROL_PID"

# Wait a moment
sleep 2

# Check if started (wait a bit more)
sleep 1
if python -c "import urllib.request; urllib.request.urlopen('http://localhost:$PORT/api/status', timeout=2)" 2>/dev/null; then
    echo "✅ Control panel is running!"
    echo ""
    echo "Open in browser: http://localhost:$PORT"
    echo ""
    echo "To stop: pkill -f control_panel"
else
    echo "⚠️  Control panel may still be starting..."
    echo "   Check: http://localhost:$PORT/api/status"
fi


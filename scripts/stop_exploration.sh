#!/bin/bash
# Stop Exploration Server (Graceful Shutdown)
# Usage: ./scripts/stop_exploration.sh [--force]
#   or:  ./scripts/stop_exploration.sh --help

set -e

# Help message
if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    cat << EOF
Stop Exploration Server

Usage:
    ./scripts/stop_exploration.sh [--force]

Options:
    --force     Force kill if graceful shutdown fails (default: auto)

This script will:
1. Try graceful shutdown (SIGTERM) - allows server to clean up
2. Wait 5 seconds for graceful shutdown
3. Force kill (SIGKILL) if still running
4. Clean up PID file

Examples:
    ./scripts/stop_exploration.sh
    ./scripts/stop_exploration.sh --force
EOF
    exit 0
fi

FORCE=${1:-}

echo "🛑 Stopping exploration server..."

# Check PID file first
if [ -f /tmp/exploration_server.pid ]; then
    PID_FROM_FILE=$(cat /tmp/exploration_server.pid)
    if ps -p "$PID_FROM_FILE" > /dev/null 2>&1; then
        echo "   Found PID from file: $PID_FROM_FILE"
        PIDS="$PID_FROM_FILE"
    else
        echo "   PID file exists but process not found, cleaning up..."
        rm -f /tmp/exploration_server.pid
        PIDS=""
    fi
else
    PIDS=""
fi

# Also find any other exploration server processes
OTHER_PIDS=$(pgrep -f "exploration_server" || true)
if [ -n "$OTHER_PIDS" ]; then
    if [ -n "$PIDS" ]; then
        # Merge PIDs, removing duplicates
        ALL_PIDS=$(echo "$PIDS $OTHER_PIDS" | tr ' ' '\n' | sort -u | tr '\n' ' ')
        PIDS="$ALL_PIDS"
    else
        PIDS="$OTHER_PIDS"
    fi
fi

if [ -z "$PIDS" ]; then
    echo "✅ No exploration server processes found"
    rm -f /tmp/exploration_server.pid
    exit 0
fi

echo "   Found processes: $PIDS"

# Try graceful shutdown first (SIGTERM)
echo "   Attempting graceful shutdown..."
for PID in $PIDS; do
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "   Sending SIGTERM to PID $PID..."
        kill -TERM "$PID" 2>/dev/null || true
    fi
done

# Wait for graceful shutdown (longer wait for cleanup)
WAIT_TIME=5
echo "   Waiting ${WAIT_TIME} seconds for graceful shutdown..."
sleep $WAIT_TIME

# Check if processes are still running
REMAINING=""
for PID in $PIDS; do
    if ps -p "$PID" > /dev/null 2>&1; then
        REMAINING="$REMAINING $PID"
    fi
done
REMAINING=$(echo "$REMAINING" | xargs)

if [ -n "$REMAINING" ]; then
    if [ "$FORCE" = "--force" ]; then
        echo "   Force killing remaining processes..."
    else
        echo "   Some processes still running, force killing..."
    fi
    for PID in $REMAINING; do
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "   Sending SIGKILL to PID $PID..."
            kill -KILL "$PID" 2>/dev/null || true
        fi
    done
    sleep 1
fi

# Final check
FINAL_CHECK=$(pgrep -f "exploration_server" || true)
if [ -n "$FINAL_CHECK" ]; then
    echo "⚠️  Some processes may still be running: $FINAL_CHECK"
    echo "   Check manually: ps aux | grep exploration_server"
    exit 1
else
    echo "✅ Exploration server stopped gracefully"
    rm -f /tmp/exploration_server.pid
    exit 0
fi


#!/bin/bash
# Stop Base Training
# Usage: ./scripts/stop_training.sh [graceful|force]

set -e

MODE=${1:-graceful}

echo "🛑 Stopping base training..."

if [ "$MODE" = "graceful" ]; then
    echo "   Attempting graceful shutdown..."
    
    # Create stop file for graceful shutdown
    touch /tmp/nanochat_stop
    echo "   Created /tmp/nanochat_stop"
    echo "   Training will stop at next consent check"
    echo ""
    echo "   To force stop immediately, run: ./scripts/stop_training.sh force"
    
    # Wait a moment
    sleep 2
    
    # Check if still running
    if pgrep -f "base_train" > /dev/null; then
        echo "   Training is still running (waiting for consent check)..."
        echo "   Monitor: tail -f /tmp/base_training.log"
    else
        echo "✅ Training stopped"
    fi
else
    echo "   Force stopping..."
    
    # Find and kill training processes
    PIDS=$(pgrep -f "base_train" || true)
    
    if [ -z "$PIDS" ]; then
        echo "✅ No training processes found"
        exit 0
    fi
    
    echo "   Found processes: $PIDS"
    
    # Kill processes
    for PID in $PIDS; do
        echo "   Killing PID $PID..."
        kill -TERM "$PID" 2>/dev/null || kill -KILL "$PID" 2>/dev/null || true
    done
    
    sleep 1
    
    # Final check
    if pgrep -f "base_train" > /dev/null; then
        echo "⚠️  Some processes may still be running"
        echo "   Check manually: ps aux | grep base_train"
    else
        echo "✅ Training stopped"
    fi
    
    # Clean up stop file
    rm -f /tmp/nanochat_stop
fi


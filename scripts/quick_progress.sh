#!/bin/bash
# Quick progress check - shows current status without continuous monitoring

LOG_FILE="/tmp/base_training.log"
STATE_FILE="/tmp/nanochat_training_state.json"
PROGRESS_FILE="/tmp/training_progress.json"

echo "🔍 QUICK PROGRESS CHECK"
echo "======================"
echo ""

# Check if process is running
if pgrep -f "base_train" > /dev/null; then
    PID=$(pgrep -f "base_train" | head -1)
    echo "✅ Process running (PID: $PID)"
else
    echo "❌ Process not running"
    exit 1
fi
echo ""

# Log file status
if [ -f "$LOG_FILE" ]; then
    SIZE=$(wc -c < "$LOG_FILE")
    MTIME=$(stat -c "%y" "$LOG_FILE" 2>/dev/null | cut -d'.' -f1)
    echo "📄 Log file: $SIZE bytes"
    echo "   Last modified: $MTIME"
    
    if [ "$SIZE" -lt 200 ]; then
        echo "   ⚠️  Still in compilation (log very small)"
    else
        echo "   ✅ Training started"
        echo ""
        echo "   Latest output:"
        tail -3 "$LOG_FILE" | sed 's/^/      /'
    fi
else
    echo "❌ Log file not found"
fi
echo ""

# Progress file
if [ -f "$PROGRESS_FILE" ]; then
    echo "📊 Progress data:"
    python3 -c "
import json
try:
    with open('$PROGRESS_FILE') as f:
        data = json.load(f)
    if data.get('latest_step'):
        step = data['latest_step']
        print(f\"   Step: {step.get('step', 'N/A')} / {step.get('total_steps', 'N/A')}\")
        print(f\"   Loss: {step.get('loss', 'N/A'):.6f}\")
        print(f\"   Speed: {step.get('tok_per_sec', 'N/A'):,} tok/sec\")
    else:
        print('   No step data yet')
except Exception as e:
    print(f'   Error: {e}')
" 2>/dev/null
else
    echo "📊 No progress file yet (run monitor_progress.py to create)"
fi
echo ""

# State file
if [ -f "$STATE_FILE" ]; then
    echo "📋 State file:"
    python3 -c "
import json
try:
    with open('$STATE_FILE') as f:
        data = json.load(f)
    print(f\"   Step: {data.get('step', 'N/A')}\")
    print(f\"   Active: {data.get('active', False)}\")
except Exception as e:
    print(f'   Error: {e}')
" 2>/dev/null
fi

echo ""
echo "💡 For continuous monitoring, run:"
echo "   python3 scripts/monitor_progress.py"


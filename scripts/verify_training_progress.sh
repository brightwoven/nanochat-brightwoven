#!/bin/bash
# Verify Training Progress - Comprehensive Check
# Run this to see if training is actually making progress

echo "🔍 TRAINING PROGRESS VERIFICATION"
echo "=================================="
echo ""

# 1. Process Status
echo "1️⃣  PROCESS STATUS:"
if pgrep -f "base_train" > /dev/null; then
    PID=$(pgrep -f "base_train" | head -1)
    ps aux | grep "$PID" | grep -v grep | awk '{printf "   ✅ Running | PID: %s | CPU: %s%% | MEM: %s%% | TIME: %s\n", $2, $3, $4, $10}'
else
    echo "   ❌ Training process not found!"
    exit 1
fi
echo ""

# 2. GPU Usage
echo "2️⃣  GPU USAGE:"
if command -v nvidia-smi &> /dev/null; then
    GPU_MEM=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>/dev/null | grep "$PID" | awk -F', ' '{print $2}')
    GPU_UTIL=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader 2>/dev/null | awk '{print $1}')
    if [ -n "$GPU_MEM" ]; then
        echo "   ✅ Using GPU: $GPU_MEM"
        echo "   GPU Utilization: $GPU_UTIL"
    else
        echo "   ⚠️  Not using GPU (might be CPU training)"
    fi
else
    echo "   ⚠️  nvidia-smi not available"
fi
echo ""

# 3. Log File Status
echo "3️⃣  LOG FILE STATUS:"
LOG_FILE="/tmp/base_training.log"
if [ -f "$LOG_FILE" ]; then
    SIZE=$(wc -c < "$LOG_FILE")
    MTIME=$(stat -c "%y" "$LOG_FILE" 2>/dev/null | cut -d'.' -f1)
    echo "   Size: $SIZE bytes"
    echo "   Last modified: $MTIME"
    
    if [ "$SIZE" -lt 200 ]; then
        echo "   ⚠️  WARNING: Log file is very small!"
        echo "      Training might not have started yet (stuck in compilation?)"
    else
        echo "   ✅ Log file has content (training likely started)"
    fi
else
    echo "   ❌ Log file not found!"
fi
echo ""

# 4. Recent Log Output
echo "4️⃣  RECENT LOG OUTPUT (last 10 lines):"
if [ -f "$LOG_FILE" ]; then
    tail -10 "$LOG_FILE" | sed 's/^/   /'
    echo ""
    echo "   Looking for: 'step' output = training started"
    echo "   If only initialization = still compiling/initializing"
else
    echo "   No log file"
fi
echo ""

# 5. Check for Errors
echo "5️⃣  ERROR CHECK:"
if [ -f "$LOG_FILE" ]; then
    ERRORS=$(grep -i "error\|exception\|traceback\|failed" "$LOG_FILE" 2>/dev/null | wc -l)
    if [ "$ERRORS" -gt 0 ]; then
        echo "   ⚠️  Found $ERRORS potential error(s):"
        grep -i "error\|exception\|traceback\|failed" "$LOG_FILE" 2>/dev/null | tail -3 | sed 's/^/      /'
    else
        echo "   ✅ No errors found in log"
    fi
else
    echo "   ⚠️  Can't check (no log file)"
fi
echo ""

# 6. State File Check
echo "6️⃣  STATE FILE CHECK:"
STATE_FILE="/tmp/nanochat_training_state.json"
if [ -f "$STATE_FILE" ]; then
    STEP=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('step', 'N/A'))" 2>/dev/null)
    ACTIVE=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('active', False))" 2>/dev/null)
    MTIME=$(stat -c "%y" "$STATE_FILE" 2>/dev/null | cut -d'.' -f1)
    echo "   Step: $STEP"
    echo "   Active: $ACTIVE"
    echo "   Last updated: $MTIME"
    
    if [ "$STEP" != "N/A" ] && [ "$STEP" != "0" ]; then
        echo "   ✅ State file shows progress (step $STEP)"
    else
        echo "   ⚠️  State file shows no progress yet"
    fi
else
    echo "   ⚠️  State file not found"
fi
echo ""

# 7. Process Activity
echo "7️⃣  PROCESS ACTIVITY:"
echo "   Files being accessed:"
lsof -p "$PID" 2>/dev/null | grep -E "parquet|\.pt|REG" | head -3 | awk '{print "      " $9}' | head -3
if lsof -p "$PID" 2>/dev/null | grep -q "parquet"; then
    echo "   ✅ Reading data files (good sign!)"
else
    echo "   ⚠️  Not reading data files (might be stuck)"
fi
echo ""

# 8. Summary
echo "📊 SUMMARY:"
echo "----------"

# Determine status
if [ -f "$LOG_FILE" ]; then
    LOG_SIZE=$(wc -c < "$LOG_FILE")
    if [ "$LOG_SIZE" -lt 200 ]; then
        echo "   ⚠️  LIKELY STUCK IN COMPILATION"
        echo "      - Log file very small (only initialization)"
        echo "      - No step output yet"
        echo "      - Process is working (CPU 100%) but not training"
        echo ""
        echo "   💡 This is normal for first run"
        echo "      - torch.compile() can take many hours"
        echo "      - Once done, training will start immediately"
        echo "      - Watch log file size to know when it finishes"
    else
        echo "   ✅ TRAINING LIKELY STARTED"
        echo "      - Log file has content"
        echo "      - Check recent output above for step numbers"
    fi
else
    echo "   ⚠️  CAN'T DETERMINE (no log file)"
fi

echo ""
echo "🔍 TO MONITOR PROGRESS:"
echo "   watch -n 10 './scripts/verify_training_progress.sh'"
echo "   or: watch -n 5 'ls -lh /tmp/base_training.log && tail -5 /tmp/base_training.log'"


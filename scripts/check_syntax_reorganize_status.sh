#!/bin/bash
# Monitor syntax data reorganization progress

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "═══════════════════════════════════════════════════════════════"
echo "📊 Syntax Data Reorganization Status"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Find the actual Python process (not the bash wrapper)
# Look for the process that has "python3" as the command (not in the bash command string)
PROCESS=$(ps aux | grep "reorganize_data_linear" | grep -v grep | awk '$11 == "python3" || $11 ~ /python3/ {print}' | head -1)

if [ -z "$PROCESS" ]; then
    echo "❌ Process not found - reorganization may have completed or stopped"
    echo ""
    # Check for completion
    OUTPUT_DIR=".cache-nanochat/linear_data/syntax"
    if [ -d "$OUTPUT_DIR" ]; then
        FILE_COUNT=$(ls "$OUTPUT_DIR"/*.parquet 2>/dev/null | wc -l)
        echo "📁 Output files found: $FILE_COUNT"
        if [ "$FILE_COUNT" -gt 0 ]; then
            echo "✅ Reorganization appears to have completed!"
        fi
    fi
    exit 0
fi

# Extract PID
PID=$(echo "$PROCESS" | awk '{print $2}')

# Get process stats
STATS=$(ps -p "$PID" -o pid,etime,pcpu,pmem,cmd --no-headers 2>/dev/null)

if [ -z "$STATS" ]; then
    echo "❌ Could not get process stats (process may have just finished)"
    exit 1
fi

# Parse stats
ELAPSED=$(echo "$STATS" | awk '{print $2}')
CPU=$(echo "$STATS" | awk '{print $3}')
MEM=$(echo "$STATS" | awk '{print $4}')

echo "🔄 Process Status:"
echo "   PID: $PID"
echo "   Running for: $ELAPSED"
echo "   CPU: ${CPU}%"
echo "   Memory: ${MEM}%"
echo ""

# Check quick scan results
QUICK_SCAN=".cache-nanochat/linear_data/syntax/shard_subject_mapping_quick_scan.json"
if [ -f "$QUICK_SCAN" ]; then
    TOTAL_SHARDS=$(python3 -c "import json; data = json.load(open('$QUICK_SCAN')); print(len(data))" 2>/dev/null)
    SYNTAX_SHARDS=$(python3 -c "import json; data = json.load(open('$QUICK_SCAN')); syntax = [k for k, v in data.items() if 'syntax' in v]; print(len(syntax))" 2>/dev/null)
    
    if [ ! -z "$TOTAL_SHARDS" ] && [ ! -z "$SYNTAX_SHARDS" ]; then
        echo "📋 Quick Scan Results:"
        echo "   Total shards scanned: $TOTAL_SHARDS"
        echo "   Shards with syntax content: $SYNTAX_SHARDS"
        echo ""
    fi
fi

# Count output files
OUTPUT_DIR=".cache-nanochat/linear_data/syntax"
if [ -d "$OUTPUT_DIR" ]; then
    FILE_COUNT=$(ls "$OUTPUT_DIR"/*.parquet 2>/dev/null | wc -l)
    JSON_COUNT=$(ls "$OUTPUT_DIR"/*.json 2>/dev/null | wc -l)
    
    echo "📁 Output Files:"
    echo "   Parquet files: $FILE_COUNT"
    echo "   JSON files: $JSON_COUNT"
    
    if [ ! -z "$SYNTAX_SHARDS" ] && [ "$SYNTAX_SHARDS" -gt 0 ]; then
        PROGRESS=$(python3 -c "print(f'{($FILE_COUNT / $SYNTAX_SHARDS) * 100:.1f}%')" 2>/dev/null)
        if [ ! -z "$PROGRESS" ]; then
            echo "   Progress: ~$PROGRESS ($FILE_COUNT / $SYNTAX_SHARDS shards processed)"
        fi
    fi
    echo ""
    
    # Show recent output files
    if [ "$FILE_COUNT" -gt 0 ]; then
        echo "📄 Recent Output Files:"
        ls -lht "$OUTPUT_DIR"/*.parquet 2>/dev/null | head -5 | awk '{print "   " $9 " (" $5 ")"}'
        echo ""
    fi
else
    echo "📁 Output directory not found yet"
    echo ""
fi

# Show recent log output
LOG_FILE=$(find .cache-nanochat/logs -name "reorganize_syntax_*.log" -type f -exec ls -lt {} + 2>/dev/null | head -1 | awk '{print $NF}')

if [ ! -z "$LOG_FILE" ] && [ -f "$LOG_FILE" ]; then
    LOG_LINES=$(wc -l < "$LOG_FILE" 2>/dev/null)
    echo "📝 Log File: $(basename "$LOG_FILE")"
    echo "   Total lines: $LOG_LINES"
    echo ""
    echo "   Recent output (last 10 lines):"
    echo "   ───────────────────────────────────────────────────────────"
    tail -10 "$LOG_FILE" 2>/dev/null | sed 's/^/   /'
    echo "   ───────────────────────────────────────────────────────────"
    echo ""
fi

# Estimate time remaining (rough)
if [ ! -z "$SYNTAX_SHARDS" ] && [ ! -z "$FILE_COUNT" ] && [ "$SYNTAX_SHARDS" -gt 0 ] && [ "$FILE_COUNT" -gt 0 ]; then
    # Parse elapsed time to minutes
    ELAPSED_MIN=$(echo "$ELAPSED" | python3 -c "
import sys
time_str = sys.stdin.read().strip()
if ':' in time_str:
    parts = time_str.split(':')
    if len(parts) == 2:
        hours, mins = map(int, parts)
        print(hours * 60 + mins)
    elif len(parts) == 3:
        hours, mins, secs = map(int, parts)
        print(hours * 60 + mins)
    else:
        print(0)
else:
    print(0)
" 2>/dev/null)
    
    if [ ! -z "$ELAPSED_MIN" ] && [ "$ELAPSED_MIN" -gt 0 ]; then
        RATE=$(python3 -c "print($FILE_COUNT / $ELAPSED_MIN)" 2>/dev/null)
        REMAINING=$(python3 -c "print(int(($SYNTAX_SHARDS - $FILE_COUNT) / $RATE))" 2>/dev/null)
        
        if [ ! -z "$REMAINING" ] && [ "$REMAINING" -gt 0 ]; then
            HOURS=$((REMAINING / 60))
            MINS=$((REMAINING % 60))
            echo "⏱️  Estimated time remaining: ~${HOURS}h ${MINS}m (rough estimate)"
            echo ""
        fi
    fi
fi

echo "💡 Tip: Run this script periodically to check progress"
echo "   Example: watch -n 60 ./scripts/check_syntax_reorganize_status.sh"


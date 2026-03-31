#!/bin/bash
# Check status of background reorganize_data_linear.py process

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

LOG_DIR="${LOG_DIR:-.cache-nanochat/logs}"

# Ensure we're in the project directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

# Find most recent PID file
PID_FILE=$(ls -t "$LOG_DIR"/reorganize_linear_*.pid 2>/dev/null | head -1)
LOG_FILE=$(ls -t "$LOG_DIR"/reorganize_linear_*.log 2>/dev/null | head -1)

if [ -z "$PID_FILE" ] || [ -z "$LOG_FILE" ]; then
    echo "❌ No reorganize process found"
    exit 1
fi

PID=$(cat "$PID_FILE" 2>/dev/null)

if [ -z "$PID" ]; then
    echo "❌ Could not read PID from $PID_FILE"
    exit 1
fi

# Check if process is running
if ps -p "$PID" > /dev/null 2>&1; then
    echo "✅ Process is running (PID: $PID)"
    echo ""
    
    # Show CPU/Memory usage
    ps -p "$PID" -o pid,pcpu,pmem,etime,cmd --no-headers | awk '{printf "   CPU: %s%%, Memory: %s%%, Runtime: %s\n", $2, $3, $4}'
    echo ""
    
    # Show last 10 lines of log
    echo "📋 Recent log output:"
    echo "   (Full log: $LOG_FILE)"
    echo "   ----------------------------------------"
    tail -10 "$LOG_FILE" | sed 's/^/   /'
    echo "   ----------------------------------------"
    echo ""
    
    # Count output files
    OUTPUT_DIR=$(grep -oP "Output: \K[^\s]+" "$LOG_FILE" | tail -1 || echo ".cache-nanochat/linear_data")
    if [ -d "$OUTPUT_DIR" ]; then
        TOTAL_FILES=$(find "$OUTPUT_DIR" -name "*.parquet" 2>/dev/null | wc -l)
        echo "📊 Output files created: $TOTAL_FILES"
        
        # Count by subject
        for subject_dir in "$OUTPUT_DIR"/*/; do
            if [ -d "$subject_dir" ]; then
                subject=$(basename "$subject_dir")
                count=$(find "$subject_dir" -name "*.parquet" 2>/dev/null | wc -l)
                if [ "$count" -gt 0 ]; then
                    echo "   $subject: $count files"
                fi
            fi
        done
    fi
    
    echo ""
    echo "To follow live progress:"
    echo "   tail -f $LOG_FILE"
    
else
    echo "❌ Process is not running (PID: $PID)"
    echo ""
    echo "Last log output:"
    echo "   ----------------------------------------"
    tail -20 "$LOG_FILE" | sed 's/^/   /'
    echo "   ----------------------------------------"
    
    # Check exit code
    if wait "$PID" 2>/dev/null; then
        EXIT_CODE=$?
        if [ "$EXIT_CODE" -eq 0 ]; then
            echo ""
            echo "✅ Process completed successfully!"
        else
            echo ""
            echo "❌ Process exited with code: $EXIT_CODE"
        fi
    fi
fi


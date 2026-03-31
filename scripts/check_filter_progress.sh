#!/bin/bash
# Quick script to check progress of shard filtering

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(cd "$SCRIPT_DIR/.." && pwd)"

if [ -f /tmp/filter_shards_pid.txt ]; then
    PID=$(cat /tmp/filter_shards_pid.txt)
    if ps -p $PID > /dev/null 2>&1; then
        # Get actual progress from log (input shards processed, not output files)
        if [ -f /tmp/filter_shards_progress.log ]; then
            # Try to get [current/total] from the log
            LAST_PROGRESS=$(tail -100 /tmp/filter_shards_progress.log | grep -o "\[[0-9]*/[0-9]*\]" | tail -1)
            if [ -n "$LAST_PROGRESS" ]; then
                CURRENT=$(echo "$LAST_PROGRESS" | grep -o "[0-9]*" | head -1)
                TOTAL=$(echo "$LAST_PROGRESS" | grep -o "[0-9]*" | tail -1)
                PERCENT=$(echo "scale=1; $CURRENT * 100 / $TOTAL" | bc 2>/dev/null || echo "0")
            else
                # Fallback to output file count
                CURRENT=$(ls -1 .cache-nanochat/filtered_data/communication_physics_fiction/*.parquet 2>/dev/null | wc -l)
                TOTAL=1325
                PERCENT=$(echo "scale=1; $CURRENT * 100 / $TOTAL" | bc 2>/dev/null || echo "0")
            fi
        else
            # Fallback if log doesn't exist
            CURRENT=$(ls -1 .cache-nanochat/filtered_data/communication_physics_fiction/*.parquet 2>/dev/null | wc -l)
            TOTAL=1325
            PERCENT=$(echo "scale=1; $CURRENT * 100 / $TOTAL" | bc 2>/dev/null || echo "0")
        fi
        
        OUTPUT_FILES=$(ls -1 .cache-nanochat/filtered_data/communication_physics_fiction/*.parquet 2>/dev/null | wc -l)
        
        echo "✅ Filtering is running (PID: $PID)"
        echo ""
        echo "Progress: $CURRENT / $TOTAL input shards processed ($PERCENT%)"
        echo "Output files created: $OUTPUT_FILES"
        echo ""
        
        # Calculate time estimate if we have enough data
        if [ "$CURRENT" -gt 5 ]; then
            if [ -f /tmp/filter_shards_progress.log ]; then
                START_TIME=$(stat -c %Y /tmp/filter_shards_progress.log 2>/dev/null || echo 0)
                CURRENT_TIME=$(date +%s)
                ELAPSED=$((CURRENT_TIME - START_TIME))
                if [ $ELAPSED -gt 0 ] && [ "$CURRENT" -gt 0 ]; then
                    RATE=$(echo "scale=2; $ELAPSED / $CURRENT" | bc 2>/dev/null || echo "0")
                    REMAINING=$((TOTAL - CURRENT))
                    ESTIMATED=$(echo "scale=0; $RATE * $REMAINING" | bc 2>/dev/null || echo "0")
                    HOURS=$(echo "scale=1; $ESTIMATED / 3600" | bc 2>/dev/null || echo "0")
                    MINUTES=$(echo "scale=0; ($ESTIMATED % 3600) / 60" | bc 2>/dev/null || echo "0")
                    echo "Elapsed: $(echo "scale=0; $ELAPSED / 60" | bc) minutes"
                    echo "Estimated remaining: ~${HOURS} hours ${MINUTES} minutes"
                    echo ""
                fi
            fi
        fi
        
        echo "Recent progress:"
        echo "=================="
        tail -30 /tmp/filter_shards_progress.log 2>/dev/null | grep -E "Processing:|Matched:|Saved:|Summary" | tail -10 || echo "Log file not available yet..."
        echo ""
        echo "Latest filtered shards:"
        ls -lht .cache-nanochat/filtered_data/communication_physics_fiction/*.parquet 2>/dev/null | head -5 | awk '{print "   " $9 " (" $5 ")"}'
    else
        echo "❌ Filtering process is not running"
        echo ""
        echo "Final output:"
        echo "============="
        tail -50 /tmp/filter_shards_progress.log 2>/dev/null || echo "No log file found"
    fi
else
    echo "No filtering process found. PID file not present."
fi


#!/bin/bash
# Run reorganize_data_linear.py in the background with logging

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

# Default values
INPUT_DIR="${INPUT_DIR:-.cache-nanochat/base_data}"
OUTPUT_DIR="${OUTPUT_DIR:-.cache-nanochat/linear_data}"
LOG_DIR="${LOG_DIR:-.cache-nanochat/logs}"
SHARD="${SHARD:-}"
SUBJECTS="${SUBJECTS:-}"
MAX_ROW_GROUPS="${MAX_ROW_GROUPS:-}"
MIN_LINEAR_LENGTH="${MIN_LINEAR_LENGTH:-1000}"

# Create log directory
mkdir -p "$LOG_DIR"

# Generate log filename with timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="$LOG_DIR/reorganize_linear_${TIMESTAMP}.log"
PID_FILE="$LOG_DIR/reorganize_linear_${TIMESTAMP}.pid"

echo "🚀 Starting reorganize_data_linear.py in background"
echo "   Log file: $LOG_FILE"
echo "   PID file: $PID_FILE"
echo ""

# Build command
CMD="source .venv/bin/activate && python -u scripts/reorganize_data_linear.py"
CMD="$CMD --input-dir '$INPUT_DIR'"
CMD="$CMD --output-dir '$OUTPUT_DIR'"

if [ -n "$SHARD" ]; then
    CMD="$CMD --shard '$SHARD'"
fi

if [ -n "$SUBJECTS" ]; then
    CMD="$CMD --subjects '$SUBJECTS'"
fi

if [ -n "$MAX_ROW_GROUPS" ]; then
    CMD="$CMD --max-row-groups $MAX_ROW_GROUPS"
fi

CMD="$CMD --min-linear-length $MIN_LINEAR_LENGTH"

# Run in background
nohup bash -c "$CMD" > "$LOG_FILE" 2>&1 &
PID=$!

# Save PID
echo $PID > "$PID_FILE"

echo "✅ Process started with PID: $PID"
echo ""
echo "To check progress:"
echo "   tail -f $LOG_FILE"
echo ""
echo "To check status:"
echo "   ./scripts/check_reorganize_status.sh"
echo ""
echo "To stop:"
echo "   kill $PID"
echo ""


#!/bin/bash
# Minimal test run to diagnose the data loading issue
# This uses minimal settings to quickly see if training starts

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

source .venv/bin/activate

echo "🧪 MINIMAL TEST RUN"
echo "==================="
echo ""
echo "This test uses minimal settings to quickly diagnose issues:"
echo "  - depth=4 (tiny model - fast to test)"
echo "  - max_seq_len=512 (smaller context)"
echo "  - device_batch_size=2 (small batch)"
echo "  - num_iterations=10 (just 10 steps to test)"
echo "  - NO understanding module (to isolate issue)"
echo "  - NO torch.compile (already disabled)"
echo ""

# Kill any existing training
if pgrep -f "base_train" > /dev/null; then
    echo "Stopping existing training..."
    pkill -f "base_train"
    sleep 2
fi

echo "Starting minimal test run..."
echo ""

# Minimal test configuration
python -u -m scripts.base_train \
    --depth=4 \
    --max_seq_len=512 \
    --device_batch_size=2 \
    --total_batch_size=1024 \
    --num_iterations=10 \
    --use_understanding=False \
    --eval_every=-1 \
    --core_metric_every=-1 \
    --save_every=-1 \
    2>&1 | tee /tmp/test_minimal_training.log

echo ""
echo "✅ Test complete!"
echo "Check /tmp/test_minimal_training.log for output"


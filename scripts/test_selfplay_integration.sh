#!/bin/bash
# Quick test of self-play integration in training
# Tests: self-play triggers, GPU memory checks, trace saving

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(cd "$SCRIPT_DIR/.." && pwd)"
source .venv/bin/activate

echo "🧪 Testing Self-Play Integration"
echo "================================"
echo ""
echo "This will run 20 training steps with self-play every 5 steps"
echo "Expected: Self-play should trigger at steps 5, 10, 15, 20"
echo ""

# Clear old traces
rm -f /tmp/self_play_traces.jsonl

# Run test
python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --num_iterations=20 \
    --resume_from_step=5400 \
    --use_understanding=True \
    --understanding_every=10 \
    --eval_every=-1 \
    --core_metric_every=-1 \
    --save_every=-1 \
    --self_play_every=5 \
    --self_play_max_tokens=256 \
    2>&1 | tee /tmp/test_selfplay.log

echo ""
echo "✅ Test completed!"
echo ""
echo "Checking results..."
echo ""

# Check if traces were created
if [ -f /tmp/self_play_traces.jsonl ]; then
    trace_count=$(wc -l < /tmp/self_play_traces.jsonl)
    echo "✅ Self-play traces found: $trace_count reflections"
    echo ""
    echo "Sample reflection:"
    tail -1 /tmp/self_play_traces.jsonl | python3 -m json.tool | head -20
else
    echo "⚠️  No self-play traces found"
fi

echo ""
echo "Check logs for self-play messages:"
echo "  grep 'self-play' /tmp/test_selfplay.log"
echo ""
echo "View all traces:"
echo "  cat /tmp/self_play_traces.jsonl | jq ."
echo ""

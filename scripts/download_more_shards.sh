#!/bin/bash
# Download more fineweb-edu shards in the background
# Usage: ./scripts/download_more_shards.sh [num_shards]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

source .venv/bin/activate

NUM_SHARDS=${1:-500}  # Default to 500 shards

echo "📥 Downloading $NUM_SHARDS fineweb-edu shards..."
echo "   This will run in the background"
echo "   Shards will be saved to: ~/.cache/nanochat/base_data/"
echo ""

# Download in background
nohup python -m nanochat.dataset --num-files $NUM_SHARDS > /tmp/download_shards.log 2>&1 &

DOWNLOAD_PID=$!
echo "   Download PID: $DOWNLOAD_PID"
echo "   Log: /tmp/download_shards.log"
echo ""
echo "✅ Download started in background!"
echo ""
echo "To check progress:"
echo "   tail -f /tmp/download_shards.log"
echo "   ls -lh ~/.cache/nanochat/base_data/*.parquet | wc -l"
echo ""


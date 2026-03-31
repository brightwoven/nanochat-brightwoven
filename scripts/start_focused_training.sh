#!/bin/bash
# Start focused training run with concept-matched benchmarks
#
# Usage:
#   ./scripts/start_focused_training.sh physics
#   ./scripts/start_focused_training.sh mathematics
#   ./scripts/start_focused_training.sh communication
#
# This script:
# 1. Selects benchmarks matching the training concept
# 2. Sets up training with linear data for the concept
# 3. Runs benchmarks that match what's being trained
# 4. Maintains the collaborative training philosophy

set -e

# Get concept from argument
if [ -z "$1" ]; then
    echo "Usage: $0 <concept>"
    echo ""
    echo "Available concepts:"
    python3 scripts/select_benchmarks_for_concept.py 2>&1 | grep -A 20 "Available concepts" || echo "  Run: python3 scripts/select_benchmarks_for_concept.py"
    exit 1
fi

CONCEPT="$1"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🚀 Starting focused training for concept: $CONCEPT"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Get benchmarks for this concept
echo "📊 Selecting benchmarks for concept: $CONCEPT"
BENCHMARKS_JSON=$(python3 scripts/select_benchmarks_for_concept.py "$CONCEPT" --json)
BENCHMARKS=$(echo "$BENCHMARKS_JSON" | python3 -c "import sys, json; data=json.load(sys.stdin); print(','.join(data['all']))")

if [ -z "$BENCHMARKS" ]; then
    echo "❌ Error: Could not determine benchmarks for concept: $CONCEPT"
    exit 1
fi

echo "✅ Selected benchmarks: $BENCHMARKS"
echo ""

# Check if linear data exists for this concept
LINEAR_DATA_DIR="$PROJECT_DIR/.cache-nanochat/linear_data/$CONCEPT"
# Check if there's a subdirectory with the concept name (created by reorganize_data_linear.py)
if [ -d "$LINEAR_DATA_DIR/$CONCEPT" ]; then
    LINEAR_DATA_DIR="$LINEAR_DATA_DIR/$CONCEPT"
fi

if [ ! -d "$LINEAR_DATA_DIR" ]; then
    echo "⚠️  Warning: Linear data directory not found: $LINEAR_DATA_DIR"
    echo "   You may need to prepare linear data first:"
    echo "   python3 scripts/reorganize_data_linear.py --output-dir .cache-nanochat/linear_data --subjects \"$CONCEPT\""
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ Found linear data: $LINEAR_DATA_DIR"
    # Count files
    FILE_COUNT=$(find "$LINEAR_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
    echo "   Files: $FILE_COUNT"
    echo ""
fi

# Set training data directory
export TRAINING_DATA_DIR="$LINEAR_DATA_DIR"
echo "📁 Training data directory: $TRAINING_DATA_DIR"
echo ""

# Set benchmark filter for evaluation (can be disabled with ALL_BENCHMARKS=1)
if [ "${ALL_BENCHMARKS:-}" = "1" ]; then
    echo "🌐 All benchmarks enabled (no filter)"
    echo "   (Evaluating on all available benchmarks)"
    # Don't set BENCHMARK_FILTER - this will evaluate all benchmarks
    unset BENCHMARK_FILTER
else
    export BENCHMARK_FILTER="$BENCHMARKS"
    echo "🎯 Benchmark filter: $BENCHMARK_FILTER"
    echo "   (Only these benchmarks will be evaluated during training)"
fi
echo ""

# Philosophy reminder
echo "💭 Training Philosophy:"
echo "   - Positive reinforcement: Adding good examples, not suppressing unwanted features"
echo "   - Collaborative learning: Model and human working together"
echo "   - Concept-matched evaluation: Benchmarks match what's being trained"
echo "   - Focused learning: One concept at a time for deep understanding"
echo ""

# Check if we should resume from a checkpoint
RESUME_FROM="${RESUME_FROM:-}"
if [ -z "$RESUME_FROM" ]; then
    echo "ℹ️  Starting new training run"
    echo "   (Set RESUME_FROM=<step> to resume from a checkpoint)"
    RESUME_ARG=""
else
    echo "🔄 Resuming from step: $RESUME_FROM"
    RESUME_ARG="$RESUME_FROM"
fi
echo ""

# Start training using the standard training script
# It will respect TRAINING_DATA_DIR and BENCHMARK_FILTER environment variables
echo "🚀 Starting training..."
echo ""

exec ./scripts/start_training_standard.sh "$RESUME_ARG"


#!/bin/bash
# Start Physics "Final Exam" Run - Fragmented Data
#
# This runs physics training on fragmented/non-linear data after
# the model has already learned from linear data. This tests if
# the model truly understands physics, not just the format.
#
# Usage:
#   ./scripts/start_physics_final_exam.sh [RESUME_FROM]
#
# Example:
#   ./scripts/start_physics_final_exam.sh 60000

set -e

# Get resume step from argument
RESUME_FROM="${1:-60000}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🎓 Starting Physics 'Final Exam' Run"
echo "   Testing true mastery with fragmented data"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Set fragmented physics data (final exam)
FRAGMENTED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/communication_physics_fiction"

if [ ! -d "$FRAGMENTED_DATA_DIR" ]; then
    echo "❌ Error: Fragmented physics data not found: $FRAGMENTED_DATA_DIR"
    exit 1
fi

# Count files
FILE_COUNT=$(find "$FRAGMENTED_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📁 Using fragmented physics data: $FRAGMENTED_DATA_DIR"
echo "   Files: $FILE_COUNT"
echo ""

# Set training data directory to fragmented data
export TRAINING_DATA_DIR="$FRAGMENTED_DATA_DIR"

# Get benchmarks for physics
echo "📊 Selecting benchmarks for physics..."
BENCHMARKS_JSON=$(python3 scripts/select_benchmarks_for_concept.py physics --json)
BENCHMARKS=$(echo "$BENCHMARKS_JSON" | python3 -c "import sys, json; data=json.load(sys.stdin); print(','.join(data['all']))")

if [ -z "$BENCHMARKS" ]; then
    echo "❌ Error: Could not determine benchmarks for physics"
    exit 1
fi

echo "✅ Selected benchmarks: $BENCHMARKS"
echo ""

# Set benchmark filter
export BENCHMARK_FILTER="$BENCHMARKS"

echo "🎯 Final Exam Configuration:"
echo "   Training Data: Fragmented physics (same concepts, different format)"
echo "   Benchmarks: $BENCHMARK_FILTER"
echo "   Resume From: Step $RESUME_FROM"
echo "   Goal: Test if model truly understands physics (not just format)"
echo ""

# Start training using the standard training script
# It will respect TRAINING_DATA_DIR and BENCHMARK_FILTER environment variables
echo "🚀 Starting training..."
echo ""

# Pass RESUME_FROM as the first argument to start_training_standard.sh
exec ./scripts/start_training_standard.sh "$RESUME_FROM"


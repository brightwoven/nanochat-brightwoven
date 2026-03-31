#!/bin/bash
# Start Syntax "Final Exam" Run - Fragmented Data
#
# This runs syntax training on fragmented/non-linear data after
# the model has already learned from linear data. This tests if
# the model truly understands syntax, not just the format.
#
# Usage:
#   ./scripts/start_syntax_final_exam.sh [RESUME_FROM]
#
# Example:
#   ./scripts/start_syntax_final_exam.sh 70000

set -e

# Get resume step from argument
RESUME_FROM="${1:-70000}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🎓 Starting Syntax 'Final Exam' Run"
echo "   Testing true mastery with fragmented data"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# For syntax, we'll use the ORIGINAL fragmented shards that were identified as containing syntax
# (same shards used to create linear data, but in their original fragmented form)
MAPPING_FILE="$PROJECT_DIR/.cache-nanochat/linear_data/syntax/shard_subject_mapping_quick_scan.json"
FRAGMENTED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/syntax"

if [ ! -f "$MAPPING_FILE" ]; then
    echo "❌ Error: Shard mapping file not found: $MAPPING_FILE"
    echo "   This file should exist from when linear syntax data was created"
    exit 1
fi

# Create filtered data directory and copy only the shards that contain syntax
if [ ! -d "$FRAGMENTED_DATA_DIR" ] || [ -z "$(find "$FRAGMENTED_DATA_DIR" -name "*.parquet" 2>/dev/null | head -1)" ]; then
    echo "📁 Creating fragmented syntax data from identified shards..."
    echo "   Using shards that were already identified as containing syntax content"
    echo ""
    
    mkdir -p "$FRAGMENTED_DATA_DIR"
    
    # Extract shard names that contain syntax
    SYNTAX_SHARDS=$(python3 -c "
import json
import os
with open('$MAPPING_FILE') as f:
    mapping = json.load(f)
    syntax_shards = [s for s, subjects in mapping.items() if 'syntax' in subjects and subjects.get('syntax', 0) > 0]
    print(' '.join(syntax_shards))
")
    
    if [ -z "$SYNTAX_SHARDS" ]; then
        echo "❌ Error: No shards found with syntax content in mapping file"
        exit 1
    fi
    
    SHARD_COUNT=$(echo "$SYNTAX_SHARDS" | wc -w)
    echo "   Found $SHARD_COUNT shards with syntax content"
    echo "   Copying shards from base_data to fragmented_data/syntax..."
    echo ""
    
    BASE_DATA_DIR="$PROJECT_DIR/.cache-nanochat/base_data"
    COPIED=0
    for shard in $SYNTAX_SHARDS; do
        if [ -f "$BASE_DATA_DIR/$shard" ]; then
            cp "$BASE_DATA_DIR/$shard" "$FRAGMENTED_DATA_DIR/"
            COPIED=$((COPIED + 1))
            if [ $((COPIED % 50)) -eq 0 ]; then
                echo "   Copied $COPIED/$SHARD_COUNT shards..."
            fi
        fi
    done
    
    echo "   ✅ Copied $COPIED shards to $FRAGMENTED_DATA_DIR"
    echo ""
fi

# Count files
FILE_COUNT=$(find "$FRAGMENTED_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📁 Using fragmented syntax data: $FRAGMENTED_DATA_DIR"
echo "   Files: $FILE_COUNT"
echo "   Note: This is the same syntax content as linear data, but in fragmented format"
echo ""

# Set training data directory to fragmented data
export TRAINING_DATA_DIR="$FRAGMENTED_DATA_DIR"

# Get benchmarks for syntax (all benchmarks enabled for final exam)
echo "📊 Selecting benchmarks for syntax..."
BENCHMARKS_JSON=$(python3 scripts/select_benchmarks_for_concept.py syntax --json)
BENCHMARKS=$(echo "$BENCHMARKS_JSON" | python3 -c "import sys, json; data=json.load(sys.stdin); print(','.join(data['all']))")

if [ -z "$BENCHMARKS" ]; then
    echo "❌ Error: Could not determine benchmarks for syntax"
    exit 1
fi

echo "✅ Selected benchmarks: $BENCHMARKS"
echo ""

# Set benchmark filter (but allow ALL_BENCHMARKS=1 to override)
if [ "${ALL_BENCHMARKS:-0}" = "1" ]; then
    echo "🌐 All benchmarks enabled (ALL_BENCHMARKS=1)"
    unset BENCHMARK_FILTER
else
    export BENCHMARK_FILTER="$BENCHMARKS"
fi

echo "🎯 Final Exam Configuration:"
echo "   Training Data: Fragmented syntax (same concepts, different format)"
echo "   Benchmarks: ${BENCHMARK_FILTER:-ALL}"
echo "   Resume From: Step $RESUME_FROM"
echo "   Goal: Test if model truly understands syntax (not just format)"
echo "   Pre-selection reasoning: ENABLED (reasoning before answer selection)"
echo ""

# Start training using the standard training script
# It will respect TRAINING_DATA_DIR and BENCHMARK_FILTER environment variables
echo "🚀 Starting training..."
echo ""

# Pass RESUME_FROM as the first argument to start_training_standard.sh
exec ./scripts/start_training_standard.sh "$RESUME_FROM"



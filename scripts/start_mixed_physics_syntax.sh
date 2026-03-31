#!/bin/bash
# Start Mixed Physics + Syntax Training Run - Non-Linear, Application/Integration Focused
#
# This runs training on a MIX of physics and syntax data in fragmented/non-linear format
# to test cross-concept integration and application skills.
#
# Usage:
#   ./scripts/start_mixed_physics_syntax.sh [RESUME_FROM] [NUM_ITERATIONS]
#
# Example:
#   ./scripts/start_mixed_physics_syntax.sh 72000 2000

set -e

# Get resume step from argument
RESUME_FROM="${1:-72000}"
NUM_ITERATIONS="${2:-2000}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🔬📚 Starting Mixed Physics + Syntax Training Run"
echo "   Non-linear format, Application/Integration focused"
echo "   Testing cross-concept understanding"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Mapping files for identifying shards
SYNTAX_MAPPING="$PROJECT_DIR/.cache-nanochat/linear_data/syntax/shard_subject_mapping_quick_scan.json"
PHYSICS_MAPPING="$PROJECT_DIR/.cache-nanochat/linear_data/shard_subject_mapping.json"
MIXED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/physics_syntax_mixed"

# Check if mapping files exist
if [ ! -f "$SYNTAX_MAPPING" ]; then
    echo "❌ Error: Syntax mapping file not found: $SYNTAX_MAPPING"
    exit 1
fi

if [ ! -f "$PHYSICS_MAPPING" ]; then
    echo "❌ Error: Physics mapping file not found: $PHYSICS_MAPPING"
    exit 1
fi

# Create mixed data directory if it doesn't exist or is empty
if [ ! -d "$MIXED_DATA_DIR" ] || [ -z "$(find "$MIXED_DATA_DIR" -name "*.parquet" 2>/dev/null | head -1)" ]; then
    echo "📁 Creating mixed physics + syntax fragmented data..."
    echo "   Combining physics and syntax shards in fragmented format"
    echo ""
    
    mkdir -p "$MIXED_DATA_DIR"
    
    # Extract shard names that contain syntax
    SYNTAX_SHARDS=$(python3 -c "
import json
import os
with open('$SYNTAX_MAPPING') as f:
    mapping = json.load(f)
    syntax_shards = [s for s, subjects in mapping.items() if isinstance(subjects, dict) and subjects.get('syntax', 0) > 0]
    print(' '.join(syntax_shards))
")
    
    # Extract shard names that contain physics
    PHYSICS_SHARDS=$(python3 -c "
import json
import os
with open('$PHYSICS_MAPPING') as f:
    mapping = json.load(f)
    physics_shards = [s for s, subjects in mapping.items() if isinstance(subjects, dict) and subjects.get('physics', 0) > 0]
    print(' '.join(physics_shards))
")
    
    if [ -z "$SYNTAX_SHARDS" ]; then
        echo "❌ Error: No shards found with syntax content"
        exit 1
    fi
    
    if [ -z "$PHYSICS_SHARDS" ]; then
        echo "❌ Error: No shards found with physics content"
        exit 1
    fi
    
    SYNTAX_COUNT=$(echo "$SYNTAX_SHARDS" | wc -w)
    PHYSICS_COUNT=$(echo "$PHYSICS_SHARDS" | wc -w)
    
    echo "   Found $SYNTAX_COUNT syntax shards"
    echo "   Found $PHYSICS_COUNT physics shards"
    echo "   Copying shards from base_data to mixed_data..."
    echo ""
    
    BASE_DATA_DIR="$PROJECT_DIR/.cache-nanochat/base_data"
    COPIED=0
    TOTAL=$((SYNTAX_COUNT + PHYSICS_COUNT))
    
    # Copy syntax shards
    for shard in $SYNTAX_SHARDS; do
        if [ -f "$BASE_DATA_DIR/$shard" ]; then
            cp "$BASE_DATA_DIR/$shard" "$MIXED_DATA_DIR/"
            COPIED=$((COPIED + 1))
            if [ $((COPIED % 100)) -eq 0 ]; then
                echo "   Copied $COPIED/$TOTAL shards..."
            fi
        fi
    done
    
    # Copy physics shards
    for shard in $PHYSICS_SHARDS; do
        if [ -f "$BASE_DATA_DIR/$shard" ]; then
            cp "$BASE_DATA_DIR/$shard" "$MIXED_DATA_DIR/"
            COPIED=$((COPIED + 1))
            if [ $((COPIED % 100)) -eq 0 ]; then
                echo "   Copied $COPIED/$TOTAL shards..."
            fi
        fi
    done
    
    echo "   ✅ Copied $COPIED shards to $MIXED_DATA_DIR"
    echo ""
fi

# Count files
FILE_COUNT=$(find "$MIXED_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📁 Using mixed physics + syntax fragmented data: $MIXED_DATA_DIR"
echo "   Files: $FILE_COUNT"
echo "   Format: Non-linear/fragmented (testing application and integration)"
echo ""

# Set training data directory
export TRAINING_DATA_DIR="$MIXED_DATA_DIR"

# Enable all benchmarks to track cross-domain performance
echo "🌐 All benchmarks enabled for cross-domain evaluation"
export ALL_BENCHMARKS=1
unset BENCHMARK_FILTER
echo ""

# Philosophy and goals
echo "💭 Training Goals:"
echo "   - Test cross-concept integration (physics + syntax)"
echo "   - Focus on application and integration skills"
echo "   - Non-linear format tests true understanding"
echo "   - Build on strengths: syntax foundational (70.43%), physics application (63.75%)"
echo ""
echo "🎯 Expected Improvements:"
echo "   - Syntax Application: 59.57% → 75% (target)"
echo "   - Syntax Integration: 58.15% → 70% (target)"
echo "   - Physics Integration: 51.10% → 70% (target)"
echo "   - Cross-domain reasoning and connections"
echo ""

# Start training using the standard training script
# It will respect TRAINING_DATA_DIR and ALL_BENCHMARKS environment variables
echo "🚀 Starting training from step $RESUME_FROM..."
echo ""

# Use the standard training script which handles arguments correctly
exec ./scripts/start_training_standard.sh "$RESUME_FROM" "$NUM_ITERATIONS"


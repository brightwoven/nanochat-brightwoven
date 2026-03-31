#!/bin/bash
# Start Mixed (Last N Subjects) Training Run - Fragmented/Non-linear Generalization
#
# This is intended as a post-topic consolidation run:
# - Mix the last 2 or 3 subject datasets (fragmented/non-linear)
# - Run for 4000 steps by default (more time for stabilization/generalization)
#
# Usage:
#   ./scripts/start_mixed_last3_subjects.sh [RESUME_FROM] [NUM_ITERATIONS] [SUBJECT_DIR_1] [SUBJECT_DIR_2] [SUBJECT_DIR_3]
#
# Examples:
#   # Two-subject mix (today's common case: physics + syntax)
#   ./scripts/start_mixed_last3_subjects.sh 82000 4000 syntax communication_physics_fiction
#
#   # Three-subject mix (when you have 3 distinct filtered subjects)
#   ./scripts/start_mixed_last3_subjects.sh 82000 4000 syntax communication_physics_fiction physics_syntax_mixed
#
#   ./scripts/start_mixed_last3_subjects.sh 82000 4000 \
#       .cache-nanochat/filtered_data/syntax \
#       .cache-nanochat/filtered_data/communication_physics_fiction \
#       .cache-nanochat/filtered_data/physics_syntax_mixed
#
# Notes:
# - SUBJECT_DIR_* can be either:
#   - a name under .cache-nanochat/filtered_data/ (e.g. "syntax"), or
#   - an explicit path to a directory containing .parquet shards.

set -e

RESUME_FROM="${1:-76000}"
NUM_ITERATIONS="${2:-4000}"
SUBJECT1="${3:-syntax}"
SUBJECT2="${4:-communication_physics_fiction}"
SUBJECT3="${5:-}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🔬📚 Starting Mixed (Last 3 Subjects) Training Run"
echo "   Format: Fragmented / non-linear"
echo "   Steps:  $NUM_ITERATIONS"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

resolve_subject_dir () {
    local arg="$1"
    if [[ "$arg" == /* ]]; then
        echo "$arg"
        return 0
    fi
    # relative path provided
    if [[ "$arg" == ./* || "$arg" == ../* ]]; then
        echo "$PROJECT_DIR/$arg"
        return 0
    fi
    # treat as filtered_data subdir name
    echo "$PROJECT_DIR/.cache-nanochat/filtered_data/$arg"
}

DIR1="$(resolve_subject_dir "$SUBJECT1")"
DIR2="$(resolve_subject_dir "$SUBJECT2")"

DIR3=""
if [ -n "$SUBJECT3" ]; then
    DIR3="$(resolve_subject_dir "$SUBJECT3")"
fi

for d in "$DIR1" "$DIR2"; do
    if [ ! -d "$d" ]; then
        echo "❌ Error: Subject directory not found: $d"
        exit 1
    fi
    if [ -z "$(find "$d" -name \"*.parquet\" 2>/dev/null | head -1)" ]; then
        echo "❌ Error: No parquet shards found in: $d"
        exit 1
    fi
done

if [ -n "$DIR3" ]; then
    if [ ! -d "$DIR3" ]; then
        echo "❌ Error: Subject directory not found: $DIR3"
        exit 1
    fi
    if [ -z "$(find "$DIR3" -name \"*.parquet\" 2>/dev/null | head -1)" ]; then
        echo "❌ Error: No parquet shards found in: $DIR3"
        exit 1
    fi
fi

echo "📁 Subjects:"
echo "   1) $DIR1"
echo "   2) $DIR2"
if [ -n "$DIR3" ]; then
    echo "   3) $DIR3"
fi
echo ""

# Build mixed directory
MIXED_PREFIX="mixed_last2"
MIXED_NAME_PARTS="$(basename "$DIR1")_$(basename "$DIR2")"
if [ -n "$DIR3" ]; then
    MIXED_PREFIX="mixed_last3"
    MIXED_NAME_PARTS="${MIXED_NAME_PARTS}_$(basename "$DIR3")"
fi

MIXED_NAME="${MIXED_PREFIX}_${MIXED_NAME_PARTS}_$(date +%Y%m%d_%H%M%S)"
MIXED_DATA_DIR="$PROJECT_DIR/.cache-nanochat/filtered_data/$MIXED_NAME"
mkdir -p "$MIXED_DATA_DIR"

echo "📦 Creating mixed dataset: $MIXED_DATA_DIR"
echo "   Copying parquet shards (may take a minute)..."

copy_with_prefix () {
    local src_dir="$1"
    local prefix="$2"
    # NOTE: dataset loader scans only the top-level directory (non-recursive),
    # so we keep files flat but prefix names to avoid collisions.
    while IFS= read -r -d '' f; do
        base="$(basename "$f")"
        dst="$MIXED_DATA_DIR/${prefix}__${base}"
        if [ -e "$dst" ]; then
            # Extremely unlikely, but handle collisions deterministically
            i=1
            while [ -e "$MIXED_DATA_DIR/${prefix}__${i}__${base}" ]; do
                i=$((i + 1))
            done
            dst="$MIXED_DATA_DIR/${prefix}__${i}__${base}"
        fi
        cp "$f" "$dst"
    done < <(find "$src_dir" -name "*.parquet" -print0)
}

copy_with_prefix "$DIR1" "$(basename "$DIR1")"
copy_with_prefix "$DIR2" "$(basename "$DIR2")"
if [ -n "$DIR3" ]; then
    copy_with_prefix "$DIR3" "$(basename "$DIR3")"
fi

FILE_COUNT=$(find "$MIXED_DATA_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "   ✅ Mixed shards: $FILE_COUNT"
echo ""

export TRAINING_DATA_DIR="$MIXED_DATA_DIR"

# Cross-domain generalization: enable all benchmarks by default
export ALL_BENCHMARKS=1
unset BENCHMARK_FILTER

echo "🌐 All benchmarks enabled (ALL_BENCHMARKS=1)"
echo "🚀 Starting training from step $RESUME_FROM..."
echo ""

exec ./scripts/start_training_standard.sh "$RESUME_FROM" "$NUM_ITERATIONS"



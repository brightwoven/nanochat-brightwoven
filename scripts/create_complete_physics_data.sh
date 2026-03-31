#!/bin/bash
# Create complete physics dataset by re-filtering existing linear physics data
# with expanded keywords that include all mastery test concepts.

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🔬 Creating Complete Physics Dataset"
echo "   Re-filtering existing linear physics data with expanded keywords"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

INPUT_DIR="${1:-.cache-nanochat/linear_data/physics}"
OUTPUT_DIR="${2:-.cache-nanochat/linear_data/physics_complete}"

echo "📁 Input directory:  $INPUT_DIR"
echo "📁 Output directory: $OUTPUT_DIR"
echo ""

# Check if input directory exists
if [ ! -d "$INPUT_DIR" ]; then
    echo "❌ Error: Input directory not found: $INPUT_DIR"
    echo ""
    echo "Usage:"
    echo "  ./scripts/create_complete_physics_data.sh [input_dir] [output_dir]"
    echo ""
    echo "Example:"
    echo "  ./scripts/create_complete_physics_data.sh"
    echo "  ./scripts/create_complete_physics_data.sh .cache-nanochat/linear_data/physics .cache-nanochat/linear_data/physics_complete"
    exit 1
fi

# Count existing files
EXISTING_COUNT=$(find "$INPUT_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📊 Found $EXISTING_COUNT existing physics files"
echo ""

# Run filtering script
echo "🚀 Starting filtering with expanded keywords..."
echo ""

python3 scripts/filter_linear_physics_complete.py \
    --input-dir "$INPUT_DIR" \
    --output-dir "$OUTPUT_DIR" \
    --min-matches 2 \
    --verbose

echo ""
echo "✅ Complete physics dataset created!"
echo ""
echo "📊 Summary:"
echo "   Input:  $INPUT_DIR ($EXISTING_COUNT files)"
NEW_COUNT=$(find "$OUTPUT_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "   Output: $OUTPUT_DIR ($NEW_COUNT files)"
echo ""
echo "💡 Next steps:"
echo "   1. Review the filtering results above"
echo "   2. Update TRAINING_DATA_DIR to use: $OUTPUT_DIR"
echo "   3. Re-run physics training (3x linear + 1x fragmented)"
echo "   4. Re-test mastery to validate improvement"
echo ""


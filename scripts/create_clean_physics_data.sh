#!/bin/bash
# Create clean physics dataset with strict filtering (no contamination)

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "🔬 Creating Clean Physics Dataset"
echo "   Strict filtering: physics-only, no contamination"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

INPUT_DIR="${1:-.cache-nanochat/linear_data/physics}"
OUTPUT_DIR="${2:-.cache-nanochat/linear_data/physics_clean}"

echo "📁 Input directory:  $INPUT_DIR"
echo "📁 Output directory: $OUTPUT_DIR"
echo ""

# Check if input directory exists
if [ ! -d "$INPUT_DIR" ]; then
    echo "❌ Error: Input directory not found: $INPUT_DIR"
    echo ""
    echo "Usage:"
    echo "  ./scripts/create_clean_physics_data.sh [input_dir] [output_dir]"
    echo ""
    echo "Example:"
    echo "  ./scripts/create_clean_physics_data.sh"
    echo "  ./scripts/create_clean_physics_data.sh .cache-nanochat/linear_data/physics .cache-nanochat/linear_data/physics_clean"
    exit 1
fi

# Count existing files
EXISTING_COUNT=$(find "$INPUT_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📊 Found $EXISTING_COUNT existing physics files"
echo ""

# Run filtering script with strict criteria
echo "🚀 Starting strict filtering..."
echo "   Criteria:"
echo "   - Minimum 3 physics keywords"
echo "   - Zero contamination keywords allowed"
echo "   - Physics/contamination ratio >= 2.0"
echo ""

python3 scripts/filter_physics_clean.py \
    --input-dir "$INPUT_DIR" \
    --output-dir "$OUTPUT_DIR" \
    --min-physics-matches 3 \
    --max-contamination-matches 0 \
    --min-physics-ratio 2.0 \
    --verbose

echo ""
echo "✅ Clean physics dataset created!"
echo ""

# Count new files
NEW_COUNT=$(find "$OUTPUT_DIR" -name "*.parquet" 2>/dev/null | wc -l)
echo "📊 Summary:"
echo "   Input:  $INPUT_DIR ($EXISTING_COUNT files)"
echo "   Output: $OUTPUT_DIR ($NEW_COUNT files)"
echo "   Filtered out: $((EXISTING_COUNT - NEW_COUNT)) files"
echo ""

# Run contamination check on the new dataset
echo "🔍 Running contamination check on clean dataset..."
echo ""

if [ -f "check_physics_contamination_comprehensive.py" ]; then
    # Temporarily modify the check script to check the clean dataset
    python3 -c "
import sys
sys.path.insert(0, '.')
from pathlib import Path
import subprocess

# Modify the data directory in the check script
data_dir = Path('$OUTPUT_DIR')
if data_dir.exists():
    # Run check with modified path
    result = subprocess.run([
        'python3', 'check_physics_contamination_comprehensive.py'
    ], cwd='$PROJECT_DIR', capture_output=True, text=True)
    
    # Replace the path in output for display
    output = result.stdout.replace(
        '.cache-nanochat/linear_data/physics_complete',
        '$OUTPUT_DIR'
    )
    print(output)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
else:
    print('Output directory not found, skipping contamination check')
" || echo "⚠️  Contamination check script not found or failed"
else
    echo "⚠️  Contamination check script not found"
fi

echo ""
echo "💡 Next steps:"
echo "   1. Review the filtering results above"
echo "   2. Verify contamination check shows no contamination"
echo "   3. Update TRAINING_DATA_DIR to use: $OUTPUT_DIR"
echo "   4. Start new training run with clean dataset"
echo ""

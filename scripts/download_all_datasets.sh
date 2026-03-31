#!/bin/bash
# Download all recommended datasets for next training run
# This script downloads:
# 1. FineWeb-Edu (additional shards)
# 2. Turing-Open-Reasoning
# 3. PhysicsEval
# 4. ArXiv Physics

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Activate virtual environment
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
else
    echo "⚠️  Warning: Virtual environment not found at .venv/bin/activate"
    echo "   Continuing anyway..."
fi

echo "============================================================"
echo "📥 DOWNLOADING ALL RECOMMENDED DATASETS"
echo "============================================================"
echo ""
echo "Target directory: .cache-nanochat/base_data/"
echo "Current shards: $(ls .cache-nanochat/base_data/*.parquet 2>/dev/null | wc -l)"
echo ""

# Check base_data directory exists
BASE_DATA_DIR=".cache-nanochat/base_data"
mkdir -p "$BASE_DATA_DIR"
echo "✅ Base data directory: $BASE_DATA_DIR"
echo ""

# 1. Download FineWeb-Edu shards (32 more shards recommended)
echo "============================================================"
echo "1️⃣  DOWNLOADING FINEWEB-EDU SHARDS"
echo "============================================================"
echo ""
echo "You currently have $(ls $BASE_DATA_DIR/*.parquet 2>/dev/null | wc -l) shards"
echo "Downloading 32 additional shards (~3GB)..."
echo ""

python3 -m nanochat.dataset -n 32 -w 4

echo ""
echo "✅ FineWeb-Edu download complete!"
echo ""

# 2. Add Turing-Open-Reasoning
echo "============================================================"
echo "2️⃣  DOWNLOADING TURING-OPEN-REASONING"
echo "============================================================"
echo ""

python3 -m scripts.add_turing_reasoning_dataset

echo ""
echo "✅ Turing-Open-Reasoning download complete!"
echo ""

# 3. Add PhysicsEval
echo "============================================================"
echo "3️⃣  DOWNLOADING PHYSICSEVAL"
echo "============================================================"
echo ""

python3 -m scripts.add_physics_eval_dataset

echo ""
echo "✅ PhysicsEval download complete!"
echo ""

# 4. Add ArXiv Physics
echo "============================================================"
echo "4️⃣  DOWNLOADING ARXIV PHYSICS"
echo "============================================================"
echo ""
echo "⚠️  Note: ArXiv Physics can be large. This may take a while..."
echo ""

python3 -m scripts.add_arxiv_physics_dataset

echo ""
echo "✅ ArXiv Physics download complete!"
echo ""

# Final summary
echo "============================================================"
echo "✅ ALL DATASETS DOWNLOADED!"
echo "============================================================"
echo ""
echo "Final shard count: $(ls $BASE_DATA_DIR/*.parquet 2>/dev/null | wc -l)"
echo ""
echo "📊 Summary:"
echo "   - FineWeb-Edu: 32 additional shards added"
echo "   - Turing-Open-Reasoning: Added"
echo "   - PhysicsEval: Added"
echo "   - ArXiv Physics: Added"
echo ""
echo "💡 All datasets are ready for the next training run!"
echo "   They will be automatically included when you start training."
echo ""


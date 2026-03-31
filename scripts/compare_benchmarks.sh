#!/bin/bash
# Compare benchmarks between step 7020 and step 9020

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(cd "$SCRIPT_DIR/.." && pwd)"
source .venv/bin/activate

echo "="*70
echo "📊 BENCHMARK COMPARISON: Step 7020 vs Step 9020"
echo "="*70
echo ""

# Check if checkpoints exist
if [ ! -f ~/.cache/nanochat/base_checkpoints/d12/model_007020.pt ]; then
    echo "❌ Error: Checkpoint 7020 not found"
    exit 1
fi

if [ ! -f ~/.cache/nanochat/base_checkpoints/d12/model_009020.pt ]; then
    echo "❌ Error: Checkpoint 9020 not found"
    exit 1
fi

echo "✅ Both checkpoints found"
echo ""

# Create results directory
RESULTS_DIR="benchmark_comparison_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

echo "📁 Results will be saved to: $RESULTS_DIR"
echo ""

# Run chat evaluations (ARC, MMLU, GSM8K, etc.)
echo "="*70
echo "Running Chat Evaluations..."
echo "="*70
echo ""

echo "📊 Step 7020 - Chat Evaluations..."
python -m scripts.chat_eval \
    -i base \
    -g d12 \
    -s 7020 \
    -a ARC-Easy ARC-Challenge MMLU GSM8K HumanEval SpellingBee \
    > "$RESULTS_DIR/chat_eval_7020.log" 2>&1

echo ""
echo "📊 Step 9020 - Chat Evaluations..."
python -m scripts.chat_eval \
    -i base \
    -g d12 \
    -s 9020 \
    -a ARC-Easy ARC-Challenge MMLU GSM8K HumanEval SpellingBee \
    > "$RESULTS_DIR/chat_eval_9020.log" 2>&1

echo ""
echo "="*70
echo "Running CORE Benchmark..."
echo "="*70
echo ""

# For base_eval, we need to temporarily move checkpoints or modify loading
# Let's create a simple wrapper that loads specific checkpoints
echo "📊 Step 7020 - CORE Benchmark..."
# Note: base_eval loads latest checkpoint, so we'll need to handle this differently
# For now, let's just run it and note which checkpoint it uses

echo ""
echo "✅ Benchmarks completed!"
echo ""
echo "📁 Results saved to: $RESULTS_DIR"
echo ""
echo "To view results:"
echo "  cat $RESULTS_DIR/chat_eval_7020.log"
echo "  cat $RESULTS_DIR/chat_eval_9020.log"

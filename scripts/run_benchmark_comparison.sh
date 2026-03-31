#!/bin/bash
# Run benchmarks on step 7020 and 9020, then compare results

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(cd "$SCRIPT_DIR/.." && pwd)"
source .venv/bin/activate

echo "======================================================================"
echo "📊 BENCHMARK COMPARISON: Step 7020 vs Step 9020"
echo "======================================================================"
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

# Tasks to evaluate
TASKS="ARC-Easy|ARC-Challenge|MMLU|GSM8K|HumanEval|SpellingBee"

echo "======================================================================"
echo "Running benchmarks on Step 7020..."
echo "======================================================================"
echo ""

python -m scripts.chat_eval \
    -i base \
    -g d12 \
    -s 7020 \
    -a "$TASKS" \
    > "$RESULTS_DIR/step_7020_results.log" 2>&1

echo ""
echo "✅ Step 7020 benchmarks completed"
echo ""

echo "======================================================================"
echo "Running benchmarks on Step 9020..."
echo "======================================================================"
echo ""

python -m scripts.chat_eval \
    -i base \
    -g d12 \
    -s 9020 \
    -a "$TASKS" \
    > "$RESULTS_DIR/step_9020_results.log" 2>&1

echo ""
echo "✅ Step 9020 benchmarks completed"
echo ""

# Extract results and create comparison
echo "======================================================================"
echo "📊 EXTRACTING RESULTS..."
echo "======================================================================"
echo ""

# Extract accuracy percentages from logs
python3 << 'PYTHON_SCRIPT'
import re
import json

def extract_results(log_file):
    results = {}
    try:
        with open(log_file, 'r') as f:
            content = f.read()
            # Look for patterns like "ARC-Easy accuracy: 25.88%"
            pattern = r'(\w+(?:-\w+)?)\s+accuracy:\s+([\d.]+)%'
            matches = re.findall(pattern, content)
            for task, acc in matches:
                results[task] = float(acc)
    except Exception as e:
        print(f"Error reading {log_file}: {e}")
    return results

results_7020 = extract_results("$RESULTS_DIR/step_7020_results.log")
results_9020 = extract_results("$RESULTS_DIR/step_9020_results.log")

# Create comparison
comparison = {
    "step_7020": results_7020,
    "step_9020": results_9020,
    "improvements": {}
}

for task in set(list(results_7020.keys()) + list(results_9020.keys())):
    val_7020 = results_7020.get(task, 0)
    val_9020 = results_9020.get(task, 0)
    diff = val_9020 - val_7020
    pct_change = (diff / val_7020 * 100) if val_7020 > 0 else 0
    comparison["improvements"][task] = {
        "absolute": round(diff, 2),
        "percent": round(pct_change, 2)
    }

# Save comparison
with open("$RESULTS_DIR/comparison.json", 'w') as f:
    json.dump(comparison, f, indent=2)

# Print comparison table
print("\n" + "="*70)
print("BENCHMARK COMPARISON")
print("="*70)
print(f"{'Task':<20} {'Step 7020':<12} {'Step 9020':<12} {'Change':<12} {'% Change':<12}")
print("-"*70)

for task in sorted(set(list(results_7020.keys()) + list(results_9020.keys()))):
    val_7020 = results_7020.get(task, 0)
    val_9020 = results_9020.get(task, 0)
    diff = val_9020 - val_7020
    pct_change = (diff / val_7020 * 100) if val_7020 > 0 else 0
    
    change_str = f"+{diff:.2f}%" if diff >= 0 else f"{diff:.2f}%"
    pct_str = f"+{pct_change:.1f}%" if pct_change >= 0 else f"{pct_change:.1f}%"
    
    print(f"{task:<20} {val_7020:>10.2f}% {val_9020:>10.2f}% {change_str:>10} {pct_str:>10}")

print("="*70)
PYTHON_SCRIPT

echo ""
echo "✅ Comparison complete!"
echo ""
echo "📁 Results saved to: $RESULTS_DIR/"
echo "   - step_7020_results.log"
echo "   - step_9020_results.log"
echo "   - comparison.json"
echo ""

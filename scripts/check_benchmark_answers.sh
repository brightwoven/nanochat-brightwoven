#!/bin/bash
# Check benchmark logs for short answers to multiple choice questions

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Find the most recent benchmark answer files
REASONING_DIR="$BASE_DIR/.cache-nanochat/benchmark_reasoning"

if [ ! -d "$REASONING_DIR" ]; then
    echo "No benchmark reasoning directory found at $REASONING_DIR"
    echo "Answer files will be created when benchmarks run with the updated code."
    exit 0
fi

# Find all answer files, sorted by modification time (newest first)
ANSWER_FILES=$(find "$REASONING_DIR" -name "*_answers_step_*.json" -type f 2>/dev/null | sort -t_ -k4 -n -r | head -10)

if [ -z "$ANSWER_FILES" ]; then
    echo "No benchmark answer files found yet."
    echo "These will be created when benchmarks run during training."
    exit 0
fi

echo "=== Benchmark Answer Files ==="
echo ""

for file in $ANSWER_FILES; do
    filename=$(basename "$file")
    step=$(echo "$filename" | grep -oP 'step_\K\d+')
    task=$(echo "$filename" | sed 's/_answers_step_.*//')
    
    echo "📄 $filename"
    echo "   Task: $task | Step: $step"
    
    # Extract a few sample answers
    if command -v jq &> /dev/null; then
        num_answers=$(jq '.num_examples' "$file" 2>/dev/null)
        accuracy=$(jq '.accuracy' "$file" 2>/dev/null)
        echo "   Accuracy: $accuracy | Examples: $num_answers"
        
        # Show first 3 answers
        echo "   Sample answers:"
        jq -r '.answers[0:3] | .[] | "      [\(if .is_correct then "✓" else "✗" end)] Selected: \(.selected_answer // "N/A")" | head -c 100' "$file" 2>/dev/null | head -3
    else
        echo "   (Install 'jq' for detailed output)"
    fi
    echo ""
done

echo "To view full details of a specific file:"
echo "  jq '.' $REASONING_DIR/<filename>"
echo ""
echo "To search for specific answers:"
echo "  jq '.answers[] | select(.selected_answer | contains(\"your search\"))' $REASONING_DIR/*.json"


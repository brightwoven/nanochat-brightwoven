#!/bin/bash
# Show the latest questions from training pauses
# Usage: ./scripts/show_latest_questions.sh [log_file]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Get the latest training log if not specified
if [ -z "$1" ]; then
    source "$SCRIPT_DIR/get_persistent_paths.sh"
    LOG_FILE="$LOG_PATH"
else
    LOG_FILE="$1"
fi

if [ ! -f "$LOG_FILE" ]; then
    echo "❌ Log file not found: $LOG_FILE"
    exit 1
fi

echo "📋 Latest Training Pause Questions"
echo "=================================="
echo "Log file: $LOG_FILE"
echo ""

# Extract the most recent pause section
# Look for "TRAINING PAUSED" and show everything after it until the next step or end
echo "Most recent pause:"
echo "------------------"
tail -1000 "$LOG_FILE" | grep -A 50 "TRAINING PAUSED" | tail -40

echo ""
echo ""
echo "Latest Model Questions (from persistent files):"
echo "-----------------------------------------------"
# Check dedicated pause questions file first (newest format)
PAUSE_QUESTIONS_FILE="collaborative_journals/shared/training_pause_questions.jsonl"
if [ -f "$PAUSE_QUESTIONS_FILE" ]; then
    echo "From dedicated pause questions file:"
    tail -5 "$PAUSE_QUESTIONS_FILE" | python3 -c "
import json
import sys
from datetime import datetime

for line in sys.stdin:
    if not line.strip():
        continue
    try:
        data = json.loads(line)
        step = data.get('step', 'unknown')
        questions = data.get('questions', [])
        ts = data.get('ts', 0)
        time_str = datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S') if ts else 'unknown'
        
        print(f'Step {step} ({time_str}):')
        if questions:
            for i, q in enumerate(questions, 1):
                print(f'  {i}. {q}')
        else:
            print('  (no questions)')
        print('')
    except Exception as e:
        print(f'Error: {e}')
        continue
"
    echo ""
fi

# Also check trace file for older entries
TRACE_FILE="collaborative_journals/shared/training_self_play_traces.jsonl"
if [ -f "$TRACE_FILE" ]; then
    echo "From trace file (if no dedicated file exists):"
    # Get the last 3 entries and extract actual [brb:...] from reflection
    tail -3 "$TRACE_FILE" | python3 -c "
import json
import sys
import re

import json
import sys
import re

example_texts = ['your question or concept', 'concept or question', '...', 'your observation']

for line in sys.stdin:
    if not line.strip():
        continue
    try:
        data = json.loads(line)
        step = data.get('step', 'unknown')
        reflection = data.get('reflection', '')
        
        # Extract [brb:...] commands from reflection
        brb_pattern = r'\[brb:([^\]]+)\]'
        all_brb = re.findall(brb_pattern, reflection, re.IGNORECASE)
        
        # Filter out example text from prompts
        actual_questions = [q.strip() for q in all_brb if q.strip().lower() not in [e.lower() for e in example_texts]]
        
        print(f'Step {step}:')
        if actual_questions:
            for i, q in enumerate(actual_questions, 1):
                print(f'  {i}. {q}')
        else:
            print('  ⚠️  No actual questions (only examples from prompt)')
        print('')
    except Exception as e:
        print(f'Error parsing line: {e}')
        continue
"
else
    echo "Trace file not found: $TRACE_FILE"
fi

echo ""
echo ""
echo "Quick view - Last 3 pause sections:"
echo "------------------------------------"
tail -2000 "$LOG_FILE" | grep -B 5 -A 20 "TRAINING PAUSED" | tail -80


#!/bin/bash
# Start the next generalized training run: 4000 steps from the current/latest step.
#
# Usage:
#   ./scripts/start_next_generalized_run.sh           # Resume from step in training_state.json, or 92000
#   ./scripts/start_next_generalized_run.sh 92000    # Resume from 92000 (4000 steps → 96000)
#
# Prerequisites:
#   - Current run stopped (or use explicit step so the new run doesn't overwrite state).
#   - Checkpoint for the chosen step exists in .cache-nanochat/base_checkpoints/<model_tag>/

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
STATE_FILE="$PROJECT_DIR/.cache-nanochat/training_state/training_state.json"
NUM_ITERATIONS=4000

# Optional explicit resume step
RESUME_FROM="$1"

if [ -z "$RESUME_FROM" ] && [ -f "$STATE_FILE" ]; then
    RESUME_FROM=$(python3 -c "
import json, sys
try:
    with open('$STATE_FILE') as f:
        d = json.load(f)
    step = d.get('step')
    if step is not None:
        print(int(step))
    else:
        print(92000, file=sys.stderr)
        print(92000)
except Exception:
    print(92000, file=sys.stderr)
    print(92000)
" 2>/dev/null || echo "92000")
    if [ -z "$RESUME_FROM" ]; then
        RESUME_FROM=92000
    fi
    echo "📌 Using step from training_state.json: $RESUME_FROM"
fi

RESUME_FROM="${RESUME_FROM:-92000}"

echo "Next run: $RESUME_FROM + $NUM_ITERATIONS steps → $((RESUME_FROM + NUM_ITERATIONS))"
echo ""

exec "$SCRIPT_DIR/start_generalized_training.sh" "$RESUME_FROM" "$NUM_ITERATIONS"

#!/bin/bash
# Get persistent paths for training logs and state files
# Usage: source this script to get LOG_PATH and STATE_PATH variables

# Get project directory (parent of scripts/)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Use .cache-nanochat in project root (same as Python get_base_dir())
BASE_DIR="${PROJECT_DIR}/.cache-nanochat"
mkdir -p "${BASE_DIR}/logs"
mkdir -p "${BASE_DIR}/training_state"

# Generate timestamped log file (to avoid overwriting)
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_PATH="${BASE_DIR}/logs/training_${TIMESTAMP}.log"

# State file (single file, gets updated)
STATE_PATH="${BASE_DIR}/training_state/training_state.json"

# Export for use in other scripts
export LOG_PATH
export STATE_PATH
export BASE_DIR


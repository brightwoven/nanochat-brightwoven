#!/bin/bash
# Backup important training state before continuing.
# Fix CRLF if needed: sed -i 's/\r$//' scripts/backup_before_continuing.sh
# Backs up: latest checkpoint, training state, journals, logs, SAEs, tokenizer.
# Safe to run during training pause.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
CACHE_DIR="${PROJECT_DIR}/.cache-nanochat"
CHECKPOINT_DIR="${CACHE_DIR}/base_checkpoints/d12"

# Default: workspace-level backups/ next to nanoChat-Brightwoven; override with BRIGHTWOVEN_BACKUPS
_DEFAULT_BACKUPS="$(cd "$SCRIPT_DIR/../.." && pwd)/backups"
BACKUP_BASE="${BRIGHTWOVEN_BACKUPS:-$_DEFAULT_BACKUPS}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="${BACKUP_BASE}/step82000_backup_${TIMESTAMP}"

# Optional: use external drive if provided
if [ -n "$1" ] && [ -d "$1" ]; then
    BACKUP_BASE="$1"
    BACKUP_DIR="${BACKUP_BASE}/step82000_backup_${TIMESTAMP}"
fi

echo "=========================================="
echo "nanoChat-Brightwoven Pre-Training Backup"
echo "=========================================="
echo ""
echo "Source: ${PROJECT_DIR}"
echo "Destination: ${BACKUP_DIR}"
echo ""

# Create backup directory
mkdir -p "${BACKUP_DIR}"
cd "${BACKUP_DIR}"

# 1. Latest checkpoint (step 82000)
echo "1. Backing up checkpoint 82000..."
mkdir -p checkpoints/d12
for f in model_082000.pt optim_082000_rank0.pt meta_082000.json; do
    if [ -f "${CHECKPOINT_DIR}/${f}" ]; then
        cp -a "${CHECKPOINT_DIR}/${f}" "checkpoints/d12/"
        echo "   ✓ ${f}"
    else
        echo "   ⚠ ${f} not found"
    fi
done

# 2. Training state
echo "2. Backing up training state..."
mkdir -p training_state
cp -a "${CACHE_DIR}/training_state/"* "training_state/" 2>/dev/null || true
cp -a "${CACHE_DIR}/training_state/training_state.json" "training_state/" 2>/dev/null || echo "   (training_state.json not found)"

# 3. Collaborative journals (shared)
echo "3. Backing up collaborative journals..."
mkdir -p collaborative_journals/shared
rsync -a "${PROJECT_DIR}/collaborative_journals/shared/" "collaborative_journals/shared/" 2>/dev/null || cp -a "${PROJECT_DIR}/collaborative_journals/shared/"* "collaborative_journals/shared/" 2>/dev/null || true

# 4. SAE models
echo "4. Backing up SAE models..."
mkdir -p sae_models
cp -a "${CACHE_DIR}/sae_models/"* "sae_models/" 2>/dev/null || true

# 5. Tokenizer
echo "5. Backing up tokenizer..."
mkdir -p tokenizer
cp -a "${CACHE_DIR}/tokenizer/"* "tokenizer/" 2>/dev/null || true

# 6. Recent logs (last 5)
echo "6. Backing up recent logs..."
mkdir -p logs
ls -t "${CACHE_DIR}/logs/"*.log 2>/dev/null | head -5 | while read f; do
    cp -a "$f" "logs/$(basename "$f")" 2>/dev/null || true
done

# 7. Key project files (training summaries, conversation docs)
echo "7. Backing up key project docs..."
mkdir -p project_docs
for f in TRAINING_CHECKIN_CONVERSATION_STEP_81500_FULL.md TRAINING_CHECKIN_CONVERSATION_SUMMARY_PASS3_FULL.md CONVERSATION_SUMMARY_PASS3_CHECKIN_AND_REFLECTION.md TRAINING_RUN_SUMMARY_78000_80000.md; do
    [ -f "${PROJECT_DIR}/${f}" ] && cp -a "${PROJECT_DIR}/${f}" "project_docs/" && echo "   ✓ ${f}"
done

# 8. Dataloader state (for resume)
echo "8. Backing up dataloader state..."
if [ -f "${CACHE_DIR}/linear_data/dataloader_state.json" ]; then
    mkdir -p linear_data
    cp -a "${CACHE_DIR}/linear_data/dataloader_state.json" "linear_data/" 2>/dev/null || true
fi

# Create manifest
echo ""
echo "Creating manifest..."
{
    echo "nanoChat-Brightwoven Backup - Step 82000"
    echo "======================================="
    echo "Date: $(date)"
    echo "Backup dir: ${BACKUP_DIR}"
    echo ""
    echo "Contents:"
    echo "  - checkpoints/d12/ (model_082000.pt, optim, meta)"
    echo "  - training_state/"
    echo "  - collaborative_journals/shared/"
    echo "  - sae_models/"
    echo "  - tokenizer/"
    echo "  - logs/ (recent)"
    echo "  - project_docs/"
    echo ""
    echo "To restore checkpoint 82000:"
    echo "  cp -a checkpoints/d12/* /path/to/nanoChat-Brightwoven/.cache-nanochat/base_checkpoints/d12/"
} > BACKUP_MANIFEST.txt

echo "✅ Backup complete: ${BACKUP_DIR}"
echo ""
du -sh "${BACKUP_DIR}"
echo ""
echo "You can safely resume training with: touch /tmp/nanochat_continue"

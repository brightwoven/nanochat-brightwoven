#!/bin/bash
# Comprehensive Project Backup Script
# Backs up everything related to nanoChat-Brightwoven project
#
# ⚠️  IMPORTANT: This script ONLY COPIES files - it NEVER deletes anything.
#    All operations are read-only from the source. Safe to run anytime.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Configuration
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKUP_BASE="${BACKUP_MOUNT:?Set BACKUP_MOUNT to your backup mount path (e.g. export BACKUP_MOUNT=/run/media/you/drive)}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="nanoChat-Brightwoven_backup_${TIMESTAMP}"
BACKUP_DIR="${BACKUP_BASE}/${BACKUP_NAME}"

echo "=========================================="
echo "nanoChat-Brightwoven Comprehensive Backup"
echo "=========================================="
echo ""
echo "⚠️  IMPORTANT: This is a COPY-ONLY backup."
echo "   No files will be deleted from the source."
echo "   This only creates copies in the backup location."
echo ""
echo "Source: ${PROJECT_DIR}"
echo "Destination: ${BACKUP_DIR}"
echo "Timestamp: ${TIMESTAMP}"
echo ""

# Check source exists
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ Error: Project directory not found: ${PROJECT_DIR}"
    exit 1
fi

# Check backup destination exists and is writable
if [ ! -d "$BACKUP_BASE" ]; then
    echo "❌ Error: Backup destination not found: ${BACKUP_BASE}"
    exit 1
fi

if [ ! -w "$BACKUP_BASE" ]; then
    echo "❌ Error: Backup destination not writable: ${BACKUP_BASE}"
    exit 1
fi

# Create backup directory
mkdir -p "${BACKUP_DIR}"
echo "✅ Created backup directory: ${BACKUP_DIR}"
echo ""

# Function to show progress
show_progress() {
    local current=$1
    local total=$2
    local name=$3
    local percent=$((current * 100 / total))
    printf "\r[%3d%%] %s" "$percent" "$name"
}

# Start backup
echo "📦 Starting backup..."
echo ""
echo "🔒 Safety: This backup is COPY-ONLY."
echo "   - No files will be deleted from source"
echo "   - No files will be modified in source"
echo "   - Only creates copies in backup location"
echo ""

# 1. Backup project files (excluding large/unnecessary files)
echo "1️⃣  Backing up project files..."
cd "$PROJECT_DIR"

# Create exclude patterns
EXCLUDE_PATTERNS=(
    "--exclude=.venv"
    "--exclude=__pycache__"
    "--exclude=*.pyc"
    "--exclude=*.pyo"
    "--exclude=.pytest_cache"
    "--exclude=.mypy_cache"
    "--exclude=.ruff_cache"
    "--exclude=.git"
    "--exclude=*.log"
    "--exclude=/tmp"
    "--exclude=node_modules"
    "--exclude=.cache-nanochat"  # Will back up separately
)

# rsync -av (archive, verbose) - COPY ONLY, NO DELETION
# --progress shows progress, but does NOT delete anything
rsync -av --progress \
    "${EXCLUDE_PATTERNS[@]}" \
    "${PROJECT_DIR}/" \
    "${BACKUP_DIR}/project/" \
    > "${BACKUP_DIR}/backup_project.log" 2>&1

echo "✅ Project files backed up"
echo ""

# 2. Backup cache directory (models, SAEs, eval bundle, etc.)
echo "2️⃣  Backing up cache directory (.cache-nanochat)..."
CACHE_SIZE=$(du -sh "${PROJECT_DIR}/.cache-nanochat" 2>/dev/null | cut -f1)
echo "   Cache size: ${CACHE_SIZE}"

rsync -av --progress \
    "${PROJECT_DIR}/.cache-nanochat/" \
    "${BACKUP_DIR}/cache-nanochat/" \
    > "${BACKUP_DIR}/backup_cache.log" 2>&1

echo "✅ Cache directory backed up"
echo ""

# 3. Backup training logs and state files
echo "3️⃣  Backing up training logs and state files..."

# Get persistent paths
BASE_DIR="${PROJECT_DIR}/.cache-nanochat"
STATE_FILE="${BASE_DIR}/training_state/training_state.json"
SELF_PLAY_TRACES="${PROJECT_DIR}/collaborative_journals/shared/training_self_play_traces.jsonl"

mkdir -p "${BACKUP_DIR}/logs"

# Training logs (check both /tmp for current run and persistent location)
if [ -f "/tmp/base_training.log" ]; then
    cp /tmp/base_training.log "${BACKUP_DIR}/logs/base_training.log"
    echo "   ✅ Copied base_training.log (from /tmp - current run)"
fi

# Also backup persistent logs
if [ -d "${BASE_DIR}/logs" ]; then
    LOG_COUNT=$(ls -1 "${BASE_DIR}/logs"/training_*.log 2>/dev/null | wc -l)
    if [ "$LOG_COUNT" -gt 0 ]; then
        mkdir -p "${BACKUP_DIR}/logs/persistent"
        cp -r "${BASE_DIR}/logs"/training_*.log "${BACKUP_DIR}/logs/persistent/" 2>/dev/null || true
        echo "   ✅ Copied $LOG_COUNT persistent training log(s)"
    fi
fi

# Training state (persistent location)
if [ -f "$STATE_FILE" ]; then
    cp "$STATE_FILE" "${BACKUP_DIR}/logs/training_state.json"
    echo "   ✅ Copied training_state.json (persistent)"
elif [ -f "/tmp/nanochat_training_state.json" ]; then
    # Fallback to /tmp if persistent not found
    cp /tmp/nanochat_training_state.json "${BACKUP_DIR}/logs/training_state.json"
    echo "   ✅ Copied training_state.json (from /tmp - legacy)"
fi

# Self-play traces (persistent location)
if [ -f "$SELF_PLAY_TRACES" ]; then
    cp "$SELF_PLAY_TRACES" "${BACKUP_DIR}/logs/training_self_play_traces.jsonl"
    echo "   ✅ Copied training_self_play_traces.jsonl (persistent)"
elif [ -f "/tmp/self_play_traces.jsonl" ]; then
    # Fallback to /tmp if persistent not found
    cp /tmp/self_play_traces.jsonl "${BACKUP_DIR}/logs/self_play_traces.jsonl"
    echo "   ✅ Copied self_play_traces.jsonl (from /tmp - legacy)"
fi

echo "✅ Training logs backed up"
echo ""

# 4. Create backup manifest
echo "4️⃣  Creating backup manifest..."
MANIFEST="${BACKUP_DIR}/BACKUP_MANIFEST.txt"

{
    echo "nanoChat-Brightwoven Backup Manifest"
    echo "====================================="
    echo ""
    echo "Backup Date: $(date)"
    echo "Backup Timestamp: ${TIMESTAMP}"
    echo "Source: ${PROJECT_DIR}"
    echo "Destination: ${BACKUP_DIR}"
    echo ""
    echo "Contents:"
    echo "--------"
    echo ""
    echo "1. Project Files:"
    echo "   - Source code (nanochat/, scripts/, tasks/, etc.)"
    echo "   - Documentation (docs/)"
    echo "   - Configuration files (pyproject.toml, etc.)"
    echo "   - Journal entries (collaborative_journals/)"
    echo ""
    echo "2. Cache Directory (.cache-nanochat/):"
    echo "   - Model checkpoints (base_checkpoints/d12/)"
    echo "   - SAE models (sae_models/d12/)"
    echo "   - Evaluation bundle (eval_bundle/)"
    echo "   - Tokenizer files (tokenizer/)"
    echo "   - Training data shards (data/)"
    echo ""
    echo "3. Training Logs:"
    ls -lh "${BACKUP_DIR}/logs/" 2>/dev/null | tail -n +2 || echo "   (no logs found)"
    echo ""
    echo "Directory Sizes:"
    echo "----------------"
    echo "Project files:"
    du -sh "${BACKUP_DIR}/project" 2>/dev/null || echo "   (not found)"
    echo "Cache:"
    du -sh "${BACKUP_DIR}/cache-nanochat" 2>/dev/null || echo "   (not found)"
    echo ""
    echo "Model Checkpoints:"
    find "${BACKUP_DIR}/cache-nanochat/base_checkpoints" -name "*.pt" -type f 2>/dev/null | wc -l | xargs echo "   Checkpoints:"
    echo ""
    echo "SAE Models:"
    find "${BACKUP_DIR}/cache-nanochat/sae_models" -name "*.pt" -type f 2>/dev/null | wc -l | xargs echo "   SAE files:"
    echo ""
    echo "Training Data Shards:"
    find "${BACKUP_DIR}/cache-nanochat" -name "*.parquet" -type f 2>/dev/null | wc -l | xargs echo "   Parquet files:"
    echo ""
    echo "Journal Entries:"
    find "${BACKUP_DIR}/project/collaborative_journals" -name "*.jsonl" -type f 2>/dev/null | wc -l | xargs echo "   Journal files:"
    echo ""
    echo "Documentation:"
    find "${BACKUP_DIR}/project/docs" -name "*.md" -type f 2>/dev/null | wc -l | xargs echo "   Markdown files:"
    echo ""
} > "${MANIFEST}"

echo "✅ Manifest created: ${MANIFEST}"
echo ""

# 5. Create restore instructions
echo "5️⃣  Creating restore instructions..."
RESTORE_INSTRUCTIONS="${BACKUP_DIR}/RESTORE_INSTRUCTIONS.md"

cat > "${RESTORE_INSTRUCTIONS}" << 'EOF'
# Restore Instructions

## Restoring the Backup

### 1. Restore Project Files

```bash
# Copy project files back
rsync -av backup/project/ /path/to/nanoChat-Brightwoven/
```

### 2. Restore Cache Directory

```bash
# Copy cache directory back
rsync -av backup/cache-nanochat/ /path/to/nanoChat-Brightwoven/.cache-nanochat/
```

### 3. Restore Training Logs (Optional)

```bash
# Copy logs back to persistent locations
mkdir -p .cache-nanochat/logs .cache-nanochat/training_state collaborative_journals/shared

# Restore training logs (if backed up from /tmp)
if [ -f backup/logs/base_training.log ]; then
    cp backup/logs/base_training.log .cache-nanochat/logs/training_restored_$(date +%Y%m%d_%H%M%S).log
fi

# Restore persistent logs
if [ -d backup/logs/persistent ]; then
    cp backup/logs/persistent/*.log .cache-nanochat/logs/ 2>/dev/null || true
fi

# Restore training state
if [ -f backup/logs/training_state.json ]; then
    cp backup/logs/training_state.json .cache-nanochat/training_state/training_state.json
fi

# Restore self-play traces
if [ -f backup/logs/training_self_play_traces.jsonl ]; then
    cp backup/logs/training_self_play_traces.jsonl collaborative_journals/shared/training_self_play_traces.jsonl
elif [ -f backup/logs/self_play_traces.jsonl ]; then
    cp backup/logs/self_play_traces.jsonl collaborative_journals/shared/training_self_play_traces.jsonl
fi
```

### 4. Verify Restore

```bash
# Check model checkpoints
ls -lh .cache-nanochat/base_checkpoints/d12/

# Check SAE models
ls -lh .cache-nanochat/sae_models/d12/

# Check journal entries
ls -lh collaborative_journals/books/training_selfplay/
```

## Important Notes

- The `.venv` directory is NOT backed up (recreate with `python -m venv .venv`)
- Training logs in `/tmp` are backed up but may need manual restoration
- Make sure the restore destination has enough space
- Verify file permissions after restore

## Backup Contents

- ✅ Project source code
- ✅ Model checkpoints
- ✅ SAE models
- ✅ Training data shards
- ✅ Evaluation bundle
- ✅ Journal entries
- ✅ Documentation
- ✅ Configuration files
- ✅ Training logs (if available)

## Excluded

- ❌ Virtual environment (.venv)
- ❌ Python cache files (__pycache__)
- ❌ Git repository (.git)
- ❌ Temporary files
EOF

echo "✅ Restore instructions created: ${RESTORE_INSTRUCTIONS}"
echo ""

# 6. Calculate total backup size
echo "6️⃣  Calculating backup size..."
TOTAL_SIZE=$(du -sh "${BACKUP_DIR}" 2>/dev/null | cut -f1)
echo "   Total backup size: ${TOTAL_SIZE}"
echo ""

# 7. Create checksums for verification (optional, can be slow for large files)
echo "7️⃣  Creating checksums for critical files..."
CHECKSUM_FILE="${BACKUP_DIR}/CHECKSUMS.txt"
echo "Creating checksums (this may take a while)..."

{
    echo "Checksums for Critical Files"
    echo "==========================="
    echo ""
    echo "Generated: $(date)"
    echo ""
    echo "Model Checkpoints:"
    find "${BACKUP_DIR}/cache-nanochat/base_checkpoints" -name "*.pt" -type f 2>/dev/null | while read file; do
        echo "  $(basename "$file"): $(md5sum "$file" | cut -d' ' -f1)"
    done
    echo ""
    echo "SAE Models:"
    find "${BACKUP_DIR}/cache-nanochat/sae_models" -name "*.pt" -type f 2>/dev/null | while read file; do
        echo "  $(basename "$file"): $(md5sum "$file" | cut -d' ' -f1)"
    done
    echo ""
    echo "Journal Entries:"
    find "${BACKUP_DIR}/project/collaborative_journals" -name "*.jsonl" -type f 2>/dev/null | while read file; do
        echo "  $(basename "$file"): $(md5sum "$file" | cut -d' ' -f1)"
    done
} > "${CHECKSUM_FILE}" 2>&1

echo "✅ Checksums created: ${CHECKSUM_FILE}"
echo ""

# Summary
echo "=========================================="
echo "✅ Backup Complete!"
echo "=========================================="
echo ""
echo "Backup Location: ${BACKUP_DIR}"
echo "Total Size: ${TOTAL_SIZE}"
echo ""
echo "Contents:"
echo "  ✅ Project files"
echo "  ✅ Cache directory (models, SAEs, data)"
echo "  ✅ Training logs"
echo "  ✅ Backup manifest"
echo "  ✅ Restore instructions"
echo "  ✅ Checksums"
echo ""
echo "Next Steps:"
echo "  1. Review BACKUP_MANIFEST.txt for details"
echo "  2. Review RESTORE_INSTRUCTIONS.md for restore steps"
echo "  3. Verify backup integrity if needed"
echo ""
echo "To verify backup:"
echo "  ls -lh ${BACKUP_DIR}"
echo "  cat ${BACKUP_DIR}/BACKUP_MANIFEST.txt"
echo ""

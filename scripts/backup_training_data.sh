#!/bin/bash
# Backup all training data to portable drive
# Usage: ./scripts/backup_training_data.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
_BACKUP_ROOT="${BACKUP_MOUNT:?Set BACKUP_MOUNT to your portable/backup drive path}"
BACKUP_DIR="${_BACKUP_ROOT}/nanoChat-Brightwoven_backup_$(date +%Y%m%d_%H%M%S)"

cd "$PROJECT_DIR"

echo "============================================================"
echo "📦 Backing Up Training Data"
echo "============================================================"
echo ""
echo "Source: $PROJECT_DIR"
echo "Destination: $BACKUP_DIR"
echo ""

# Check if backup location exists
if [ ! -d "$_BACKUP_ROOT" ]; then
    echo "❌ Backup location not found: $_BACKUP_ROOT"
    echo "   Please mount the portable drive first."
    exit 1
fi

# Create backup directory
mkdir -p "$BACKUP_DIR"

echo "📁 Backing up .cache-nanochat/ (training data, checkpoints, benchmarks)..."
rsync -av --progress \
    --exclude='*.tmp' \
    --exclude='*.lock' \
    .cache-nanochat/ \
    "$BACKUP_DIR/.cache-nanochat/"

echo ""
echo "📁 Backing up collaborative_journals/ (conversations, summaries)..."
rsync -av --progress \
    collaborative_journals/ \
    "$BACKUP_DIR/collaborative_journals/"

echo ""
echo "📁 Backing up training logs..."
if [ -d ".cache-nanochat/logs" ]; then
    rsync -av --progress \
        .cache-nanochat/logs/ \
        "$BACKUP_DIR/logs/"
fi

echo ""
echo "✅ Backup complete!"
echo ""
echo "Backup location: $BACKUP_DIR"
echo ""
du -sh "$BACKUP_DIR"/* 2>/dev/null | head -5
echo ""
echo "To verify backup:"
echo "  ls -lh $BACKUP_DIR"


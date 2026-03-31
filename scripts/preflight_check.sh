#!/bin/bash
# Pre-Flight Training Check
# Verifies everything is ready before starting training
# Usage: ./scripts/preflight_check.sh

set -e

echo "============================================================"
echo "Pre-Flight Training Check"
echo "============================================================"
echo ""

ERRORS=0
WARNINGS=0

# Check 1: Virtual environment
echo "1. Virtual Environment..."
if [ -d ".venv" ]; then
    echo "   ✅ Virtual environment exists"
else
    echo "   ❌ Virtual environment not found"
    echo "      Run: python -m venv .venv"
    ((ERRORS++))
fi

# Check 2: Training already running
echo ""
echo "2. Training Status..."
if pgrep -f "base_train" > /dev/null; then
    echo "   ⚠️  Training is already running"
    echo "      Stop it first: ./scripts/stop_training.sh"
    ((WARNINGS++))
else
    echo "   ✅ No training process running"
fi

# Check 3: GPU availability
echo ""
echo "3. GPU Availability..."
if command -v nvidia-smi &> /dev/null; then
    if nvidia-smi &> /dev/null; then
        GPU_MEMORY=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
        echo "   ✅ GPU available (${GPU_MEMORY} MB free)"
        
        # Check exploration server GPU usage
        if pgrep -f "exploration_server" > /dev/null; then
            EXPLORATION_PID=$(pgrep -f "exploration_server" | head -1)
            EXPLORATION_GPU=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null | grep "$EXPLORATION_PID" | awk -F', ' '{print $2}' || echo "0")
            if [ -n "$EXPLORATION_GPU" ] && [ "$EXPLORATION_GPU" -gt 1000 ]; then
                echo "   ⚠️  Exploration server using ${EXPLORATION_GPU} MB GPU"
                echo "      Consider: ./scripts/start_exploration.sh 8001 d12 \"\" true"
                ((WARNINGS++))
            else
                echo "   ✅ Exploration server using CPU offloading"
            fi
        fi
    else
        echo "   ⚠️  nvidia-smi available but GPU not accessible"
        ((WARNINGS++))
    fi
else
    echo "   ⚠️  nvidia-smi not available (CPU-only mode)"
    ((WARNINGS++))
fi

# Check 4: Checkpoint directory
echo ""
echo "4. Checkpoint Directory..."
CHECKPOINT_DIR="$HOME/.cache/nanochat/base_checkpoints/d12"
if [ -d "$CHECKPOINT_DIR" ]; then
    CHECKPOINT_COUNT=$(ls -1 "$CHECKPOINT_DIR"/model_*.pt 2>/dev/null | wc -l)
    echo "   ✅ Checkpoint directory exists ($CHECKPOINT_COUNT checkpoints)"
    
    if [ "$CHECKPOINT_COUNT" -gt 0 ]; then
        LATEST=$(ls -t "$CHECKPOINT_DIR"/model_*.pt 2>/dev/null | head -1)
        STEP=$(basename "$LATEST" | grep -oE "[0-9]+")
        echo "   ℹ️  Latest checkpoint: Step $STEP"
    fi
else
    echo "   ⚠️  Checkpoint directory doesn't exist (will be created)"
    ((WARNINGS++))
fi

# Check 5: Tokenizer
echo ""
echo "5. Tokenizer..."
TOKENIZER_PATH="$HOME/.cache/nanochat/tokenizer"
if [ -d "$TOKENIZER_PATH" ]; then
    if [ -f "$TOKENIZER_PATH/tokenizer.json" ] || [ -f "$TOKENIZER_PATH/token_bytes.pt" ]; then
        echo "   ✅ Tokenizer files found"
    else
        echo "   ⚠️  Tokenizer directory exists but files missing"
        ((WARNINGS++))
    fi
else
    echo "   ⚠️  Tokenizer directory not found (will be downloaded)"
    ((WARNINGS++))
fi

# Check 6: SAE files (for understanding module)
echo ""
echo "6. SAE Files (for Understanding Module)..."
SAE_DIR="$HOME/.cache/nanochat/sae_models/d12"
if [ -d "$SAE_DIR" ]; then
    SAE_COUNT=$(ls -1 "$SAE_DIR"/layer_*_sae.pt 2>/dev/null | wc -l)
    if [ "$SAE_COUNT" -gt 0 ]; then
        echo "   ✅ SAE files found ($SAE_COUNT layers)"
    else
        echo "   ⚠️  SAE directory exists but no SAE files found"
        echo "      Understanding module will use layer-level detection only"
        ((WARNINGS++))
    fi
else
    echo "   ⚠️  SAE directory not found"
    echo "      Understanding module will use layer-level detection only"
    ((WARNINGS++))
fi

# Check 7: Log directory
echo ""
echo "7. Log Directory..."
if [ -w "/tmp" ]; then
    echo "   ✅ Log directory writable (/tmp)"
else
    echo "   ❌ Cannot write to /tmp"
    ((ERRORS++))
fi

# Summary
echo ""
echo "============================================================"
if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo "✅ All checks passed! Ready to start training."
    echo ""
    echo "Start training with:"
    echo "   ./scripts/start_training_standard.sh [STEP] [ITERATIONS]"
    echo ""
    echo "Or resume from latest checkpoint:"
    echo "   ./scripts/resume_training.sh [ITERATIONS]"
elif [ $ERRORS -eq 0 ]; then
    echo "⚠️  $WARNINGS warning(s) - training can proceed but may have issues"
    echo ""
    echo "Start training with:"
    echo "   ./scripts/start_training_standard.sh [STEP] [ITERATIONS]"
else
    echo "❌ $ERRORS error(s), $WARNINGS warning(s) - please fix errors before training"
    exit 1
fi
echo "============================================================"

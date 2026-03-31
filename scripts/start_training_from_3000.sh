#!/bin/bash
# Resume training from step 3500 (last checkpoint before OOM)
# This will train 1500 more steps (to step 5000) with OOM protection

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(cd "$SCRIPT_DIR/.." && pwd)"
source .venv/bin/activate

echo "🚀 Resuming training from step 3500..."
echo "   Target: Step 5000 (1500 more steps)"
echo "   OOM protection: CORE metric evaluations will skip on OOM"
echo ""

python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=512 \
    --device_batch_size=1 \
    --total_batch_size=2048 \
    --num_iterations=1500 \
    --resume_from_step=3500 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=-1 \
    --core_metric_every=-1 \
    --save_every=500 \
    2>&1 | tee /tmp/training_run_from_3500.log

echo ""
echo "✅ Training complete! Check /tmp/training_run_from_3000.log for details"


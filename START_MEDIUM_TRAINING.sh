#!/bin/bash
# Medium Model Training for RTX 3070 Ti (8GB VRAM)
# Conservative configuration to avoid OOM

cd "$(dirname "$0")"
source .venv/bin/activate

echo "Starting medium model training for RTX 3070 Ti (8GB VRAM)..."
echo "Configuration: depth=12, device_batch_size=2, max_seq_len=1024"
echo ""

python -m scripts.base_train \
    --device_type=cuda \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --num_iterations=3000 \
    --matrix_lr=0.01 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=250 \
    --sample_every=500 \
    --save_every=1000 \
    --core_metric_every=-1

echo ""
echo "Training complete!"


#!/bin/bash
# Full SAE Training Run
# Trains SAEs on layers 0, 6, 11 of the d12 model

cd "$(dirname "$0")"
source .venv/bin/activate

echo "=========================================="
echo "Starting Full SAE Training"
echo "=========================================="
echo ""
echo "Model: d12 (step 3000)"
echo "Layers: 0, 6, 11"
echo "Hidden dim: 4096 features"
echo "Samples: 100,000 activations per layer"
echo "Epochs: 1000 per SAE"
echo ""
echo "This will take several hours..."
echo ""

python -m scripts.train_sae \
    --source base \
    --model-tag d12 \
    --step 3000 \
    --layers 0 6 11 \
    --hidden-dim 4096 \
    --num-samples 100000 \
    --num-epochs 1000 \
    --learning-rate 0.001 \
    --batch-size 32 \
    --sparsity-weight 0.1 \
    --sparsity-target 0.01 \
    --log-every 50

echo ""
echo "=========================================="
echo "SAE Training Complete!"
echo "=========================================="
echo ""
echo "SAEs saved to: ~/.cache/nanochat/sae_models/d12/"
echo "  - layer_0_sae.pt"
echo "  - layer_6_sae.pt"
echo "  - layer_11_sae.pt"
echo ""


# SAE Training Guide

## What We Created

### 1. `nanochat/sae.py` ✅
- **SparseAutoencoder class** - Adapted for nanoChat (768-dim input)
- **Training utilities** - Normalization, DataLoader creation, training loop
- **Loading utilities** - Load trained SAE models

### 2. `scripts/train_sae.py` ✅
- **Activation collection** - Hooks to observe/collect activations from nanoChat layers
- **SAE training** - Trains SAEs on collected activations
- **Model saving** - Saves trained SAEs with metadata

## Quick Start

### Basic Usage

Train SAEs on your d12 model (layers 0, 6, 11):

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.train_sae \
    --source base \
    --model-tag d12 \
    --step 3000 \
    --layers 0 6 11 \
    --hidden-dim 4096 \
    --num-samples 100000 \
    --num-epochs 1000
```

### Parameters Explained

**Model Loading:**
- `--source base` - Load from base training checkpoints
- `--model-tag d12` - Your model tag
- `--step 3000` - Checkpoint step (or omit for latest)

**SAE Configuration:**
- `--layers 0 6 11` - Which layers to train SAEs on
- `--hidden-dim 4096` - Number of features (matches your reference)
- `--sparsity-weight 0.1` - Sparsity loss weight (default, tune as needed)

**Training:**
- `--num-samples 100000` - How many activations to collect
- `--num-epochs 1000` - Training epochs
- `--learning-rate 0.001` - Learning rate (default)
- `--batch-size 32` - Batch size for SAE training

### Output

SAEs will be saved to:
```
~/.cache/nanochat/sae_models/d12/
  ├── layer_0_sae.pt
  ├── layer_0_sae_metadata.json
  ├── layer_6_sae.pt
  ├── layer_6_sae_metadata.json
  ├── layer_11_sae.pt
  └── layer_11_sae_metadata.json
```

## Testing First

### Small Test Run

Test with a small sample first to verify everything works:

```bash
python -m scripts.train_sae \
    --source base \
    --model-tag d12 \
    --step 3000 \
    --layers 0 \
    --hidden-dim 4096 \
    --num-samples 1000 \
    --num-epochs 10 \
    --log-every 5
```

This will:
- Collect 1000 activations (quick)
- Train for 10 epochs (quick)
- Test on layer 0 only
- Verify the pipeline works

### Full Training

Once verified, run full training:

```bash
python -m scripts.train_sae \
    --source base \
    --model-tag d12 \
    --step 3000 \
    --layers 0 6 11 \
    --hidden-dim 4096 \
    --num-samples 100000 \
    --num-epochs 1000 \
    --log-every 100
```

## Hyperparameter Tuning

### Sparsity Weight

Your reference used different sparsity weights:
- General: 0.1 (default)
- Tuned: 0.0001 (for Dyck QCF)

**Start with 0.1**, then tune if needed:
```bash
--sparsity-weight 0.1   # Default
--sparsity-weight 0.01  # More sparse
--sparsity-weight 0.001 # Very sparse
```

### Learning Rate

Default is 0.001 (matches your reference). Adjust if needed:
```bash
--learning-rate 0.001  # Default
--learning-rate 0.0001 # Slower
```

## What Happens

1. **Load Model** - Loads your trained d12 model
2. **Collect Activations** - Runs model on data, extracts activations from specified layers
3. **Normalize** - L2 normalizes activations (matches your reference)
4. **Train SAEs** - Trains one SAE per layer
5. **Save Models** - Saves trained SAEs and metadata

## Next Steps After Training

Once SAEs are trained, you can:
1. **Load SAEs** - Use `load_sae()` from `nanochat.sae`
2. **Extract Features** - Get active features for any activation
3. **Visualize** - Build heatmaps, node maps (next phase)
4. **Concept Freezing** - Identify concepts to preserve (next phase)

## Troubleshooting

### Out of Memory
- Reduce `--num-samples` (e.g., 50000 instead of 100000)
- Reduce `--batch-size` (e.g., 16 instead of 32)

### Slow Collection
- Reduce `--num-samples` for testing
- Use smaller `--max-seq-len` (e.g., 512)

### Training Issues
- Check that activations are being collected (watch logs)
- Verify model loads correctly
- Check that layer indices are valid (0-11 for d12)

## Differences from Reference

**What Changed:**
- ✅ Input dim: 512 → 768 (nanoChat n_embd)
- ✅ Model loading: HuggingFace → nanoChat checkpoints
- ✅ Hook registration: Pythia → nanoChat Block structure
- ✅ Tokenization: HuggingFace → nanoChat tokenizer

**What Stayed the Same:**
- ✅ SAE architecture (encoder/decoder)
- ✅ Training loop (reconstruction + sparsity loss)
- ✅ L2 normalization
- ✅ Hyperparameter approach

Ready to train! 🚀


# Full SAE Training Plan

## What We're Training

**3 SAEs** for your d12 model:
- **Layer 0** (early layer - basic features)
- **Layer 6** (middle layer - intermediate concepts)
- **Layer 11** (late layer - complex concepts)

Each SAE will have **4096 features** (hidden dimension).

## Training Parameters

- **Samples per layer:** 100,000 activations
- **Training epochs:** 1,000 per SAE
- **Learning rate:** 0.001
- **Batch size:** 32
- **Sparsity weight:** 0.1
- **Sparsity target:** 0.01

## Estimated Time

- **Activation collection:** ~30-60 minutes per layer (3 layers = 1.5-3 hours)
- **SAE training:** ~1-2 hours per SAE (3 SAEs = 3-6 hours)
- **Total:** ~4.5-9 hours

*Times depend on your GPU and data loading speed.*

## Output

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

## How to Run

### Option 1: Use the Script
```bash
cd $NANOCHAT_ROOT
./TRAIN_SAE_FULL.sh
```

### Option 2: Run Directly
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
    --num-epochs 1000 \
    --learning-rate 0.001 \
    --batch-size 32 \
    --sparsity-weight 0.1 \
    --sparsity-target 0.01 \
    --log-every 50
```

## What to Expect

1. **Model Loading** - Loads d12 model from checkpoint
2. **Activation Collection** - For each layer:
   - Collects 100,000 activation samples
   - Progress updates every 10 batches
3. **SAE Training** - For each layer:
   - Trains SAE for 1000 epochs
   - Logs loss every 50 epochs
   - Saves model and metadata when complete

## Monitoring Progress

The script will log:
- Activation collection progress
- Training loss per epoch
- Final loss values
- Save locations

You can monitor in real-time or check logs later.

## After Training

Once training completes:
1. **Restart exploration server** - It will auto-load the new SAEs
2. **Test features** - Click features in the UI to see top words
3. **Build visualizations** - Heatmaps and node maps will work
4. **Concept freezing** - Ready for next phase!

## Notes

- Training runs sequentially (one layer at a time)
- Each SAE is independent
- You can stop and resume (though you'd need to restart from beginning)
- GPU memory usage: ~2-4GB per SAE training

Ready to start! 🚀


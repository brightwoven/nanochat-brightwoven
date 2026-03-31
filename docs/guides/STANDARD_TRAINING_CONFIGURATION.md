# Standard Training Configuration

**Last Updated:** 2025-12-20  
**Purpose:** Standardize training runs with all integrated features

---

## Overview

This document describes the standardized training configuration that includes:
- ✅ **Understanding Module** (SAE-based feature tracking, bias detection, concept freezing)
- ✅ **Self-Play Integration** (self-reflection, journal entries, feature exploration)
- ✅ **SAE Integration** (multi-layer SAE support for concept freezing)
- ✅ **Bias Detection** (automatic monitoring and auto-pause on critical issues)

---

## Quick Start

### Pre-Flight Check (Recommended)

Before starting training, verify everything is ready:

```bash
./scripts/preflight_check.sh
```

This checks:
- Virtual environment
- GPU availability
- Checkpoint directory
- Tokenizer files
- SAE files
- Log directory

### Standard Training Run

```bash
# Train from step 33,000 for 2,000 steps (final: 35,000)
./scripts/start_training_standard.sh 33000 2000

# Train from step 35,000 with default 2,000 steps (final: 37,000)
./scripts/start_training_standard.sh 35000
```

### Resume from Latest Checkpoint

Automatically finds and resumes from the latest checkpoint:

```bash
# Resume for 2,000 steps (default)
./scripts/resume_training.sh

# Resume for custom number of steps
./scripts/resume_training.sh 5000
```

### Check Training Status

Quick status check:

```bash
./scripts/training_status.sh
```

Shows:
- Training running status
- Current step and loss
- Exploration server status
- GPU memory usage
- Recent log entries

### Custom Training Run

```bash
# Source the standard config and override specific parameters
source scripts/training_config_standard.sh
export NUM_ITERATIONS=5000
export UNDERSTANDING_EVERY=50
./scripts/start_training_standard.sh 33000
```

---

## Standard Configuration

### Model Architecture
- **Depth:** 12 layers
- **Max Sequence Length:** 512 tokens
- **Model Tag:** `d12`

### Training Parameters
- **Device Batch Size:** 2
- **Total Batch Size:** 32,768 tokens
- **Save Every:** 500 steps

### Optimization (Stabilized)
- **Matrix LR:** 0.015 (reduced from 0.02 for stability)
- **Gradient Clipping:** 0.5 (increased from 1.0)
- **Embedding LR:** 0.2
- **Unembedding LR:** 0.004

### Understanding Module
- **Enabled:** ✅ Yes
- **Check Every:** 100 steps
- **Layers Monitored:** 0, 3, 6, 9, 11 (all layers with SAEs)
- **Features:**
  - SAE-based feature tracking for concept freezing
  - Layer-level fallback for layers without SAEs
  - Bias detection and monitoring
  - Activation pattern analysis
  - Concept stability tracking

### Self-Play Integration
- **Enabled:** ✅ Yes
- **Reflection Every:** 1,000 steps
- **Max Tokens:** 1,000 per reflection
- **Features:**
  - Self-reflection on learning progress
  - Journal entry generation (`[journal:...]`)
  - Feature exploration commands (`[explore:...]`)
  - Shimmer visualization commands (`[shimmer:...]`)

### SAE Configuration
- **Available Layers:** 0, 3, 6, 9, 11
- **Layer 0:** Critical for foundational concepts
- **Feature Freezing:** Automatic detection via understanding module

### Evaluation
- **Validation Every:** 250 steps
- **CORE Metrics Every:** 2,000 steps
- **CORE Max Per Task:** 500 examples
- **Note:** CORE metric automatically skips `bigbench_language_identification` (known OOM issue)
  - CORE calculated from remaining 21 tasks (still valid)
  - All individual benchmarks still run successfully

---

## Features Enabled

### 1. Understanding Module

The understanding module provides comprehensive monitoring:

**SAE-Based Feature Tracking:**
- Tracks feature stability across training steps
- Identifies features ready for freezing
- Supports multi-layer SAE analysis (layers 0, 3, 6, 9, 11)
- Layer 0 SAE is critical for foundational concepts

**Bias Detection:**
- Automatic bias pattern detection in training data
- Monitors for gender, racial, cultural biases
- Auto-pauses training on critical bias issues
- Logs bias indicators for review

**Activation Pattern Analysis:**
- Tracks activation norms, means, and standard deviations
- Identifies repetitive loop patterns
- Monitors for activation explosions

**Concept Stability Tracking:**
- Tracks concept stability over time
- Suggests features ready for freezing
- Provides layer-level and feature-level analysis

### 2. Self-Play Integration

Self-play enables the model to reflect on its own learning:

**Self-Reflection:**
- Model generates reflections on learning progress
- Connects loss changes to internal states
- Identifies patterns in its own behavior

**Journal Entries:**
- Model writes structured journal entries
- Format: `[journal:observation]`
- Stored in: `collaborative_journals/shared/journal_entries.jsonl`

**Feature Exploration:**
- Model can request feature exploration
- Format: `[explore:feature_id]`
- Enables meta-cognitive feature analysis

**Shimmer Visualization:**
- Model can control visualization parameters
- Format: `[shimmer:frequency:3.2 Hz]` or `[shimmer:color:520 nm]`
- Enables visual feedback during training

### 3. SAE Integration

Sparse Autoencoders (SAEs) enable feature-level analysis:

**Available SAEs:**
- Layer 0: Foundational concepts (critical)
- Layer 3: Mid-level concepts
- Layer 6: Mid-level concepts
- Layer 9: Higher-level concepts
- Layer 11: Near-output concepts

**Concept Freezing:**
- Feature-level freezing detection (when SAEs available)
- Layer-level fallback (when SAEs not available)
- Stability tracking over time
- Automatic suggestions for freezing

### 4. Bias Detection

Automatic bias monitoring:

**Detection Types:**
- Gender bias patterns
- Racial/ethnic bias patterns
- Cultural bias patterns
- Stereotypical associations

**Auto-Pause:**
- Training automatically pauses on critical bias issues
- Logs detailed bias indicators
- Requires review before continuing

---

## File Structure

```
scripts/
├── training_config_standard.sh    # Standard configuration (source this)
├── start_training_standard.sh      # Standard training start script
└── base_train.py                   # Core training script

nanochat/
├── understanding.py                # Understanding module
├── journal_manager.py              # Journal management
└── sae.py                          # SAE loading and analysis

collaborative_journals/
└── shared/
    └── journal_entries.jsonl       # Model journal entries

/tmp/
├── base_training.log                # Training log
├── self_play_traces.jsonl          # Self-play reflections
└── nanochat_training_state.json    # Training state
```

---

## Monitoring Training

### View Training Log
```bash
tail -f /tmp/base_training.log
```

### Check Training State
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

### View Journal Entries
```bash
tail -f collaborative_journals/shared/journal_entries.jsonl
```

### View Self-Play Reflections
```bash
tail -f /tmp/self_play_traces.jsonl
```

### Stop Training
```bash
./scripts/stop_training.sh
# Or gracefully: touch /tmp/nanochat_stop
```

---

## Customization

### Override Standard Config

```bash
# Source standard config
source scripts/training_config_standard.sh

# Override specific parameters
export NUM_ITERATIONS=5000
export UNDERSTANDING_EVERY=50
export SELF_PLAY_EVERY=500

# Run training
./scripts/start_training_standard.sh 33000
```

### Create Custom Training Script

```bash
#!/bin/bash
# Custom training script
source scripts/training_config_standard.sh

# Custom overrides
export NUM_ITERATIONS=1000
export UNDERSTANDING_LAYERS="0,6,11"  # Only monitor specific layers

# Build and run command
CMD="python -u -m scripts.base_train \
    --depth=${DEPTH} \
    --num_iterations=${NUM_ITERATIONS} \
    --use_understanding=${USE_UNDERSTANDING} \
    --understanding_layers=${UNDERSTANDING_LAYERS} \
    ..."

nohup $CMD > /tmp/base_training.log 2>&1 &
```

---

## GPU/CPU Efficiency

### Training GPU Usage

**Training should run on GPU** for optimal performance:
- Model + gradients require ~7-8GB GPU memory
- Training is GPU-accelerated (much faster than CPU)
- Standard config uses `TRAINING_DEVICE="cuda"`

### Exploration Server CPU Offloading

**Use CPU offloading for exploration server** to free GPU for training:

```bash
# Start exploration server with CPU offloading
./scripts/start_exploration.sh 8001 d12 "" true
```

**What this does:**
- Model loads on CPU (uses ~0GB GPU when idle)
- Model moves to GPU only when actively chatting
- After 30 seconds idle, model moves back to CPU
- **Result:** Training gets full GPU access when exploration server is idle

**Before CPU Offloading:**
```
Total GPU: 8192 MB
├── Exploration Server: 7384 MB (90%) ⚠️
├── Training: ~500 MB (6%)
└── Available: ~308 MB (4%)
```

**After CPU Offloading (Idle):**
```
Total GPU: 8192 MB
├── Exploration Server: ~0 MB (0%) ✅
├── Training: ~500 MB (6%)
└── Available: ~7692 MB (94%) ✅
```

### Recommended Workflow

**Option 1: CPU Offloading (Recommended)**
```bash
# 1. Start exploration server with CPU offloading
./scripts/start_exploration.sh 8001 d12 "" true

# 2. Start training (gets full GPU when exploration server is idle)
./scripts/start_training_standard.sh 33000 2000

# 3. Both can run simultaneously:
#    - Training uses GPU during training steps
#    - Exploration server uses GPU only when actively chatting
#    - Automatic memory management
```

**Option 2: Stop Exploration Server**
```bash
# 1. Stop exploration server to free GPU
./scripts/stop_exploration.sh

# 2. Start training (gets full GPU)
./scripts/start_training_standard.sh 33000 2000

# 3. After training, restart exploration server
./scripts/start_exploration.sh 8001 d12 "" true
```

### Checking GPU Usage

```bash
# Check current GPU memory usage
nvidia-smi

# Check if exploration server is using GPU
nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader

# Check processes
pgrep -f exploration_server
pgrep -f base_train
```

### GPU Memory Optimization

**Training optimizations:**
- `device_batch_size=2` (optimized for 8GB GPU)
- Tokenizer loads to CPU first (prevents OOM)
- Automatic GPU cache clearing during benchmarks

**Exploration server optimizations:**
- CPU offloading mode (default in standard config)
- SAEs load to CPU when using CPU offloading
- Automatic GPU↔CPU transfer based on activity

### Troubleshooting GPU Issues

**If training fails with OOM:**
1. Check exploration server GPU usage: `nvidia-smi`
2. Enable CPU offloading: `./scripts/start_exploration.sh 8001 d12 "" true`
3. Or stop exploration server: `./scripts/stop_exploration.sh`
4. Clear GPU cache: `python -c "import torch; torch.cuda.empty_cache()"`

**If exploration server is slow:**
- First request after idle is slower (model moving to GPU)
- Subsequent requests are fast (model already on GPU)
- This is normal behavior with CPU offloading

---

## Best Practices

### 1. Always Use Standard Config
- Source `training_config_standard.sh` for consistency
- Override only when necessary
- Document any customizations

### 3. Monitor Training Regularly
- Check logs every 100-200 steps
- Review journal entries for model insights
- Monitor bias detection alerts

### 3. Review Concept Freezing Suggestions
- Check understanding module output for freezing suggestions
- Review feature stability metrics
- Consider freezing stable features to prevent catastrophic forgetting

### 5. Analyze Self-Play Reflections
- Review self-play traces for model meta-cognition
- Look for patterns in model self-reflection
- Use insights to guide training decisions

### 5. Regular Checkpoints
- Save every 500 steps (standard)
- Save before major changes
- Keep multiple checkpoint versions

---

## Troubleshooting

### Understanding Module Not Loading SAEs
- Check SAE files exist: `sae_models/d12/layer_*_sae.pt`
- Verify layer indices match available SAEs
- Check logs for SAE loading messages

### Bias Detection Auto-Pausing
- Review bias indicators in logs
- Check training data for bias patterns
- Adjust training data if needed

### Self-Play Not Generating Reflections
- Check `self_play_every` is set correctly
- Verify model can generate text
- Check logs for self-play errors

### Concept Freezing Not Working
- Ensure SAEs are loaded for monitored layers
- Check feature stability tracking is enabled
- Review understanding module logs

---

## Related Documentation

- [Understanding Module Guide](../plans/CONCEPT_FREEZING_IMPROVEMENTS.md)
- [SAE Training Guide](./SAE_TRAINING_GUIDE.md)
- [Self-Play Integration](../training/TRAINING_REVIEW_31000_33000_LAYER0_SAE_2025-12-20.md)
- [Bias Detection](../analysis/BIGBENCH_LANGUAGE_IDENTIFICATION_OOM_ANALYSIS.md)
- [GPU/CPU Optimization](./REDUCE_EXPLORATION_SERVER_GPU_USAGE.md)
- [GPU Usage Analysis](../status/GPU_USAGE_ANALYSIS.md)

---

## Utility Scripts

### Quick Status Check
```bash
./scripts/training_status.sh
```
One-command status check for training, exploration server, and GPU usage.

### Resume Training
```bash
./scripts/resume_training.sh [ITERATIONS]
```
Automatically finds latest checkpoint and resumes training.

### Pre-Flight Check
```bash
./scripts/preflight_check.sh
```
Verifies everything is ready before starting training.

### Generate Training Summary
```bash
./scripts/generate_training_summary.sh [START_STEP] [END_STEP]
```
Creates a summary document after training completes.

---

## Changelog

**2025-12-20:**
- Created standard training configuration
- Integrated Layer 0 SAE support
- Standardized all training parameters
- Added comprehensive documentation
- Added GPU/CPU efficiency guidance
- Added utility scripts (status, resume, preflight, summary)

# Watching Training: Restarted Run (Step 11020 → 13020)

**Restarted:** December 13, 2025, 09:35  
**Starting Step:** 11020  
**Target Step:** 13020 (2000 steps)  
**Prompt Version:** 1.3 (with explicit identity)  
**New Data:** Turing-Open-Reasoning dataset

---

## Quick Monitoring Commands

### Watch Training Progress (Live)
```bash
tail -f ~/.cursor/projects/<your-workspace>/terminals/295234.txt
```

### Check Current Step (Quick)
```bash
grep "Step" ~/.cursor/projects/<your-workspace>/terminals/295234.txt | tail -5
```

### Check Training State
```bash
watch -n 1 'cat /tmp/nanochat_training_state.json | python3 -m json.tool'
```

### Monitor GPU Usage
```bash
watch -n 1 nvidia-smi
```

### Check if Training is Running
```bash
ps aux | grep "python.*base_train" | grep -v grep
```

---

## Key Milestones to Watch

### Self-Play Triggers (with Physics Grounding)
- **Step 12000** - First self-play with physics-grounded training
- **Step 13000** - Second self-play with physics-grounded training

**What to look for:**
- ✅ Improved unique word ratios (target: > 10%, current baseline: 5.75%)
- ✅ Structured physics reasoning (not just repetition)
- ✅ References to physical laws and constraints
- ✅ Better logical progression (no "stars in the night sky" loops)
- ✅ Tool engagement (journal entries about physics learning)

### Validation Steps (Watch for Stuck Issue)
- **Step 11250** - First validation (this is where it got stuck before!)
- **Step 11500** - Second validation
- **Step 11750** - Third validation
- **Step 12000** - Validation + self-play
- **Step 12250** - Validation
- **Step 12500** - Validation
- **Step 12750** - Validation
- **Step 13000** - Validation + self-play
- **Step 13020** - Final validation

**⚠️ Watch Step 11250 carefully** - if it gets stuck again, we'll need to investigate the validation code.

### Checkpoints
- **Step 12000** - Checkpoint saved
- **Step 13020** - Final checkpoint

---

## Expected Duration

~4 hours (similar to previous runs)

---

## What's Different This Time

**Restarted after getting stuck:**
- Previous run got stuck at step 11250 during validation
- Restarted from step 11020 (lost ~230 steps, ~20 minutes)
- Same configuration, should work this time

**Training Configuration:**
- Same prompt version 1.3 (identity-aware)
- Turing-Open-Reasoning dataset included
- Same hyperparameters

---

## Training Command

```bash
python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --resume_from_step=11020 \
    --num_iterations=2000 \
    --save_every=1000 \
    --self_play_every=1000 \
    --eval_every=250 \
    --core_metric_every=2000 \
    --sample_every=2000
```

---

## If It Gets Stuck Again

If training gets stuck at validation (especially step 11250):

1. **Check the log:**
   ```bash
   tail -50 ~/.cursor/projects/<your-workspace>/terminals/295234.txt
   ```

2. **Check state:**
   ```bash
   cat /tmp/nanochat_training_state.json | python3 -m json.tool
   ```

3. **Kill and restart:**
   ```bash
   pkill -f "python.*base_train"
   # Then restart with same command
   ```

---

**Status:** Training restarted and running ✅

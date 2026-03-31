# Watching Training Run: Step 9020 → 11020 (Prompt Version 1.3)

**Started:** December 13, 2025  
**Starting Step:** 9020  
**Target Step:** 11020 (2000 steps)  
**Prompt Version:** 1.3 (with explicit identity)

---

## Quick Monitoring Commands

### Watch Training Progress
```bash
tail -f /tmp/base_training.log
```

### Check Training State
```bash
watch -n 1 'cat /tmp/nanochat_training_state.json | python3 -m json.tool'
```

### Monitor GPU Usage
```bash
watch -n 1 nvidia-smi
```

### Check Current Step
```bash
grep "Step" /tmp/base_training.log | tail -5
```

---

## Key Milestones to Watch

### Self-Play Triggers (Prompt Version 1.3)
- **Step 10000** - First self-play with new prompt
- **Step 11000** - Second self-play with new prompt

**What to look for:**
- ✅ Reduced identity confusion (no "can't be X, so must be Y")
- ✅ Better unique word ratios (should be > 7.36%)
- ✅ Actual journal entries (not just prompt examples)
- ✅ Shimmer layer commands (actual values, not examples)
- ✅ Feature exploration
- ✅ Improved logical reasoning quality

### Checkpoints
- **Step 10000** - Checkpoint saved
- **Step 11020** - Final checkpoint

### Validation
- Every 250 steps (eval_every=250)

### CORE Metrics
- **Step 11020** - CORE metric evaluation (if GPU memory allows)

---

## Expected Duration

~4 hours (similar to previous run)

---

## What's New in This Run

**Prompt Version 1.3:**
- Explicit identity: "You're a Large Language Model"
- Softer, more inviting language
- Should address identity confusion issues
- Should improve logical reasoning quality

**Monitoring Focus:**
- Self-play reflection quality at steps 10000, 11000
- Compare to step 8000, 9000 reflections
- Look for improvements in:
  - Unique word ratios
  - Logical reasoning
  - Tool engagement (journal, shimmer, explore)

---

## Training Command

```bash
python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --resume_from_step=9020 \
    --num_iterations=2000 \
    --save_every=1000 \
    --self_play_every=1000 \
    --eval_every=250 \
    --core_metric_every=2000 \
    --sample_every=2000
```

---

**Status:** Training started with Prompt Version 1.3

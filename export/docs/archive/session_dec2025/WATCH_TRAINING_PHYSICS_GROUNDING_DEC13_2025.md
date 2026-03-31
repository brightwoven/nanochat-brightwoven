# Watching Training Run: Step 11020 → 13020 (Physics Grounding)

**Started:** December 13, 2025  
**Starting Step:** 11020  
**Target Step:** 13020 (2000 steps)  
**Prompt Version:** 1.3 (with explicit identity)  
**New Data:** Turing-Open-Reasoning dataset added

---

## Quick Monitoring Commands

### Watch Training Progress
```bash
tail -f ~/.cursor/projects/<your-workspace>/terminals/747977.txt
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
grep "Step" ~/.cursor/projects/<your-workspace>/terminals/747977.txt | tail -5
```

---

## Key Milestones to Watch

### Self-Play Triggers (with Physics Grounding)
- **Step 12000** - First self-play with physics-grounded training
- **Step 13000** - Second self-play with physics-grounded training

**What to look for:**
- ✅ Improved unique word ratios (target: > 10%, current: 5.75%)
- ✅ Structured physics reasoning (not just repetition)
- ✅ References to physical laws and constraints
- ✅ Better logical progression (no "stars in the night sky" loops)
- ✅ Tool engagement (journal entries about physics learning)

### Checkpoints
- **Step 12000** - Checkpoint saved
- **Step 13020** - Final checkpoint

### Validation
- Every 250 steps (eval_every=250)

### CORE Metrics
- **Step 13020** - CORE metric evaluation (if GPU memory allows)

---

## Expected Duration

~4 hours (similar to previous runs)

---

## What's New in This Run

**Turing-Open-Reasoning Dataset:**
- Added 50 physics/biology/chemistry reasoning problems
- Structured question-answer-code format
- Should improve physics grounding and reduce repetition

**Training Configuration:**
- Same prompt version 1.3 (identity-aware)
- Continuing from step 11020
- 2000 more steps (to step 13020)

**Monitoring Focus:**
- Compare self-play reflections at steps 12000, 13000 to:
  - Step 11000: 5.75% unique words, "stars in the night sky" repetition
  - Step 8000: 7.36% unique words, "social scientist" repetition
- Look for improvements in:
  - Unique word ratios (target: > 10%)
  - Physics reasoning quality
  - Structured logical progression
  - Tool engagement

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

## Success Metrics

### Primary Goals
1. ✅ **Unique word ratio > 10%** (vs. current 5.75%)
2. ✅ **Structured physics reasoning** in self-play reflections
3. ✅ **Reduced repetition loops** (no more "stars in the night sky" patterns)

### Secondary Goals
1. ✅ **Tool engagement** (journal entries, shimmer commands)
2. ✅ **Better validation metrics** (validation bpb improvement)
3. ✅ **Physics concept understanding** in reflections

---

**Status:** Training started with Turing-Open-Reasoning dataset + Prompt Version 1.3

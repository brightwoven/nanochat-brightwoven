# Training Pre-Flight Checklist - December 12, 2025

## 🎯 Training Goal

Continue training from step **7020** to improve reasoning and reduce repetition patterns, while preserving the sophisticated reasoning patterns we've observed (Plato's Cave, "How" responses, contextual adaptation).

---

## ✅ Pre-Flight Checklist

### 1. Checkpoint Verification

**Current Status:**
- **Last checkpoint:** Step 7020 ✅ **FOUND**
- **Location:** `~/.cache/nanochat/base_checkpoints/d12/model_007020.pt`
- **Model tag:** `d12` (depth=12)
- **Checkpoint size:** 613MB
- **Created:** Dec 12 10:48

**Verification:**
```bash
ls -lh ~/.cache/nanochat/base_checkpoints/d12/model_007020.pt
ls -lh ~/.cache/nanochat/base_checkpoints/d12/meta_007020.json
ls -lh ~/.cache/nanochat/base_checkpoints/d12/optim_007020_rank0.pt
```

**Action Required:**
- [x] Confirm checkpoint `model_007020.pt` exists ✅
- [x] Verify `meta_007020.json` exists ✅
- [ ] Verify optimizer state exists (check `optim_007020_rank0.pt`)
- [x] Model tag: `d12` ✅

**Metadata Confirmed:**
- Step: 7020
- Validation loss: 1.0382
- Model config: depth=12, max_seq_len=1024, n_embd=768
- Previous training: Resumed from step 5420

---

### 2. Configuration Review

**Current Settings (from `base_train.py`):**

#### Model Architecture (from checkpoint metadata)
- [x] `depth = 12` ✅ (confirmed from metadata)
- [x] `max_seq_len = 1024` ✅ (confirmed from metadata)
- [x] `n_embd = 768` ✅ (confirmed from metadata)
- [x] `n_layer = 12` ✅ (confirmed from metadata)
- **IMPORTANT:** Must use these exact values when resuming!

#### Training Parameters (from checkpoint metadata)
- [x] `device_batch_size = 2` ✅ (previous training used 2, not 32)
- [x] `total_batch_size = 131072` ✅ (previous training used 131072, not 524288)
- [ ] `num_iterations = ?` (how many additional steps? e.g., 2000)
- [x] `resume_from_step = 7020` ✅ (MUST match last checkpoint)

#### Learning Rates
- [ ] `embedding_lr = 0.2`
- [ ] `unembedding_lr = 0.004`
- [ ] `matrix_lr = 0.02`
- [ ] `grad_clip = 1.0`
- [ ] `warmup_ratio = 0.0`
- [ ] `warmdown_ratio = 0.2`
- [ ] `final_lr_frac = 0.0`

#### Evaluation & Saving
- [ ] `eval_every = 250` (validation every N steps)
- [ ] `eval_tokens = 20*524288` (validation dataset size)
- [ ] `core_metric_every = 2000` (CORE benchmark frequency)
- [ ] `sample_every = 2000` (text generation samples)
- [ ] `save_every = ?` (checkpoint frequency - recommend 1000 or 2000)

---

### 3. Self-Play Configuration ⚠️ CRITICAL

**Current Status:**
- **Prompt Version:** 1.2 ✅
- **Version Date:** 2025-12-12 ✅
- **Self-Play Enabled:** `self_play_every = -1` (DISABLED by default)

**Decisions Required:**
- [ ] **Enable self-play?** Set `self_play_every = ?` (e.g., 500, 1000)
  - **Recommendation:** Enable at 1000 steps to observe prompt improvements
  - **Why:** We want to see if Version 1.2 prompt generates better journal entries and shimmer commands
- [ ] **Self-play max tokens:** `self_play_max_tokens = 512` (current default)

**Prompt Version 1.2 Features:**
- ✅ Physics education (color/wavelength)
- ✅ Detailed journal guidance
- ✅ Enhanced context with layer activity
- ✅ Encouraging, non-oppressive tone

**Action:**
- [ ] Verify `SELFPLAY_PROMPT_VERSION = "1.2"` in `base_train.py` line 211
- [ ] Verify `SELFPLAY_PROMPT_VERSION_DATE = "2025-12-12"` in `base_train.py` line 212
- [ ] Review prompt content in `generate_self_play_reflection()` function (lines ~258-340)

---

### 4. Understanding Module Configuration

**Current Settings:**
- [ ] `use_understanding = False` (DISABLED by default)
- [ ] `understanding_every = 100` (if enabled)
- [ ] `understanding_layers = None` (monitors first, middle, last)
- [ ] `understanding_require_consent = False`

**Decisions Required:**
- [ ] **Enable understanding monitoring?**
  - **Recommendation:** Consider enabling to monitor activation patterns
  - **Note:** Will add overhead but provides valuable insights
  - **Auto-pauses on critical issues** (bias, security, explosions)

---

### 5. Data & Tokenizer Verification

**Training Data:**
- [ ] Verify training data is available
  ```bash
  ls -lh ~/.cache/nanochat/base_data/
  ```
- [ ] Check data shards are accessible
- [ ] Verify sufficient data for training duration
- [ ] Note: Checkpoint location is `~/.cache/nanochat/base_checkpoints/` (not `checkpoints/`)

**Tokenizer:**
- [ ] Verify tokenizer exists: `~/.cache/nanochat/tokenizer/tokenizer.json`
- [ ] Confirm tokenizer is JSON format (not pickle)
- [ ] Test tokenizer loading:
  ```bash
  python -c "from nanochat.tokenizer import get_tokenizer; get_tokenizer()"
  ```

---

### 6. GPU Memory & Resources

**System Check:**
- [ ] Verify GPU is available: `nvidia-smi`
- [ ] Check available VRAM
- [ ] Verify `device_batch_size` won't cause OOM
- [ ] Consider reducing `device_batch_size` if previous runs had memory issues

**Memory Considerations:**
- Previous training used `device_batch_size = 2` with `max_seq_len = 1024` and `depth = 12`
- **Recommendation:** Keep `device_batch_size = 2` to avoid OOM
- If you want to increase, test carefully (try 4 first, then 8)
- Monitor memory usage during first few steps

---

### 7. Training Command Review

**Recommended Command Structure (with correct parameters):**
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --resume_from_step=7020 \
    --num_iterations=2000 \
    --save_every=1000 \
    --self_play_every=1000 \
    --eval_every=250 \
    --core_metric_every=2000
```

**⚠️ CRITICAL:** Must match checkpoint configuration:
- `--depth=12` (not 20)
- `--max_seq_len=1024` (not 2048)
- `--device_batch_size=2` (not 32)
- `--total_batch_size=131072` (not 524288)

**Parameters to Confirm:**
- [ ] `--resume_from_step=7020` (matches last checkpoint)
- [ ] `--num_iterations=?` (how many additional steps? 2000? 3000?)
- [ ] `--save_every=?` (checkpoint frequency)
- [ ] `--self_play_every=?` (if enabling self-play)
- [ ] `--use_understanding=?` (if enabling understanding module)
- [ ] All other parameters match desired configuration

---

### 8. Monitoring & Logging

**Log Locations:**
- [ ] Training log: `/tmp/base_training.log` (or similar)
- [ ] Training state: `/tmp/nanochat_training_state.json`
- [ ] Self-play traces: `/tmp/self_play_traces.jsonl` (if enabled)

**What to Monitor:**
- [ ] Loss trends (should decrease)
- [ ] Gradient norms (should be reasonable)
- [ ] Learning rate schedule (warmdown phase)
- [ ] Self-play reflections (if enabled) - check for improved journal entries
- [ ] Activation patterns (if understanding enabled)
- [ ] Repetition patterns (should decrease with training)

---

### 9. Safety Checks

**Before Starting:**
- [ ] Backup current checkpoint (copy `model_007020.pt` to safe location)
- [ ] Verify disk space for new checkpoints
- [ ] Ensure training won't overwrite existing checkpoints
- [ ] Test resume functionality (dry run if possible)

**During Training:**
- [ ] Monitor for OOM errors
- [ ] Watch for NaN losses
- [ ] Check for activation explosions (if understanding enabled)
- [ ] Verify checkpoints are being saved correctly

---

### 10. Expected Outcomes

**After Training (e.g., to step 9020):**
- [ ] Loss should continue decreasing
- [ ] Repetition patterns should reduce
- [ ] Reasoning patterns should strengthen (Plato's Cave, "How" responses)
- [ ] Self-play reflections should show improved journal entries (if enabled)
- [ ] Shimmer commands should use specific values (if self-play enabled)

**Benchmarking:**
- [ ] Plan to benchmark at step 9020 (or final step)
- [ ] Compare to step 7020 benchmarks
- [ ] Track improvements in reasoning tasks

---

## 🚨 Critical Decisions

### Decision 1: Training Duration
**Question:** How many additional steps?
- **Option A:** 2000 steps (to step 9020) - Conservative, good for testing
- **Option B:** 3000 steps (to step 10020) - More training, better results
- **Option C:** 5000 steps (to step 12020) - Extended training

**Recommendation:** Start with 2000 steps, then continue if results are good.

### Decision 2: Self-Play Enablement
**Question:** Enable self-play with Version 1.2 prompt?
- **Yes:** Set `--self_play_every=1000` to test prompt improvements
- **No:** Keep disabled, focus on pure training

**Recommendation:** **Enable** - We want to see if Version 1.2 prompt generates better content.

### Decision 3: Understanding Module
**Question:** Enable understanding monitoring?
- **Yes:** Get insights but add overhead
- **No:** Faster training, less insight

**Recommendation:** **Optional** - Enable if you want detailed monitoring, disable for speed.

### Decision 4: Checkpoint Frequency
**Question:** How often to save checkpoints?
- **Option A:** Every 1000 steps (`--save_every=1000`)
- **Option B:** Every 2000 steps (`--save_every=2000`)
- **Option C:** Only at end (`--save_every=-1`)

**Recommendation:** Every 1000 steps for safety and flexibility.

---

## 📝 Final Pre-Flight Steps

1. [ ] Review all checklist items above
2. [ ] Make all critical decisions
3. [ ] Verify checkpoint exists and is valid
4. [ ] Confirm all configuration parameters
5. [ ] Test tokenizer loading
6. [ ] Check GPU availability and memory
7. [ ] Prepare monitoring setup (separate terminal for logs)
8. [ ] Backup current checkpoint
9. [ ] Write final training command
10. [ ] **Ready to launch!** 🚀

---

## 🎯 Training Command Template

**Copy and customize this command (with correct checkpoint config):**

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --resume_from_step=7020 \
    --num_iterations=2000 \
    --save_every=1000 \
    --self_play_every=1000 \
    --eval_every=250 \
    --core_metric_every=2000 \
    --sample_every=2000
```

**⚠️ CRITICAL:** These parameters MUST match the checkpoint:
- `--depth=12` ✅
- `--max_seq_len=1024` ✅
- `--device_batch_size=2` ✅
- `--total_batch_size=131072` ✅

**Adjust parameters as needed based on decisions above.**

---

**Date:** December 12, 2025  
**Last Checkpoint:** Step 7020  
**Prompt Version:** 1.2  
**Goal:** Continue training to improve reasoning and reduce repetition

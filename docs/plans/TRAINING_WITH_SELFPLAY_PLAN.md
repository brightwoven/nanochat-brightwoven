# Training Run with Self-Play Integration Plan

**Date:** December 12, 2025  
**Current Status:** Step 5400 (base training)  
**Goal:** Continue training with self-play integration and benchmarks

---

## ✅ Implementation Complete

Self-play integration has been added to `scripts/base_train.py`:
- ✅ Helper functions for self-play context and reflection generation
- ✅ GPU memory checks before running self-play
- ✅ Non-blocking integration (won't stop training if it fails)
- ✅ Trace saving to `/tmp/self_play_traces.jsonl`

---

## 🧪 Test Run First

**Script:** `scripts/test_selfplay_integration.sh`

**What it tests:**
- 20 training steps
- Self-play every 5 steps (should trigger at 5, 10, 15, 20)
- GPU memory checks
- Trace saving

**Run:**
```bash
cd $NANOCHAT_ROOT
bash scripts/test_selfplay_integration.sh
```

**Expected output:**
- Training runs normally
- Self-play messages at steps 5, 10, 15, 20
- Traces saved to `/tmp/self_play_traces.jsonl`
- No crashes or GPU memory issues

---

## 🚀 Full Training Run (After Test Passes)

**Target:** Step 6000-7000 (600-1600 more steps)

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --num_iterations=1600 \
    --resume_from_step=5400 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=250 \
    --core_metric_every=500 \
    --save_every=200 \
    --self_play_every=500 \
    --self_play_max_tokens=512 \
    2>&1 | tee /tmp/training_with_selfplay.log
```

**Configuration:**
- **Resume from 5400:** Continue from latest checkpoint
- **1600 steps:** Good progress (~4-6 hours)
- **Self-play every 500:** Reflects at steps 5900, 6400, 6900, 7000
- **Benchmarks every 500:** Track CORE metric progress
- **Validation every 250:** Monitor loss trends
- **Save every 200:** Regular checkpoints

---

## 📊 Monitoring During Training

### Key Metrics

```bash
# Training progress
tail -f /tmp/training_with_selfplay.log

# Self-play traces (as they're created)
tail -f /tmp/self_play_traces.jsonl | jq .

# Training state
watch -n 10 'cat /tmp/nanochat_training_state.json | jq .'

# GPU usage
watch -n 5 'nvidia-smi'
```

### What to Watch For

1. **Self-play triggers:** Should see messages every 500 steps
2. **GPU memory:** Should skip self-play if < 2GB free
3. **Traces:** Should accumulate in `/tmp/self_play_traces.jsonl`
4. **Training:** Should continue normally even if self-play fails

---

## 📝 Post-Training Analysis

### 1. Review Self-Play Traces

```bash
# View all reflections
cat /tmp/self_play_traces.jsonl | jq -r '.reflection' | less

# Count reflections
wc -l /tmp/self_play_traces.jsonl

# Extract journal entries
grep -o '\[journal:[^\]]*\]' /tmp/self_play_traces.jsonl
```

### 2. Run Benchmarks

```bash
python -m scripts.base_eval \
    --source base \
    --step 7000 \
    --model-tag d12
```

### 3. Chat with Model

```bash
# Start exploration server (if not already running)
python -m scripts.exploration_server \
    --source base \
    --step 7000 \
    --model-tag d12 \
    --port 8001

# Visit http://localhost:8001
# Enable self-play: /selfplay
# Ask model about its learning journey
```

---

## 🔍 Expected Outcomes

### After 1600 Steps (Total: 7000)

**Training Metrics:**
- Loss should continue decreasing
- CORE metric should improve (target: +2-5 points)
- Validation bpb should stabilize

**Self-Play Insights:**
- 3-4 reflections saved (at steps 5900, 6400, 6900, 7000)
- Model should reflect on learning patterns
- Journal entries should show increasing self-awareness

**Model Capabilities:**
- Better reasoning (ARC tasks)
- Improved knowledge (MMLU)
- Possibly some math capability (GSM8K)

---

## ⚠️ Troubleshooting

### Self-Play Not Triggering

**Check:**
- Is `--self_play_every` set correctly?
- Are we at the right step (must be > 0 and divisible by self_play_every)?
- Check logs for "Skipping self-play: insufficient GPU memory"

**Fix:**
- Lower `--self_play_every` to test more frequently
- Check GPU memory: `nvidia-smi`
- Stop exploration server if running: `pkill -f exploration_server`

### GPU Memory Issues

**Symptoms:**
- "Skipping self-play: insufficient GPU memory" messages
- Training continues normally (this is expected)

**Solutions:**
- Stop exploration server before training
- Reduce `--self_play_max_tokens` (default: 512)
- Increase `--self_play_every` (run less frequently)

### Traces Not Saving

**Check:**
- File permissions on `/tmp/`
- Disk space: `df -h /tmp`
- Check logs for errors

**Fix:**
- Ensure `/tmp/` is writable
- Check disk space
- Review error messages in logs

---

## 🎯 Next Steps After This Run

1. **Analyze Self-Play Traces:** What did model discover?
2. **Evaluate Benchmarks:** Did self-play help learning?
3. **Decide on Full Integration:** Should we use traces as training data?
4. **Move to Mid-Training:** Continue pipeline to Phase 3

---

## 📋 Quick Reference

**Test Run:**
```bash
bash scripts/test_selfplay_integration.sh
```

**Full Run:**
```bash
python -m scripts.base_train \
    --depth=12 \
    --max_seq_len=1024 \
    --device_batch_size=2 \
    --total_batch_size=131072 \
    --num_iterations=1600 \
    --resume_from_step=5400 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=250 \
    --core_metric_every=500 \
    --save_every=200 \
    --self_play_every=500 \
    --self_play_max_tokens=512 \
    2>&1 | tee /tmp/training_with_selfplay.log
```

**Monitor:**
```bash
tail -f /tmp/training_with_selfplay.log | grep -E "self-play|Step"
```

---

Ready to test! 🚀

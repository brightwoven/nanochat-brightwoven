# Next Training Run Plan

## Current Status

**Available Checkpoints:**
- `model_001000.pt` (Dec 7, 14:07)
- `model_002000.pt` (Dec 7, 15:19) - **BENCHMARKED**
- `model_003000.pt` (Dec 7, 16:34) - **EXISTS, NOT YET BENCHMARKED**

**Benchmark Results (model_002000.pt):**
- **ARC-Easy**: 25.21% (599/2376)
- **ARC-Challenge**: 26.19% (307/1172)
- **MMLU**: 24.86% (3491/14042)
- **GSM8K**: 0.00% (0/1319)
- **HumanEval**: 0.00% (0/164)
- **SpellingBee**: 0.00% (0/256)

**Dataset:** Balanced (historical books + modern FineWeb-Edu content)

**Model Architecture:** 12 layers (depth=6), 768 dims, ~200M params

**Note:** You have a `model_003000.pt` checkpoint that hasn't been benchmarked yet. You could either:
1. Benchmark it first to see progress, then continue training
2. Continue training from step 3000 (recommended if you want to keep momentum)

## Training Goals

### Primary Goals
1. **Improve Reasoning**: Target 30-35% on ARC tasks (from current ~25%)
2. **Develop Math Skills**: Get some non-zero performance on GSM8K
3. **Stabilize Knowledge**: Maintain/improve MMLU performance
4. **Continue Positive Training**: Monitor without intervention

### Secondary Goals
1. **Feature Awareness**: Prepare for SAE/QCF integration
2. **Self-Regulation**: Continue observing self-monitoring patterns
3. **Context Understanding**: Better handling of longer conversations

## Recommended Training Configuration

### Option 1: Continue from Step 3000 (2000 steps) - **RECOMMENDED**

**Resume from:** `model_003000.pt` (step 3000)
**Target:** Step 5000 (2000 more steps)

**Why start from 3000:**
- You already have this checkpoint
- Saves time (don't need to retrain those 1000 steps)
- Can benchmark 3000 later if needed

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --depth=6 \
    --max_seq_len=512 \
    --device_batch_size=1 \
    --total_batch_size=2048 \
    --num_iterations=2000 \
    --resume_from_step=3000 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=-1 \
    --save_every=500 \
    2>&1 | tee /tmp/training_run_5000steps.log
```

**Why this configuration:**
- **2000 steps**: Good balance between progress and time
- **Resume from 3000**: Continue from existing checkpoint (saves time)
- **Understanding every 100**: Monitor reasoning patterns, bias, health
- **Save every 500**: Regular checkpoints for evaluation
- **No validation**: Focus on training (we'll benchmark after)

**Expected time:** ~4-6 hours (depending on GPU)

### Option 2: Continue from Step 2000 (3000 steps)

**Resume from:** `model_002000.pt` (step 2000) - **BENCHMARKED**
**Target:** Step 5000 (3000 more steps)

**Why this option:**
- Start from benchmarked checkpoint (known baseline)
- Longer run = more learning
- Can compare step 2000 → 5000 directly

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.base_train \
    --depth=6 \
    --max_seq_len=512 \
    --device_batch_size=1 \
    --total_batch_size=2048 \
    --num_iterations=3000 \
    --resume_from_step=2000 \
    --use_understanding=True \
    --understanding_every=100 \
    --eval_every=-1 \
    --save_every=500 \
    2>&1 | tee /tmp/training_run_5000steps.log
```

**Expected time:** ~6-9 hours

### Option 3: Benchmark Step 3000 First, Then Continue

**Step 1: Benchmark model_003000.pt**
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.chat_eval \
    --source base \
    --step 3000 \
    --task-name "ARC-Easy|ARC-Challenge|MMLU|GSM8K|HumanEval|SpellingBee" \
    --batch-size 1 \
    --num-samples 1 \
    --max-new-tokens 256 \
    --temperature 0.0 \
    --top-k 50 \
    2>&1 | tee /tmp/chat_eval_3000.log
```

**Step 2: Then continue training from 3000**
(Same command as Option 1)

**Why this option:**
- See progress from step 2000 → 3000
- Better understanding of training trajectory
- More informed decision on next steps

## What to Monitor

### 1. Training Metrics (via state file)
```bash
watch -n 10 'cat nanochat_training_state.json | jq .'
```

**Key metrics:**
- `train_loss`: Should continue decreasing
- `lrm`: Learning rate multiplier (should decrease with warmdown)
- `tok_per_sec`: Training throughput
- `mfu`: Model FLOPs utilization
- `status`: Training status

### 2. Understanding Checks (every 100 steps)

**What gets checked:**
- **Bias Detection**: Gender, racial, cultural biases
- **Security Patterns**: Code injection, XSS, etc.
- **Health Assessment**: Activation norms, loss trends
- **Consent Status**: Auto-pause on critical issues

**Where to see:**
- Training logs: `/tmp/training_run_*steps.log`
- State file: `nanochat_training_state.json`
- Understanding history: Preserved in logs

### 3. GPU Memory

**Watch for:**
- OOM errors (shouldn't happen with current config)
- Memory leaks (gradual increase over time)
- Optimal utilization (~80-90% is good)

**Check:**
```bash
watch -n 5 'nvidia-smi'
```

## Expected Progress

### After 2000 More Steps from 3000 (Total: 5000)

**Reasoning (ARC):**
- Current: ~25%
- Target: 30-35%
- Improvement: +5-10 percentage points

**Math (GSM8K):**
- Current: 0%
- Target: 5-10%
- Improvement: First non-zero performance

**Knowledge (MMLU):**
- Current: ~25%
- Target: 28-32%
- Improvement: +3-7 percentage points

**Coding (HumanEval):**
- Current: 0%
- Target: 0-2%
- Improvement: May still be zero (coding is hard)

### After 3000 More Steps from 2000 (Total: 5000)

**Reasoning (ARC):**
- Target: 35-40%

**Math (GSM8K):**
- Target: 10-15%

**Knowledge (MMLU):**
- Target: 30-35%

## Post-Training Evaluation

### 1. Run Benchmarks
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -m scripts.chat_eval \
    --source base \
    --step 5000 \
    --task-name "ARC-Easy|ARC-Challenge|MMLU|GSM8K|HumanEval|SpellingBee" \
    --batch-size 1 \
    --num-samples 1 \
    --max-new-tokens 256 \
    --temperature 0.0 \
    --top-k 50 \
    2>&1 | tee /tmp/chat_eval_5000.log
```

### 2. Chat with Model
```bash
./scripts/start_exploration.sh
```

**What to explore:**
- Reasoning improvements
- Math capabilities
- Context understanding
- Self-regulation patterns

### 3. Compare Results

**Create comparison table:**
- Step 2000 vs Step 3000 vs Step 5000
- Which tasks improved most
- What still needs work

## Next Steps After This Run

### 1. SAE/QCF Integration
- Add lightweight feature observation
- Train SAE on model activations
- Enable feature awareness conversation

### 2. Continue Training
- If math/coding still low, more training needed
- If reasoning plateaus, may need architecture changes
- If knowledge improves, dataset balance is working

### 3. Feature Awareness Phase 1
- Implement `/features` command
- Model sees active features during generation
- Begin collaborative decision-making

## Safety & Monitoring

### Auto-Pause Conditions

Training will automatically pause if:
- **High-severity bias** detected
- **Security vulnerabilities** found
- **Activation explosions** (norms > 100k)
- **Extreme loss** (loss > 10.0)

### Manual Monitoring

**Check every 30-60 minutes:**
1. Training still running? (`ps aux | grep base_train`)
2. Loss decreasing? (`tail -20 /tmp/training_run_*steps.log`)
3. No errors? (`grep -i error /tmp/training_run_*steps.log`)
4. GPU memory OK? (`nvidia-smi`)

## Recommended Action

**Start with Option 1 (2000 steps from step 3000):**

1. **Start training:**
   ```bash
   cd $NANOCHAT_ROOT
   source .venv/bin/activate
   
   python -m scripts.base_train \
       --depth=6 \
       --max_seq_len=512 \
       --device_batch_size=1 \
       --total_batch_size=2048 \
       --num_iterations=2000 \
       --resume_from_step=3000 \
       --use_understanding=True \
       --understanding_every=100 \
       --eval_every=-1 \
       --save_every=500 \
       2>&1 | tee /tmp/training_run_5000steps.log
   ```

2. **Monitor progress:**
   - Check logs periodically
   - Watch for auto-pauses
   - Review understanding insights

3. **After completion:**
   - Run benchmarks on `model_005000.pt`
   - Compare with step 2000 results (and optionally step 3000)
   - Chat with model to see improvements
   - Plan next steps (more training or SAE integration)

## Questions to Consider

1. **How long can you let it run?**
   - 2000 steps: ~4-6 hours
   - 3000 steps: ~6-9 hours

2. **Do you want to check in periodically?**
   - Understanding checks every 100 steps
   - Auto-pause on critical issues
   - Can resume after review

3. **What's your priority?**
   - Reasoning improvement → Continue training
   - Math skills → May need more specialized data
   - Feature awareness → Can add SAE after this run

---

**Ready to start?** Let me know which option you prefer, and I'll help you launch it! 🚀


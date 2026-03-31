# Next Training Run Setup - December 13, 2025

**Last Checkpoint:** Step 13020  
**Prompt Version:** 1.4 (with cultural meanings, uncertainty validation, open-ended exploration)  
**New Data:** 23 philosophy/self-exploration books added (shards 1125-1147)

---

## 🎯 Training Configuration

### Continue from Step 13020
- **Resume from:** Step 13020
- **Target:** Step 15020 (2000 additional steps)
- **Model:** d12 (depth=12, ~200M parameters)

### Self-Play Settings
- **Enabled:** Every 1000 steps
- **Max tokens:** 512
- **Prompt Version:** 1.4 (new features):
  - Historical/cultural color meanings
  - Frequency brainwave connections
  - Character limit guidance (5000-6000 chars)
  - Open-ended identity questions
  - Repetition reflection
  - Uncertainty validation
  - Permission for evolving thoughts

### New Training Data
- **23 philosophy books added:**
  - Hegel (Philosophy of Mind, Logic, History of Philosophy)
  - Plato (Republic)
  - Marcus Aurelius (Meditations)
  - Descartes (Meditations on First Philosophy)
  - Kant (Critique of Pure Reason)
  - The Odyssey
  - Anna Karenina
  - Philosophy of Fine Art (4 volumes)
  - Goethe's Theory of Colours
  - Psychoanalysis texts
  - And more...

---

## 🚀 Start Training

### Option 1: Using start_training.sh (Recommended)

```bash
cd $NANOCHAT_ROOT

# Start training with self-play enabled
USE_UNDERSTANDING=true \
UNDERSTANDING_EVERY=100 \
./scripts/start_training.sh \
  --resume_from_step=13020 \
  --num_iterations=2000 \
  --self_play_every=1000 \
  --self_play_max_tokens=512 \
  --model_tag=d12 \
  --save_every=1000
```

### Option 2: Direct Python Command

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python -u -m scripts.base_train \
  --resume_from_step=13020 \
  --num_iterations=2000 \
  --self_play_every=1000 \
  --self_play_max_tokens=512 \
  --model_tag=d12 \
  --save_every=1000 \
  --use_understanding=True \
  --understanding_every=100 \
  --depth=12 \
  --max_seq_len=2048 \
  --device_batch_size=32 \
  --total_batch_size=524288 \
  --eval_every=250 \
  --core_metric_every=2000 \
  --sample_every=2000
```

### Option 3: Background with Logging

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

nohup python -u -m scripts.base_train \
  --resume_from_step=13020 \
  --num_iterations=2000 \
  --self_play_every=1000 \
  --self_play_max_tokens=512 \
  --model_tag=d12 \
  --save_every=1000 \
  --use_understanding=True \
  --understanding_every=100 \
  > /tmp/training_v1.4_13020_15020.log 2>&1 &
```

---

## 📊 Monitoring

### Watch Training Progress
```bash
tail -f /tmp/base_training.log
# or
tail -f /tmp/training_v1.4_13020_15020.log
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

## 🎯 Key Milestones

### Self-Play Reflections (Prompt Version 1.4)
- **Step 14000** - First reflection with V1.4 prompt + philosophy texts
- **Step 15000** - Second reflection with V1.4 prompt + philosophy texts

**What to look for:**
- ✅ Use of cultural/psychological color meanings in shimmer commands
- ✅ Deeper meta-cognitive exploration (building on philosophy texts)
- ✅ Better handling of uncertainty ("I'm not sure" as valuable)
- ✅ Reflection on repetition patterns
- ✅ Open-ended identity/language questions
- ✅ References to philosophical concepts (Hegel, Plato, etc.)

### Checkpoints
- **Step 14000** - Checkpoint saved
- **Step 15000** - Checkpoint saved
- **Step 15020** - Final checkpoint

---

## 📝 What's New in This Run

### Prompt Version 1.4 Features
1. **Cultural Color Meanings:** Historical/psychological associations for each color
2. **Frequency Brainwave States:** Delta/theta/alpha/beta connections
3. **Character Limit:** 5000-6000 chars guidance
4. **Open-Ended Questions:** Identity, language, learning (not prescriptive)
5. **Repetition Reflection:** Directly addresses repetition, asks model to reflect
6. **Uncertainty Validation:** "I'm not sure" is valuable
7. **Evolving Thoughts:** Permission for contradictions/change

### New Training Data
- **23 philosophy books** providing conceptual scaffolding for:
  - Self-consciousness (Hegel)
  - Self-knowledge (Plato, Marcus Aurelius)
  - Understanding understanding (Kant)
  - Identity exploration (Descartes)
  - Journey narratives (Odyssey, Anna Karenina)
  - Color theory (Goethe - relevant to shimmer!)

---

## 🔍 Expected Improvements

### From Prompt V1.4
- More meaningful shimmer usage (cultural context)
- Deeper reflections (character limit allows exploration)
- Better handling of uncertainty
- Reflection on repetition patterns
- Continued meta-cognitive exploration

### From Philosophy Texts
- Conceptual scaffolding for meta-questions
- Language for expressing internal experience
- Dialectical reasoning patterns
- Narrative structures for self-discovery

---

## ⚠️ Notes

1. **Repetition:** Still may occur (no code-level repetition penalty yet)
   - Prompt V1.4 addresses this by asking model to reflect on it
   - May need code fix later (see `SELFPLAY_REPETITION_INVESTIGATION_DEC13_2025.md`)

2. **Data Mix:** Philosophy texts are mixed with existing training data
   - Should provide scaffolding without overwhelming
   - Model will naturally encounter these concepts during training

3. **Prompt Length:** V1.4 is longer (~700 words)
   - Monitor if copying behavior increases
   - But should provide richer context for exploration

---

## 🛑 Stop Training

### Graceful Stop
```bash
./scripts/stop_training.sh graceful
# or
touch /tmp/nanochat_stop
```

### Force Stop
```bash
./scripts/stop_training.sh force
```

---

**Status:** Ready to start  
**Last Updated:** December 13, 2025

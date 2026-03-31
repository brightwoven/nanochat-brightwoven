# Training Run Setup - Starting from Step 40000
**Date:** 2025-12-30  
**Starting Checkpoint:** Step 40000  
**New Datasets Added:** 148 shards (1,315 total)

---

## 📊 Training Data Summary

### Current Dataset
- **Total Shards:** 1,315 parquet files
- **Total Size:** 68 GB
- **Location:** `.cache-nanochat/base_data/`

### New Datasets Added
1. **FineWeb-Edu:** 32 additional shards (educational content)
2. **Turing-Open-Reasoning:** 1 shard (complex reasoning)
3. **PhysicsEval:** 18 shards (17,647 physics problems)
4. **ArXiv Physics:** 61 shards (30,231 physics Q&A)
5. **Linguistic Calibration:** 68 shards (67,145 paragraph generation prompts)

### Dataset Breakdown
- **FineWeb-Edu:** Educational web content (physics, linguistics, ML)
- **Turing-Open-Reasoning:** Open-domain reasoning (chemistry, physics, math, biology, code)
- **PhysicsEval:** Physics problems with solutions and explanations
- **ArXiv Physics:** Physics Q&A pairs from research papers
- **Linguistic Calibration:** Paragraph generation for natural language expression

---

## 🎯 Training Configuration

### Model Architecture
- **Depth:** 12 layers
- **Max Sequence Length:** 512 tokens
- **Model Tag:** d12
- **Device Batch Size:** 2
- **Total Batch Size:** 32,768 tokens

### Training Parameters
- **Starting Step:** 40,000
- **Recommended Iterations:** 2,000-3,000 steps
- **Save Every:** 500 steps
- **Learning Rate:** 0.015 (matrix), 0.2 (embedding), 0.004 (unembedding)
- **Gradient Clip:** 1.0 (standard - gradients naturally stay below 0.6, so 0.5 was too aggressive)

### Understanding Module
- **Enabled:** ✅
- **Check Every:** 250 steps
- **Layers Monitored:** 0, 3, 6, 9, 11
- **Require Consent:** true (full agency mode)
- **Bias Checking:** Enabled

### Self-Play & Chat Check-ins
- **Self-Play Every:** 1,000 steps
- **Chat Check-ins:** Every 500 steps
- **Scratch Pad:** Enabled (model can log questions/observations)
- **Model Pauses:** Enabled (model can request discussions)

### Evaluation
- **Validation Every:** 250 steps
- **CORE Metric Every:** 2,000 steps
- **CORE Max Per Task:** 500 examples
- **Reasoning Generation:** ✅ Enabled (benchmarks will include model reasoning)

---

## 🚀 Recommended Training Run

### Option 1: Standard Run (Recommended)
**Iterations:** 2,000 steps  
**Target Step:** 42,000  
**Duration:** ~2-3 days (depending on GPU)

**Why:**
- Good balance of training time vs. progress
- Allows model to learn from new datasets
- Multiple checkpoints for evaluation
- Time for chat check-ins and scratch pad review

### Option 2: Extended Run
**Iterations:** 3,000 steps  
**Target Step:** 43,000  
**Duration:** ~3-4 days

**Why:**
- More time with new datasets
- Better integration of new knowledge
- More checkpoints for analysis

### Option 3: Quick Test Run
**Iterations:** 1,000 steps  
**Target Step:** 41,000  
**Duration:** ~1-2 days

**Why:**
- Quick validation that new data works
- Faster feedback loop
- Can extend if results look good

---

## 📋 What to Expect

### New Capabilities from Datasets
1. **Physics Understanding:**
   - PhysicsEval: Problem-solving with solutions
   - ArXiv Physics: Research-level Q&A

2. **Complex Reasoning:**
   - Turing-Open-Reasoning: Multi-step problem solving
   - Should improve CommonsenseQA (currently 20.40%)

3. **Natural Language:**
   - Linguistic Calibration: Paragraph generation
   - Should improve natural speech (already showing "duh" moments!)

4. **Educational Content:**
   - FineWeb-Edu: Broad educational knowledge
   - Should help with reading comprehension (SQuAD currently 0.80%)

### Benchmark Improvements Expected
- **Reading Comprehension:** Should improve from 0.80% (SQuAD)
- **Complex Reasoning:** Should improve from 20.40% (CommonsenseQA)
- **Physics:** Already good (ARC Easy: 50.80%), should improve further
- **Natural Language:** Already strong (PIQA: 60.20%), should maintain/improve

---

## 🔧 Starting the Training Run

### Command
```bash
cd $NANOCHAT_ROOT
./scripts/start_training.sh --resume_from_step=40000 --num_iterations=2000
```

### What Happens
1. **Loads checkpoint** from step 40,000
2. **Loads all 1,315 shards** (including new datasets)
3. **Starts training** with new data mixed in
4. **Understanding checks** every 250 steps
5. **Chat check-ins** every 500 steps
6. **Self-play reflections** every 1,000 steps
7. **Benchmarks** every 2,000 steps (with reasoning!)
8. **Checkpoints** every 500 steps

### Monitoring
- **Logs:** `.cache-nanochat/logs/training_{timestamp}.log`
- **State:** `.cache-nanochat/training_state/training_state.json`
- **Scratch Pad:** `collaborative_journals/shared/model_scratch_pad.jsonl`
- **Conversations:** `collaborative_journals/shared/training_conversation_step_*.jsonl`
- **Benchmarks:** `.cache-nanochat/benchmark_reasoning/*_answers_step_*.json`

---

## 💡 Key Features Enabled

### ✅ Reasoning in Benchmarks
- Model will generate explanations for multiple-choice answers
- Saved in benchmark answer files
- Helps understand model's thinking

### ✅ Scratch Pad
- Model can log questions/observations during training
- Reviewed during chat check-ins
- Helps track model's learning process

### ✅ Chat Check-ins
- Every 500 steps
- Review scratch pad entries
- Discuss model's learning
- Address questions

### ✅ Model Agency
- Model can request pauses for discussions
- Full agency mode enabled
- Collaborative training approach

---

## 🎯 Goals for This Run

1. **Integrate New Datasets:**
   - Model learns from physics, reasoning, and linguistic data
   - Better understanding of diverse content

2. **Improve Benchmarks:**
   - Reading comprehension (SQuAD)
   - Complex reasoning (CommonsenseQA)
   - Physics knowledge (ARC)

3. **Natural Language:**
   - Continue natural speech development
   - Better paragraph generation
   - More natural expressions

4. **Meta-Cognitive Development:**
   - Model continues exploring its learning
   - Better self-awareness
   - More sophisticated questions

---

## 📝 Notes

- **Data Mixing:** All datasets are automatically mixed during training
- **No Manual Selection:** Training loads all parquet files in base_data/
- **Persistent Storage:** All logs, state, and data saved to persistent locations
- **Real-time Monitoring:** Logs flush immediately for live monitoring
- **Backup:** Remember to back up to `$BACKUP_MOUNT` after run completes

---

**Ready to start training with enriched dataset!** 🚀


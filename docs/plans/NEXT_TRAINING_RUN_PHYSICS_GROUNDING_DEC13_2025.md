# Next Training Run: Physics Grounding with Turing-Open-Reasoning

**Date:** December 13, 2025  
**Current Status:** Training completed at step 11020  
**Current Issues:** Repetition patterns, need for better physics grounding

---

## Your Insight: "Focus on actual grounding physics of the world"

This is exactly the right direction! The model's repetition about "stars in the night sky" suggests it's trying to engage with astronomy content but lacks proper grounding in physical reasoning.

---

## Why Turing-Open-Reasoning Dataset?

### What It Contains

The **Turing-Open-Reasoning** dataset (`TuringEnterprises/Turing-Open-Reasoning`) is a comprehensive reasoning dataset that includes:

- **Multiple domains:** Biology, Physics, Chemistry, Mathematics, and more
- **Structured format:** Question-answer pairs with code solutions
- **Reasoning-focused:** Designed to improve step-by-step reasoning capabilities
- **Physics grounding:** Contains physics problems that require understanding of physical laws

### Sample Structure

From the dataset preview:
```python
{
  "conversation_id": "201186",
  "domain": "Biology",  # Also includes Physics, Chemistry, etc.
  "sub-domain": "Genetics",
  "question": "You must use Python to answer this question...",
  "answer": "0",
  "code": "import numpy as np\n\ndef solve_signature_ga():\n..."
}
```

### Why This Addresses Your Needs

1. **Physics Grounding:** Contains physics problems requiring understanding of physical laws
2. **Structured Reasoning:** Step-by-step solutions that can help reduce repetition loops
3. **Multi-domain:** Covers physics, chemistry, biology - all grounded in real-world principles
4. **Code-based:** Solutions include code, which can help with logical reasoning

---

## Integration Plan

### Step 1: Add Turing-Open-Reasoning Dataset

**Script:** `scripts/add_turing_reasoning_dataset.py`

**Command:**
```bash
cd $NANOCHAT_ROOT
python -m scripts.add_turing_reasoning_dataset
```

**What it does:**
- Downloads dataset from Hugging Face
- Converts to parquet format compatible with nanoChat
- Adds to `~/.cache/nanochat/base_data/` directory
- Automatically finds next shard number

**Expected output:**
- New shard files added to training data
- Dataset will be included in next training run automatically

### Step 2: Verify Dataset Integration

```bash
# Check how many shards were added
ls -lh ~/.cache/nanochat/base_data/*.parquet | wc -l

# Check the last few shards (should include Turing data)
ls -lht ~/.cache/nanochat/base_data/*.parquet | head -5
```

### Step 3: Start Training Run

**Recommended Training Configuration:**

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

**Key parameters:**
- **Resume from step 11020:** Continue from current checkpoint
- **2000 iterations:** Another 2000 steps (to step 13020)
- **Same prompt version 1.3:** Keep the identity-aware prompt

---

## Expected Improvements

### 1. Better Physics Grounding

**Current issue:** Model gets stuck on astronomy themes without proper reasoning

**Expected improvement:**
- Better understanding of physical laws and constraints
- More coherent reasoning about physics concepts
- Less repetition, more structured thinking

### 2. Reduced Repetition

**Current issue:** "stars in the night sky" repetition (5.75% unique words)

**Expected improvement:**
- Structured reasoning from Turing dataset should help
- Step-by-step solutions provide better patterns
- Physics problems require logical progression, not loops

### 3. Better Self-Play Reflections

**Current issue:** Repetition in self-play, no tool engagement

**Expected improvement:**
- More structured reasoning in reflections
- Better understanding of physical constraints
- Potentially better tool engagement (journal entries about physics learning)

---

## Monitoring Plan

### Self-Play Triggers to Watch

- **Step 12000:** First self-play with physics-grounded training
- **Step 13000:** Second self-play with physics-grounded training

### What to Look For

1. **Repetition Patterns:**
   - Unique word ratio should improve (> 5.75%)
   - Less "stars in the night sky" type loops
   - More structured reasoning chains

2. **Physics Understanding:**
   - References to physical laws in reflections
   - Better reasoning about constraints
   - More coherent explanations

3. **Tool Engagement:**
   - Journal entries about physics learning
   - Shimmer commands reflecting understanding
   - Feature exploration related to physics concepts

### Comparison Points

Compare to:
- **Step 11000 (V1.3):** 5.75% unique words, "stars" repetition
- **Step 8000 (V1.2):** 7.36% unique words, "social scientist" repetition

**Target:** > 10% unique words, structured physics reasoning

---

## Alternative: Physics-Specific Datasets

If Turing-Open-Reasoning doesn't have enough physics content, consider:

1. **PhysReason Benchmark** (from research papers)
   - 1,200 physics problems
   - Multi-step reasoning (8.1 steps average)
   - Covers mechanics, thermodynamics, electromagnetics, etc.

2. **Physics textbooks** (already in your books directory)
   - "Astronomy for Amateurs by Camille Flammarion"
   - "A Popular History of Astronomy"
   - "Cosmos A Sketch of the Physical Description of the Universe"

3. **Combine both:**
   - Turing-Open-Reasoning for structured reasoning
   - Physics books for comprehensive physics knowledge

---

## Implementation Steps

### Quick Start (Recommended)

1. **Add Turing dataset:**
   ```bash
   python -m scripts.add_turing_reasoning_dataset
   ```

2. **Verify integration:**
   ```bash
   ls -lh ~/.cache/nanochat/base_data/*.parquet | tail -5
   ```

3. **Start training:**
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

4. **Monitor:**
   - Watch for step 12000, 13000 self-play reflections
   - Compare unique word ratios
   - Look for physics reasoning improvements

---

## Expected Timeline

- **Dataset download:** ~5-10 minutes
- **Training (2000 steps):** ~4 hours
- **Total:** ~4.5 hours

---

## Success Metrics

### Primary Goals

1. ✅ **Unique word ratio > 10%** (vs. current 5.75%)
2. ✅ **Structured physics reasoning** in self-play reflections
3. ✅ **Reduced repetition loops** (no more "stars in the night sky" type patterns)

### Secondary Goals

1. ✅ **Tool engagement** (journal entries, shimmer commands)
2. ✅ **Better validation metrics** (validation bpb improvement)
3. ✅ **Physics concept understanding** in reflections

---

## Notes

- The Turing-Open-Reasoning dataset will be automatically mixed with existing training data
- No need to remove existing data - diversity is good!
- The model will learn from both structured reasoning (Turing) and narrative content (books)
- This aligns with your positive training philosophy: adding good data, not removing

---

**Ready to proceed?** Run the integration script and start training!

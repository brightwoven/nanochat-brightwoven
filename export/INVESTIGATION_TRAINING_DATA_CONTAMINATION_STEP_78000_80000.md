# Investigation: Training Data Contamination / Model Hallucination - Steps 78000-80000

**Date:** 2025-01-26  
**Status:** 🔴 **CRITICAL - IMMEDIATE INVESTIGATION REQUIRED**  
**Issue:** Model generating content about topics NOT in training data

---

## Executive Summary

The model is generating content about topics that **should not be in the physics training data**:
- Essays and essay writing
- Financial statements and balance sheets
- Chinese slaves
- Romans eating
- Training advice text

**This is extremely concerning** because:
1. The training data is confirmed to be physics-only
2. The model should not be generating content about topics it hasn't seen in training
3. This suggests either data contamination, model hallucination, or activation issues

---

## Evidence

### 1. Training Data Confirmed Correct

**Logs show correct data directory:**
```
[DataLoader] Using custom data directory: 
$NANOCHAT_ROOT/.cache-nanochat/linear_data/physics_complete
```

**Training script sets:**
```bash
export TRAINING_DATA_DIR="$LINEAR_DATA_DIR"  # physics_complete
```

**DataLoader uses:**
```python
custom_data_dir = os.environ.get('TRAINING_DATA_DIR', None)
```

✅ **Data loading is correct** - using physics_complete directory

### 2. Model Generating Non-Physics Content

**Step 79500 - Essay/Finance Obsession:**
- "What are the 6 steps of a good essay?"
- "What are the 5 types of financial statements?"
- "How do you write a balance sheet?"
- "how much money does your father (or the government) earn each year?"

**Step 79999 - Bizarre Topics:**
- "Where do the Chinese slaves live?"
- "What did the Romans eat?"
- Training advice text: "Be your own agent", "Before you speak, be sure to show your patience"

**These topics are NOT in physics training data.**

---

## Possible Explanations

### 1. Base Pre-Training Data Leakage ⚠️

**Hypothesis:** Model is pulling from base pre-training data (FineWeb-Edu) instead of physics data.

**Evidence:**
- FineWeb-Edu is a general education dataset
- Could contain essays, finance, history topics
- Model might be accessing base data somehow

**Investigation Needed:**
- Check if base_data directory is being accessed
- Verify data loader isn't falling back to base data
- Check if there's a data mixing issue

### 2. Model Hallucination / Confabulation ⚠️

**Hypothesis:** Model is generating content it hasn't seen, possibly due to:
- Overfitting causing pattern matching to unrelated concepts
- Activation instability
- Loss of coherence

**Evidence:**
- Model at step 78000 was coherent
- Progressive degradation suggests instability
- Topics appear randomly, not from training data

**Investigation Needed:**
- Check activation patterns
- Review loss values
- Check gradient norms

### 3. Data Contamination ⚠️

**Hypothesis:** Physics data directory contains non-physics files.

**Evidence:**
- Unlikely but possible
- Could be from data preparation error

**Investigation Needed:**
- Sample physics data files
- Check for contamination
- Verify file contents

### 4. Context Window Contamination ⚠️

**Hypothesis:** Model is seeing non-physics content in:
- Conversation history
- Benchmark prompts
- Self-play traces

**Evidence:**
- Model sees conversation history
- Could be pulling from previous conversations
- Benchmark prompts might contain non-physics content

**Investigation Needed:**
- Review conversation history
- Check benchmark prompts
- Review self-play traces

---

## Investigation Steps

### Step 1: Verify Training Data Contents

**Script Created:** `check_data_contamination.py`

**Run the check:**
```bash
cd $NANOCHAT_ROOT
python3 check_data_contamination.py
```

**Suspicious Filenames Found:**
From the file listing, I noticed several files with non-physics topics in their names:
- `shard_00005_antislavery movement in americ.parquet` - Could contain slavery content
- Various files with non-physics topics visible in filenames

**The script will:**
- Sample 5 files (first, 25%, 50%, 75%, last)
- Check for contamination keywords (essays, finances, Chinese slaves, Romans, etc.)
- Check for physics keywords (force, energy, etc.)
- Report any contamination found

**Check for:**
- Essays
- Financial statements
- Chinese slaves / Romans
- Training advice
- Any non-physics content

### Step 2: Check Base Data Access

```bash
# Check if base_data is being accessed
grep -r "base_data" .cache-nanochat/logs/
# Check if DATA_DIR fallback is being used
```

**Look for:**
- References to base_data
- Fallback to default DATA_DIR
- Data mixing

### Step 3: Review Training Logs

```bash
# Check for data loading issues
grep -i "error\|warning\|fallback" .cache-nanochat/logs/physics_complete_linear_pass3_*.log
# Check activation patterns
grep -i "activation\|gradient\|loss" .cache-nanochat/logs/physics_complete_linear_pass3_*.log | tail -50
```

**Look for:**
- Data loading errors
- Activation explosions
- Gradient issues
- Loss instability

### Step 4: Check Conversation History

**Review conversation logs:**
- Are non-physics topics in conversation history?
- Could model be pulling from previous conversations?
- Is there contamination in conversation context?

### Step 5: Compare Checkpoints

**Load step 78000 vs 79999:**
- Compare model outputs
- Check if degradation is gradual or sudden
- Identify when contamination started

---

## Immediate Actions

### 1. **PAUSE TRAINING** ⛔
Stop current training run to prevent further degradation.

### 2. **Sample Training Data** 🔍
Check actual contents of physics_complete data files for contamination.

### 3. **Review Training Logs** 📋
Look for errors, warnings, or data loading issues.

### 4. **Check Activation Patterns** 📊
Review activation norms, gradients, loss values for instability.

### 5. **Compare Checkpoints** 🔄
Load step 78000 vs 79999 to see what changed.

---

## Questions to Answer

1. **Is the physics data actually clean?**
   - Sample files to verify contents
   - Check for contamination

2. **Is base data being accessed?**
   - Check if fallback to base_data is happening
   - Verify data loader isn't mixing sources

3. **Is this hallucination?**
   - Check activation patterns
   - Review loss/gradient stability
   - Compare to known hallucination patterns

4. **Is this context contamination?**
   - Review conversation history
   - Check benchmark prompts
   - Review self-play traces

5. **When did this start?**
   - Compare step 78000 vs 79500 vs 79999
   - Identify when contamination began

---

## Comparison: Pass 2 vs Pass 3

### Pass 2 (76000-78000) - Healthy
- Coherent conversations
- Physics-focused topics
- Some repetition but meaningful
- Model could self-regulate

### Pass 3 (78000-80000) - Degraded
- Non-physics topics appearing
- Complete breakdown
- Cannot self-regulate
- Bizarre topic contamination

**Key Difference:** Pass 3 is the **third pass** through the same physics data. This could indicate:
- Overfitting
- Loss of novelty
- Activation instability from repeated exposure

---

## Recommendations

### Immediate
1. **Pause training** - Stop current run
2. **Investigate data** - Sample physics files for contamination
3. **Review logs** - Check for errors or issues
4. **Compare checkpoints** - See what changed

### Short-term
1. **Verify data integrity** - Ensure physics data is clean
2. **Check activation patterns** - Look for instability
3. **Review training dynamics** - Is Pass 3 causing issues?

### Long-term
1. **Consider data diversity** - Maybe Pass 3 needs different data
2. **Monitor activation** - Add activation monitoring
3. **Adjust training schedule** - Maybe fewer passes needed

---

## Conclusion

**This is a critical issue.** The model is generating content about topics **not in the training data**, which suggests:

1. **Data contamination** (unlikely but possible)
2. **Base data leakage** (possible if fallback occurs)
3. **Model hallucination** (possible due to instability)
4. **Context contamination** (possible from conversation history)

**Immediate investigation required** to identify root cause and prevent further degradation.

---

**Next Steps:** Follow investigation steps above, starting with data sampling and log review.


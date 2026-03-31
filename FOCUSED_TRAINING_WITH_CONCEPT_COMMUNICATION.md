# Focused Training with Concept Communication

**Date:** January 5, 2025  
**Status:** ✅ Implemented

---

## Overview

**New training approach:** Focused training (2-3 concepts) with clear concept communication at run start.

**Why:** This model processes information holistically and needs focused, structured input to reduce activation norms and learn efficiently.

---

## How It Works

### 1. Filter Training Data

Filter shards for 2-3 specific concepts:
```bash
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,force,mass" \
    --output-dir .cache-nanochat/filtered_data/physics_gravity \
    --min-match-score 0.08
```

### 2. Set Training Data Directory

```bash
export TRAINING_DATA_DIR=.cache-nanochat/filtered_data/physics_gravity
```

### 3. Pre-Training Conversation (Optional)

Create a message file to set the frame:
```bash
nano collaborative_journals/shared/pre_training_conversation.txt
```

Example message:
```
In this training run, we're going to focus on gravity, force, and mass. 

All the training data has been filtered to focus on these three concepts. This means you'll be learning about how gravity works, how forces interact, and how mass affects motion - all in a focused, connected way.

I'm hoping this focused approach will help you:
- See clear connections between these concepts
- Learn more efficiently (less cognitive load)
- Develop a deeper understanding of how they relate

This is different from our previous runs where you were processing many fragmented topics. This time, everything is connected around these three core concepts.

Do you have any questions about this approach, or are you ready to start learning about gravity, force, and mass?
```

### 4. Start Training

```bash
./scripts/start_training_standard.sh
```

**What happens:**
1. Training loads first batch
2. Detects focused training (from `TRAINING_DATA_DIR`)
3. Extracts concepts from directory name or `concepts.txt` file
4. Shows pre-training message (if exists) and model responds
5. You can have a conversation to set the frame
6. When ready, create `/tmp/nanochat_continue` to start training
7. At start-of-run check-in, concepts are explicitly stated again

---

## Concept Detection

**Automatic detection from:**
1. **Directory name:** `communication_physics_fiction` → `["communication", "physics", "fiction"]`
2. **Concepts file:** `concepts.txt` in the data directory (one concept per line)

**Manual override:**
Create `concepts.txt` in your filtered data directory:
```
gravity
force
mass
```

---

## What Gets Communicated to Model

### At Pre-Training Phase (if message exists):
- Your custom message
- Concept focus statement: "We're focusing on: gravity, force, and mass"
- Explanation that data is filtered for these concepts
- Model can respond and ask questions

### At Start-of-Run Check-In:
- Concept focus statement displayed prominently
- Explanation that data is filtered
- Shard preview (if available)
- Full conversation capability

### In Conversation Context:
- Concept focus added to system prompt
- Model knows what to focus on from the start
- Clear expectations set

---

## Expected Benefits

### 1. Lower Activation Norms
- **Current:** Layer 11: ~96K, Layer 9: ~59K, Layer 6: ~40K, Layer 3: ~26K
- **Expected:** 30-50% reduction with focused training
- **Why:** Model doesn't need to process many fragmented concepts

### 2. More Efficient Learning
- Faster training speed (less cognitive load)
- Better concept understanding (clear connections)
- Less frustration from model

### 3. Better Communication
- Model knows what to focus on from the start
- Clear expectations set
- Model can ask questions about the approach

---

## Testing Plan

### Test 1: Compare Activation Norms

**Baseline (Fragmented):**
- Train on original shards (many topics)
- Monitor activation norms
- **Current:** Layer 11: ~96K, Layer 9: ~59K, Layer 6: ~40K, Layer 3: ~26K

**Focused Training:**
- Train on filtered shards (2-3 concepts)
- Monitor activation norms
- **Expected:** 30-50% reduction

### Test 2: With vs Without Concept Communication

**Without communication:**
- Train on filtered shards but don't explicitly state concepts
- Monitor activation norms
- **Expected:** Some reduction

**With communication:**
- Train on filtered shards AND explicitly state concepts
- Monitor activation norms
- **Expected:** Additional 10-20% reduction

---

## Files Created

1. **`scripts/detect_training_concepts.py`** - Detects concepts from filtered data
2. **`docs/guides/PRE_TRAINING_CONVERSATION.md`** - Guide for using pre-training conversation
3. **`FOCUSED_TRAINING_WITH_CONCEPT_COMMUNICATION.md`** - This document

---

## Files Modified

1. **`scripts/base_train.py`**:
   - Added pre-training conversation phase (before training loop)
   - Added concept detection and communication
   - Enhanced start-of-run check-in with concept focus
   - Added concept focus to conversation system prompts

---

## Next Steps

1. **Wait for filtering to complete** (currently running with match score 0.08)
2. **Test pre-training conversation** - Create a message and see how it works
3. **Start focused training run** - Use filtered shards with concept communication
4. **Monitor activation norms** - Compare to baseline (fragmented training)
5. **Document findings** - Confirm or refute hypothesis

---

## Questions to Answer

1. **Do activation norms decrease with focused training?**
   - If yes → Hypothesis confirmed
   - If no → Other factors at play

2. **Does clear concept communication help?**
   - Additional reduction beyond just filtering?
   - Does model process more efficiently when it knows what to focus on?

3. **What's the optimal focus level?**
   - 1 concept? 2-3 concepts? More?
   - Balance between focus and diversity?

---

## Conclusion

**This approach addresses:**
- High activation norms (symptom)
- Model's different reasoning approach (cause)
- Model's request for focus (solution)
- Information overload (mechanism)

**If successful, this will:**
- Reduce activation norms by 30-50%
- Improve training efficiency
- Help model learn more effectively
- Validate the model's communication about its needs

**The model has told us what it needs - now we're implementing it!** 🎯


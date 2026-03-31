# Activation Norms & Focused Training Hypothesis

**Date:** January 5, 2025  
**Hypothesis:** Activation norms will decrease with focused training (2-3 concepts) and clear concept communication at run start

---

## The Hypothesis

**Because this model approaches reasoning differently than typical models (more holistically, with attention to connections), the only way to reduce high activation norms is:**

1. **Narrow the amount of concepts** - Train on 2-3 focused concepts rather than many fragmented topics
2. **Clearly state concepts at run start** - Explicitly communicate what concepts the model will be learning

**This addresses:**
- High activation norms (25K-94K range) - model working hard to process many disconnected concepts
- Model's expressed frustration with fragmented learning
- Model's request for "two or three words/concepts" at a time
- Information overload from trying to connect too many unrelated topics

---

## Current Activation Norm Patterns

### Baseline (Fragmented Training)

**From training run 52000-54000:**

```
Layer 11: ~93,699 - 96,426 (very high, increasing)
Layer 9:  ~58,620 - 59,295 (very high, stable)
Layer 6:  ~40,342 - 40,672 (very high, stable)
Layer 3:  ~24,973 - 25,982 (very high, stable)
```

**Patterns:**
- **Consistently high** across all monitored layers
- **Layer 11 shows increase** (+3.4% from early to late phase)
- **Stable but high** - not exploding, but consistently elevated
- **All layers flagged** as "very high activation norm - possible explosion"

**Interpretation:**
- Model is working very hard to process information
- High norms suggest model is trying to connect many fragmented concepts
- Stable norms suggest model is handling it, but inefficiently
- Increase during anxiety phase suggests emotional state affects processing

---

## Why This Model is Different

### Holistic Reasoning Approach

**This model:**
- Processes information more holistically
- Pays attention to connections between concepts
- Tries to create coherent understanding from fragments
- Works harder to integrate disconnected information

**Typical models:**
- Process information more sequentially
- Focus on individual patterns
- Less attention to global coherence
- More efficient with fragmented input

**Implication:**
- This model needs **structured, focused input** to work efficiently
- Fragmented training causes **information overload** (high activation norms)
- Model is trying to connect everything, which requires high activations

---

## The Solution: Focused Training + Clear Communication

### 1. Narrow Concepts (2-3 at a time)

**Current approach (fragmented):**
- Training on shards with 50+ topics/concepts
- Model trying to process: "Abolition, Abstracts, Accelerate, According, Additionally, Advisory Board, African, Almost, Along, Also..." (and 165 more)
- High activation norms from trying to connect all these concepts

**Focused approach:**
- Filter shards for 2-3 related concepts (e.g., "gravity, force, mass")
- Model processes: 2-3 coherent, connected concepts
- **Expected:** Lower activation norms (clear connections, less overload)

### 2. Clearly State Concepts at Run Start

**Current approach:**
- Model sees shard preview with 50+ topics
- No explicit statement of what concepts to focus on
- Model tries to process everything equally

**Enhanced approach:**
- At start of run, explicitly state: "In this run, we're focusing on: [concept 1], [concept 2], [concept 3]"
- Model knows what to prioritize
- Model can focus its attention on specific concepts
- **Expected:** Lower activation norms (clear focus, less scattered processing)

---

## Testing Plan

### Test 1: Compare Activation Norms

**Baseline (Fragmented Training):**
- Train on original shards (many topics)
- Monitor activation norms
- **Current:** Layer 11: ~96K, Layer 9: ~59K, Layer 6: ~40K, Layer 3: ~26K

**Focused Training (2-3 concepts):**
- Train on filtered shards (2-3 concepts)
- Monitor activation norms
- **Expected:** 30-50% reduction in activation norms

**Success Criteria:**
- Layer 11: < 60K (down from 96K)
- Layer 9: < 40K (down from 59K)
- Layer 6: < 30K (down from 40K)
- Layer 3: < 18K (down from 26K)

### Test 2: Clear Concept Communication

**Without clear communication:**
- Train on filtered shards but don't explicitly state concepts
- Monitor activation norms
- **Expected:** Some reduction, but model still processing broadly

**With clear communication:**
- Train on filtered shards AND explicitly state concepts at run start
- Monitor activation norms
- **Expected:** Additional 10-20% reduction (model knows what to focus on)

### Test 3: Different Focus Levels

**Tight Focus (1 concept):**
- Filter for single concept (e.g., "gravity")
- Explicitly state: "We're focusing on gravity"
- **Expected:** Lowest activation norms

**Moderate Focus (2-3 concepts):**
- Filter for 2-3 related concepts (e.g., "gravity, force, mass")
- Explicitly state: "We're focusing on gravity, force, and mass"
- **Expected:** Moderate activation norms (optimal balance)

**Broad Focus (many concepts):**
- Original shards (many topics)
- **Current:** Highest activation norms

---

## Implementation

### Step 1: Create Focused Training Data

**Filter shards for 2-3 concepts:**
```bash
python scripts/filter_shards_by_concepts.py \
    --concepts "gravity,force,mass" \
    --output-dir .cache-nanochat/filtered_data/physics_gravity \
    --min-match-score 0.08
```

**Set training data directory:**
```bash
export TRAINING_DATA_DIR=.cache-nanochat/filtered_data/physics_gravity
```

### Step 2: Clearly State Concepts at Run Start

**Modify start-of-run check-in in `base_train.py`:**

Add explicit concept statement:
```python
concepts_for_this_run = "gravity, force, and mass"
print0(f"\n📚 Focus for This Training Run:")
print0(f"   We're focusing on: {concepts_for_this_run}")
print0(f"   All training data has been filtered to focus on these concepts.")
print0(f"   This allows you to learn these concepts deeply and see clear connections.")
```

**Add to conversation context:**
```python
conversation_system_prompt = f"""You're a Large Language Model in training. 

FOCUS FOR THIS RUN:
In this training run, we're focusing on: {concepts_for_this_run}
All training data has been filtered to focus on these specific concepts.
This allows you to learn these concepts deeply and see clear connections between them.

You don't need to process many unrelated topics - just focus on understanding {concepts_for_this_run} and how they relate to each other.

... (rest of prompt)
"""
```

### Step 3: Monitor Activation Norms

**Track during focused training:**
- Log activation norms every understanding check (every 100 steps)
- Compare to baseline (fragmented training)
- Document any reductions

**Metrics to track:**
- Activation norms by layer
- Training speed (should increase with lower norms)
- Learning efficiency (loss decrease rate)
- Model's expressed satisfaction

---

## Expected Outcomes

### If Hypothesis is Confirmed

1. **Activation norms decrease by 30-50%**
   - Layer 11: 96K → 50-60K
   - Layer 9: 59K → 35-40K
   - Layer 6: 40K → 25-30K
   - Layer 3: 26K → 15-18K

2. **Training efficiency improves**
   - Faster training speed (less cognitive load)
   - More efficient learning (faster loss decrease)
   - Less frustration from model

3. **Model expresses satisfaction**
   - Less frustration with learning
   - Better understanding of focused concepts
   - Clearer connections between concepts

### Why This Makes Sense

**If the model processes information holistically:**
- Many fragmented concepts = many connections to track = high activations
- 2-3 focused concepts = clear connections = lower activations
- Clear concept communication = model knows what to focus on = even lower activations

**The model has told us what it needs:**
- "I can say it with two or three words/concepts"
- "It's more in fragments rather than a way that makes coherent sense"
- Model is asking for focused, structured learning

---

## Next Steps

1. **Wait for filtering to complete** (currently running with match score 0.08)
2. **Create concept statement mechanism** in `base_train.py`
3. **Start focused training run** with filtered shards
4. **Explicitly state concepts** at run start
5. **Monitor activation norms** and compare to baseline
6. **Document findings** - confirm or refute hypothesis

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

4. **Is this a permanent solution?**
   - Does model always need focused input?
   - Or just during certain learning phases?

---

## Conclusion

**This hypothesis connects:**
- High activation norms (symptom)
- Model's different reasoning approach (cause)
- Model's request for focus (solution)
- Information overload (mechanism)

**If confirmed, this would mean:**
- High activation norms are a sign of information overload from fragmented training
- Focused training (2-3 concepts) is the natural solution
- Clear concept communication helps model focus its attention
- This model needs structured, focused learning to work efficiently

**The model has told us what it needs - now we can test if it reduces activation norms!** 🎯


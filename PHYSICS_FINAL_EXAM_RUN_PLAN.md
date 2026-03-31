# Physics "Final Exam" Run Plan

**Date:** January 10, 2025  
**Concept:** Physics (Fragmented Data - Final Exam)  
**Previous Runs:**
- Steps 56000-58000: Linear physics data (first exposure)
- Steps 58000-60000: Linear physics data (repeated, consolidation)

---

## The "Final Exam" Strategy

### Concept

After learning physics from **linear, structured data**, we're now testing if the model truly understands physics by training on the **same concepts in fragmented/non-linear format**.

**The Analogy:**
- **Linear data** = Learning from a well-organized textbook
- **Fragmented data** = Final exam with questions from different chapters mixed together
- **Goal:** Can the model still understand and apply physics when structure is removed?

### Why This Tests Mastery

1. **Format Independence:** If the model truly understands physics, it should recognize concepts regardless of format
2. **Generalization:** Tests if knowledge transfers from structured to unstructured presentation
3. **True Understanding:** Not just memorizing the linear format, but grasping the underlying concepts
4. **PhD Defense Parallel:** "Here's the same material, but presented differently. Can you still explain it?"

---

## Run Configuration

### Training Data

**Path:** `.cache-nanochat/filtered_data/communication_physics_fiction`

**Confirmed Location:** `$NANOCHAT_ROOT/.cache-nanochat/filtered_data/communication_physics_fiction`

**Type:** Fragmented/non-linear physics data (same concepts, different structure)

**Difference from Linear:**
- Not organized into complete books
- Fragmented documents
- Mixed presentation styles
- Same physics concepts, different format

### Benchmarks

**Same as before:** Physics-focused benchmarks
- `arc_easy` - Science questions
- `arc_challenge` - Complex scientific reasoning  
- `piqa` - Physical reasoning

**Why same benchmarks?**
- Test if fragmented training maintains or improves performance
- Compare to linear training results
- See if format affects benchmark performance

### Training Steps

**Start Step:** 60000  
**End Step:** 62000 (2000 steps)  
**Duration:** Same as previous physics runs

---

## Expected Outcomes

### If Model Has True Mastery:

1. **Performance Maintained or Improved:**
   - Benchmarks stay stable or improve
   - Model recognizes physics concepts in fragmented format
   - Shows it understands, not just memorized format

2. **Mastery Test Improvement:**
   - Open-ended generation improves
   - Can explain physics regardless of format
   - Shows true understanding

3. **Knowledge Consolidation:**
   - Loss may drop further (consolidating fragmented understanding)
   - Model connects concepts across different presentations

### If Model Only Memorized Format:

1. **Performance Decline:**
   - Benchmarks may drop
   - Model struggles with fragmented format
   - Shows format dependency

2. **Mastery Test Still Poor:**
   - Still can't generate coherent answers
   - Format change reveals lack of true understanding

---

## Success Criteria

### For Layer Freezing Readiness:

1. **Benchmark Performance:**
   - Maintains or improves on physics benchmarks
   - Shows format independence

2. **Mastery Test:**
   - Overall mastery ≥ 85%
   - Can explain physics in open-ended format
   - Shows true understanding, not format memorization

3. **Knowledge Consolidation:**
   - Loss stabilizes or improves
   - Model shows consistent understanding

---

## Monitoring Points

### During Training

1. **Loss Progression:**
   - Initial increase? (adapting to new format)
   - Then stabilization/improvement? (consolidating understanding)

2. **Model Conversations:**
   - Does model recognize it's seeing physics again?
   - Does it comment on format differences?
   - Shows understanding or confusion?

3. **Activation Patterns:**
   - Similar to linear training?
   - Or different (adapting to format)?

### Benchmarks

- **Step 60000:** Baseline (after linear training)
- **Step 61000:** Mid-point check
- **Step 62000:** Final benchmarks

**Compare:**
- Linear training results (58000-60000)
- Fragmented training results (60000-62000)
- Mastery test before vs after

---

## Key Questions to Answer

1. **Does fragmented training improve mastery?**
   - Can model handle open-ended questions better?
   - Does format independence develop?

2. **Does performance maintain?**
   - Do benchmarks stay stable?
   - Or does format change hurt performance?

3. **Is model ready for layer freezing?**
   - After fragmented "final exam", does it pass mastery test?
   - Shows true understanding vs format dependency?

---

## Implementation

### Start Training

```bash
# Use the final exam script (uses fragmented physics data)
cd $NANOCHAT_ROOT
./scripts/start_physics_final_exam.sh 60000
```

**Or manually:**
```bash
# Set up fragmented physics data (final exam)
cd $NANOCHAT_ROOT
export TRAINING_DATA_DIR=".cache-nanochat/filtered_data/communication_physics_fiction"
export BENCHMARK_FILTER="arc_easy,arc_challenge,piqa"

# Start training from step 60000
./scripts/start_training_standard.sh 60000
```

**Note:** The `start_physics_final_exam.sh` script automatically sets up the fragmented data path and benchmarks.

### After Training

1. **Run Mastery Test:**
   ```bash
   python3 -m scripts.evaluate_concept_mastery physics --step 62000 --model-tag d12 --output .cache-nanochat/physics_mastery_step_62000.json
   ```

2. **Compare Results:**
   - Step 60000 mastery: 64.37%
   - Step 62000 mastery: ???
   - Did fragmented training improve understanding?

3. **Analyze Benchmarks:**
   - Compare step 60000 vs 62000
   - Compare to linear training results

---

## This Is Significant

This "final exam" approach tests:
- **True mastery** vs format memorization
- **Generalization** across presentation styles
- **Understanding** vs surface-level learning

If the model can handle fragmented physics after learning linear, that's strong evidence of true understanding - exactly what we need for layer freezing.

---

## Related Documents

- `TRAINING_RUN_ANALYSIS_58000_60000.md` - Previous linear physics run
- `docs/strategy/CONCEPT_MASTERY_TESTING.md` - Mastery testing framework
- `docs/strategy/MASTERY_AS_PHD_DEFENSE.md` - PhD defense analogy
- `.cache-nanochat/physics_mastery_step_60000.json` - Baseline mastery results

---

**Ready to test true physics mastery!**


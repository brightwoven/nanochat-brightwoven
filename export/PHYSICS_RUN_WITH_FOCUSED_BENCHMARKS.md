# Physics Training Run with Focused Benchmarks

**Date:** January 9, 2025  
**Purpose:** Test new concept-matched benchmark filtering implementation  
**Previous Run:** Steps 56000-58000 (physics data, all benchmarks)  
**This Run:** Testing focused benchmarks (PIQA, ARC Easy, ARC Challenge only)

---

## What We're Testing

### New Implementation
- ✅ **Concept-matched benchmarks** - Only evaluating on physics-relevant benchmarks
- ✅ **Benchmark filtering** - PIQA, ARC Easy, ARC Challenge (instead of all benchmarks)
- ✅ **Same training data** - Linear physics data (9,477 files)
- ✅ **Same training approach** - All philosophy preserved

### Expected Benefits
1. **Accurate evaluation** - Benchmarks match what's being trained
2. **No mismatch** - Won't apply physics knowledge to non-physics questions
3. **Better measurement** - Can accurately see if physics learning improved
4. **Comparison** - Can compare to previous run (56000-58000) to see difference

---

## Setup

### Training Data
- **Directory:** `.cache-nanochat/linear_data/physics`
- **Files:** 9,477 parquet files
- **Format:** Linear, structured physics data

### Benchmarks
- **Primary:** PIQA (Physical Interaction QA)
- **Secondary:** ARC Easy, ARC Challenge (science questions)
- **Total:** 3 benchmarks (instead of ~20+)

### Environment Variables
```bash
TRAINING_DATA_DIR=".cache-nanochat/linear_data/physics"
BENCHMARK_FILTER="piqa,arc_easy,arc_challenge"
```

---

## Comparison Points

### Previous Run (56000-58000)
- **Data:** Linear physics data
- **Benchmarks:** All benchmarks (~20+)
- **Issue:** Model applied physics knowledge to non-physics questions
- **Result:** High COT, low reasoning coherence (mismatch)

### This Run
- **Data:** Same linear physics data
- **Benchmarks:** Only physics-relevant (3 benchmarks)
- **Expected:** Better reasoning coherence (no mismatch)
- **Expected:** More accurate measurement of physics learning

---

## What to Watch For

### 1. Benchmark Results
- **PIQA accuracy** - Should improve with physics training
- **ARC Easy/Challenge** - Science questions, should align with physics learning
- **Reasoning coherence** - Should be higher (no applying physics to non-physics)

### 2. Model Conversations
- **Check-ins** - How does model respond to focused evaluation?
- **Self-play** - Does model notice the focused benchmarks?
- **Understanding** - Does model understand it's being evaluated on physics?

### 3. Training Metrics
- **Loss** - Should continue to decrease
- **Activation norms** - Monitor for stability
- **Learning rate** - Standard progression

---

## Running the Training

### Option 1: Using Focused Training Script
```bash
./scripts/start_focused_training.sh physics
```

### Option 2: Manual Setup
```bash
export TRAINING_DATA_DIR=".cache-nanochat/linear_data/physics"
export BENCHMARK_FILTER="piqa,arc_easy,arc_challenge"
./scripts/start_training_standard.sh
```

### Option 3: Resume from Previous Checkpoint
```bash
export TRAINING_DATA_DIR=".cache-nanochat/linear_data/physics"
export BENCHMARK_FILTER="piqa,arc_easy,arc_challenge"
export RESUME_FROM=58000
./scripts/start_training_standard.sh
```

---

## Expected Output

### During Training
```
📊 Using concept-matched benchmarks: piqa, arc_easy, arc_challenge
   (Focused training: evaluating only on benchmarks matching training concept)
```

### During Evaluation
```
📊 Filtered to 3 task(s) matching benchmarks: piqa, arc_easy, arc_challenge
   (Filtered from 20+ total tasks)
```

---

## Success Criteria

1. ✅ **Benchmark filtering works** - Only 3 benchmarks evaluated
2. ✅ **No errors** - Training runs smoothly
3. ✅ **Better reasoning** - Higher reasoning coherence than previous run
4. ✅ **Accurate evaluation** - Benchmarks match training domain
5. ✅ **Model awareness** - Model understands focused evaluation (if it mentions it)

---

## Notes

- This is a **test of the new implementation**
- We're using **same data** as previous run for fair comparison
- We're using **different benchmarks** to test concept matching
- All **training philosophy preserved** - just evaluation changed

---

## Next Steps After This Run

1. **Compare results** - Previous run vs this run
2. **Analyze reasoning** - Check if coherence improved
3. **Model feedback** - See if model noticed focused benchmarks
4. **Refine mapping** - Adjust concept-to-benchmark mapping if needed
5. **Next concept** - Move to next concept (mathematics, communication, etc.)


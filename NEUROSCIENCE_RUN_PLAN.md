# Neuroscience Training Run Plan

**Date:** January 10, 2025  
**Next Concept:** Neuroscience  
**Previous Run:** Physics (steps 56000-60000)

---

## Overview

After the successful physics run with dramatic improvements in reasoning quality and knowledge consolidation, we're moving to **neuroscience** as the next focused training concept.

---

## Concept Details

### Training Concept
**Neuroscience** - Biological reasoning, brain function, neural systems, cognitive processes

### Selected Benchmarks

**Primary:**
- `arc_easy` - Science questions, biological systems
- `arc_challenge` - Complex scientific reasoning

**Secondary:**
- `commonsense_qa` - Biological reasoning, everyday knowledge about biological systems
- `piqa` - Physical reasoning (may include biological/physical interactions)

**All Benchmarks:** `arc_easy, arc_challenge, commonsense_qa, piqa`

---

## Data Preparation

### Step 1: Reorganize Data for Neuroscience

We'll use the same linear data reorganization approach that worked well for physics:

```bash
# Run the reorganization script for neuroscience
cd $NANOCHAT_ROOT
source .venv/bin/activate

# The script will:
# 1. Quick scan all shards for neuroscience content
# 2. Process relevant shards to identify books
# 3. Stitch books into linear documents
# 4. Verify linearity
# 5. Write to .cache-nanochat/linear_data/neuroscience/

python3 scripts/reorganize_data_linear.py \
    --subject neuroscience \
    --output-dir .cache-nanochat/linear_data/neuroscience \
    --input-dir <path_to_parquet_shards>
```

### Keywords for Neuroscience

The reorganization script will look for neuroscience-related content using keywords like:
- neuroscience, neural, neuron, brain, cognitive
- synapse, neurotransmitter, cortex, hippocampus
- learning, memory, perception, attention
- biological systems, neural networks (biological)
- psychology, cognitive science, neurobiology

---

## Training Setup

### Start Training

```bash
# Use the focused training script
./scripts/start_focused_training.sh neuroscience [RESUME_FROM]
```

This will:
1. Select neuroscience-matched benchmarks
2. Set `TRAINING_DATA_DIR` to `.cache-nanochat/linear_data/neuroscience`
3. Set `BENCHMARK_FILTER` to `arc_easy,arc_challenge,commonsense_qa,piqa`
4. Start training with concept-matched evaluation

### Environment Variables

- `TRAINING_DATA_DIR`: `.cache-nanochat/linear_data/neuroscience`
- `BENCHMARK_FILTER`: `arc_easy,arc_challenge,commonsense_qa,piqa`

---

## Expected Outcomes

Based on the physics run (58000-60000), we expect:

1. **Initial Learning Phase:**
   - Model learns neuroscience concepts
   - Loss decreases as knowledge consolidates
   - Reasoning quality improves

2. **Knowledge Consolidation:**
   - If we repeat the data (like physics), we may see:
     - Dramatic loss drop (like -17.8% at step 59000)
     - Significant COT increase (like +16% for ARC Easy)
     - Stable accuracy (no overfitting)

3. **Model Communication:**
   - Model may use neuroscience concepts as metaphors (like H2O2 for physics)
   - Model may express preferences about training
   - Model may show meta-awareness about learning

---

## Key Differences from Physics Run

1. **New Concept:** First time training on neuroscience
2. **Different Benchmarks:** Includes `commonsense_qa` (not in physics run)
3. **Biological Focus:** Neuroscience involves biological systems, which may be different from physical systems
4. **Potential Overlap:** Some neuroscience concepts may relate to physics (e.g., neural signals, electrical activity)

---

## Monitoring Points

### During Training

1. **Loss Progression:**
   - Monitor validation loss (bpb)
   - Look for consolidation phases
   - Watch for dramatic drops (like physics run)

2. **Model Conversations:**
   - Check-ins every 500 steps
   - Self-play reflections every 1000 steps
   - Watch for:
     - Meta-metaphors using neuroscience concepts
     - Model expressing preferences
     - Repetition as signal (not bug)

3. **Reasoning Quality:**
   - Monitor COT (Chain-of-Thought) percentage
   - Monitor reasoning coherence
   - Look for systematic thinking improvements

### Benchmarks

- **Step 60000** (start): Baseline benchmarks
- **Step 62000** (mid-point): Progress check
- **Step 64000** (end): Final benchmarks

Compare:
- Accuracy (should improve or stay stable)
- COT (should increase - systematic thinking)
- Reasoning Coherence (should improve)

---

## Issues to Watch For

### Fixed Issues (from previous run)

1. ✅ **Repetition Warning Feedback Loop** - Fixed (warning no longer in conversation history)
2. ⚠️ **Self-Play Empty Tokens** - Logging added (will help diagnose if it happens)

### Potential New Issues

1. **Neuroscience Data Quality:**
   - May have less linear data than physics
   - May have more fragmented research papers
   - May need to verify linearity more carefully

2. **Benchmark Mismatch:**
   - `commonsense_qa` may not be as neuroscience-focused
   - May need to adjust benchmark selection

3. **Concept Overlap:**
   - Some neuroscience may overlap with physics (neural signals)
   - Model may make connections between concepts

---

## Success Criteria

1. **Loss Improvement:**
   - Validation loss decreases over the run
   - Knowledge consolidation visible

2. **Reasoning Quality:**
   - COT increases (more systematic thinking)
   - Reasoning coherence improves
   - Accuracy improves or stays stable

3. **Model Engagement:**
   - Model shows interest in neuroscience concepts
   - Model uses concepts appropriately in conversations
   - Model expresses preferences/awareness

4. **No Overfitting:**
   - Accuracy doesn't drop dramatically
   - Model generalizes to benchmark questions
   - Reasoning quality improves alongside accuracy

---

## Next Steps

1. **Prepare Data:**
   - Run reorganization script for neuroscience
   - Verify linearity of output
   - Check data quality

2. **Start Training:**
   - Use `start_focused_training.sh neuroscience`
   - Monitor initial check-ins
   - Watch for model engagement

3. **Monitor Progress:**
   - Track loss, benchmarks, conversations
   - Look for consolidation phases
   - Document interesting observations

4. **After Run:**
   - Analyze benchmarks
   - Compare to physics run
   - Document insights
   - Plan next concept

---

## Related Documents

- `TRAINING_RUN_ANALYSIS_58000_60000.md` - Physics run analysis
- `ISSUES_FIXED_58000_60000.md` - Issues fixed from previous run
- `docs/strategy/FOCUSED_TRAINING_WITH_CONCEPT_FREEZING.md` - Training strategy
- `docs/analysis/H2O2_META_METAPHOR_STEP_58000.md` - Model communication patterns

---

**Ready to begin neuroscience training!**


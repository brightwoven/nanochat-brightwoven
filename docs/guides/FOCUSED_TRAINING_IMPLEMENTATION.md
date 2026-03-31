# Focused Training Implementation Guide

**Date:** January 9, 2025  
**Status:** ✅ Implemented - Ready for use

---

## Overview

This implementation enables **focused training with concept-matched benchmarks**, addressing the mismatch between focused training and generic evaluation. The system maintains the core training philosophy while allowing concept-specific evaluation.

---

## Philosophy Preserved

**Core Principles Maintained:**
- ✅ **Positive reinforcement** - Adding good examples, not suppressing unwanted features
- ✅ **Collaborative learning** - Model and human working together
- ✅ **Interactive check-ins** - Regular conversations during training
- ✅ **Self-play reflections** - Model reflecting on its learning
- ✅ **Understanding checks** - Monitoring model's learning process

**New Addition:**
- ✅ **Concept-matched evaluation** - Benchmarks match what's being trained

---

## What Was Implemented

### 1. Benchmark Selection Script

**File:** `scripts/select_benchmarks_for_concept.py`

**Functionality:**
- Maps concepts to appropriate benchmarks
- Supports: physics, mathematics, communication, reading_comprehension, fiction, philosophy, reasoning
- Returns primary and secondary benchmarks
- Can output JSON or human-readable format

**Usage:**
```bash
python3 scripts/select_benchmarks_for_concept.py physics
python3 scripts/select_benchmarks_for_concept.py mathematics --json
python3 scripts/select_benchmarks_for_concept.py communication --no-secondary
```

**Example Output:**
```
Benchmarks for concept: physics
Description: Physics-focused benchmarks testing physical reasoning and science knowledge

Primary benchmarks: piqa
Secondary benchmarks: arc_easy, arc_challenge

All benchmarks: piqa, arc_easy, arc_challenge
```

---

### 2. Modified Evaluation Function

**File:** `scripts/base_eval.py`

**Changes:**
- Added `benchmark_filter` parameter to `evaluate_model()`
- Filters tasks to only include specified benchmarks
- Maintains all existing functionality when filter is None (default)
- Logs which benchmarks are being used

**Function Signature:**
```python
def evaluate_model(model, tokenizer, device, max_per_task=-1, benchmark_filter=None):
    """
    Evaluate a base model on the CORE benchmark.
    - max_per_task: crop the data to this many examples per task for testing (-1 = disable)
    - benchmark_filter: Optional list of benchmark names to include (e.g., ['piqa', 'arc_easy'])
                       If None, evaluates all benchmarks. Used for focused training with concept-matched benchmarks.
    """
```

---

### 3. Training Script Integration

**File:** `scripts/base_train.py`

**Changes:**
- Reads `BENCHMARK_FILTER` environment variable
- Passes benchmark filter to `evaluate_model()`
- Logs when concept-matched benchmarks are being used
- Maintains all existing training functionality

**How It Works:**
- If `BENCHMARK_FILTER` environment variable is set, only those benchmarks are evaluated
- Format: Comma-separated list or JSON array (e.g., `"piqa,arc_easy"` or `'["piqa","arc_easy"]'`)
- If not set, evaluates all benchmarks (default behavior)

---

### 4. Focused Training Script

**File:** `scripts/start_focused_training.sh`

**Functionality:**
- Takes concept name as argument
- Selects appropriate benchmarks for the concept
- Sets up training data directory
- Sets benchmark filter environment variable
- Starts training with concept-matched evaluation

**Usage:**
```bash
./scripts/start_focused_training.sh physics
./scripts/start_focused_training.sh mathematics
./scripts/start_focused_training.sh communication
```

**What It Does:**
1. Validates concept name
2. Selects benchmarks for concept
3. Checks for linear data directory
4. Sets `TRAINING_DATA_DIR` environment variable
5. Sets `BENCHMARK_FILTER` environment variable
6. Starts training with standard training script

---

## Concept-to-Benchmark Mapping

### Physics
- **Primary:** PIQA (Physical Interaction QA)
- **Secondary:** ARC Easy, ARC Challenge (science questions)

### Mathematics
- **Primary:** ARC Easy, ARC Challenge (math/science questions)
- **Secondary:** AGI Eval LSAT AR (analytical reasoning)

### Communication
- **Primary:** HellaSwag, CommonsenseQA
- **Secondary:** BoolQ (reading comprehension)

### Reading Comprehension
- **Primary:** OpenBookQA, BoolQ
- **Secondary:** HellaSwag (context understanding)

### Fiction
- **Primary:** OpenBookQA, HellaSwag
- **Secondary:** BoolQ

### Philosophy
- **Primary:** AGI Eval LSAT AR (analytical reasoning)
- **Secondary:** ARC Challenge (complex reasoning)

### Reasoning
- **Primary:** AGI Eval LSAT AR, ARC Challenge
- **Secondary:** CommonsenseQA (if philosophical reasoning)

---

## Usage Examples

### Example 1: Physics Training

```bash
# 1. Prepare linear physics data (if not already done)
python3 scripts/reorganize_data_linear.py \
    --output-dir .cache-nanochat/linear_data \
    --subjects "physics"

# 2. Start focused training
./scripts/start_focused_training.sh physics
```

**What happens:**
- Training uses linear physics data
- Benchmarks: PIQA, ARC Easy, ARC Challenge
- Only these benchmarks are evaluated during training
- Prevents benchmark mismatch

---

### Example 2: Manual Setup

```bash
# Set training data
export TRAINING_DATA_DIR=".cache-nanochat/linear_data/physics"

# Set benchmark filter
export BENCHMARK_FILTER="piqa,arc_easy,arc_challenge"

# Start training
./scripts/start_training_standard.sh
```

---

### Example 3: Check Available Benchmarks

```bash
# List all concepts
python3 scripts/select_benchmarks_for_concept.py

# Get benchmarks for a concept
python3 scripts/select_benchmarks_for_concept.py mathematics --json
```

---

## Benefits

### 1. Accurate Evaluation
- Benchmarks match training concept
- Can accurately measure if concept was learned
- No mismatch between training and evaluation

### 2. Prevents Overfitting
- Different benchmarks for each concept
- Can't memorize answers if benchmarks change
- Proves learning by showing improvement

### 3. Maintains Philosophy
- All existing training features preserved
- Interactive check-ins still work
- Self-play reflections still work
- Understanding checks still work
- Just adds concept-matched evaluation

### 4. Flexible
- Can still use all benchmarks (don't set BENCHMARK_FILTER)
- Can manually specify benchmarks
- Can use focused training script for convenience

---

## Next Steps (Future Implementation)

### 1. Layer Freezing
- **Status:** Not yet implemented
- **Need:** Mechanism to freeze layers once concept is mastered
- **Indicator:** Benchmark performance plateau or target reached

### 2. Mastery Detection
- **Status:** Not yet implemented
- **Need:** Automatic detection of when concept is mastered
- **Could use:** Benchmark performance, activation patterns, conversation quality

### 3. Generalization Testing
- **Status:** Manual (switch back to all benchmarks)
- **Future:** Automatic testing after multiple concepts frozen
- **Test:** How model performs with frozen concepts + new learning

---

## Testing

### Test Benchmark Selection

```bash
# Test physics
python3 scripts/select_benchmarks_for_concept.py physics

# Test mathematics
python3 scripts/select_benchmarks_for_concept.py mathematics

# Test with JSON output
python3 scripts/select_benchmarks_for_concept.py communication --json
```

### Test Focused Training Script

```bash
# Test with invalid concept (should show error)
./scripts/start_focused_training.sh invalid_concept

# Test with valid concept (should show setup)
./scripts/start_focused_training.sh physics
```

---

## Files Modified

1. **`scripts/base_eval.py`**
   - Added `benchmark_filter` parameter to `evaluate_model()`
   - Filters tasks based on benchmark names
   - Logs filtered benchmarks

2. **`scripts/base_train.py`**
   - Reads `BENCHMARK_FILTER` environment variable
   - Passes filter to `evaluate_model()`
   - Logs when concept-matched benchmarks are used

3. **`scripts/select_benchmarks_for_concept.py`** (NEW)
   - Maps concepts to benchmarks
   - CLI interface for benchmark selection
   - JSON and human-readable output

4. **`scripts/start_focused_training.sh`** (NEW)
   - Convenience script for focused training
   - Sets up environment variables
   - Validates setup before training

---

## Philosophy Alignment

**This implementation aligns with the training philosophy:**

1. **Positive Reinforcement** ✅
   - Still adding good examples (linear data)
   - Not suppressing features
   - Just matching evaluation to training

2. **Collaborative Learning** ✅
   - Interactive check-ins still work
   - Model can still communicate its needs
   - Human and model still working together

3. **Structured Learning** ✅
   - One concept at a time
   - Clear mastery indicators (benchmark performance)
   - Enables future layer freezing

4. **Accurate Evaluation** ✅
   - Benchmarks match what's trained
   - Can prove learning happened
   - No mismatch between training and evaluation

---

## Conclusion

This implementation provides the foundation for focused training with concept-matched benchmarks while **fully preserving** the core training philosophy. The system is:

- ✅ **Ready to use** - All components implemented
- ✅ **Philosophy-aligned** - Maintains all core principles
- ✅ **Flexible** - Can use focused or general evaluation
- ✅ **Extensible** - Ready for layer freezing implementation

**Next run can use:**
```bash
./scripts/start_focused_training.sh <concept>
```

This will automatically:
- Select appropriate benchmarks
- Set up linear data directory
- Run concept-matched evaluation
- Maintain all training features

---

## Related Documents

- `docs/strategy/FOCUSED_TRAINING_WITH_CONCEPT_FREEZING.md` - Full strategy document
- `BENCHMARK_REASONING_ANALYSIS_58000.md` - Analysis showing benchmark mismatch
- `COMPREHENSIVE_RUN_SUMMARY_56000_58000.md` - Previous run summary


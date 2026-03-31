# Benchmark Reasoning Analysis Guide

## Overview

This guide helps you analyze model reasoning across benchmarks and training steps. The analysis compares:
- Model's reasoning vs actual answers
- How reasoning quality has developed over time
- Patterns in correct vs incorrect reasoning

## Available Benchmarks

You have reasoning data for **10 benchmarks** across steps 38000-50000:

1. **piqa** - Physical Interaction QA (7 steps)
2. **arc_easy** - ARC Easy (7 steps)
3. **arc_challenge** - ARC Challenge (7 steps)
4. **commonsense_qa** - Commonsense QA (7 steps)
5. **hellaswag** - HellaSwag (7 steps)
6. **boolq** - BoolQ (7 steps)
7. **openbook_qa** - OpenBook QA (7 steps)
8. **agi_eval_lsat_ar** - LSAT Analytical Reasoning (7 steps)
9. **copa** - Choice of Plausible Alternatives (3 steps: 38000-42000)
10. **hellaswag_zeroshot** - HellaSwag Zero-shot (3 steps: 38000-42000)

## Using the Analysis Script

### Basic Usage

**View all benchmarks:**
```bash
python scripts/analyze_benchmark_reasoning.py
```

**Analyze a specific benchmark:**
```bash
python scripts/analyze_benchmark_reasoning.py --benchmark piqa
```

**Analyze a specific step:**
```bash
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --step 48000
```

**Compare reasoning across all steps:**
```bash
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --compare-steps
```

**Show more/fewer sample answers:**
```bash
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --samples 10
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --no-samples
```

**Focus on wrong answers with good reasoning (most interesting!):**
```bash
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --step 48000 --focus-wrong --samples 10
```

**Skip reasoning quality analysis:**
```bash
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --no-quality-analysis
```

### What the Analysis Shows

For each benchmark, you'll see:

1. **Accuracy Metrics**
   - Overall accuracy
   - Number of correct/incorrect answers

2. **Reasoning Statistics**
   - How many answers have reasoning (coverage)
   - Average reasoning length
   - Length range (min-max)
   - Repetitive patterns detected

3. **Sample Answers** (if enabled)
   - Shows actual questions
   - Model's selected answer vs correct answer
   - Model's reasoning for the answer
   - Whether the answer was correct or incorrect

4. **Step Comparisons** (with `--compare-steps`)
   - Accuracy changes between steps
   - Reasoning coverage changes
   - Reasoning length changes
   - Repetitive pattern changes

## Example Workflow

### Step 1: Get Overview
```bash
# See all available benchmarks
python scripts/analyze_benchmark_reasoning.py
```

### Step 2: Analyze Each Benchmark Individually
```bash
# Start with PIQA
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --compare-steps

# Then ARC Easy
python scripts/analyze_benchmark_reasoning.py --benchmark arc_easy --compare-steps

# Continue with each benchmark...
```

### Step 3: Deep Dive into Specific Steps
```bash
# Look at reasoning at step 48000
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --step 48000 --samples 10

# Compare with step 50000
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --step 50000 --samples 10
```

### Step 4: Focus on Wrong Answers with Good Reasoning
```bash
# This is the most interesting analysis - find cases where model was "wrong" 
# but had better reasoning than the expected answer
python scripts/analyze_benchmark_reasoning.py --benchmark piqa --step 48000 --focus-wrong --samples 10
```

This will show you:
- Questions where model's reasoning was good but answer was marked "wrong"
- Cases where the model's reasoning might actually be better than the expected answer
- Quality breakdown for each case (relevance, coherence, length, repetition)

### Step 5: Deep Dive into Specific Cases
The script shows sample answers where you can see:
- Questions where model's reasoning was good but answer was wrong (most interesting!)
- Questions where model's reasoning was poor but answer was right
- How reasoning quality has improved over time

## Understanding the Output

### Reasoning Quality Analysis

The script now includes **Reasoning Quality Analysis** that categorizes answers into:

1. **⭐ Wrong answer but GOOD reasoning** - Most interesting! These are cases where the model was marked "wrong" but had valid, coherent reasoning that might actually be better than the expected answer.

2. **⚠️ Correct answer but POOR reasoning** - Model got it right but reasoning was weak (maybe just lucky).

3. **✅ Correct answer with GOOD reasoning** - Ideal case: correct answer backed by solid reasoning.

4. **❌ Wrong answer with POOR reasoning** - Model was wrong and reasoning was also poor.

### Reasoning Quality Score

Each reasoning gets a quality score (0-1) based on:
- **Relevance** (40%): Does reasoning relate to the question?
- **Coherence** (30%): Is reasoning structured and meaningful?
- **Length** (30%): Longer reasoning (up to a point) is generally better

### Quality Indicators

**Good Signs:**
- High reasoning coverage (100% is ideal)
- Longer average reasoning length (shows more thought)
- Low repetitive patterns
- Reasoning that actually relates to the question
- High quality scores (>0.5) even for "wrong" answers

**Areas for Improvement:**
- Low reasoning coverage
- Very short reasoning (< 20 chars)
- High repetitive patterns
- Reasoning that doesn't relate to the question
- Low quality scores for correct answers

### Example: PIQA at Step 48000

```
Accuracy: 0.6100 (305/500 correct)
Reasoning Statistics:
  - Has reasoning: 500/500 (100.0%) ✅ Good coverage
  - Average length: 136.9 chars ✅ Reasonable length
  - Repetitive patterns: 16 ⚠️ Some repetition (expected for small model)
```

## Key Insights to Look For

1. **Wrong Answers with Good Reasoning** ⭐ (Most Important!)
   - Use `--focus-wrong` to find these cases
   - These show where the model's reasoning might actually be better than the expected answer
   - Look for cases where model had valid alternative interpretations
   - Example: Model chose "candle wax" instead of "car wax" - both could work, model's reasoning was valid!

2. **Reasoning Development Over Time**
   - Does reasoning get longer/more detailed?
   - Does reasoning become less repetitive?
   - Does reasoning become more relevant to questions?
   - Do more "wrong" answers have good reasoning over time? (This could indicate model is developing better reasoning even when it disagrees with expected answers)

3. **Correct vs Incorrect Reasoning**
   - Are correct answers backed by good reasoning?
   - Are incorrect answers due to poor reasoning or valid alternative interpretations?
   - **Remember: sometimes the model's reasoning is better than the "correct" answer!**
   - Look for cases where model's answer makes sense even if it's not the expected one

4. **Benchmark-Specific Patterns**
   - Physical reasoning (PIQA): Does model understand cause-effect? Are there valid alternative methods?
   - Commonsense (Commonsense_QA, HellaSwag): Does model show real-world understanding? Are there multiple valid interpretations?
   - Science (ARC): Does model show logical reasoning? Are there alternative valid explanations?

5. **Repetitive Patterns**
   - Small models often get stuck in loops
   - Look for improvement over time
   - Note which types of questions trigger repetition
   - Quality score helps identify when repetition is actually a problem vs. when it's just stylistic

## Tips

- **Start with PIQA** - It's a good benchmark for physical reasoning
- **Use `--compare-steps`** to see development over time
- **Use `--samples 10`** to see more examples
- **Focus on cases where reasoning differs from correctness** - these are most interesting
- **Remember**: Repetition is expected for a small model learning to communicate

## Next Steps

After analyzing all benchmarks, you might want to:
1. Create a summary document comparing reasoning across benchmarks
2. Identify which benchmarks show best reasoning development
3. Note interesting cases where model's reasoning was better than expected answer
4. Track specific improvements over training steps

## Files Generated

The analysis script reads from:
- `.cache-nanochat/benchmark_reasoning/*_answers_step_*.json`

Each file contains:
- Task name and step
- Overall accuracy
- Array of answers with:
  - Question/query
  - Selected answer
  - Correct answer
  - Whether answer was correct
  - Model's reasoning


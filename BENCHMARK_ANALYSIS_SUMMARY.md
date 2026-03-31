# Benchmark Reasoning Analysis Summary

**Analysis Date:** January 3, 2026  
**Training Steps Analyzed:** 38000-50000  
**Total Benchmark Files:** 62  
**Full Analysis Output:** `benchmark_analysis_all.txt`

## Overview

This analysis compares model reasoning vs actual answers across all benchmarks and training steps, with special focus on cases where the model was marked "wrong" but had good reasoning (potentially better than the expected answer).

## Key Finding: Wrong Answers with Good Reasoning

Many benchmarks show a significant number of cases where the model was marked "wrong" but had valid, coherent reasoning that might actually be better than the expected answer.

## How to Use This Analysis

1. **View Full Analysis:**
   ```bash
   less benchmark_analysis_all.txt
   # or
   cat benchmark_analysis_all.txt | grep -A 20 "Wrong answer but GOOD reasoning"
   ```

2. **Focus on Specific Benchmark:**
   ```bash
   python scripts/analyze_benchmark_reasoning.py --benchmark piqa --step 50000 --focus-wrong --samples 10
   ```

3. **Compare Across Steps:**
   ```bash
   python scripts/analyze_benchmark_reasoning.py --benchmark piqa --compare-steps
   ```

## Key Findings: Wrong Answers with Good Reasoning (Step 50000)

**This is the most interesting finding!** Many cases where the model was marked "wrong" but had valid, coherent reasoning:

| Benchmark | Wrong but Good Reasoning | Total Cases | Percentage |
|-----------|-------------------------|-------------|------------|
| **hellaswag** | 350 | ~500 | ~70% |
| **arc_challenge** | 347 | ~500 | ~69% |
| **openbook_qa** | 319 | ~500 | ~64% |
| **commonsense_qa** | 306 | ~500 | ~61% |
| **arc_easy** | 231 | ~500 | ~46% |
| **boolq** | 218 | ~500 | ~44% |
| **piqa** | 166 | 500 | 33% |
| **agi_eval_lsat_ar** | 152 | 230 | 66% |

### Interpretation

These numbers suggest that:
- **Many "wrong" answers have valid reasoning** - The model's reasoning might actually be better than the expected answer in many cases
- **HellaSwag and ARC Challenge** show the highest rates (70% and 69%) - These benchmarks may have multiple valid interpretations
- **PIQA shows lower rate (33%)** - Physical reasoning questions might have more objectively correct answers

### Examples of Interesting Cases

The full analysis shows specific examples where:
- Model chose "candle wax" instead of "car wax" (both could work!)
- Model had valid alternative interpretations of questions
- Model's reasoning was coherent and relevant even when answer was "wrong"

## Analysis Results

See `benchmark_analysis_all.txt` for complete details. The file contains:
- Step-by-step comparisons for each benchmark
- Reasoning quality analysis for all benchmarks
- Sample cases of wrong answers with good reasoning
- Accuracy trends over time
- Reasoning development metrics
- Quality breakdowns (relevance, coherence, length, repetition)

## Next Steps

1. Review interesting cases where model's reasoning was good but answer was "wrong"
2. Identify patterns in reasoning quality across different benchmark types
3. Track how reasoning quality improves over training steps
4. Document cases where model's reasoning/answer might be better than expected


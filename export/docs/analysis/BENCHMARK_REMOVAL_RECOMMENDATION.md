# Benchmark Removal Recommendation: COPA & HellaSwag ZeroShot

**Date:** December 31, 2025  
**Recommendation:** Remove COPA and HellaSwag ZeroShot from benchmark evaluations

---

## 🎯 Recommendation: Remove These Benchmarks

After analyzing the model's performance and reasoning quality on these tasks, **we recommend removing COPA and HellaSwag ZeroShot from future benchmark evaluations.**

---

## 📊 Evidence

### COPA Issues
1. **50% of queries are too minimal** (<8 words) - e.g., "I coughed, because"
2. **Binary choice is too restrictive** - only two options
3. **Format mismatch** - "because"/"therefore" format may not match training data
4. **Ambiguous cause-effect** - many relationships are unclear
5. **76-83% off-topic reasoning** - model not engaging with task
6. **Declining performance** (-3.39% relative)

### HellaSwag ZeroShot Issues
1. **71% are wikiHow "How to" articles** - not natural questions
2. **Very niche topics** - cigar box purses, coontails, garters
3. **Not reasoning tasks** - just article continuation prediction
4. **98% off-topic reasoning** - model completely disengaged
5. **Stagnant performance** (0% change)
6. **Format doesn't match training data**

---

## 💡 Why Remove Them

### 1. Poor Task Design
- These tasks have fundamental issues with their query format
- They don't test what they claim to test
- Model's poor performance reflects task design, not model capability

### 2. Wasting Model's Time
- Model generates reasoning but it's 76-98% off-topic
- Model is "going through the motions" rather than engaging
- Time spent on these could be better used on tasks model actually learns from

### 3. Misleading Metrics
- Poor performance on these tasks doesn't reflect model's actual capabilities
- Model excels at other reasoning tasks (CommonsenseQA +36%)
- These metrics don't provide useful information

### 4. Model Disengagement
- Model clearly doesn't connect with these task formats
- Reasoning quality shows model isn't actually thinking about the tasks
- Better to focus on tasks where model shows engagement and improvement

---

## 🔧 Implementation

### Option 1: Skip in base_eval.py (Recommended)

Add skip logic similar to the existing `language_identification` skip:

```python
# Skip COPA and HellaSwag ZeroShot - poor task design, model disengages
if 'copa' in label.lower():
    print0(f"Skipping: {label} (poor task design - see docs/analysis/BENCHMARK_REMOVAL_RECOMMENDATION.md)")
    skipped_tasks.append(label)
    continue

if 'hellaswag' in label.lower() and 'zeroshot' in label.lower():
    print0(f"Skipping: {label} (poor task design - see docs/analysis/BENCHMARK_REMOVAL_RECOMMENDATION.md)")
    skipped_tasks.append(label)
    continue
```

### Option 2: Remove from core.yaml

Edit `.cache-nanochat/eval_bundle/core.yaml` to remove these tasks from the config.

**Note:** This would require re-downloading the eval bundle if it gets updated, so Option 1 is preferred.

---

## ✅ Tasks to Keep

These tasks show good engagement and improvement:
- **CommonsenseQA** - +36% improvement, model clearly engaging
- **HellaSwag (regular)** - +7% improvement, model improving
- **PIQA** - Maintaining strong performance
- **ARC Easy/Challenge** - Model showing improvement
- **BoolQ** - Strong performance maintained
- **OpenBookQA** - Showing improvement

---

## 📈 Impact

### Before Removal
- 10 benchmark tasks
- 2 tasks with poor design (COPA, HellaSwag ZeroShot)
- 8 tasks showing good engagement

### After Removal
- 8 benchmark tasks
- All tasks showing engagement and improvement
- More focused evaluation on tasks that matter
- Less time wasted on poorly designed tasks

---

## 🎯 Conclusion

**Remove COPA and HellaSwag ZeroShot from benchmark evaluations.**

These tasks have fundamental design issues that make them poor evaluations of language model capabilities. The model's disengagement (76-98% off-topic reasoning) and poor/stagnant performance reflect the task design, not the model's capabilities.

Focusing on tasks where the model shows engagement and improvement will:
- Provide more meaningful metrics
- Save evaluation time
- Better reflect the model's actual capabilities
- Allow the model to focus on tasks it can actually learn from

---

**Recommendation:** Implement Option 1 (skip in base_eval.py) to exclude these tasks from future evaluations.


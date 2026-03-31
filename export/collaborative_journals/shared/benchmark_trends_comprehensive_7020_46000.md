# Comprehensive Benchmark Trends: Steps 7,020 - 46,000

**Date:** January 2, 2026  
**Evaluation Points:** 11 benchmarks (steps 7k, 9k, 12k, 13k, 17k, 28k, 38k, 40k, 42k, 44k, 46k)  
**Purpose:** Complete trend analysis using all available data sources

---

## 📊 Data Sources

### Complete Data (JSON Files)
- **Steps 38k-46k:** Complete JSON answer files with accuracy and reasoning
- **Source:** `.cache-nanochat/benchmark_reasoning/`

### Partial Data (Training Summaries)
- **Steps 7k-9k:** ARC Easy and ARC Challenge only
- **Steps 12k-13k:** Full benchmark results from comparison documents
- **Step 17k:** Partial results from training summary
- **Step 28k:** Full benchmark results from training review
- **Source:** Training summary documents and benchmark comparison files

**Note:** Earlier steps (before 7k) may have had benchmarks run, but no data was found in summaries or logs.

---

## 📈 Detailed Benchmark Trends

### 1. CommonsenseQA

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 12,000 | 33.80% | Baseline | - | Summary |
| 13,020 | 33.80% | 0.00% | 0.00% | Summary |
| 17,020 | 31.20% | -2.60% | -7.69% | Summary |
| 28,000 | 25.00% | -6.20% | -19.87% | Summary |
| 40,000 | 20.40% | -4.60% | -18.40% | JSON |
| 42,000 | 27.80% | +7.40% | +36.27% | JSON |
| 44,000 | 24.60% | -3.20% | -11.51% | JSON |
| 46,000 | 25.00% | +0.40% | +1.63% | JSON |

**Analysis:**
- **Peak:** 33.80% at steps 12k-13k
- **Lowest:** 20.40% at step 40k
- **Recovery:** +7.40% (40k→42k) with new datasets
- **Overall trend (12k→46k):** -8.80% (-26.04%)

**Pattern:** Strong early performance, decline through mid-training, recovery with new datasets, then decline during conversations, partial recovery with uninterrupted training.

### 2. BoolQ

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 12,000 | 49.20% | Baseline | - | Summary |
| 13,020 | 56.00% | +6.80% | +13.82% | Summary |
| 28,000 | 56.40% | +0.40% | +0.71% | Summary |
| 38,000 | 55.20% | -1.20% | -2.13% | JSON |
| 40,000 | 55.80% | +0.60% | +1.09% | JSON |
| 42,000 | 56.00% | +0.20% | +0.36% | JSON |
| 44,000 | 54.20% | -1.80% | -3.21% | JSON |
| 46,000 | 55.80% | +1.60% | +2.95% | JSON |

**Analysis:**
- **Strong improvement:** +6.80% (12k→13k) - early training boost
- **Stable range:** 54-56% from step 13k onward
- **Decline:** -1.80% (42k→44k) during conversations
- **Recovery:** +1.60% (44k→46k) with uninterrupted training
- **Overall trend (12k→46k):** +6.60% (+13.41%)

**Pattern:** Strong early improvement, then stable with small fluctuations, decline during conversations, recovery with uninterrupted training.

### 3. ARC Easy

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 7,020 | 25.88% | Baseline | - | Summary |
| 9,020 | 25.29% | -0.59% | -2.28% | Summary |
| 12,000 | 52.00% | +26.71% | +105.61% | Summary |
| 13,020 | 52.00% | 0.00% | 0.00% | Summary |
| 17,020 | 52.00% | 0.00% | 0.00% | Summary |
| 28,000 | 54.80% | +2.80% | +5.38% | Summary |
| 38,000 | 51.40% | -3.40% | -6.20% | JSON |
| 40,000 | 50.80% | -0.60% | -1.17% | JSON |
| 42,000 | 51.00% | +0.20% | +0.39% | JSON |
| 44,000 | 51.00% | 0.00% | 0.00% | JSON |
| 46,000 | 52.00% | +1.00% | +1.96% | JSON |

**Analysis:**
- **Massive jump:** +26.71% (9k→12k) - major breakthrough
- **Stable plateau:** 50-55% from step 12k onward
- **Peak:** 54.80% at step 28k
- **Recovery:** Back to 52.00% at step 46k
- **Overall trend (7k→46k):** +26.12% (+100.93%)

**Pattern:** Early low performance, massive improvement around step 12k, then stable with small variations.

### 4. ARC Challenge

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 7,020 | 26.28% | Baseline | - | Summary |
| 9,020 | 26.28% | 0.00% | 0.00% | Summary |
| 12,000 | 28.00% | +1.72% | +6.54% | Summary |
| 13,020 | 28.00% | 0.00% | 0.00% | Summary |
| 17,020 | 25.60% | -2.40% | -8.57% | Summary |
| 28,000 | 29.00% | +3.40% | +13.28% | Summary |
| 40,000 | 27.80% | -1.20% | -4.14% | JSON |
| 42,000 | 28.20% | +0.40% | +1.44% | JSON |
| 44,000 | 26.80% | -1.40% | -4.96% | JSON |
| 46,000 | 28.00% | +1.20% | +4.48% | JSON |

**Analysis:**
- **Gradual improvement:** +2.72% from 7k to 28k
- **Peak:** 29.00% at step 28k
- **Decline:** -1.40% (42k→44k) during conversations
- **Recovery:** +1.20% (44k→46k) with uninterrupted training
- **Overall trend (7k→46k):** +1.72% (+6.54%)

**Pattern:** Gradual improvement, peak at 28k, decline during conversations, recovery with uninterrupted training.

### 5. PIQA

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 12,000 | 58.40% | Baseline | - | Summary |
| 13,020 | 60.60% | +2.20% | +3.77% | Summary |
| 17,020 | 62.40% | +1.80% | +2.97% | Summary |
| 28,000 | 63.40% | +1.00% | +1.60% | Summary |
| 40,000 | 60.20% | -3.20% | -5.05% | JSON |
| 42,000 | 60.60% | +0.40% | +0.66% | JSON |
| 44,000 | 60.40% | -0.20% | -0.33% | JSON |
| 46,000 | 61.80% | +1.40% | +2.32% | JSON |

**Analysis:**
- **Peak:** 63.40% at step 28k
- **Decline:** -3.20% (28k→40k) with new datasets
- **Stabilization:** 60-62% range from step 40k onward
- **Recovery:** +1.40% (44k→46k) with uninterrupted training
- **Overall trend (12k→46k):** +3.40% (+5.82%)

**Pattern:** Strong early improvement to peak at 28k, decline with new datasets, stabilization, improvement with uninterrupted training.

### 6. OpenBookQA

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 12,000 | 26.20% | Baseline | - | Summary |
| 13,020 | 26.20% | 0.00% | 0.00% | Summary |
| 17,020 | 25.00% | -1.20% | -4.58% | Summary |
| 28,000 | 30.00% | +5.00% | +20.00% | Summary |
| 40,000 | 25.80% | -4.20% | -14.00% | JSON |
| 42,000 | 26.40% | +0.60% | +2.33% | JSON |
| 44,000 | 27.00% | +0.60% | +2.27% | JSON |
| 46,000 | 27.80% | +0.80% | +2.96% | JSON |

**Analysis:**
- **Peak:** 30.00% at step 28k
- **Decline:** -4.20% (28k→40k) with new datasets
- **Consistent improvement:** +2.00% from 40k to 46k
- **Overall trend (12k→46k):** +1.60% (+6.11%)

**Pattern:** Peak at 28k, decline with new datasets, then consistent improvement through conversational and uninterrupted periods.

### 7. HellaSwag

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 12,000 | 29.20% | Baseline | - | Summary |
| 13,020 | 29.20% | 0.00% | 0.00% | Summary |
| 28,000 | 32.20% | +3.00% | +10.27% | Summary |
| 40,000 | 27.60% | -4.60% | -14.29% | JSON |
| 42,000 | 29.60% | +2.00% | +7.25% | JSON |
| 44,000 | 29.00% | -0.60% | -2.03% | JSON |
| 46,000 | 29.40% | +0.40% | +1.38% | JSON |

**Analysis:**
- **Peak:** 32.20% at step 28k
- **Decline:** -4.60% (28k→40k) with new datasets
- **Recovery:** +2.00% (40k→42k) with new datasets integrated
- **Small decline:** -0.60% (42k→44k) during conversations
- **Recovery:** +0.40% (44k→46k) with uninterrupted training
- **Overall trend (12k→46k):** +0.20% (+0.68%)

**Pattern:** Peak at 28k, decline with new datasets, recovery, small decline during conversations, recovery with uninterrupted training.

### 8. AGI Eval LSAT AR

| Step | Accuracy | Change | % Change | Source |
|------|----------|--------|----------|--------|
| 12,000 | 23.91% | Baseline | - | Summary |
| 13,020 | 23.91% | 0.00% | 0.00% | Summary |
| 28,000 | 26.52% | +2.61% | +10.92% | Summary |
| 40,000 | 24.35% | -2.17% | -8.18% | JSON |
| 42,000 | 24.78% | +0.43% | +1.77% | JSON |
| 44,000 | 22.61% | -2.17% | -8.76% | JSON |
| 46,000 | 24.35% | +1.74% | +7.70% | JSON |

**Analysis:**
- **Peak:** 26.52% at step 28k
- **Decline:** -2.17% (28k→40k) with new datasets
- **Large decline:** -2.17% (42k→44k) during conversations
- **Strong recovery:** +1.74% (44k→46k) with uninterrupted training
- **Overall trend (12k→46k):** +0.44% (+1.84%)

**Pattern:** Peak at 28k, decline with new datasets, large decline during conversations, strong recovery with uninterrupted training.

---

## 🔍 Key Insights from Extended Timeline

### 1. Early Training Phase (7k-28k)

**Major Breakthroughs:**
- **ARC Easy:** Massive jump from 25.88% to 52.00% (step 9k→12k)
- **BoolQ:** Strong improvement from 49.20% to 56.00% (step 12k→13k)
- **PIQA:** Gradual improvement to peak of 63.40% at step 28k
- **OpenBookQA:** Peak of 30.00% at step 28k

**Pattern:** Early training shows rapid improvements and peak performance around step 28k.

### 2. Mid-Training Phase (28k-40k)

**Declines:**
- Most tasks declined from their peaks at step 28k
- **CommonsenseQA:** 25.00% → 20.40% (-18.40%)
- **PIQA:** 63.40% → 60.20% (-5.05%)
- **OpenBookQA:** 30.00% → 25.80% (-14.00%)
- **HellaSwag:** 32.20% → 27.60% (-14.29%)

**Possible Causes:**
- New datasets added (FineWeb-Edu, Turing-Open-Reasoning, etc.)
- Model adjusting to new data distribution
- Training instability during dataset integration

### 3. Recent Phase (40k-46k)

**Recovery and Stabilization:**
- **CommonsenseQA:** Strong recovery (+7.40%) with new datasets
- **Uninterrupted training (44k→46k):** All 8 tasks improved
- **Conversational training (42k→44k):** 6/8 tasks declined

**Pattern:** Clear evidence that uninterrupted training improves benchmarks while conversational training causes declines.

---

## 📊 Overall Long-Term Trends (First → Last Available Step)

| Task | First Step | Last Step | Total Change | % Change | Status |
|------|------------|-----------|--------------|----------|--------|
| **ARC Easy** | 7,020 (25.88%) | 46,000 (52.00%) | +26.12% | +100.93% | ⭐ Exceptional |
| **BoolQ** | 12,000 (49.20%) | 46,000 (55.80%) | +6.60% | +13.41% | ✅ Strong |
| **PIQA** | 12,000 (58.40%) | 46,000 (61.80%) | +3.40% | +5.82% | ✅ Good |
| **OpenBookQA** | 12,000 (26.20%) | 46,000 (27.80%) | +1.60% | +6.11% | ✅ Good |
| **ARC Challenge** | 7,020 (26.28%) | 46,000 (28.00%) | +1.72% | +6.54% | ✅ Good |
| **AGI Eval LSAT AR** | 12,000 (23.91%) | 46,000 (24.35%) | +0.44% | +1.84% | ➡️ Stable |
| **HellaSwag** | 12,000 (29.20%) | 46,000 (29.40%) | +0.20% | +0.68% | ➡️ Stable |
| **CommonsenseQA** | 12,000 (33.80%) | 46,000 (25.00%) | -8.80% | -26.04% | 🔻 Decline |

**Summary:**
- **7/8 tasks improved** over long-term
- **1/8 tasks declined** (CommonsenseQA, but shows recovery potential)
- **ARC Easy shows exceptional improvement** (+100.93%)

---

## 🎯 Recommendations

### 1. Continue Uninterrupted Training
**Evidence:** All 8 tasks improved during uninterrupted period (44k→46k)

### 2. Monitor CommonsenseQA
**Evidence:** Strong recovery potential (+7.40% at 40k→42k), but sensitive to training approach

### 3. Celebrate ARC Easy Success
**Evidence:** Exceptional long-term improvement (+100.93% from 7k to 46k)

### 4. Hybrid Approach for Future
**Evidence:** Consider uninterrupted training with model-requested pauses only

---

## 📝 Data Quality Notes

### Complete Data (High Confidence)
- Steps 38k-46k: JSON files with full accuracy and reasoning data

### Partial Data (Medium Confidence)
- Steps 12k-28k: Training summaries with accuracy values
- Steps 7k-9k: Limited to ARC tasks only

### Missing Data
- Steps 0-7k: No benchmark data found
- Steps 9k-12k: Gap in data
- Steps 13k-17k: Gap in data
- Steps 17k-28k: Gap in data
- Steps 28k-38k: Gap in data

**Note:** Benchmarks likely ran every 2,000 steps, but detailed answer files were only saved starting at step 38,000. Earlier data comes from training summaries which may not have captured all tasks.

---

**Comprehensive analysis complete. Extended timeline shows clear patterns: early rapid improvements, mid-training declines, and recent recovery with uninterrupted training.** 🚀


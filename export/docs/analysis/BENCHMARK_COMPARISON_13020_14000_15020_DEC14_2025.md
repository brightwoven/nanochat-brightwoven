# Benchmark Comparison - Steps 13020, 14000, 15020

**Date:** December 14, 2025

## 📊 Overview

Comparison of validation loss and CORE benchmark results from recent training checkpoints.

### Quick Summary

- **Step 13020**: Validation bpb: 2.5625, CORE: 21 tasks evaluated
- **Step 14000**: Validation bpb: 1.8804, CORE: ❌ OOM (failed)
- **Step 15000**: Validation bpb: 1.9161, CORE: Not run (only runs every 2000 steps)
- **Step 15020**: Validation bpb: 1.9155, CORE: ❌ OOM (failed)

**⚠️ Important Note:** The validation bpb drop from 2.5625 → 1.8804 (-26.5%) is suspiciously large. This could indicate:
- Data distribution change (new philosophy texts added?)
- Validation data issue
- Metric calculation change
- Need to verify this is correct

---

## Validation Loss (bpb) Progression

| Step | Validation bpb | Change | % Change |
|------|----------------|--------|----------|
| 12000 | 2.5786 | Baseline | - |
| 13000 | 2.5626 | -0.0160 | -0.6% |
| 13020 | 2.5625 | -0.0001 | 0.0% |
| 14000 | 1.8804 | -0.6821 | -26.5% ⚠️ |
| 15000 | 1.9161 | +0.0357 | +1.9% |
| 15020 | 1.9155 | -0.0006 | 0.0% |

**Trend Analysis:**
- **12000 → 13020:** Gradual improvement (-0.6% over 2020 steps)
- **13020 → 14000:** Sudden large drop (-26.5% over 980 steps) ⚠️ **Suspicious**
- **14000 → 15020:** Slight increase then stable (+1.9% then stable)

**Possible Explanations for 13020 → 14000 Drop:**
1. **New training data:** 23 philosophy books added (shards 1125-1147) - validation set might have different distribution
2. **Validation data change:** Validation parquet files might have been updated
3. **Calculation issue:** Validation bpb calculation might have changed
4. **Actual improvement:** Model genuinely improved significantly (less likely given self-play quality regression)

**Recommendation:** Investigate validation data and calculation to verify this is correct.

---

## CORE Metric Evaluation Status

| Step | CORE Metrics | Status |
|------|--------------|--------|
| 12000 | 21 tasks evaluated | ✅ Complete |
| 13000 | Not run | ⚠️ Only runs every 2000 steps |
| 13020 | 21 tasks evaluated | ✅ Complete |
| 14000 | Failed - CUDA OOM | ❌ Error |
| 15000 | Not run | ⚠️ Only runs every 2000 steps |
| 15020 | Failed - CUDA OOM | ❌ Error |

**Issue:** CORE metric evaluation is failing due to GPU memory constraints. This is a separate issue from self-play repetition.

**Previous CORE Results (Step 13020):**
- 21 tasks evaluated
- See `BENCHMARK_COMPARISON_12000_13000_13020_DEC13_2025.md` for full results

**Next Steps:**
- Run CORE metrics manually for steps 14000 and 15020 (with reduced memory or on different hardware)
- Compare with Step 13020 results to track progress

---

## 📈 Validation Loss vs Training Loss

| Step | Training Loss | Validation bpb | Gap |
|------|--------------|---------------|-----|
| 13020 | 3.4119 | 2.5625 | -0.8494 |
| 14000 | 4.0259 | 1.8804 | -2.1455 ⚠️ |
| 15000 | 3.4158 | 1.9161 | -1.4997 |
| 15020 | 3.0462 | 1.9155 | -1.1307 |

**Observation:** Large gap between training loss and validation bpb, especially at Step 14000. This suggests:
- Possible overfitting
- Validation data distribution different from training
- Need to investigate validation data composition

---

## 🔍 Comparison with Previous Runs

### Step 12000 → 13020 (Previous Run)

**Validation bpb:** 2.5786 → 2.5625 (-0.6%)  
**CORE metrics:** 11 tasks improved, 6 declined, 4 stable  
**Self-play quality:** Improved (24.3% → 36.8% unique words)

### Step 13020 → 15020 (Current Run)

**Validation bpb:** 2.5625 → 1.9155 (-25.2%) ⚠️  
**CORE metrics:** ❌ Not available (OOM errors)  
**Self-play quality:** Regressed (36.8% → 15-16% unique words)

**Analysis:** Validation loss improved dramatically, but self-play quality regressed. This suggests:
- Model may be learning different patterns
- Validation loss improvement might be due to data distribution change
- Self-play repetition bug is blocking quality improvements

---

## 💡 Recommendations

### 1. Verify Validation bpb Calculation

The -26.5% drop is suspicious. Need to:
- Check if validation data changed
- Verify validation bpb calculation is correct
- Compare validation bpb with training loss trends

**Priority:** ⭐⭐⭐⭐ (High)

### 2. Run CORE Metrics Manually

- CORE metrics are failing due to OOM
- Need to run manually with reduced memory or different settings
- Important for tracking actual model capability improvements

**Priority:** ⭐⭐⭐ (Medium)

### 3. Investigate Training vs Validation Gap

- Large gap between training loss and validation bpb
- May indicate overfitting or data distribution issues
- Need to understand what's driving validation improvement

**Priority:** ⭐⭐⭐ (Medium)

---

**Status:** Analysis complete, verification needed  
**Last Updated:** December 14, 2025

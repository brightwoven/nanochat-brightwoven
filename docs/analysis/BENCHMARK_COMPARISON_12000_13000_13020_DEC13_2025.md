# Benchmark Comparison - Steps 12000, 13000, 13020
**Date:** December 13, 2025

## 📊 Overview

Comparison of CORE benchmark results from the last 3 training checkpoints.

### Quick Summary

- **Step 12000**: 21 tasks evaluated, validation bpb: 2.5786
- **Step 13000**: No CORE metrics (only validation bpb: 2.5626)
- **Step 13020**: 21 tasks evaluated, validation bpb: 2.5625

**Overall Progress (12000 → 13020):**
- ✅ **11 tasks improved** (52%)
- ⚠️ **6 tasks declined** (29%)
- ➡️ **4 tasks stable** (19%)
- **Validation loss improved**: 2.5786 → 2.5625 (-0.6%)

**Top Improvements:**
1. `boolq`: +13.8% (0.4920 → 0.5600)
2. `coqa`: +35.0% relative (0.0400 → 0.0540)
3. `bigbench_operators`: +29.4% relative (0.0810 → 0.1048)
4. `piqa`: +3.8% (0.5840 → 0.6060)
5. `copa`: +3.5% (0.5700 → 0.5900)

---

## Step 12000 Results

**Validation bpb:** 2.5786  
**Checkpoint saved:** December 13, 16:29

| Task | Accuracy | Centered |
|------|----------|----------|
| hellaswag_zeroshot | 0.3060 | 0.0747 |
| jeopardy | 0.0020 | 0.0020 |
| bigbench_qa_wikidata | 0.2860 | 0.2860 |
| arc_easy | 0.5200 | 0.3600 |
| arc_challenge | 0.2800 | 0.0400 |
| copa | 0.5700 | 0.1400 |
| commonsense_qa | 0.3380 | 0.1725 |
| piqa | 0.5840 | 0.1680 |
| openbook_qa | 0.2620 | 0.0160 |
| lambada_openai | 0.1980 | 0.1980 |
| hellaswag | 0.2920 | 0.0560 |
| winograd | 0.5531 | 0.1062 |
| winogrande | 0.5160 | 0.0320 |
| bigbench_dyck_languages | 0.0600 | 0.0600 |
| agi_eval_lsat_ar | 0.2391 | 0.0489 |
| bigbench_cs_algorithms | 0.3640 | 0.3640 |
| bigbench_operators | 0.0810 | 0.0810 |
| bigbench_repeat_copy_logic | 0.0000 | 0.0000 |
| squad | 0.0040 | 0.0040 |
| coqa | 0.0400 | 0.0400 |
| boolq | 0.4920 | -0.3368 |
| bigbench_language_identification | ❌ OOM | - |

---

## Step 13000 Results

**Validation bpb:** 2.5626  
**Checkpoint saved:** December 13, 18:38

*Note: Step 13000 did not run CORE metrics (only runs every 2000 steps or at final step). Only validation bpb available.*

---

## Step 13020 Results (Final)

**Validation bpb:** 2.5625  
**Checkpoint saved:** December 13, 18:48

| Task | Accuracy | Centered |
|------|----------|----------|
| hellaswag_zeroshot | 0.3000 | 0.0667 |
| jeopardy | 0.0000 | 0.0000 |
| bigbench_qa_wikidata | 0.2900 | 0.2900 |
| arc_easy | 0.5320 | 0.3760 |
| arc_challenge | 0.2720 | 0.0293 |
| copa | 0.5900 | 0.1800 |
| commonsense_qa | 0.3440 | 0.1800 |
| piqa | 0.6060 | 0.2120 |
| openbook_qa | 0.2660 | 0.0213 |
| lambada_openai | 0.2180 | 0.2180 |
| hellaswag | 0.2780 | 0.0373 |
| winograd | 0.5641 | 0.1282 |
| winogrande | 0.5120 | 0.0240 |
| bigbench_dyck_languages | 0.0360 | 0.0360 |
| agi_eval_lsat_ar | 0.2522 | 0.0652 |
| bigbench_cs_algorithms | 0.3640 | 0.3640 |
| bigbench_operators | 0.1048 | 0.1048 |
| bigbench_repeat_copy_logic | 0.0000 | 0.0000 |
| squad | 0.0080 | 0.0080 |
| coqa | 0.0540 | 0.0540 |
| boolq | 0.5600 | -0.1579 |
| bigbench_language_identification | ❌ OOM | - |

---

## 📊 Side-by-Side Comparison Table

| Task | Step 12000 | Step 13020 | Change | % Change |
|------|------------|------------|--------|----------|
| arc_easy | 0.5200 | 0.5320 | +0.0120 | +2.3% |
| arc_challenge | 0.2800 | 0.2720 | -0.0080 | -2.9% |
| boolq | 0.4920 | 0.5600 | +0.0680 | +13.8% |
| bigbench_cs_algorithms | 0.3640 | 0.3640 | 0.0000 | 0.0% |
| bigbench_dyck_languages | 0.0600 | 0.0360 | -0.0240 | -40.0% |
| bigbench_operators | 0.0810 | 0.1048 | +0.0238 | +29.4% |
| bigbench_qa_wikidata | 0.2860 | 0.2900 | +0.0040 | +1.4% |
| bigbench_repeat_copy_logic | 0.0000 | 0.0000 | 0.0000 | 0.0% |
| commonsense_qa | 0.3380 | 0.3440 | +0.0060 | +1.8% |
| copa | 0.5700 | 0.5900 | +0.0200 | +3.5% |
| coqa | 0.0400 | 0.0540 | +0.0140 | +35.0% |
| hellaswag | 0.2920 | 0.2780 | -0.0140 | -4.8% |
| hellaswag_zeroshot | 0.3060 | 0.3000 | -0.0060 | -2.0% |
| jeopardy | 0.0020 | 0.0000 | -0.0020 | -100.0% |
| lambada_openai | 0.1980 | 0.2180 | +0.0200 | +10.1% |
| openbook_qa | 0.2620 | 0.2660 | +0.0040 | +1.5% |
| piqa | 0.5840 | 0.6060 | +0.0220 | +3.8% |
| squad | 0.0040 | 0.0080 | +0.0040 | +100.0% |
| winograd | 0.5531 | 0.5641 | +0.0110 | +2.0% |
| winogrande | 0.5160 | 0.5120 | -0.0040 | -0.8% |
| agi_eval_lsat_ar | 0.2391 | 0.2522 | +0.0131 | +5.5% |
| bigbench_language_identification | ❌ OOM | ❌ OOM | - | - |

**Validation bpb:** 2.5786 → 2.5625 (-0.0161, -0.6%)

---

## 📈 Key Changes (12000 → 13020)

### Improvements:
- **arc_easy**: 0.5200 → 0.5320 (+0.0120, +2.3%)
- **copa**: 0.5700 → 0.5900 (+0.0200, +3.5%)
- **piqa**: 0.5840 → 0.6060 (+0.0220, +3.8%)
- **boolq**: 0.4920 → 0.5600 (+0.0680, +13.8%)
- **winograd**: 0.5531 → 0.5641 (+0.0110, +2.0%)
- **bigbench_operators**: 0.0810 → 0.1048 (+0.0238, +29.4%)
- **coqa**: 0.0400 → 0.0540 (+0.0140, +35.0%)

### Declines:
- **hellaswag_zeroshot**: 0.3060 → 0.3000 (-0.0060, -2.0%)
- **arc_challenge**: 0.2800 → 0.2720 (-0.0080, -2.9%)
- **hellaswag**: 0.2920 → 0.2780 (-0.0140, -4.8%)
- **winogrande**: 0.5160 → 0.5120 (-0.0040, -0.8%)
- **commonsense_qa**: 0.3380 → 0.3440 (+0.0060, +1.8%) *slight improvement*

### Stable:
- **bigbench_cs_algorithms**: 0.3640 (no change)
- **bigbench_repeat_copy_logic**: 0.0000 (no change)
- **jeopardy**: 0.0020 → 0.0000 (essentially zero)

---

## 💡 Observations

1. **Overall Progress**: Most tasks show improvement or stability over 1,020 steps
2. **Best Improvements**: 
   - `boolq`: +13.8% (significant improvement)
   - `coqa`: +35.0% (relative improvement, though still low)
   - `bigbench_operators`: +29.4% (relative improvement)
3. **Validation Loss**: Improved from 2.5786 → 2.5625 (-0.0161)
4. **Memory Issues**: `bigbench_language_identification` consistently fails with OOM at both checkpoints

---

**Status:** Comparison complete  
**Last Updated:** December 13, 2025

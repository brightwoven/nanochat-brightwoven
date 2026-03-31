# Why Contamination Happened - Root Cause Analysis

**Date:** January 26, 2026  
**Issue:** Physics training data contamination in steps 78000-80000

---

## What Data Was Used in 78000-80000?

**Confirmed:** The 78000-80000 run (Pass 3) was using:
- **Directory:** `.cache-nanochat/linear_data/physics_complete`
- **Files:** 8,586 parquet files
- **Source:** Filtered from `.cache-nanochat/linear_data/physics` (9,477 files)

**Training Log Evidence:**
```
[DataLoader] Using custom data directory: 
$NANOCHAT_ROOT/.cache-nanochat/linear_data/physics_complete
[DataLoader] Found 8585 parquet file(s) for train split
```

---

## How Did Contamination Get Into physics_complete?

### The Filtering Process

1. **Source Data:** `.cache-nanochat/linear_data/physics` (9,477 files)
   - This was the original linear physics dataset
   - **Already contained contaminated files** from the original data source

2. **Filtering Script:** `scripts/filter_linear_physics_complete.py`
   - **Input:** `physics` directory (9,477 files)
   - **Output:** `physics_complete` directory (8,586 files)
   - **Method:** Keyword matching with expanded physics keywords

3. **The Fatal Flaw:** The filtering script **ONLY checks for positive keywords** (physics keywords) and **DOES NOT exclude negative keywords** (contamination keywords).

### Why Contaminated Files Passed Through

The filtering logic works like this:

```python
def check_keyword_match(text: str, keywords: List[str], min_matches: int = 2) -> bool:
    # Checks if text contains at least 2 physics keywords
    # Returns True if matches, False otherwise
    # NO CHECK FOR CONTAMINATION KEYWORDS!
```

**Example:** A file about "Roman battles and war" might contain:
- ✅ "force" (as in "force of arms")
- ✅ "energy" (as in "energy of battle")
- ✅ "work" (as in "work of war")
- ✅ "motion" (as in "motion of troops")
- ✅ "action" (as in "military action")

**Result:** The file passes the filter because it contains 5+ physics keywords, even though it's actually about Roman history, not physics!

### The Problem

**The filtering script is too permissive:**
- It includes ANY file that has 2+ physics keywords
- It doesn't check if the file is actually ABOUT physics
- It doesn't exclude files with contamination keywords
- It doesn't verify physics keyword density vs. contamination keyword density

**Contaminated files that passed:**
- `shard_00005_antislavery movement in americ.parquet` - Contains "force", "energy", "work", "action" (12 physics keywords found!)
- `shard_00013_39th north carolina infantry r.parquet` - Contains "force", "motion", "energy" (7 physics keywords found!)
- `shard_00094_roman being drawn into disadva.parquet` - Contains "force", "work", "action" (6 physics keywords found!)

All of these files contain physics keywords in non-physics contexts, so they passed the filter.

---

## Where Did the Original Contamination Come From?

The contamination was already present in the source dataset (`.cache-nanochat/linear_data/physics`). This likely came from:

1. **Original Data Source:** The base dataset (FineWeb-Edu or similar) contains diverse educational content
2. **Initial Filtering:** The original physics filtering was too broad and included:
   - Historical texts that mention physics concepts
   - Educational materials that discuss physics alongside other topics
   - Documents that use physics terminology in non-physics contexts

3. **No Negative Filtering:** The original filtering process didn't exclude non-physics topics

---

## The Cascade of Failures

1. **Original Data:** Contained mixed content (physics + history + essays + etc.)
2. **Initial Filtering:** Only checked for physics keywords, didn't exclude non-physics
3. **Linear Reorganization:** Preserved contaminated files (just reorganized them)
4. **Complete Dataset Filtering:** Same mistake - only positive keywords, no negative exclusions
5. **Training:** Model trained on contaminated data for 3 passes (74000-80000)
6. **Result:** Model learned to generate essays, financial statements, history, etc.

---

## Why It Got Worse in Pass 3 (78000-80000)

The contamination became more apparent in Pass 3 because:

1. **Third Pass:** The model had seen the same contaminated data 3 times
2. **Pattern Reinforcement:** Contamination patterns became more strongly encoded
3. **Overfitting:** The model started to overfit to the contamination patterns
4. **Activation Issues:** Repeated exposure to non-physics content caused activation patterns to diverge

---

## The Fix

To prevent this in the future:

1. **Add Negative Keyword Filtering:**
   - Exclude files with contamination keywords (essay, war, slavery, roman, etc.)
   - Check contamination keyword density
   - Reject files with high contamination density

2. **Improve Positive Keyword Matching:**
   - Require higher physics keyword density
   - Check keyword context (are they actually about physics?)
   - Require minimum physics keyword ratio vs. total words

3. **Content-Based Filtering:**
   - Use semantic analysis, not just keyword matching
   - Check if the document is actually ABOUT physics
   - Verify topic coherence

4. **Validation:**
   - Run contamination checks before training
   - Sample and verify filtered datasets
   - Monitor for contamination during data preparation

---

## Summary

**What happened:**
- 78000-80000 run used `physics_complete` dataset (8,586 files)
- `physics_complete` was created by filtering `physics` dataset (9,477 files)
- Filtering script only checked for positive keywords (physics keywords)
- Contaminated files passed because they contained physics keywords in non-physics contexts
- Original `physics` dataset was already contaminated from source data

**Root cause:**
- Filtering script is too permissive (only positive keywords, no negative exclusions)
- No validation of actual content vs. keyword matches
- Original data source contained mixed content

**Solution:**
- Add negative keyword filtering
- Improve keyword matching logic
- Add content validation
- Run contamination checks before training

---

**Status:** Root cause identified  
**Action Required:** Fix filtering script and re-create clean dataset

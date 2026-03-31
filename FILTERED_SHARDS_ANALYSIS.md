# Filtered Shards Analysis

**Date:** January 5, 2025  
**Filtered Shards:** 114 shards (out of 420 processed so far)  
**Status:** Filtering still in progress (~905 shards remaining, ~19-20 hours estimated)

## Summary Statistics

- **Total Documents:** 170 documents
- **Total Size:** 21.34 MB
- **Average Document Length:** 328,279 characters (very long!)
- **Min Document Length:** 55,347 characters
- **Max Document Length:** 599,737 characters
- **Estimated Tokens:** ~14 million tokens
- **Batches (at 32K tokens/batch):** ~436 batches
- **Epochs (at 1000 steps):** ~0.4 epochs

## Concept Coverage

**All documents match all three categories:**
- Communication: 170 documents (100%)
- Physics: 170 documents (100%)
- Fiction: 170 documents (100%)
- Mixed (multiple categories): 170 documents (100%)

**Top Concept Matches:**
- `force`: 170 documents (100%)
- `story`: 170 documents (100%)
- `physical`: 169 documents (99.4%)
- `motion`: 169 documents (99.4%)
- `character`: 169 documents (99.4%)

## Assessment

### ⚠️ **LOW document count for focused training**

**Issues:**
1. **Very few documents:** Only 170 documents across 114 shards (average 1.5 documents per shard)
2. **Low diversity:** All documents match all three concept categories, suggesting they're very general/mixed content
3. **Very long documents:** Average 328K characters per document - these are likely full articles or book chapters
4. **Limited training data:** ~14M tokens is only ~0.4 epochs at 1000 steps - not enough for a focused training run

**What this means:**
- The documents are highly relevant (they match all concepts), but there aren't enough of them
- The match score (0.15) might be too restrictive, filtering out too many documents
- We're getting quality over quantity, but we need more quantity for training

## Recommendations

### Option 1: **Continue filtering** (current approach)
- **Pros:** Will eventually get more documents
- **Cons:** Takes ~19-20 more hours, may still not get enough documents
- **Best for:** If you want to wait and see what we get

### Option 2: **Lower the match score** (optimize current approach)
- **Action:** Reduce `--min-match-score` from 0.15 to 0.10 or 0.08
- **Pros:** Will get more documents faster, still focused on relevant content
- **Cons:** May include less relevant documents
- **Best for:** If you want more documents quickly

### Option 3: **Use what we have + supplement**
- **Action:** Use the 114 shards we have, but supplement with more focused filtering
- **Pros:** Can start training sooner
- **Cons:** May not have enough data for complete concept coverage
- **Best for:** If you want to test the focused training approach

### Option 4: **Rethink the filtering approach**
- **Action:** Instead of filtering all shards, filter specific shard ranges or use a different strategy
- **Ideas:**
  - Filter first 500 shards only (faster)
  - Use a two-pass approach: quick scan for high-match shards, then detailed filtering
  - Filter by document length (shorter documents = more diversity)
- **Best for:** If you want to optimize the process for future runs

## Sample Documents

The filtered documents appear to be:
- Full articles (e.g., "Herschel and the Puzzle of Infrared")
- Book chapters (e.g., "MIRROR, MIRROR ON THE SCREEN")
- Academic papers (e.g., language prejudice research)

They're very long and comprehensive, which is good for depth but limits diversity.

## Next Steps

1. **Decide on approach:** Continue, optimize, or rethink?
2. **If continuing:** Let the filtering finish (~19-20 hours)
3. **If optimizing:** Stop current process, restart with lower match score
4. **If rethinking:** Design a new filtering strategy

## Questions to Consider

- How many documents do we need for a focused training run?
- Is 0.4 epochs enough, or do we need more?
- Should we prioritize document count or document quality?
- Do we want shorter, more diverse documents or longer, comprehensive ones?


# Data Contamination Check - Instructions and Results

**Date:** 2025-01-26  
**Purpose:** Verify physics training data is clean and doesn't contain non-physics topics

---

## How to Run the Check

```bash
cd $NANOCHAT_ROOT
python3 check_data_contamination.py
```

The script will:
1. Find all parquet files in `.cache-nanochat/linear_data/physics_complete`
2. Sample 5 files (first, 25%, 50%, 75%, last)
3. Check each file for contamination keywords
4. Report findings

---

## Suspicious Filenames Observed

From the file listing, these filenames suggest potential non-physics content:

**History/Social Topics:**
- `shard_00005_antislavery movement in americ.parquet`
- `shard_00013_39th north carolina infantry r.parquet`
- `shard_00010_from the 13th century till the.parquet`

**Other Topics:**
- `shard_00000_10 reasons some kids arent rea.parquet` (education/reading)
- `shard_00000_anecdotal tales of the soviet .parquet` (history)
- `shard_00004_legal definition of family vio.parquet` (legal)
- `shard_00004_stunts and tricks.parquet` (entertainment)
- `shard_00005_learning by making.parquet` (education)

**Note:** Filenames don't always reflect content accurately, but these are worth checking.

---

## What to Look For

### Contamination Keywords (Should NOT be in physics data):
- `essay`, `financial statement`, `balance sheet`, `income statement`
- `chinese slave`, `roman`, `romans eating`
- `training advice`, `be your own agent`, `show your patience`
- `hurricane sandy`, `great lakes war`
- `church of jesus`

### Physics Keywords (SHOULD be in physics data):
- `force`, `energy`, `momentum`, `acceleration`, `velocity`
- `electric`, `magnetic`, `field`, `wave`, `particle`
- `temperature`, `pressure`, `thermodynamics`, `quantum`

---

## Expected Results

### If Data is Clean:
- ✅ No contamination keywords found
- ✅ Physics keywords present in samples
- ✅ All content is physics-related

### If Data is Contaminated:
- ⚠️ Contamination keywords found
- ⚠️ Non-physics content in samples
- ⚠️ Files need to be removed or filtered

---

## Next Steps Based on Results

### If Contamination Found:
1. **Identify contaminated files** - Note which files contain non-physics content
2. **Remove or filter** - Either delete contaminated files or re-filter the dataset
3. **Recreate physics_complete** - Re-run the filtering script to create clean dataset
4. **Revert to checkpoint 78000** - Delete Pass 3 run and restart with clean data

### If No Contamination Found:
1. **Investigate other causes** - Model hallucination, base data leakage, etc.
2. **Check activation patterns** - Look for instability
3. **Review training logs** - Check for errors or issues
4. **Compare checkpoints** - See what changed between 78000 and 79999

---

## Running the Check

**To run the contamination check:**

```bash
cd $NANOCHAT_ROOT
python3 check_data_contamination.py > data_contamination_check_results.txt 2>&1
```

This will save results to `data_contamination_check_results.txt` for review.

---

**Status:** ⏳ Waiting for check to be run


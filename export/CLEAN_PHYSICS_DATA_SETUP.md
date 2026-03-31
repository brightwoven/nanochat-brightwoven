# Clean Physics Data Setup

**Date:** January 26, 2026  
**Purpose:** Create a clean, contamination-free physics dataset for training

---

## Overview

After discovering contamination in the `physics_complete` dataset, we've created a new filtering script that:

1. ✅ **Checks for physics keywords** (minimum 3 required)
2. ✅ **Excludes contamination keywords** (zero allowed)
3. ✅ **Requires physics keyword dominance** (ratio >= 2.0)
4. ✅ **Validates output** with contamination checks

---

## New Filtering Script

**Script:** `scripts/filter_physics_clean.py`

**Features:**
- **Positive filtering:** Requires minimum physics keywords (default: 3)
- **Negative filtering:** Excludes files with contamination keywords (default: 0 allowed)
- **Ratio check:** Requires physics keywords to dominate contamination (default: 2.0 ratio)
- **Detailed statistics:** Shows what was filtered and why

**Filtering Criteria:**
- Minimum physics keywords: **3**
- Maximum contamination keywords: **0** (none allowed)
- Minimum physics/contamination ratio: **2.0**

---

## How to Create Clean Dataset

### Option 1: Use the Shell Script (Recommended)

```bash
cd $NANOCHAT_ROOT
./scripts/create_clean_physics_data.sh
```

This will:
1. Filter the physics data with strict criteria
2. Create output in `.cache-nanochat/linear_data/physics_clean`
3. Run a contamination check on the output
4. Show summary statistics

### Option 2: Run Python Script Directly

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

python3 scripts/filter_physics_clean.py \
    --input-dir .cache-nanochat/linear_data/physics \
    --output-dir .cache-nanochat/linear_data/physics_clean \
    --min-physics-matches 3 \
    --max-contamination-matches 0 \
    --min-physics-ratio 2.0 \
    --verbose
```

### Custom Options

You can adjust the filtering criteria:

```bash
python3 scripts/filter_physics_clean.py \
    --input-dir .cache-nanochat/linear_data/physics \
    --output-dir .cache-nanochat/linear_data/physics_clean \
    --min-physics-matches 4 \          # Require 4+ physics keywords
    --max-contamination-matches 1 \     # Allow 1 contamination keyword max
    --min-physics-ratio 3.0 \          # Require 3:1 physics/contamination ratio
    --verbose
```

---

## What Gets Filtered Out

The script will reject files that:

1. **Have contamination keywords:**
   - Essays, financial topics, history (war, slavery, roman), legal topics, etc.
   - Even if they contain physics keywords

2. **Don't have enough physics keywords:**
   - Files with fewer than 3 physics keywords are rejected

3. **Have low physics keyword density:**
   - Files where contamination keywords outnumber physics keywords

**Example:** A file about "Roman battles" might contain:
- ✅ "force", "energy", "work", "action" (4 physics keywords)
- ❌ "war", "battle", "roman", "soldier" (4 contamination keywords)
- **Result:** Rejected (contamination keywords present, ratio = 1.0 < 2.0)

---

## Expected Results

Based on the contamination check:
- **Input:** ~9,477 files (from `physics` directory)
- **Expected output:** ~7,000-8,000 files (estimated)
- **Filtered out:** ~1,500-2,500 contaminated files

The exact numbers will depend on:
- How many files have contamination keywords
- How many files have sufficient physics keywords
- The physics/contamination ratio in each file

---

## Validation

After creating the clean dataset, validate it:

```bash
# Run contamination check
python3 check_physics_contamination_comprehensive.py

# Or check specific directory
python3 -c "
from check_physics_contamination_comprehensive import *
import sys
sys.argv = ['check', '.cache-nanochat/linear_data/physics_clean']
main()
"
```

**Expected result:** ✅ No contamination detected

---

## Using the Clean Dataset

### Third pass with clean data (recommended)

Use the clean dataset for **Pass 3** (steps 80000 → 82000) so the final linear pass is contamination-free:

```bash
cd $NANOCHAT_ROOT
PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 80000 3
```

This uses `.cache-nanochat/linear_data/physics_clean` (2,409 files) for 2,000 steps. The script checks that `physics_clean` exists and names the run `physics_clean_linear_pass3_*` so logs stay distinct.

### Using clean data for other passes

You can run any pass on clean data by setting `PHYSICS_CLEAN=1`:

```bash
# Pass 1 on clean data (from 74000, 4000 steps)
PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 74000 1

# Pass 2 on clean data (from 78000, 2000 steps)
PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 78000 2

# Pass 3 on clean data (from 80000, 2000 steps) — good way to “correct” after pass 1–2 on contaminated data
PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 80000 3
```

### Legacy: set TRAINING_DATA_DIR yourself

If you prefer to point training at the clean dir without the script’s `PHYSICS_CLEAN` logic, you can still set the env and use a runner that doesn’t override it (the physics training script now respects `PHYSICS_CLEAN` and sets `TRAINING_DATA_DIR` from it, so this is only for custom workflows).

### Monitor for contamination

- Confirm in the log that the dataloader uses the intended directory (`[DataLoader] Using custom data directory: .../physics_clean`).
- Optionally run the contamination check script on `physics_clean` to confirm zero contamination.
- Watch model outputs for non-physics topics.

---

## Comparison: Old vs New Filtering

### Old Filtering (`filter_linear_physics_complete.py`)
- ✅ Checks for physics keywords (minimum 2)
- ❌ **No contamination keyword checking**
- ❌ **No ratio checking**
- ❌ **Too permissive** - allows contaminated files

### New Filtering (`filter_physics_clean.py`)
- ✅ Checks for physics keywords (minimum 3)
- ✅ **Excludes contamination keywords** (zero allowed)
- ✅ **Checks physics/contamination ratio** (>= 2.0)
- ✅ **Strict filtering** - rejects contaminated files

---

## Files Created

1. **`scripts/filter_physics_clean.py`** - Main filtering script with negative keyword exclusion
2. **`scripts/create_clean_physics_data.sh`** - Shell script to run filtering and validation
3. **`CLEAN_PHYSICS_DATA_SETUP.md`** - This document

---

## Next Steps

1. **Create clean dataset** (if not already done):
   ```bash
   ./scripts/create_clean_physics_data.sh
   ```

2. **Validate clean dataset** (optional):
   ```bash
   python3 check_physics_contamination_comprehensive.py
   ```
   (Point it at `physics_clean` if the script has a configurable data dir.)

3. **Run third pass with clean data** (resume from 80000, 2000 steps):
   ```bash
   PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 80000 3
   ```

4. **Monitor training:**
   - Confirm in logs: `[DataLoader] Using custom data directory: .../physics_clean`
   - Log file: `.cache-nanochat/logs/physics_clean_linear_pass3_*.log`
   - Run periodic contamination checks if you add more data later

---

**Status:** ✅ Ready to create clean dataset  
**Action Required:** Run `./scripts/create_clean_physics_data.sh`

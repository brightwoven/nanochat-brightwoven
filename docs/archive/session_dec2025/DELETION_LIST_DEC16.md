# Files Safe to Delete - December 16, 2025

## ✅ Backup Verification

**Backup Location:** `$BACKUP_MOUNT/nano_brightwoven_backupdec16/nanochat`  
**Original Location:** `~/.cache/nanochat`

**Verification Results:**
- ✅ **Total size:** Both 131GB (match)
- ✅ **Total files:** Both 1,397 files (match)
- ✅ **Checkpoints:** 78 files in both (match)
- ✅ **Training data:** 1,149 parquet files in both (match)
- ✅ **SAE models:** 5 files in both (match)
- ✅ **Tokenizer:** 3 files in both (match)

**All key files are backed up!** ✅

---

## 🗑️ Files Safe to Delete

### Summary
- **Total files to delete:** 105 files
- **Total size to free:** **51.68 GB**
- **Steps to delete:** 1000 through 18000 (35 checkpoint steps)
- **Steps to keep:** 19000, 19020, 19500, 20000 (and any newer)

### Files to Delete (by step)

#### Steps 1000-18000 (35 checkpoints = 105 files)

Each checkpoint step has 3 files:
- `model_STEP.pt` (~612 MB each)
- `optim_STEP_rank0.pt` (~900 MB each)  
- `meta_STEP.json` (~1.3 KB each)

**Steps to delete:**
- 1000, 2000, 3000, 3500, 4000, 4500, 5000, 5200, 5400, 5420
- 5600, 5800, 6000, 6200, 6400, 6600, 6800, 7000, 7020, 8000
- 9000, 9020, 10000, 11000, 11020, 12000, 13000, 13020, 14000, 15000
- 15020, 16000, 17000, 17020, 18000

**Total per step:** ~1.5 GB (612 MB + 900 MB + tiny JSON)  
**Total for all 35 steps:** ~51.68 GB

### Files to Keep

**Recent checkpoints (keep all 3 file types for each):**
- ✅ Step 19000
- ✅ Step 19020 (resume point for current training)
- ✅ Step 19500
- ✅ Step 20000 (latest checkpoint)
- ✅ Any checkpoints >= 20000 (if they exist)

**Total kept:** ~6 GB (4 checkpoints × ~1.5 GB each)

---

## 📝 Deletion Command (Review Before Running!)

**⚠️ DO NOT RUN YET - REVIEW FIRST**

To delete old checkpoints (steps 1000-18000):

```bash
cd ~/.cache/nanochat/base_checkpoints/d12

# Delete old model files
rm -f model_{001000,002000,003000,003500,004000,004500,005000,005200,005400,005420,005600,005800,006000,006200,006400,006600,006800,007000,007020,008000,009000,009020,010000,011000,011020,012000,013000,013020,014000,015000,015020,016000,017000,017020,018000}.pt

# Delete old optimizer files
rm -f optim_{001000,002000,003000,003500,004000,004500,005000,005200,005400,005420,005600,005800,006000,006200,006400,006600,006800,007000,007020,008000,009000,009020,010000,011000,011020,012000,013000,013020,014000,015000,015020,016000,017000,017020,018000}_rank0.pt

# Delete old metadata files
rm -f meta_{001000,002000,003000,003500,004000,004500,005000,005200,005400,005420,005600,005800,006000,006200,006400,006600,006800,007000,007020,008000,009000,009020,010000,011000,011020,012000,013000,013020,014000,015000,015020,016000,017000,017020,018000}.json
```

**Or use a loop (safer, more explicit):**

```bash
cd ~/.cache/nanochat/base_checkpoints/d12

# Delete all files for steps 1000-18000
for step in 1000 2000 3000 3500 4000 4500 5000 5200 5400 5420 5600 5800 6000 6200 6400 6600 6800 7000 7020 8000 9000 9020 10000 11000 11020 12000 13000 13020 14000 15000 15020 16000 17000 17020 18000; do
    printf "%06d" $step | xargs -I {} rm -f model_{}.pt optim_{}_rank0.pt meta_{}.json
done
```

---

## ✅ After Deletion

**Expected free space:** ~51.68 GB  
**New disk usage:** ~147 GB / 211 GB (70% full)  
**Training should speed up significantly!**

---

## 📋 Notes

- All files are safely backed up
- Training is currently at step ~20,115 (target: 21,020)
- Keeping checkpoints 19000+ ensures you can resume if needed
- The 20000 checkpoint is the latest saved checkpoint
- Training will continue creating new checkpoints as it progresses

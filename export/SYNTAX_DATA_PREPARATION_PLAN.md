# Syntax Data Preparation Plan

**Date:** January 10, 2025  
**Concept:** Linguistics - Syntax  
**Goal:** Prepare linear, structured syntax data for focused training

---

## Overview

We'll use the `reorganize_data_linear.py` script to:
1. **Quick scan** all shards to identify which contain syntax content
2. **Process relevant shards** to extract and stitch syntax books/documents
3. **Verify linearity** and organize by subject
4. **Output** to `.cache-nanochat/linear_data/syntax/`

---

## Step 1: Create Syntax Keywords File

✅ **Done!** Created `scripts/concept_keywords/syntax_keywords.json`

This file contains 40+ syntax-specific keywords including:
- Core terms: syntax, syntactic, grammar, grammatical
- Structures: sentence structure, phrase structure, constituency, dependency
- Analysis: parsing, parse tree, syntactic analysis
- Theories: transformational grammar, generative grammar, Chomsky, X-bar theory
- And more...

---

## Step 2: Run Quick Scan + Processing

### Option A: Run in Background (Recommended for Full Dataset)

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

# Run in background with logging (using PYTHONUNBUFFERED for real-time output)
PYTHONUNBUFFERED=1 nohup python3 scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data/syntax \
    --subjects "syntax" \
    --subject-keywords-file scripts/concept_keywords/syntax_keywords.json \
    > .cache-nanochat/logs/reorganize_syntax_$(date +%Y%m%d_%H%M%S).log 2>&1 &

# Save PID
echo $! > /tmp/reorganize_syntax.pid
echo "✅ Reorganization started in background (PID: $(cat /tmp/reorganize_syntax.pid))"
```

### Option B: Test on Single Shard First

```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate

# Test on one shard first
python3 scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data/syntax \
    --shard shard_00000.parquet \
    --subject-keywords-file scripts/concept_keywords/syntax_keywords.json \
    --subjects "syntax"
```

### Option C: Use Background Script (If Available)

```bash
cd $NANOCHAT_ROOT
./scripts/run_reorganize_background.sh syntax
```

---

## Step 3: Monitor Progress

### Check Status

```bash
# Check if process is running
ps aux | grep reorganize_data_linear.py | grep -v grep

# Check PID file
if [ -f /tmp/reorganize_syntax.pid ]; then
    PID=$(cat /tmp/reorganize_syntax.pid)
    echo "Process PID: $PID"
    ps -p $PID -o pid,cmd,etime,pcpu,pmem
fi

# Check output files
ls -lh .cache-nanochat/linear_data/syntax/*.parquet 2>/dev/null | wc -l
echo "Output files created so far"

# Check latest log
find .cache-nanochat/logs -name "reorganize_syntax_*.log" -type f -exec ls -lt {} + | head -1 | awk '{print $NF}' | xargs tail -50
```

### Follow Log in Real-Time

```bash
# Find latest log and follow it
find .cache-nanochat/logs -name "reorganize_syntax_*.log" -type f -exec ls -lt {} + | head -1 | awk '{print $NF}' | xargs tail -f
```

---

## Step 4: Verify Results

Once processing is complete (or after a test run):

```bash
# Check output directory
ls -lh .cache-nanochat/linear_data/syntax/

# Count output files
echo "Total output files: $(ls .cache-nanochat/linear_data/syntax/*.parquet 2>/dev/null | wc -l)"

# Check a sample file
python3 -c "
import pyarrow.parquet as pq
import sys
from pathlib import Path

output_dir = Path('.cache-nanochat/linear_data/syntax')
parquet_files = list(output_dir.glob('*.parquet'))

if parquet_files:
    sample_file = parquet_files[0]
    print(f'Sample file: {sample_file.name}')
    pf = pq.ParquetFile(sample_file)
    print(f'  Row groups: {pf.num_row_groups}')
    
    # Read first document
    table = pf.read_row_groups([0])
    if len(table) > 0:
        first_doc = table['text'][0].as_py()
        print(f'  First document length: {len(first_doc)} chars')
        print(f'  Preview: {first_doc[:200]}...')
else:
    print('No output files found yet')
"
```

---

## Expected Output

The script will:
1. **Quick scan** all shards and identify which contain syntax content
2. **Process relevant shards** to:
   - Identify books/documents about syntax
   - Stitch fragments together into linear documents
   - Verify linearity (length, structure, narrative flow)
   - Write to `.cache-nanochat/linear_data/syntax/linear_XXXXX.parquet`

3. **Create mapping files:**
   - `shard_subject_mapping_quick_scan.json` - Quick scan results
   - `shard_subject_mapping.json` - Detailed processing results

---

## Next Steps After Data Preparation

1. **Verify data quality** - Check a few sample files
2. **Update benchmark mapping** - Add syntax to `select_benchmarks_for_concept.py` if needed
3. **Create mastery questions** - `scripts/concept_mastery_questions/syntax_mastery.json`
4. **Start training** - `./scripts/start_focused_training.sh syntax`

---

## Troubleshooting

### If Process Hangs or is Slow

- Check if it's actually processing (check log)
- Consider using `--max-row-groups` for testing
- Check disk space: `df -h`
- Check memory: `free -h`

### If No Syntax Data Found

- Review keywords in `syntax_keywords.json`
- Check if data actually contains syntax content
- Try broader keywords or check "communication" subject (which includes some syntax)

### If Output Files are Empty

- Check log for errors
- Verify input directory has data
- Check that subject keywords are matching

---

## Notes

- The quick scan phase will save time by only processing relevant shards
- Processing can take a while for full dataset (hours to days depending on size)
- Output will be organized by subject in `.cache-nanochat/linear_data/syntax/`
- Each output file will contain linear, stitched documents about syntax


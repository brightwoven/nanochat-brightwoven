# Reorganize Data to Linear Format - Usage Guide

**Date:** January 7, 2025  
**Script:** `scripts/reorganize_data_linear.py`

---

## Overview

This script reorganizes fragmented parquet data into linear, structured format using a multi-pass approach:

1. **First pass:** Identify what books/data are in parquet files
2. **Second pass:** One shard at a time, identify subjects (e.g., physics)
3. **Third pass:** Within that shard, stitch books back together
4. **Fourth pass:** Identify next subject, repeat, move to next shard

This incremental approach allows checking linearity as we go and avoids massive upfront processing.

---

## Basic Usage

### Process All Shards

```bash
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data
```

### Process Single Shard (Testing)

```bash
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data \
    --shard shard_00000.parquet
```

### With Subject Filtering

```bash
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data \
    --subjects "physics,communication,fiction"
```

---

## How It Works

### Pass 0: Quick Scan (NEW - Optional)

- **Quickly scans all shards** to identify which ones contain target subject content
- Samples ~100 documents per shard (fast)
- Only processes shards that likely contain relevant content
- **Saves time** by skipping shards with no relevant data

### Pass 1: Identify Books

- Scans documents for book titles (Project Gutenberg headers, title patterns)
- Groups fragments that appear to belong to the same book
- Uses heuristics to match unidentified fragments

### Pass 2: Identify Subjects

- Matches text against subject keywords
- Default subjects: physics, communication, fiction, philosophy, mathematics
- Can specify custom subjects via `--subject-keywords-file`

### Pass 3: Stitch Books Together

- Combines fragments into single linear documents
- Maintains sequential order
- Adds appropriate spacing between fragments

### Pass 4: Verify and Write

- Verifies linearity (length, structure, narrative flow)
- Writes linear documents organized by subject
- One document per parquet file (preserves linearity)

---

## Output Structure

```
linear_data/
├── physics/
│   ├── shard_00000_physics_book_1.parquet
│   ├── shard_00000_physics_book_2.parquet
│   └── ...
├── communication/
│   ├── shard_00001_communication_book_1.parquet
│   └── ...
└── fiction/
    └── ...
```

Each parquet file contains a single linear document (one row group).

---

## Options

### `--input-dir`, `-i`
Input directory containing parquet shards. Defaults to `.cache-nanochat/base_data`.

### `--output-dir`, `-o` (required)
Output directory for linear data (organized by subject).

### `--shard`
Process only a specific shard (e.g., `shard_00000.parquet`). Useful for testing.

### `--subjects`
Comma-separated list of target subjects. Only documents matching these subjects will be included.

### `--subject-keywords-file`
JSON file with custom subject keywords. Format:
```json
{
  "physics": ["physics", "quantum", "mechanics", ...],
  "communication": ["communication", "language", "speech", ...],
  "custom_subject": ["keyword1", "keyword2", ...]
}
```

### `--min-linear-length`
Minimum length (characters) for a document to be considered linear. Default: 1000.

### `--skip-quick-scan`
Skip the quick scan phase and process all shards (original behavior). Use this if you want to process everything without filtering.

---

## Example Workflow

### Step 1: Test on Single Shard

```bash
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data_test \
    --shard shard_00000.parquet \
    --subjects "physics"
```

**Check output:**
- Verify books were identified correctly
- Check if stitching worked
- Verify linearity metrics

### Step 2: Quick Scan + Process Relevant Shards (Recommended)

```bash
# Quick scan identifies which shards have physics content, then only processes those
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data \
    --subjects "physics,communication,fiction"
```

**This is faster** because it:
1. Quickly scans all shards (~100 docs per shard)
2. Identifies which shards have relevant content
3. Only processes those shards in detail

### Step 3: Process All Shards (Original Behavior)

```bash
# Process everything without quick scan (slower but thorough)
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data \
    --subjects "physics,communication,fiction" \
    --skip-quick-scan
```

### Step 3: Verify Linearity

```bash
# Check output structure
ls -lh .cache-nanochat/linear_data/physics/

# Preview a linear document
python scripts/preview_shard.py --shard linear_data/physics/shard_00000_*.parquet
```

---

## Linearity Verification

The script verifies linearity using:

1. **Length:** Document must be at least `--min-linear-length` characters
2. **Structure:** Must have chapters, paragraphs, or narrative flow
3. **Narrative Flow:** Must have multiple sentences and paragraphs

Documents that don't meet these criteria are skipped with a warning.

---

## Custom Subjects

Create a JSON file with custom subjects:

```json
{
  "astronomy": [
    "astronomy", "star", "planet", "galaxy", "cosmos",
    "telescope", "observatory", "celestial", "solar"
  ],
  "chemistry": [
    "chemistry", "chemical", "molecule", "compound",
    "reaction", "element", "periodic", "table"
  ]
}
```

Then use:
```bash
python scripts/reorganize_data_linear.py \
    --input-dir .cache-nanochat/base_data \
    --output-dir .cache-nanochat/linear_data \
    --subject-keywords-file custom_subjects.json
```

---

## Troubleshooting

### Books Not Being Identified

- Check if documents have title patterns
- Try lowering `--min-linear-length` to see more fragments
- Check output for warnings about skipped documents

### Fragments Not Stitching Together

- The script uses heuristics to match fragments
- Fragments must be in sequential order in the original shard
- Check if fragments have continuation patterns (chapter markers, etc.)

### Too Many/Few Documents

- Adjust `--min-linear-length` to filter by size
- Use `--subjects` to focus on specific subjects
- Check subject keyword matching (may need to add more keywords)

---

## Next Steps

After reorganizing:

1. **Verify output:**
   ```bash
   python scripts/verify_linear_data.py --data-dir .cache-nanochat/linear_data
   ```

2. **Use for training:**
   ```bash
   export TRAINING_DATA_DIR=.cache-nanochat/linear_data/physics
   ./scripts/start_training_standard.sh 56000 2000
   ```

3. **Monitor reasoning quality:**
   - Check if COT percentage improves
   - Verify reasoning coherence
   - Compare to previous fragmented data results

---

**Related Documents:**
- `ENSURING_LINEAR_DATA.md` - Why linear data is needed
- `LINEAR_DATA_STRUCTURE_INSIGHT.md` - Model's request for linear data


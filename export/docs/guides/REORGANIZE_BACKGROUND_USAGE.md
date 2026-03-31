# Running Reorganize Data Linear in Background

**Date:** January 7, 2025  
**Scripts:** `scripts/run_reorganize_background.sh`, `scripts/check_reorganize_status.sh`

---

## Quick Start

### Run in Background

```bash
# Basic usage (processes all shards)
./scripts/run_reorganize_background.sh

# With options via environment variables
SUBJECTS="physics,communication,fiction" \
MAX_ROW_GROUPS=10 \
./scripts/run_reorganize_background.sh

# Process specific shard
SHARD="shard_00000.parquet" \
SUBJECTS="physics" \
./scripts/run_reorganize_background.sh
```

### Check Progress

```bash
# Check status (shows if running, progress, output files)
./scripts/check_reorganize_status.sh

# Follow live log
tail -f .cache-nanochat/logs/reorganize_linear_*.log
```

---

## Environment Variables

Set these before running `run_reorganize_background.sh`:

- **`INPUT_DIR`**: Input directory (default: `.cache-nanochat/base_data`)
- **`OUTPUT_DIR`**: Output directory (default: `.cache-nanochat/linear_data`)
- **`SHARD`**: Specific shard to process (optional)
- **`SUBJECTS`**: Comma-separated subjects (optional, e.g., `"physics,communication,fiction"`)
- **`MAX_ROW_GROUPS`**: Limit to first N row groups (optional, for testing)
- **`MIN_LINEAR_LENGTH`**: Minimum length for linear documents (default: 1000)

---

## Examples

### Test Run (Limited)

```bash
MAX_ROW_GROUPS=5 \
SUBJECTS="physics" \
./scripts/run_reorganize_background.sh
```

### Full Run (All Shards, All Subjects)

```bash
./scripts/run_reorganize_background.sh
```

### Focused Run (Specific Subjects)

```bash
SUBJECTS="physics,communication,fiction" \
./scripts/run_reorganize_background.sh
```

### Single Shard Test

```bash
SHARD="shard_00000.parquet" \
SUBJECTS="physics" \
MAX_ROW_GROUPS=2 \
./scripts/run_reorganize_background.sh
```

---

## Checking Status

### Status Command

```bash
./scripts/check_reorganize_status.sh
```

**Output shows:**
- ✅/❌ Process running status
- CPU and memory usage
- Runtime
- Recent log output (last 10 lines)
- Number of output files created
- Files by subject

### Live Log Following

```bash
# Find most recent log
LOG_FILE=$(ls -t .cache-nanochat/logs/reorganize_linear_*.log | head -1)

# Follow it
tail -f "$LOG_FILE"
```

### Manual Status Check

```bash
# Check if process is running
ps aux | grep reorganize_data_linear | grep -v grep

# Check output files
find .cache-nanochat/linear_data -name "*.parquet" | wc -l

# Check by subject
ls -lh .cache-nanochat/linear_data/physics/ | head -10
```

---

## Stopping the Process

### Find PID

```bash
# From status script
./scripts/check_reorganize_status.sh

# Or find manually
PID=$(cat .cache-nanochat/logs/reorganize_linear_*.pid | head -1)
echo $PID
```

### Stop Process

```bash
# Graceful stop
kill $PID

# Force stop if needed
kill -9 $PID
```

---

## Log Files

Logs are saved to: `.cache-nanochat/logs/reorganize_linear_YYYYMMDD_HHMMSS.log`

**Log contains:**
- All print statements from the script
- Progress indicators
- Statistics
- Errors (if any)

**To view:**
```bash
# Most recent log
tail -50 $(ls -t .cache-nanochat/logs/reorganize_linear_*.log | head -1)

# Search for errors
grep -i error $(ls -t .cache-nanochat/logs/reorganize_linear_*.log | head -1)

# Search for completion
grep -i "done\|complete\|summary" $(ls -t .cache-nanochat/logs/reorganize_linear_*.log | head -1)
```

---

## Workflow Example

### Step 1: Start Background Process

```bash
SUBJECTS="physics" \
MAX_ROW_GROUPS=10 \
./scripts/run_reorganize_background.sh
```

### Step 2: Check Status (After a Few Minutes)

```bash
./scripts/check_reorganize_status.sh
```

### Step 3: Monitor Progress

```bash
# In another terminal
tail -f .cache-nanochat/logs/reorganize_linear_*.log
```

### Step 4: Verify Output

```bash
# Check files created
ls -lh .cache-nanochat/linear_data/physics/ | head -10

# Verify one file
python -c "
import pyarrow.parquet as pq
pf = pq.ParquetFile('.cache-nanochat/linear_data/physics/shard_00000_*.parquet')
rg = pf.read_row_group(0)
text = rg.column('text').to_pylist()[0]
print(f'Length: {len(text):,} chars')
print(f'First 300 chars:\n{text[:300]}')
"
```

### Step 5: If Test Successful, Run Full Process

```bash
# Stop test process if running
./scripts/check_reorganize_status.sh  # Get PID
kill $PID

# Run full process
SUBJECTS="physics,communication,fiction" \
./scripts/run_reorganize_background.sh
```

---

## Tips

1. **Start Small**: Test with `MAX_ROW_GROUPS=1` or `MAX_ROW_GROUPS=5` first
2. **Check Often**: Use `check_reorganize_status.sh` to monitor progress
3. **Watch Logs**: Follow the log file to see detailed progress
4. **Verify Output**: Check a few output files to ensure linearity
5. **Subject Filtering**: Use `SUBJECTS` to focus on specific topics

---

## Troubleshooting

### Process Not Found

```bash
# Check if process exists
ps aux | grep reorganize_data_linear

# Check log files
ls -lh .cache-nanochat/logs/reorganize_linear_*.log
```

### Process Stuck

```bash
# Check CPU usage
./scripts/check_reorganize_status.sh

# If CPU is 0%, process might be stuck
# Check log for errors
tail -50 .cache-nanochat/logs/reorganize_linear_*.log | grep -i error
```

### No Output Files

```bash
# Check if process completed
./scripts/check_reorganize_status.sh

# Check log for completion message
tail -20 .cache-nanochat/logs/reorganize_linear_*.log

# Verify output directory
ls -la .cache-nanochat/linear_data/
```

---

**Related:**
- `REORGANIZE_DATA_LINEAR_USAGE.md` - Detailed script usage
- `ENSURING_LINEAR_DATA.md` - Why linear data is needed


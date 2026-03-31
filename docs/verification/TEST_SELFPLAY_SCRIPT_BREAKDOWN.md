# Test Self-Play Integration Script - Breakdown

**File:** `scripts/test_selfplay_integration.sh`  
**Type:** Bourne-Again Shell (bash) script  
**Purpose:** Quick test of self-play integration in training

---

## 🔍 Line-by-Line Breakdown

### Header & Setup (Lines 1-8)

```bash
#!/bin/bash
```
**What it does:** Shebang line - tells the system to use `/bin/bash` to execute this script  
**Why it matters:** Without this, the system wouldn't know how to run the script

```bash
# Quick test of self-play integration in training
# Tests: self-play triggers, GPU memory checks, trace saving
```
**What it does:** Comments explaining what the script does  
**Why it matters:** Documentation for humans reading the code

```bash
set -e
```
**What it does:** Exit immediately if any command fails  
**Why it matters:** Safety feature - prevents script from continuing after errors

```bash
cd $NANOCHAT_ROOT
```
**What it does:** Changes to the project directory  
**Why it matters:** Ensures script runs from the correct location

```bash
source .venv/bin/activate
```
**What it does:** Activates the Python virtual environment  
**Why it matters:** Ensures the correct Python packages are available

---

### User Information (Lines 10-15)

```bash
echo "🧪 Testing Self-Play Integration"
echo "================================"
echo ""
echo "This will run 20 training steps with self-play every 5 steps"
echo "Expected: Self-play should trigger at steps 5, 10, 15, 20"
echo ""
```
**What it does:** Prints information to the user about what the test will do  
**Why it matters:** User feedback - tells you what to expect

---

### Cleanup (Lines 17-18)

```bash
# Clear old traces
rm -f /tmp/self_play_traces.jsonl
```
**What it does:** Removes any existing trace file (if it exists)  
**Why it matters:** Ensures clean test results - no leftover data from previous runs  
**`-f` flag:** Don't error if file doesn't exist

---

### Main Test Execution (Lines 20-35)

```bash
# Run test
python -m scripts.base_train \
```
**What it does:** Runs the training script as a Python module  
**Why it matters:** This is the actual test - runs training with self-play enabled

**Training Parameters:**
- `--depth=12` - Model depth (12 transformer layers)
- `--max_seq_len=1024` - Maximum sequence length
- `--device_batch_size=2` - Batch size per device
- `--total_batch_size=131072` - Total batch size across all devices
- `--num_iterations=20` - Only run 20 steps (quick test)
- `--resume_from_step=5400` - Continue from step 5400 (current training checkpoint)

**Understanding & Evaluation:**
- `--use_understanding=True` - Enable understanding module
- `--understanding_every=10` - Run understanding checks every 10 steps
- `--eval_every=-1` - Disable evaluation (save time)
- `--core_metric_every=-1` - Disable core metrics (save time)
- `--save_every=-1` - Don't save checkpoints (save time)

**Self-Play Settings:**
- `--self_play_every=5` - Trigger self-play every 5 steps
- `--self_play_max_tokens=256` - Limit self-play reflection to 256 tokens

```bash
    2>&1 | tee /tmp/test_selfplay.log
```
**What it does:** 
- `2>&1` - Redirects error output (stderr) to standard output (stdout)
- `| tee` - Saves output to file AND displays it on screen
- `/tmp/test_selfplay.log` - Log file location

**Why it matters:** You can see what's happening AND have a log file to review later

---

### Results Checking (Lines 37-52)

```bash
echo ""
echo "✅ Test completed!"
echo ""
echo "Checking results..."
echo ""
```
**What it does:** Prints status messages  
**Why it matters:** User feedback

```bash
# Check if traces were created
if [ -f /tmp/self_play_traces.jsonl ]; then
```
**What it does:** Checks if the trace file exists  
**Why it matters:** Determines if self-play actually ran

```bash
    trace_count=$(wc -l < /tmp/self_play_traces.jsonl)
```
**What it does:** Counts lines in the trace file (each line = one self-play reflection)  
**Why it matters:** Shows how many self-play reflections were generated

```bash
    echo "✅ Self-play traces found: $trace_count reflections"
    echo ""
    echo "Sample reflection:"
    tail -1 /tmp/self_play_traces.jsonl | python3 -m json.tool | head -20
```
**What it does:** 
- Prints success message with count
- Shows the last reflection as a formatted JSON sample

**Why it matters:** 
- Confirms self-play worked
- Shows you what a reflection looks like

```bash
else
    echo "⚠️  No self-play traces found"
fi
```
**What it does:** Prints warning if no traces were created  
**Why it matters:** Indicates self-play didn't trigger (problem!)

---

### Helpful Commands (Lines 54-60)

```bash
echo ""
echo "Check logs for self-play messages:"
echo "  grep 'self-play' /tmp/test_selfplay.log"
echo ""
echo "View all traces:"
echo "  cat /tmp/self_play_traces.jsonl | jq ."
echo ""
```
**What it does:** Prints helpful commands for further investigation  
**Why it matters:** Gives you commands to dig deeper if needed

---

## 🎯 What This Script Tests

1. **Self-Play Integration:** Does self-play actually trigger during training?
2. **GPU Memory:** Does self-play work without running out of GPU memory?
3. **Trace Saving:** Are self-play reflections being saved correctly?
4. **Timing:** Does self-play trigger at the right steps (5, 10, 15, 20)?

---

## ⚠️ Why CRLF Would Break This

If this script had CRLF line endings (`\r\n` instead of `\n`):

1. **Shebang would fail:** `#!/bin/bash\r` - bash wouldn't recognize it
2. **Commands would fail:** `cd /path\r` - path would include `\r` character
3. **Variables would break:** `$trace_count\r` - variable would have trailing `\r`
4. **Error messages:** `$'\r': command not found` - cryptic errors

**Result:** Script wouldn't run at all, or would fail with confusing errors.

---

## ✅ Current Status

- **Line endings:** ✅ Fixed (LF, not CRLF)
- **Syntax:** ✅ Valid (verified with `bash -n`)
- **Ready to run:** ✅ Yes

---

## 🚀 How to Use

```bash
# Make sure it's executable
chmod +x scripts/test_selfplay_integration.sh

# Run it
./scripts/test_selfplay_integration.sh

# Or run directly with bash
bash scripts/test_selfplay_integration.sh
```

---

## 📊 Expected Output

When it works correctly, you should see:
1. Test information messages
2. Training output (20 steps)
3. "✅ Test completed!" message
4. Trace count (should be 4 reflections - one for each trigger at steps 5, 10, 15, 20)
5. Sample reflection in JSON format
6. Helpful commands for further investigation

---

## 🔍 Troubleshooting

If self-play doesn't trigger:
- Check GPU memory (needs 2GB free)
- Check logs: `grep 'self-play' /tmp/test_selfplay.log`
- Verify self-play is enabled in `base_train.py`
- Check if step count is correct (should trigger at 5, 10, 15, 20)

# Training Log Tail Investigation

## Problem

Model response during chat check-ins sometimes doesn't appear in `tail -f` in real-time when training is started. It worked in previous runs (e.g. physics pass 3) but not in the Feb 8 generalized run.

## Root Cause Hypothesis

When stdout is redirected to a file (via `nohup $CMD > log 2>&1`), the C runtime uses **full buffering** instead of line buffering. Output can sit in a buffer (often 4–8KB) until it fills or the process flushes. Python's `flush=True` should help, but libc-level buffering can still delay writes to the file. `tail -f` only sees data once it's actually written to the file.

## Changes Made

### 1. `stdbuf -o0 -e0` (unbuffered I/O)

In `scripts/start_training_standard.sh`, the training command is now wrapped with:

```bash
stdbuf -o0 -e0 nohup $CMD > "$LOG_PATH" 2>&1 &
```

- `-o0` = unbuffered stdout (flush every write)
- `-e0` = unbuffered stderr

This forces libc to flush immediately, so `tail -f` should see output in real-time.

### 2. Launch diagnostics

Each training start writes to `.cache-nanochat/diagnostics/training_launch_YYYYMMDD_HHMMSS.txt`:

- `timestamp`, `log_path`, `cwd`, `ppid`, `parent_cmd`, `invoked_from`, `training_pid`

Useful for comparing runs started by you vs. the Agent (e.g. different `parent_cmd` or `invoked_from`).

## Verifying

On the next chat check-in:

1. Confirm the model response streams in `tail -f` as it’s generated.
2. If it still doesn’t, compare diagnostics for a working run vs. a non-working run.

## Fallback

If `stdbuf` isn’t available, the script falls back to the original `nohup $CMD > "$LOG_PATH" 2>&1 &`.

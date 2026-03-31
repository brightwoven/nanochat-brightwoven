# Monitor Training Progress - December 13, 2025

## Quick Status Check

### Check Current Step (Fastest)
```bash
cat /tmp/nanochat_training_state.json | python3 -c "import json, sys, time; d=json.load(sys.stdin); elapsed=time.time()-d['last_update']; print(f\"Step: {d['step']}/{13020} ({d.get('pct_done', 0):.1f}%)\"); print(f\"Loss: {d.get('loss', 0):.4f}\"); print(f\"Last update: {elapsed:.1f}s ago\")"
```

### Watch Training State (Live Updates) - SIMPLE VERSION
```bash
# Use the monitoring script
watch -n 10 $NANOCHAT_ROOT/check_training.sh
```

### Or Watch Raw JSON (Simple)
```bash
watch -n 5 'cat /tmp/nanochat_training_state.json | python3 -m json.tool | head -20'
```

## Detailed Monitoring

### Watch Training Logs (If Available)
```bash
# Find the latest terminal log
find ~/.cursor/projects/<your-workspace>/terminals -name "*.txt" -type f -exec ls -lt {} + 2>/dev/null | head -1 | awk '{print $NF}' | xargs tail -f
```

### Monitor GPU Usage
```bash
watch -n 2 nvidia-smi
```

### Check Process Status
```bash
watch -n 5 'ps aux | grep "python.*base_train" | grep -v grep'
```

## Training Target

- **Start Step:** 11020
- **Target Step:** 13020
- **Total Steps:** 2000
- **Current:** Check with commands above

## Expected Completion

At ~7 seconds per step:
- **Time per step:** ~7 seconds
- **Remaining steps:** ~1600 (at step 11420)
- **Estimated time:** ~3 hours

## Monitoring Script (Recommended)

A script is available at: `check_training.sh`

### Use it once:
```bash
$NANOCHAT_ROOT/check_training.sh
```

### Watch it live (updates every 10 seconds):
```bash
watch -n 10 $NANOCHAT_ROOT/check_training.sh
```

---

## Quick Commands Summary

**One-time check:**
```bash
$NANOCHAT_ROOT/check_training.sh
```

**Live monitoring (every 10 seconds):**
```bash
watch -n 10 $NANOCHAT_ROOT/check_training.sh
```

**Simple JSON view:**
```bash
watch -n 5 'cat /tmp/nanochat_training_state.json | python3 -m json.tool | head -15'
```

# Quick Reference: Training Monitoring

## Before Training

```bash
# Check if everything is ready
python scripts/diagnose_training_setup.py
```

## Start Training

```bash
# Start training (logs to /tmp/base_training.log)
./scripts/start_training.sh
```

## Monitor Training

### Quick Health Check
```bash
python scripts/health_check.py
```

### Watch Logs
```bash
tail -f /tmp/base_training.log
```

### Check State File
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

### Check if Process is Running
```bash
ps aux | grep base_train
```

## Stop Training

```bash
./scripts/stop_training.sh
```

## What to Look For

### ✅ Healthy Training
- Process is running (`ps aux | grep base_train`)
- State file shows recent updates (< 5 minutes old)
- Log shows step numbers increasing
- Loss is decreasing (or stable)

### ⚠️ Possible Issues
- No update in state file for > 10 minutes → Check logs
- Process not running → Training may have crashed
- First batch taking > 5 minutes → Check data files
- Loss is NaN or very high → Check for errors in logs

## Common Issues

### "No parquet files found"
- Run `python scripts/diagnose_training_setup.py` to check
- May need to download data or add book shards

### "Training stuck at first batch"
- Check logs: `tail -f /tmp/base_training.log`
- First batch can take 30-60 seconds (normal)
- If > 5 minutes, check data files

### "No GPU utilization"
- Check GPU: `nvidia-smi`
- Make sure exploration server is stopped
- Check batch size settings


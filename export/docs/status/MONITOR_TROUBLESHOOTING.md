# Monitor Script Troubleshooting

If the monitor script isn't working, try these steps:

## Quick Fixes

### 1. Make sure you're in the right directory:
```bash
cd $NANOCHAT_ROOT
python3 scripts/monitor_progress.py
```

### 2. Try the simple version first:
```bash
python3 scripts/simple_monitor.py
```

### 3. Run the diagnostic test:
```bash
./scripts/test_monitor.sh
```

## Common Issues

### Issue: "No such file or directory"
**Solution:** Make sure you're in the project directory:
```bash
cd $NANOCHAT_ROOT
```

### Issue: "Permission denied"
**Solution:** Make the script executable:
```bash
chmod +x scripts/monitor_progress.py
```

### Issue: "Module not found" or import errors
**Solution:** These should all be standard library. Check Python version:
```bash
python3 --version  # Should be 3.6+
```

### Issue: Script runs but shows nothing
**Solution:** This might be normal if training hasn't started yet. Try:
```bash
# Check if training is running
pgrep -f base_train

# Check log file
ls -lh /tmp/base_training.log
cat /tmp/base_training.log
```

### Issue: "Command not found: python3"
**Solution:** Try `python` instead:
```bash
python scripts/monitor_progress.py
```

## Alternative: Use the simple monitor

If the full monitor doesn't work, use the simple version:

```bash
python3 scripts/simple_monitor.py
```

This shows:
- Log file status
- Process status  
- Recent log content

## Still Not Working?

Run the diagnostic script and share the output:

```bash
./scripts/test_monitor.sh
```

This will show exactly what's working and what's not.

## Manual Monitoring

If scripts don't work, you can monitor manually:

```bash
# Watch log file size (compilation finished when it grows)
watch -n 5 'ls -lh /tmp/base_training.log'

# Watch log content
tail -f /tmp/base_training.log

# Check process
ps aux | grep base_train
```


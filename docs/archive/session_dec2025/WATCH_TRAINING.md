# Watch Training Output

## Quick Commands

### Option 1: Watch Terminal Output (Real-time)
```bash
tail -f ~/.cursor/projects/<your-workspace>/terminals/922122.txt
```

### Option 2: Watch Training State (Updates every step)
```bash
watch -n 1 'cat /tmp/nanochat_training_state.json | python3 -m json.tool'
```

### Option 3: Monitor with Simple Display
```bash
watch -n 5 'echo "=== Training Status ===" && cat /tmp/nanochat_training_state.json | python3 -c "import sys, json; d=json.load(sys.stdin); print(f\"Step: {d.get(\"step\", \"N/A\")}\"); print(f\"Loss: {d.get(\"loss\", \"N/A\"):.4f}\"); print(f\"Active: {d.get(\"active\", False)}\"); print(f\"Progress: {d.get(\"pct_done\", 0):.1f}%\"); print(f\"Tokens/sec: {d.get(\"tok_per_sec\", 0):.0f}\"); print(f\"MFU: {d.get(\"mfu\", 0):.2%}\")"'
```

### Option 4: Check GPU Usage
```bash
watch -n 1 nvidia-smi
```

## File Locations

- **Terminal Output**: `~/.cursor/projects/<your-workspace>/terminals/922122.txt`
- **Training State**: `/tmp/nanochat_training_state.json`
- **Training Log** (if created): `/tmp/base_training.log`

## Recommended: Use Option 2
The training state file updates regularly and shows all the key metrics in a clean format.

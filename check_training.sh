#!/bin/bash
# Quick training status check

python3 << 'PYEOF'
import json
import time
import os

state_file = '/tmp/nanochat_training_state.json'
if not os.path.exists(state_file):
    print("❌ Training state file not found")
    exit(1)

with open(state_file, 'r') as f:
    state = json.load(f)

current = state['step']
target = 13020
start = 11020
remaining = target - current
pct = (current - start) / 2000 * 100
elapsed = time.time() - state['last_update']

print("="*70)
print("TRAINING STATUS")
print("="*70)
print(f"Step: {current}/{target} ({pct:.1f}% complete)")
print(f"Remaining: {remaining} steps")
print(f"Loss: {state.get('loss', 0):.4f}")
print(f"Tokens/sec: {state.get('tok_per_sec', 0):.0f}")
print(f"MFU: {state.get('mfu', 0):.3f}")
print(f"Status: {state.get('status', 'unknown')}")
print(f"Last update: {elapsed:.1f}s ago ({elapsed/60:.1f} minutes)")

if elapsed > 180:
    print(f"\n⚠️  WARNING: No update in {elapsed:.1f}s - may be stuck!")
elif elapsed > 60:
    print(f"\n⚠️  Slow: No update in {elapsed:.1f}s")
else:
    print(f"\n✅ Training active")

# Estimate time remaining
if state.get('tok_per_sec', 0) > 0:
    dt_ms = state.get('dt_ms', 7000)
    time_per_step = dt_ms / 1000.0
    time_remaining = remaining * time_per_step
    print(f"\nEstimated time remaining: {time_remaining/60:.1f} minutes ({time_remaining/3600:.1f} hours)")
PYEOF

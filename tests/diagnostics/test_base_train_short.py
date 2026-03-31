#!/usr/bin/env python3
"""
Quick test of actual base_train.py with understanding enabled.
This runs a very short training to verify it doesn't freeze.
"""
import subprocess
import sys
import time
from pathlib import Path

_NANOCHAT_ROOT = Path(__file__).resolve().parents[2]

print("="*70)
print("TESTING ACTUAL base_train.py WITH UNDERSTANDING")
print("="*70)
print("\nThis will run base_train.py with:")
print("  - depth=4 (small model)")
print("  - num_iterations=15 (very short)")
print("  - use_understanding=True")
print("  - understanding_every=5 (check every 5 steps)")
print("\nIf it completes without freezing, the fix works!")
print("="*70 + "\n")

cmd = [
    "python", "-m", "scripts.base_train",
    "--device_type=cuda",
    "--depth=4",
    "--max_seq_len=512",
    "--device_batch_size=2",
    "--total_batch_size=1024",
    "--num_iterations=15",
    "--use_understanding=True",
    "--understanding_every=5",
    "--eval_every=-1",
    "--core_metric_every=-1",
    "--sample_every=-1",
]

start = time.time()
try:
    result = subprocess.run(
        cmd,
        cwd=str(_NANOCHAT_ROOT),
        timeout=300,  # 5 minute max
        capture_output=False,  # Show output in real-time
        text=True
    )
    elapsed = time.time() - start
    
    if result.returncode == 0:
        print("\n" + "="*70)
        print("✅ SUCCESS! Training completed without freezing!")
        print(f"   Total time: {elapsed:.1f}s")
        print("="*70)
    else:
        print("\n" + "="*70)
        print(f"❌ Training exited with code {result.returncode}")
        print(f"   Total time: {elapsed:.1f}s")
        print("="*70)
        sys.exit(1)
        
except subprocess.TimeoutExpired:
    print("\n" + "="*70)
    print("❌ TIMEOUT - Training appears to have frozen!")
    print("   Exceeded 5 minute limit")
    print("="*70)
    sys.exit(1)
except KeyboardInterrupt:
    print("\n\nInterrupted by user")
    sys.exit(1)


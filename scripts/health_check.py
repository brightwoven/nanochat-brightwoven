#!/usr/bin/env python3
"""
Real-time health check for training process.
Shows current status, progress, and detects if training is stuck.
"""

import os
import sys
import json
import time
import subprocess
from datetime import datetime, timedelta

def get_training_state():
    """Read training state file."""
    state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', '/tmp/nanochat_training_state.json')
    if not os.path.exists(state_file):
        return None
    
    try:
        with open(state_file, 'r') as f:
            return json.load(f)
    except:
        return None

def get_training_log_tail(n_lines=20):
    """Get last N lines from training log."""
    log_file = '/tmp/base_training.log'
    if not os.path.exists(log_file):
        return []
    
    try:
        result = subprocess.run(
            ['tail', '-n', str(n_lines), log_file],
            capture_output=True,
            text=True,
            timeout=2
        )
        return result.stdout.strip().split('\n')
    except:
        return []

def check_process_running():
    """Check if training process is actually running."""
    try:
        result = subprocess.run(
            ['pgrep', '-f', 'base_train'],
            capture_output=True,
            timeout=2
        )
        return result.returncode == 0
    except:
        return False

def format_time(seconds):
    """Format seconds as human-readable time."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        return f"{seconds/60:.1f}m"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"

def main():
    print("\n" + "="*70)
    print("  🩺 TRAINING HEALTH CHECK")
    print("="*70)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check if process is running
    process_running = check_process_running()
    print(f"Process running: {'✅ YES' if process_running else '❌ NO'}")
    
    # Get training state
    state = get_training_state()
    
    if state is None:
        print("\n⚠️  No training state file found")
        print("   Training may not have started yet, or state file is missing.")
        return
    
    print(f"\nStatus: {state.get('status', 'unknown')}")
    print(f"Active: {'✅ YES' if state.get('active', False) else '❌ NO'}")
    
    step = state.get('step', 0)
    if step is not None:
        print(f"Step: {step:,}")
    
    pct_done = state.get('pct_done', None)
    if pct_done is not None:
        print(f"Progress: {pct_done:.1f}%")
    
    loss = state.get('loss', None)
    if loss is not None:
        print(f"Loss: {loss:.6f}")
    
    tok_per_sec = state.get('tok_per_sec', None)
    if tok_per_sec is not None:
        print(f"Tokens/sec: {tok_per_sec:,}")
    
    mfu = state.get('mfu', None)
    if mfu is not None:
        print(f"MFU: {mfu:.2f}%")
    
    # Check last update time
    last_update = state.get('last_update', None)
    if last_update:
        elapsed = time.time() - last_update
        last_update_str = datetime.fromtimestamp(last_update).strftime('%H:%M:%S')
        print(f"\nLast update: {last_update_str} ({format_time(elapsed)} ago)")
        
        # Health check: if no update in 10 minutes, something might be wrong
        if elapsed > 600:  # 10 minutes
            print(f"⚠️  WARNING: No update in {format_time(elapsed)}")
            print("   Training may be stuck or very slow.")
        elif elapsed > 300:  # 5 minutes
            print(f"⚠️  CAUTION: No update in {format_time(elapsed)}")
            print("   Training may be slow, but could be normal.")
        else:
            print("✅ Recent activity detected")
    
    message = state.get('message', '')
    if message:
        print(f"\nMessage: {message}")
    
    # Show recent log lines
    print("\n" + "-"*70)
    print("Recent log output:")
    print("-"*70)
    log_lines = get_training_log_tail(10)
    if log_lines:
        for line in log_lines[-10:]:
            print(f"  {line}")
    else:
        print("  (No log output available)")
    
    # Overall health assessment
    print("\n" + "="*70)
    if not process_running:
        print("❌ HEALTH: Process not running")
    elif state.get('active') and last_update and (time.time() - last_update) < 600:
        print("✅ HEALTH: Training appears healthy")
    elif state.get('status') == 'loading_first_batch':
        elapsed = time.time() - last_update if last_update else 0
        if elapsed > 300:
            print("⚠️  HEALTH: First batch loading taking a while")
            print("   This can be normal for large datasets, but check logs if >10min")
        else:
            print("⏳ HEALTH: Loading first batch (normal)")
    else:
        print("⚠️  HEALTH: Status unclear - check logs")
    print("="*70)

if __name__ == "__main__":
    main()


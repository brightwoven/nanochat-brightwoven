#!/usr/bin/env python3
"""
Real-time Training Progress Monitor
Monitors training log and shows progress updates with a nice display
"""

import os
import sys
import time
import re
import json
import argparse
from datetime import datetime

# Configuration
LOG_FILE = "/tmp/base_training.log"
STATE_FILE = "/tmp/nanochat_training_state.json"
PROGRESS_FILE = "/tmp/training_progress.json"
UPDATE_INTERVAL = 2  # seconds
STALL_THRESHOLD_BYTES = 90  # log size that indicates we're still in compilation
# Compilation timeout: reasonable time for torch.compile() to finish
# - Small models (d4-d8): 1-2 hours
# - Medium models (d12-d16): 2-4 hours  
# - Large models (d20+): 4-6 hours
# If it takes longer, something might be wrong (stuck, memory issues, etc.)
# You can override this with: STALL_MAX_SECONDS=21600 python3 scripts/monitor_progress.py
STALL_MAX_SECONDS = int(os.environ.get('COMPILATION_TIMEOUT_HOURS', '6')) * 60 * 60  # Default: 6 hours (configurable)

def parse_args():
    parser = argparse.ArgumentParser(description="Training progress monitor")
    parser.add_argument("--simple", action="store_true", help="Simple one-shot output (no live refresh, minimal output)")
    return parser.parse_args()

def clear_screen():
    """Clear terminal screen - works in most terminals"""
    try:
        # Try ANSI escape code first (works in most terminals)
        print("\033[2J\033[H", end='')
    except:
        try:
            # Fallback to os.system
            os.system('clear' if os.name != 'nt' else 'cls')
        except:
            # If all else fails, just print newlines
            print("\n" * 50)

def get_file_size(filepath):
    """Get file size in bytes"""
    try:
        return os.path.getsize(filepath)
    except:
        return 0

def get_file_mtime(filepath):
    """Get file modification time"""
    try:
        return datetime.fromtimestamp(os.path.getmtime(filepath))
    except:
        return None

def parse_step_line(line):
    """Parse a training step line from the log"""
    # Format: step 00001/10000 (0.01%) | loss: 2.345678 | lrm: 1.00 | dt: 123.45ms | tok/sec: 1,234 | mfu: 12.34 | total time: 1.23m
    pattern = r'step\s+(\d+)/(\d+)\s+\(([\d.]+)%\)\s+\|\s+loss:\s+([\d.]+)\s+\|.*?lrm:\s+([\d.]+)\s+\|.*?dt:\s+([\d.]+)ms\s+\|.*?tok/sec:\s+([\d,]+)\s+\|.*?mfu:\s+([\d.]+)\s+\|.*?total time:\s+([\d.]+)m'
    match = re.search(pattern, line)
    if match:
        try:
            return {
                'step': int(match.group(1)),
                'total_steps': int(match.group(2)),
                'percent': float(match.group(3)),
                'loss': float(match.group(4)),
                'lrm': float(match.group(5)),
                'dt': float(match.group(6)),
                'tok_per_sec': int(match.group(7).replace(',', '')),
                'mfu': float(match.group(8)),
                'total_time': float(match.group(9))
            }
        except:
            return None
    return None

def parse_validation_line(line):
    """Parse a validation line from the log"""
    # Format: Step 00001 | Validation bpb: 2.3456
    pattern = r'Step\s+(\d+)\s+\|\s+Validation bpb:\s+([\d.]+)'
    match = re.search(pattern, line)
    if match:
        try:
            return {
                'step': int(match.group(1)),
                'val_bpb': float(match.group(2))
            }
        except:
            return None
    return None

def read_log_tail(filepath, last_size=0):
    """Read new content from log file"""
    try:
        current_size = get_file_size(filepath)
        if current_size <= last_size:
            return "", last_size
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            f.seek(last_size)
            new_content = f.read()
            return new_content, current_size
    except Exception as e:
        return "", last_size

def get_process_info():
    """Get info about the training process"""
    try:
        import subprocess
        result = subprocess.run(
            ['pgrep', '-f', 'base_train'],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            if pids and pids[0]:
                pid = pids[0].strip()
                # Get process stats
                try:
                    ps_result = subprocess.run(
                        ['ps', '-p', pid, '-o', 'pid,pcpu,pmem,etime,cmd'],
                        capture_output=True,
                        text=True,
                        timeout=2
                    )
                    if ps_result.returncode == 0 and ps_result.stdout:
                        lines = ps_result.stdout.strip().split('\n')
                        if len(lines) > 1:
                            parts = lines[1].split(None, 4)
                            if len(parts) >= 4:
                                return {
                                    'pid': parts[0],
                                    'cpu': parts[1],
                                    'mem': parts[2],
                                    'etime': parts[3],
                                    'running': True
                                }
                except:
                    pass
                return {'pid': pid, 'running': True}
        return {'running': False}
    except Exception as e:
        return {'running': False, 'error': str(e)}

def get_gpu_info():
    """Get GPU usage info"""
    try:
        import subprocess
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=utilization.gpu,utilization.memory,memory.used,memory.total', '--format=csv,noheader,nounits'],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.returncode == 0 and result.stdout:
            parts = result.stdout.strip().split(', ')
            if len(parts) >= 4:
                return {
                    'gpu_util': int(parts[0]),
                    'mem_util': int(parts[1]),
                    'mem_used': int(parts[2]),
                    'mem_total': int(parts[3])
                }
    except:
        pass
    return None

def format_time(seconds):
    """Format seconds into human-readable time"""
    try:
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            return f"{seconds/60:.1f}m"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    except:
        return "N/A"

def display_progress_simple(progress_data, process_info, gpu_info, log_size, log_mtime, compilation_elapsed):
    """Minimal, one-shot summary (used by --simple and simple_monitor wrapper)."""
    print("=" * 60)
    print("Simple Training Monitor")
    print("=" * 60)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Process
    if process_info.get('running'):
        print(f"Process: ✅ PID {process_info.get('pid', 'N/A')} CPU {process_info.get('cpu', 'N/A')}% MEM {process_info.get('mem', 'N/A')}% Runtime {process_info.get('etime', 'N/A')}")
    else:
        print("Process: ❌ not found")
    print()

    # GPU
    if gpu_info:
        print(f"GPU: util {gpu_info['gpu_util']}% | mem {gpu_info['mem_used']}/{gpu_info['mem_total']} MiB ({gpu_info['mem_util']}%)")
    else:
        print("GPU: not available")
    print()

    # Log / compilation
    status = "Compilation phase" if log_size < 200 else "Training"
    print(f"Status: {status} | Log size: {log_size} bytes")
    if log_mtime:
        print(f"Last log update: {log_mtime.strftime('%H:%M:%S')}")
    if compilation_elapsed is not None:
        print(f"Compilation elapsed: {format_time(compilation_elapsed)}")
    print()

    # Steps
    latest = progress_data.get("latest_step")
    if latest:
        print(f"Step: {latest['step']}/{latest['total_steps']} ({latest['percent']:.2f}%) | loss {latest['loss']:.4f} | tok/sec {latest['tok_per_sec']:,} | mfu {latest['mfu']:.2f}")
    else:
        print("Step: not yet detected")
    print()

    # Validation
    val = progress_data.get("latest_validation")
    if val:
        print(f"Validation: step {val['step']} | bpb {val['val_bpb']:.4f}")

def display_progress(progress_data, process_info, gpu_info, log_size, log_mtime, compilation_elapsed):
    """Display progress in a nice format"""
    clear_screen()
    
    print("=" * 80)
    print("🚀 TRAINING PROGRESS MONITOR")
    print("=" * 80)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Process Status
    print("📊 PROCESS STATUS:")
    if process_info.get('running'):
        print(f"   ✅ Running | PID: {process_info.get('pid', 'N/A')}")
        if 'cpu' in process_info:
            print(f"   CPU: {process_info['cpu']}% | MEM: {process_info['mem']}% | Runtime: {process_info.get('etime', 'N/A')}")
    else:
        print("   ❌ Process not found!")
        if 'error' in process_info:
            print(f"   Error: {process_info['error']}")
    print()
    
    # GPU Status
    if gpu_info:
        print("🎮 GPU STATUS:")
        print(f"   Utilization: {gpu_info['gpu_util']}%")
        print(f"   Memory: {gpu_info['mem_used']} MiB / {gpu_info['mem_total']} MiB ({gpu_info['mem_util']}%)")
        print()
    else:
        print("🎮 GPU STATUS: Not available")
        print()
    
    # Training Status
    print("📈 TRAINING STATUS:")
    
    if log_size < 200:
        print("   ⚠️  COMPILATION PHASE")
        print(f"   Log file: {log_size} bytes (very small = still compiling)")
        if log_mtime:
            print(f"   Last update: {log_mtime.strftime('%H:%M:%S')}")
        print()
        print("   💡 torch.compile() is running...")
        print("   This can take many hours on first run.")
        print("   Training will start automatically when compilation finishes.")
        print()
        print("   Watch for: Log file size increasing = compilation finished!")
        if compilation_elapsed is not None:
            hours = compilation_elapsed / 3600
            max_hours = STALL_MAX_SECONDS / 3600
            print(f"   ⏱️  Compilation time: {hours:.1f} hours (max: {max_hours:.0f}h)")
            if compilation_elapsed >= STALL_MAX_SECONDS:
                print(f"   ❌ STALLED: Log has stayed <= 90 bytes for {max_hours:.0f}+ hours.")
                print("   Suggestion: stop current run and restart without torch.compile for now.")
    else:
        print(f"   ✅ Training started (log: {log_size:,} bytes)")
        if log_mtime:
            print(f"   Last update: {log_mtime.strftime('%H:%M:%S')}")
        print()
        
        # Show latest step info
        if progress_data.get('latest_step'):
            step_info = progress_data['latest_step']
            print("   📍 LATEST STEP:")
            print(f"      Step: {step_info['step']:,} / {step_info.get('total_steps', '?')}")
            if 'percent' in step_info:
                print(f"      Progress: {step_info['percent']:.2f}%")
            if 'loss' in step_info:
                print(f"      Loss: {step_info['loss']:.6f}")
            if 'tok_per_sec' in step_info:
                print(f"      Speed: {step_info['tok_per_sec']:,} tok/sec")
            if 'mfu' in step_info:
                print(f"      MFU: {step_info['mfu']:.2f}%")
            if 'total_time' in step_info:
                print(f"      Training time: {step_info['total_time']:.2f} minutes")
            print()
        
        # Show validation info
        if progress_data.get('latest_validation'):
            val_info = progress_data['latest_validation']
            print("   📊 LATEST VALIDATION:")
            print(f"      Step: {val_info['step']:,}")
            print(f"      Validation BPB: {val_info['val_bpb']:.4f}")
            print()
        
        # Show step history
        if progress_data.get('step_history'):
            history = progress_data['step_history'][-5:]  # Last 5 steps
            print("   📜 RECENT STEPS:")
            for step_info in history:
                step_num = step_info.get('step', '?')
                loss = step_info.get('loss', 0)
                print(f"      Step {step_num:,}: loss={loss:.6f}")
            print()
    
    # Statistics
    if progress_data.get('stats'):
        stats = progress_data['stats']
        print("📊 STATISTICS:")
        print(f"   Total steps logged: {stats.get('total_steps_logged', 0)}")
        if stats.get('steps_per_minute', 0) > 0:
            print(f"   Steps per minute: {stats.get('steps_per_minute', 0):.2f}")
        if stats.get('elapsed_time'):
            print(f"   Elapsed time: {format_time(stats['elapsed_time'])}")
        print()
    
    print("=" * 80)
    print("Press Ctrl+C to exit | Updates every 2 seconds")
    print("=" * 80)

def save_progress(progress_data):
    """Save progress to file"""
    try:
        with open(PROGRESS_FILE, 'w') as f:
            json.dump(progress_data, f, indent=2)
    except Exception as e:
        pass  # Silently fail

def load_progress():
    """Load previous progress"""
    try:
        if os.path.exists(PROGRESS_FILE):
            with open(PROGRESS_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return {
        'latest_step': None,
        'latest_validation': None,
        'step_history': [],
        'stats': {
            'total_steps_logged': 0,
            'first_step_time': None,
            'last_step_time': None
        }
    }

def main():
    """Main monitoring loop"""
    args = parse_args()
    simple_mode = args.simple
    progress_data = load_progress()
    last_log_size = get_file_size(LOG_FILE)
    compilation_start_time = time.time()
    
    if not simple_mode:
        print("Starting progress monitor...")
        print(f"Monitoring: {LOG_FILE}")
        print("Press Ctrl+C to stop")
        time.sleep(1)
    
    try:
        while True:
            # Read new log content
            new_content, current_size = read_log_tail(LOG_FILE, last_log_size)
            last_log_size = current_size
            
            if new_content:
                lines = new_content.split('\n')
                for line in lines:
                    # Parse step lines
                    step_info = parse_step_line(line)
                    if step_info:
                        progress_data['latest_step'] = step_info
                        progress_data['step_history'].append(step_info)
                        # Keep only last 50 steps in history
                        if len(progress_data['step_history']) > 50:
                            progress_data['step_history'] = progress_data['step_history'][-50:]
                        
                        # Update stats
                        stats = progress_data['stats']
                        stats['total_steps_logged'] += 1
                        now = time.time()
                        if stats['first_step_time'] is None:
                            stats['first_step_time'] = now
                        stats['last_step_time'] = now
                        if stats['first_step_time'] and stats['last_step_time']:
                            elapsed = stats['last_step_time'] - stats['first_step_time']
                            if elapsed > 0:
                                stats['steps_per_minute'] = (stats['total_steps_logged'] / elapsed) * 60
                    
                    # Parse validation lines
                    val_info = parse_validation_line(line)
                    if val_info:
                        progress_data['latest_validation'] = val_info
            
            # Get process and GPU info
            process_info = get_process_info()
            gpu_info = get_gpu_info()
            
            # Display progress
            # Log size and stall detection
            log_size = get_file_size(LOG_FILE)
            log_mtime = get_file_mtime(LOG_FILE)

            # Track how long we've been stuck in compilation (small log)
            if log_size > STALL_THRESHOLD_BYTES:
                compilation_start_time = None
            compilation_elapsed = None
            if compilation_start_time is not None:
                compilation_elapsed = time.time() - compilation_start_time

            # Display progress
            if simple_mode:
                display_progress_simple(progress_data, process_info, gpu_info, log_size, log_mtime, compilation_elapsed)
            else:
                display_progress(progress_data, process_info, gpu_info, log_size, log_mtime, compilation_elapsed)

            # If stuck too long, exit with a warning code so the user can choose to stop
            if compilation_elapsed is not None and compilation_elapsed >= STALL_MAX_SECONDS:
                max_hours = STALL_MAX_SECONDS / 3600
                print("\n" * 3)
                print("=" * 80)
                print("⚠️  COMPILATION STALLED")
                print("=" * 80)
                print(f"Log file has stayed at {log_size} bytes for {max_hours:.0f}+ hours.")
                print("This suggests compilation is stuck or taking too long.")
                print()
                print("💡 RECOMMENDATION:")
                print("   1. Kill the training process")
                print("   2. Restart WITHOUT torch.compile() for faster startup")
                print("   3. Training will be slightly slower but will start immediately")
                print()
                print("To disable torch.compile(), edit scripts/base_train.py line 138:")
                print("   # model = torch.compile(model, dynamic=False)")
                print("   model = model  # Use uncompiled model")
                print()
                print(f"Or increase timeout: COMPILATION_TIMEOUT_HOURS=12 python3 scripts/monitor_progress.py")
                print("=" * 80)
                sys.exit(2)
            
            # Save progress
            save_progress(progress_data)
            
            # In simple mode, run once and exit
            if simple_mode:
                return
            
            # Wait before next update
            time.sleep(UPDATE_INTERVAL)
            
    except KeyboardInterrupt:
        print("\n\nMonitor stopped.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

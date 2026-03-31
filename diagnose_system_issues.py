#!/usr/bin/env python3
"""
Diagnostic script to check system state and identify potential issues.
Checks for:
- Terminal/bash access
- Training process status
- Environment variables
- File permissions
- System logs
- Recent changes
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime, timedelta

_REPO_ROOT = Path(__file__).resolve().parent

def run_command(cmd, timeout=5):
    """Try to run a command and return result."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        }
    except subprocess.TimeoutExpired:
        return {'success': False, 'error': 'Timeout'}
    except Exception as e:
        return {'success': False, 'error': str(e)}

def check_bash_access():
    """Check if bash is accessible."""
    print("=" * 80)
    print("1. BASH/TERMINAL ACCESS CHECK")
    print("=" * 80)
    
    checks = {}
    
    # Check bash locations
    bash_paths = ['/usr/bin/bash', '/bin/bash', '/bin/sh']
    for path in bash_paths:
        exists = os.path.exists(path)
        checks[path] = {
            'exists': exists,
            'executable': os.access(path, os.X_OK) if exists else False
        }
        if exists:
            stat = os.stat(path)
            checks[path]['size'] = stat.st_size
            checks[path]['mode'] = oct(stat.st_mode)
    
    # Try to execute bash
    for path in bash_paths:
        if os.path.exists(path):
            result = run_command(f'{path} --version')
            checks[path]['execution_test'] = result
    
    # Check PATH
    path_env = os.environ.get('PATH', '')
    checks['PATH'] = path_env.split(':')
    
    # Check SHELL
    checks['SHELL'] = os.environ.get('SHELL', 'Not set')
    
    return checks

def check_training_process():
    """Check training process status."""
    print("\n" + "=" * 80)
    print("2. TRAINING PROCESS CHECK")
    print("=" * 80)
    
    checks = {}
    
    # Check for base_train processes
    result = run_command('pgrep -f "base_train"')
    if result['success']:
        pids = result['stdout'].strip().split('\n')
        pids = [p for p in pids if p]
        checks['base_train_pids'] = pids
        
        # Get process details
        if pids:
            for pid in pids[:3]:  # Check first 3
                proc_info = run_command(f'ps -p {pid} -o pid,cmd,etime,rss,vsz')
                checks[f'process_{pid}'] = proc_info
    else:
        checks['base_train_pids'] = []
        checks['no_processes'] = True
    
    # Check for training state files
    state_files = [
        '/tmp/nanochat_stop',
        '/tmp/nanochat_continue',
        '/tmp/nanochat_training_state.json'
    ]
    for fpath in state_files:
        if os.path.exists(fpath):
            stat = os.stat(fpath)
            checks[fpath] = {
                'exists': True,
                'size': stat.st_size,
                'mtime': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'readable': os.access(fpath, os.R_OK),
                'writable': os.access(fpath, os.W_OK)
            }
            # Read content if small
            if stat.st_size < 1000:
                try:
                    with open(fpath, 'r') as f:
                        checks[fpath]['content'] = f.read()[:500]
                except:
                    pass
        else:
            checks[fpath] = {'exists': False}
    
    return checks

def check_environment():
    """Check environment variables."""
    print("\n" + "=" * 80)
    print("3. ENVIRONMENT VARIABLES CHECK")
    print("=" * 80)
    
    checks = {}
    
    relevant_vars = [
        'PATH', 'SHELL', 'HOME', 'USER',
        'TRAINING_DATA_DIR', 'NANOCHAT_BASE_DIR',
        'PYTHONPATH', 'PYTHON', 'CUDA_VISIBLE_DEVICES',
        'LD_LIBRARY_PATH', 'LD_PRELOAD'
    ]
    
    for var in relevant_vars:
        value = os.environ.get(var)
        if value:
            checks[var] = value
        else:
            checks[var] = 'Not set'
    
    return checks

def check_file_permissions():
    """Check file permissions for key files."""
    print("\n" + "=" * 80)
    print("4. FILE PERMISSIONS CHECK")
    print("=" * 80)
    
    checks = {}
    
    key_files = [
        '/usr/bin/bash',
        '/bin/bash',
        '/bin/sh',
        str(_REPO_ROOT / 'scripts/stop_training.sh'),
        str(_REPO_ROOT / 'run_contamination_check.py'),
    ]
    
    for fpath in key_files:
        if os.path.exists(fpath):
            stat = os.stat(fpath)
            checks[fpath] = {
                'exists': True,
                'readable': os.access(fpath, os.R_OK),
                'writable': os.access(fpath, os.W_OK),
                'executable': os.access(fpath, os.X_OK),
                'mode': oct(stat.st_mode),
                'uid': stat.st_uid,
                'gid': stat.st_gid
            }
        else:
            checks[fpath] = {'exists': False}
    
    return checks

def check_system_logs():
    """Check system logs for recent errors."""
    print("\n" + "=" * 80)
    print("5. SYSTEM LOGS CHECK (Last 24 hours)")
    print("=" * 80)
    
    checks = {}
    
    # Check syslog for bash/terminal errors
    log_commands = [
        ('dmesg_tail', 'dmesg | tail -50'),
        ('journalctl_bash', 'journalctl --since "24 hours ago" | grep -i "bash\|spawn\|enoent" | tail -20'),
        ('journalctl_errors', 'journalctl --since "24 hours ago" -p err | tail -20')
    ]
    
    for name, cmd in log_commands:
        result = run_command(cmd, timeout=10)
        if result['success'] and result['stdout']:
            checks[name] = result['stdout']
        elif result.get('error'):
            checks[name] = {'error': result['error']}
        else:
            checks[name] = 'No relevant entries'
    
    return checks

def check_training_data_access():
    """Check if training data directory is accessible."""
    print("\n" + "=" * 80)
    print("6. TRAINING DATA ACCESS CHECK")
    print("=" * 80)
    
    checks = {}
    
    data_dir = Path('.cache-nanochat/linear_data/physics_complete')
    checks['data_dir'] = str(data_dir.resolve())
    checks['exists'] = data_dir.exists()
    checks['readable'] = os.access(data_dir, os.R_OK) if data_dir.exists() else False
    
    if data_dir.exists():
        # Count files
        parquet_files = list(data_dir.glob('*.parquet'))
        checks['parquet_file_count'] = len(parquet_files)
        checks['sample_files'] = [f.name for f in parquet_files[:5]]
    
    # Check TRAINING_DATA_DIR env var
    training_data_dir = os.environ.get('TRAINING_DATA_DIR')
    if training_data_dir:
        checks['TRAINING_DATA_DIR_env'] = training_data_dir
        checks['TRAINING_DATA_DIR_exists'] = os.path.exists(training_data_dir)
        checks['TRAINING_DATA_DIR_readable'] = os.access(training_data_dir, os.R_OK) if os.path.exists(training_data_dir) else False
    
    return checks

def check_recent_file_changes():
    """Check for recently modified files in project."""
    print("\n" + "=" * 80)
    print("7. RECENT FILE CHANGES (Last 24 hours)")
    print("=" * 80)
    
    checks = {}
    
    project_dir = _REPO_ROOT
    
    # Find recently modified Python files
    now = datetime.now()
    recent_files = []
    
    for py_file in project_dir.rglob('*.py'):
        try:
            mtime = datetime.fromtimestamp(py_file.stat().st_mtime)
            if (now - mtime) < timedelta(hours=24):
                recent_files.append({
                    'path': str(py_file.relative_to(project_dir)),
                    'mtime': mtime.isoformat(),
                    'size': py_file.stat().st_size
                })
        except:
            pass
    
    checks['recent_python_files'] = recent_files[:20]  # First 20
    
    # Check for recently created files
    recent_created = []
    for item in project_dir.iterdir():
        if item.is_file():
            try:
                ctime = datetime.fromtimestamp(item.stat().st_ctime)
                if (now - ctime) < timedelta(hours=24):
                    recent_created.append({
                        'name': item.name,
                        'ctime': ctime.isoformat(),
                        'size': item.stat().st_size
                    })
            except:
                pass
    
    checks['recently_created_files'] = recent_created[:20]
    
    return checks

def main():
    print("=" * 80)
    print("SYSTEM DIAGNOSTIC CHECK")
    print(f"Time: {datetime.now().isoformat()}")
    print("=" * 80)
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'bash_access': check_bash_access(),
        'training_process': check_training_process(),
        'environment': check_environment(),
        'file_permissions': check_file_permissions(),
        'system_logs': check_system_logs(),
        'training_data_access': check_training_data_access(),
        'recent_file_changes': check_recent_file_changes()
    }
    
    # Print summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    # Bash access summary
    bash_ok = any(
        results['bash_access'].get(path, {}).get('executable', False)
        for path in ['/usr/bin/bash', '/bin/bash', '/bin/sh']
    )
    print(f"Bash Access: {'✅ OK' if bash_ok else '❌ ISSUE'}")
    
    # Training process summary
    has_training = len(results['training_process'].get('base_train_pids', [])) > 0
    print(f"Training Running: {'✅ Yes' if has_training else '❌ No'}")
    
    # Data access summary
    data_ok = results['training_data_access'].get('readable', False)
    print(f"Training Data Access: {'✅ OK' if data_ok else '❌ ISSUE'}")
    
    # Save results
    output_file = 'system_diagnostic_results.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n✅ Full results saved to: {output_file}")
    print("\nReview the output above and the JSON file for details.")

if __name__ == '__main__':
    main()


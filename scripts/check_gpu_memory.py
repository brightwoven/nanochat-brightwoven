#!/usr/bin/env python3
"""
GPU Memory Checker and Config Suggester

Checks available GPU memory and suggests optimal training configurations.
"""

import sys
import subprocess
import re

def get_nvidia_smi_info():
    """Get GPU info from nvidia-smi."""
    try:
        result = subprocess.run(['nvidia-smi', '--query-gpu=memory.total,memory.used,memory.free,name', '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            gpus = []
            for line in lines:
                parts = line.split(', ')
                if len(parts) >= 4:
                    gpus.append({
                        'total_mb': int(parts[0]),
                        'used_mb': int(parts[1]),
                        'free_mb': int(parts[2]),
                        'name': parts[3]
                    })
            return gpus
    except Exception as e:
        print(f"Could not run nvidia-smi: {e}")
    return []

def get_gpu_processes():
    """Get processes using GPU memory."""
    try:
        result = subprocess.run(['nvidia-smi', '--query-compute-apps=pid,process_name,used_memory', '--format=csv,noheader,nounits'],
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            processes = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    parts = line.split(', ')
                    if len(parts) >= 3:
                        try:
                            processes.append({
                                'pid': int(parts[0]),
                                'name': parts[1],
                                'memory_mb': int(parts[2])
                            })
                        except:
                            pass
            return processes
    except:
        pass
    return []

def estimate_training_memory(depth, batch_size, seq_len, device_batch_size=None):
    """
    Rough estimate of GPU memory needed for training.
    
    This is a simplified estimate:
    - Model: ~depth * 0.15 GB (rough approximation)
    - Activations: batch_size * seq_len * 0.0005 GB
    - Gradients: ~same as model
    - Optimizer states: ~2x model (Adam + Muon)
    - Overhead: ~0.5 GB
    
    Total: model*3 + activations + overhead
    """
    if device_batch_size is None:
        device_batch_size = batch_size
    
    # Model memory (rough: depth * 0.15 GB for depth=12 ~200M params)
    model_memory = depth * 0.15  # GB
    
    # Activation memory (batch * seq_len * hidden_dim * bytes)
    # Hidden dim ~= depth * 64
    hidden_dim = depth * 64
    activation_memory = (device_batch_size * seq_len * hidden_dim * 2) / (1024**3)  # bfloat16 = 2 bytes
    
    # Gradients (same as model)
    gradient_memory = model_memory
    
    # Optimizer states (Adam + Muon, roughly 2x model)
    optimizer_memory = model_memory * 2
    
    # Overhead
    overhead = 0.5
    
    total = model_memory + activation_memory + gradient_memory + optimizer_memory + overhead
    
    return {
        'total': total,
        'model': model_memory,
        'activations': activation_memory,
        'gradients': gradient_memory,
        'optimizer': optimizer_memory,
        'overhead': overhead
    }

def suggest_configs(available_gb):
    """Suggest training configurations based on available memory."""
    suggestions = []
    
    # Conservative configs (use 60-70% of available)
    target_memory = available_gb * 0.65
    
    # Try different depths
    for depth in [4, 6, 8, 10, 12, 16, 20]:
        for seq_len in [512, 1024, 2048]:
            for batch_size in [1, 2, 4]:
                est = estimate_training_memory(depth, batch_size, seq_len, batch_size)
                if est['total'] <= target_memory:
                    suggestions.append({
                        'depth': depth,
                        'seq_len': seq_len,
                        'batch_size': batch_size,
                        'estimated_memory': est['total'],
                        'safety_margin': available_gb - est['total']
                    })
    
    # Sort by depth (prefer larger models) then by safety margin
    suggestions.sort(key=lambda x: (-x['depth'], -x['safety_margin']))
    
    return suggestions[:5]  # Top 5 suggestions

def main():
    print("="*70)
    print("🎮 GPU Memory Checker & Config Suggester")
    print("="*70)
    print()
    
    # Get GPU info
    gpus = get_nvidia_smi_info()
    if not gpus:
        print("❌ Could not get GPU information. Is nvidia-smi available?")
        return 1
    
    gpu = gpus[0]  # Use first GPU
    total_gb = gpu['total_mb'] / 1024
    used_gb = gpu['used_mb'] / 1024
    free_gb = gpu['free_mb'] / 1024
    
    print(f"GPU: {gpu['name']}")
    print(f"Total Memory: {total_gb:.2f} GB")
    print(f"Used Memory: {used_gb:.2f} GB")
    print(f"Free Memory: {free_gb:.2f} GB")
    print()
    
    # Check processes
    processes = get_gpu_processes()
    exploration_server = None
    
    if processes:
        print("Processes using GPU:")
        total_process_memory = 0
        for proc in processes:
            proc_gb = proc['memory_mb'] / 1024
            total_process_memory += proc_gb
            proc_name = proc['name']
            print(f"  PID {proc['pid']:6d}: {proc_name:30s} {proc_gb:6.2f} GB")
            
            # Check if it's exploration server (by name or by being large python process)
            # Large python processes (>4GB) are likely exploration server
            is_exploration = (
                'exploration' in proc_name.lower() or 
                'exploration_server' in proc_name.lower() or
                (proc_name.lower() == 'python' and proc['memory_mb'] > 4000)
            )
            
            if is_exploration:
                exploration_server = proc
                print(f"    ⚠️  This is likely the exploration server - consider stopping it before training")
        print(f"  Total process memory: {total_process_memory:.2f} GB")
        print()
    
    # Estimate available for training
    # Reserve 0.5 GB for system overhead
    available_for_training = free_gb - 0.5
    
    # Calculate what would be available if exploration server stopped
    available_if_stopped = available_for_training
    if exploration_server:
        exploration_memory = exploration_server['memory_mb'] / 1024
        available_if_stopped = (free_gb + exploration_memory) - 0.5
    
    # Determine which memory to use for suggestions
    # If current memory is too low but stopping exploration server would help, use that
    if available_for_training < 1.0 and exploration_server and available_if_stopped >= 1.0:
        memory_for_suggestions = available_if_stopped
        show_stopped_warning = True
        print("❌ CRITICAL: Less than 1 GB available for training!")
        print("   You MUST free GPU memory before training.")
        print()
        print("="*70)
        print("💡 If you stop the exploration server:")
        print("="*70)
        print(f"   Available memory would be: {available_if_stopped:.2f} GB")
        print(f"   Command to stop: pkill -f 'exploration_server'")
        print()
    elif available_for_training >= 1.0:
        memory_for_suggestions = available_for_training
        show_stopped_warning = False
        print(f"Available for training: {available_for_training:.2f} GB (reserved 0.5 GB for overhead)")
        if exploration_server:
            print(f"If exploration server stopped: {available_if_stopped:.2f} GB available")
        print()
    else:
        # Even with exploration server stopped, not enough memory
        memory_for_suggestions = available_if_stopped
        show_stopped_warning = True
        print("❌ CRITICAL: Less than 1 GB available even if exploration server stopped!")
        print("   You need to free more GPU memory or use a very small model.")
        print()
    
    print(f"Available for training: {available_for_training:.2f} GB (reserved 0.5 GB for overhead)")
    print()
    
    # Suggest configurations
    print("="*70)
    if show_stopped_warning and available_for_training < 1.0:
        print("💡 Suggested Training Configurations (if exploration server stopped)")
    else:
        print("💡 Suggested Training Configurations")
    print("="*70)
    print()
    
    suggestions = suggest_configs(memory_for_suggestions)
    
    if not suggestions:
        print("⚠️  No safe configurations found.")
        if show_stopped_warning:
            print(f"   Even with {memory_for_suggestions:.2f} GB available, no configs fit.")
        else:
            print(f"   With {memory_for_suggestions:.2f} GB available, no configs fit.")
        print("   Consider:")
        print("   1. Stopping other GPU processes")
        print("   2. Using smaller model (depth=2 or depth=4)")
        print("   3. Using smaller batch size (device_batch_size=1)")
        print("   4. Using smaller sequence length (max_seq_len=256 or 512)")
        return 1
    
    print("Top recommended configurations (sorted by model size):")
    print()
    
    for i, config in enumerate(suggestions, 1):
        print(f"{i}. Depth={config['depth']}, SeqLen={config['seq_len']}, BatchSize={config['batch_size']}")
        print(f"   Estimated memory: {config['estimated_memory']:.2f} GB")
        print(f"   Safety margin: {config['safety_margin']:.2f} GB")
        # Calculate proper total_batch_size (must be multiple of device_batch_size * seq_len)
        world_tokens = config['batch_size'] * config['seq_len']
        total_batch = world_tokens * 4  # 4x for gradient accumulation
        
        print(f"   Command:")
        print(f"   python -m scripts.base_train \\")
        print(f"     --depth={config['depth']} \\")
        print(f"     --max_seq_len={config['seq_len']} \\")
        print(f"     --device_batch_size={config['batch_size']} \\")
        print(f"     --total_batch_size={total_batch} \\")
        print(f"     --num_iterations=1000")
        print()
    
    # Best recommendation
    best = suggestions[0]
    print("="*70)
    print("⭐ BEST RECOMMENDATION")
    print("="*70)
    print(f"Depth: {best['depth']}")
    print(f"Sequence Length: {best['seq_len']}")
    print(f"Device Batch Size: {best['batch_size']}")
    print(f"Estimated Memory: {best['estimated_memory']:.2f} GB")
    print(f"Safety Margin: {best['safety_margin']:.2f} GB")
    print()
    print("Full command:")
    # Calculate total_batch_size that's a multiple of (device_batch_size * max_seq_len)
    world_tokens = best['batch_size'] * best['seq_len']  # Assuming single GPU
    # Use a reasonable total batch size (e.g., 4x the world_tokens for gradient accumulation)
    # This ensures total_batch_size % world_tokens == 0
    total_batch = world_tokens * 4
    
    print(f"python -m scripts.base_train \\")
    print(f"  --depth={best['depth']} \\")
    print(f"  --max_seq_len={best['seq_len']} \\")
    print(f"  --device_batch_size={best['batch_size']} \\")
    print(f"  --total_batch_size={total_batch} \\")
    print(f"  --num_iterations=1000 \\")
    print(f"  --use_understanding=True")
    print()
    
    # Warnings
    if available_for_training < 3.0:
        print("⚠️  WARNING: Low GPU memory available.")
        print("   Training may be slow or fail. Consider freeing more memory.")
        print()
    
    if processes and any('exploration' in p['name'].lower() for p in processes):
        print("⚠️  WARNING: Exploration server is running.")
        print("   For best results, stop it before training:")
        print("   pkill -f 'exploration_server'")
        print()
    
    return 0

if __name__ == '__main__':
    sys.exit(main())


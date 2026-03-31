#!/usr/bin/env python3
"""
Quick GPU/CUDA diagnostic. Run from project root:
  python scripts/check_gpu.py
  or: .venv/bin/python scripts/check_gpu.py
"""
import sys
import os

def main():
    print("=== GPU / CUDA check ===\n")

    # 1. nvidia-smi (driver / GPU visible to OS)
    print("1. nvidia-smi (driver + GPU):")
    ret = os.system("nvidia-smi 2>/dev/null")
    if ret != 0:
        print("   nvidia-smi failed or not found → driver not installed, not in PATH, or no GPU.")
    print()

    # 2. PyTorch CUDA
    print("2. PyTorch CUDA:")
    try:
        import torch
        print(f"   torch.__version__ = {torch.__version__}")
        print(f"   torch.cuda.is_available() = {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"   torch.cuda.device_count() = {torch.cuda.device_count()}")
            print(f"   torch.version.cuda = {torch.version.cuda}")
            for i in range(torch.cuda.device_count()):
                print(f"   Device {i}: {torch.cuda.get_device_name(i)}")
        else:
            # Often the actual error is swallowed; trigger it to show
            try:
                _ = torch.cuda.device_count()
            except Exception as e:
                print(f"   Error when querying CUDA: {e}")
    except Exception as e:
        print(f"   Error: {e}")
    print()

    # 3. Environment hints
    print("3. Environment:")
    print(f"   CUDA_VISIBLE_DEVICES = {os.environ.get('CUDA_VISIBLE_DEVICES', '(not set)')}")
    if os.path.exists("/proc/driver/nvidia/version"):
        with open("/proc/driver/nvidia/version") as f:
            print(f"   Driver (kernel): {f.read().strip()}")
    else:
        print("   /proc/driver/nvidia/version not found (no nvidia driver loaded or not Linux).")
    print()

    # 4. Common causes of Error 304
    print("4. Error 304 / NVML often means:")
    print("   - WSL1 (no GPU support); use WSL2 with GPU passthrough.")
    print("   - Container without GPU: Docker needs --gpus all or nvidia-container-toolkit.")
    print("   - Driver not loaded: reboot after driver install, or run as root to load module.")
    print("   - PyTorch built for different CUDA/driver: reinstall torch with matching CUDA.")
    print("   - VM or remote session without GPU passthrough.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

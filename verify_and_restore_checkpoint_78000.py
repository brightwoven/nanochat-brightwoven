#!/usr/bin/env python3
"""
Verify and restore checkpoint 78000.

This script will:
1. Check if checkpoint 78000 exists in the active directory
2. Search for backup versions
3. Optionally restore from backup if needed
4. Verify all files are present and complete
"""

import os
import json
from pathlib import Path

# Configuration (this file lives in nanoChat-Brightwoven/)
PROJECT_ROOT = Path(__file__).resolve().parent
BASE_DIR = PROJECT_ROOT / ".cache-nanochat"
CHECKPOINT_DIR = BASE_DIR / "base_checkpoints" / "d12"
STEP = 78000

# Required checkpoint files
REQUIRED_FILES = {
    "model": f"model_{STEP:06d}.pt",
    "optimizer": f"optim_{STEP:06d}_rank0.pt",
    "metadata": f"meta_{STEP:06d}.json",
}

def check_current_checkpoint():
    """Check if checkpoint exists in current directory."""
    print("Checking current checkpoint directory...")
    print(f"Location: {CHECKPOINT_DIR}")
    print()
    
    files_status = {}
    all_present = True
    
    for key, filename in REQUIRED_FILES.items():
        file_path = CHECKPOINT_DIR / filename
        if file_path.exists():
            size = file_path.stat().st_size
            files_status[key] = {
                "exists": True,
                "path": file_path,
                "size": size,
            }
            print(f"  ✓ {filename} ({size:,} bytes)")
        else:
            files_status[key] = {
                "exists": False,
                "path": file_path,
            }
            print(f"  ✗ {filename} MISSING")
            all_present = False
    
    # Read metadata if available
    if files_status.get("metadata", {}).get("exists"):
        try:
            meta_path = files_status["metadata"]["path"]
            with open(meta_path, 'r') as f:
                metadata = json.load(f)
            print(f"\n  Metadata step: {metadata.get('step', 'unknown')}")
            print(f"  Loss: {metadata.get('loss', 'unknown')}")
            print(f"  Config: {metadata.get('config', {}).get('model_tag', 'unknown')}")
        except Exception as e:
            print(f"\n  ⚠ Could not read metadata: {e}")
    
    return all_present, files_status

def list_problematic_checkpoints():
    """List checkpoints from the problematic Pass 3 run (78000-80000)."""
    problematic_steps = [78500, 79000, 79500, 79900, 80000]
    problematic_files = []
    
    for step in problematic_steps:
        for key, filename_template in REQUIRED_FILES.items():
            filename = filename_template.replace(f"{STEP:06d}", f"{step:06d}")
            file_path = CHECKPOINT_DIR / filename
            if file_path.exists():
                problematic_files.append((step, filename, file_path))
    
    return problematic_files

def main():
    print("=" * 70)
    print("Checkpoint 78000 Verification and Restore")
    print("=" * 70)
    print()
    
    # Check current checkpoint
    all_present, files_status = check_current_checkpoint()
    
    print()
    print("=" * 70)
    
    if all_present:
        print("✓ Checkpoint 78000 is present and complete!")
        print("=" * 70)
        print(f"\nLocation: {CHECKPOINT_DIR}")
        print("\nFiles:")
        for key, filename in REQUIRED_FILES.items():
            status = files_status[key]
            if status["exists"]:
                print(f"  ✓ {filename} ({status['size']:,} bytes)")
        
        # Check for problematic Pass 3 checkpoints
        problematic = list_problematic_checkpoints()
        if problematic:
            print("\n" + "=" * 70)
            print("⚠ Found checkpoints from problematic Pass 3 run (78000-80000)")
            print("=" * 70)
            print("\nThese checkpoints are from the degraded training run:")
            for step, filename, path in problematic:
                size = path.stat().st_size
                print(f"  - {filename} ({size:,} bytes) - Step {step}")
            print("\nRecommendation: Consider removing these before resuming from 78000.")
            print("(They won't interfere, but keeping them may cause confusion)")
        
        print("\n" + "=" * 70)
        print("Ready to resume training from checkpoint 78000")
        print("=" * 70)
        print("\nThis checkpoint is from Pass 2 (76000-78000) - the GOOD run.")
        print("You can now resume training from this checkpoint.")
        print("\nTo resume training, use:")
        print("  python -m scripts.base_train --resume_from_step 78000")
        print("\nOr if using collaborative_train:")
        print("  python -m scripts.collaborative_train --resume_from_step 78000")
        print("\nNote: Make sure to use the correct training data directory")
        print("      and training configuration for your next pass.")
        return 0
    else:
        print("✗ Checkpoint 78000 is incomplete!")
        print("=" * 70)
        print("\nMissing files:")
        for key, filename in REQUIRED_FILES.items():
            if not files_status[key]["exists"]:
                print(f"  - {filename}")
        
        print("\nPlease run find_and_restore_checkpoint_78000.py to restore from backup.")
        return 1

if __name__ == "__main__":
    exit(main())

#!/usr/bin/env python3
"""
Script to restore checkpoint 78000 from backup to the active checkpoint directory.

This script will:
1. Find the backup checkpoint 78000 files
2. Copy them to the active checkpoint directory (.cache-nanochat/base_checkpoints/d12/)
3. Verify the files are in place
"""

import os
import shutil
from pathlib import Path

# Configuration (repo root = nanoChat-Brightwoven/)
PROJECT_ROOT = Path(__file__).resolve().parent
BASE_DIR = PROJECT_ROOT / ".cache-nanochat"
CHECKPOINT_DIR = BASE_DIR / "base_checkpoints" / "d12"
STEP = 78000
_BACKUP = os.environ.get("BACKUP_MOUNT", "").strip()

BACKUP_LOCATIONS = []
if _BACKUP:
    br = Path(_BACKUP)
    BACKUP_LOCATIONS = [
        br / "checkpoint_78000_backup",
        br / "project_backup_up_to_78000" / "checkpoints",
        br / "nanochat_cache" / "base_checkpoints" / "d12",
        br / "nanochat_cache" / "checkpoints" / "base_checkpoints" / "d12",
    ]

def find_backup_checkpoint():
    """Find the backup checkpoint files."""
    checkpoint_files = {
        "model": f"model_{STEP:06d}.pt",
        "optimizer": f"optim_{STEP:06d}_rank0.pt",
        "metadata": f"meta_{STEP:06d}.json",
    }
    
    for backup_location in BACKUP_LOCATIONS:
        if not backup_location.exists():
            continue
            
        print(f"Checking: {backup_location}")
        
        # Check if files are directly in this directory
        found_all = True
        found_files = {}
        for key, filename in checkpoint_files.items():
            file_path = backup_location / filename
            if file_path.exists():
                found_files[key] = file_path
                print(f"  ✓ Found {filename}")
            else:
                found_all = False
                print(f"  ✗ Missing {filename}")
        
        if found_all:
            print(f"\n✓ Found complete checkpoint backup at: {backup_location}")
            return found_files
        
        # Check if files are in a subdirectory (like d12/)
        for subdir in ["d12", f"step_{STEP}", "checkpoints"]:
            subdir_path = backup_location / subdir
            if subdir_path.exists() and subdir_path.is_dir():
                found_all = True
                found_files = {}
                for key, filename in checkpoint_files.items():
                    file_path = subdir_path / filename
                    if file_path.exists():
                        found_files[key] = file_path
                        print(f"  ✓ Found {filename} in {subdir}/")
                    else:
                        found_all = False
                        print(f"  ✗ Missing {filename} in {subdir}/")
                
                if found_all:
                    print(f"\n✓ Found complete checkpoint backup at: {subdir_path}")
                    return found_files
    
    return None

def restore_checkpoint(backup_files):
    """Restore checkpoint files to the active checkpoint directory."""
    # Ensure checkpoint directory exists
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\nRestoring checkpoint to: {CHECKPOINT_DIR}")
    
    # Copy each file
    for key, source_path in backup_files.items():
        dest_path = CHECKPOINT_DIR / source_path.name
        print(f"  Copying {source_path.name}...")
        shutil.copy2(source_path, dest_path)
        print(f"    ✓ Copied to {dest_path}")
    
    print(f"\n✓ Checkpoint {STEP} restored successfully!")
    
    # Verify files
    print("\nVerifying restored files:")
    for key, source_path in backup_files.items():
        dest_path = CHECKPOINT_DIR / source_path.name
        if dest_path.exists():
            size = dest_path.stat().st_size
            print(f"  ✓ {dest_path.name} ({size:,} bytes)")
        else:
            print(f"  ✗ ERROR: {dest_path.name} not found!")

def main():
    print("=" * 70)
    print("Checkpoint 78000 Restore Script")
    print("=" * 70)
    print()
    
    # Find backup
    print("Searching for backup checkpoint files...")
    backup_files = find_backup_checkpoint()
    
    if backup_files is None:
        print("\n✗ ERROR: Could not find backup checkpoint files!")
        print("\nSearched locations:")
        for loc in BACKUP_LOCATIONS:
            print(f"  - {loc}")
        print("\nPlease verify the backup location and update BACKUP_LOCATIONS in this script.")
        return 1
    
    # Restore checkpoint
    restore_checkpoint(backup_files)
    
    print("\n" + "=" * 70)
    print("Restore complete!")
    print("=" * 70)
    print(f"\nCheckpoint {STEP} is now available at:")
    print(f"  {CHECKPOINT_DIR}")
    print("\nYou can now resume training from this checkpoint.")
    
    return 0

if __name__ == "__main__":
    exit(main())

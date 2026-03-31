#!/usr/bin/env python3
"""
Find and restore checkpoint 78000 from backup locations.

This script will:
1. Search multiple possible backup locations
2. Find checkpoint 78000 files (model, optimizer, metadata)
3. Copy them to the active checkpoint directory
4. Verify the restoration
"""

import os
import shutil
from pathlib import Path

# Configuration
PROJECT_ROOT = Path(__file__).resolve().parent
BASE_DIR = PROJECT_ROOT / ".cache-nanochat"
CHECKPOINT_DIR = BASE_DIR / "base_checkpoints" / "d12"
STEP = 78000
MODEL_TAG = "d12"

# Optional: export BACKUP_MOUNT to your portable drive before running
_BACKUP_ROOT = os.environ.get("BACKUP_MOUNT", "").strip()

# Checkpoint file names
CHECKPOINT_FILES = {
    "model": f"model_{STEP:06d}.pt",
    "optimizer": f"optim_{STEP:06d}_rank0.pt",
    "metadata": f"meta_{STEP:06d}.json",
}

def _backup_paths(root: Path):
    return [
        root / "checkpoint_78000_backup",
        root / "checkpoint_78000_backup" / "d12",
        root / "project_backup_up_to_78000",
        root / "project_backup_up_to_78000" / "checkpoints",
        root / "project_backup_up_to_78000" / "checkpoints" / "d12",
        root / "project_backup_up_to_78000" / "base_checkpoints",
        root / "project_backup_up_to_78000" / "base_checkpoints" / "d12",
        root / "nanochat_cache",
        root / "nanochat_cache" / "base_checkpoints",
        root / "nanochat_cache" / "base_checkpoints" / "d12",
        root / "nanochat_cache" / "checkpoints",
        root / "nanochat_cache" / "checkpoints" / "base_checkpoints",
        root / "nanochat_cache" / "checkpoints" / "base_checkpoints" / "d12",
    ]

# Possible backup locations to search
BACKUP_LOCATIONS = []
if _BACKUP_ROOT:
    BACKUP_LOCATIONS.extend(_backup_paths(Path(_BACKUP_ROOT)))
BACKUP_LOCATIONS.append(BASE_DIR / "base_checkpoints" / MODEL_TAG)

def find_backup_checkpoint():
    """Search for backup checkpoint files."""
    print("Searching for checkpoint 78000 backup files...")
    print("=" * 70)
    
    for backup_location in BACKUP_LOCATIONS:
        if not backup_location.exists():
            continue
        
        print(f"\nChecking: {backup_location}")
        
        # Check if all files exist in this location
        found_files = {}
        all_found = True
        
        for key, filename in CHECKPOINT_FILES.items():
            file_path = backup_location / filename
            if file_path.exists() and file_path.is_file():
                size = file_path.stat().st_size
                found_files[key] = file_path
                print(f"  ✓ {filename} ({size:,} bytes)")
            else:
                all_found = False
                print(f"  ✗ {filename} not found")
        
        if all_found:
            print(f"\n✓ Found complete checkpoint backup!")
            return found_files
    
    return None

def restore_checkpoint(backup_files):
    """Restore checkpoint files to active directory."""
    print("\n" + "=" * 70)
    print("Restoring checkpoint to active directory...")
    print("=" * 70)
    
    # Ensure checkpoint directory exists
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\nTarget directory: {CHECKPOINT_DIR}")
    
    # Check if files already exist
    existing_files = []
    for key, filename in CHECKPOINT_FILES.items():
        dest_path = CHECKPOINT_DIR / filename
        if dest_path.exists():
            existing_files.append(filename)
            print(f"  ⚠ {filename} already exists")
    
    if existing_files:
        response = input(f"\n{len(existing_files)} file(s) already exist. Overwrite? (yes/no): ")
        if response.lower() != "yes":
            print("Restore cancelled.")
            return False
    
    # Copy files
    print("\nCopying files...")
    for key, source_path in backup_files.items():
        dest_path = CHECKPOINT_DIR / source_path.name
        print(f"  Copying {source_path.name}...")
        try:
            shutil.copy2(source_path, dest_path)
            size = dest_path.stat().st_size
            print(f"    ✓ Copied ({size:,} bytes)")
        except Exception as e:
            print(f"    ✗ ERROR: {e}")
            return False
    
    # Verify
    print("\nVerifying restored files...")
    all_ok = True
    for key, filename in CHECKPOINT_FILES.items():
        dest_path = CHECKPOINT_DIR / filename
        if dest_path.exists():
            size = dest_path.stat().st_size
            print(f"  ✓ {filename} verified ({size:,} bytes)")
        else:
            print(f"  ✗ ERROR: {filename} not found after copy!")
            all_ok = False
    
    return all_ok

def main():
    print("=" * 70)
    print("Checkpoint 78000 Restore Script")
    print("=" * 70)
    print()
    
    # Find backup
    backup_files = find_backup_checkpoint()
    
    if backup_files is None:
        print("\n" + "=" * 70)
        print("✗ ERROR: Could not find backup checkpoint files!")
        print("=" * 70)
        print("\nSearched locations:")
        for loc in BACKUP_LOCATIONS:
            exists = "✓" if loc.exists() else "✗"
            print(f"  {exists} {loc}")
        print("\nPlease:")
        print("1. Verify the backup location exists")
        print("2. Check that checkpoint 78000 files are present")
        print("3. Update BACKUP_LOCATIONS in this script if needed")
        return 1
    
    # Restore
    if restore_checkpoint(backup_files):
        print("\n" + "=" * 70)
        print("✓ Checkpoint 78000 restored successfully!")
        print("=" * 70)
        print(f"\nCheckpoint location: {CHECKPOINT_DIR}")
        print("\nFiles restored:")
        for key, filename in CHECKPOINT_FILES.items():
            print(f"  - {filename}")
        print("\nYou can now resume training from checkpoint 78000.")
        return 0
    else:
        print("\n✗ Restore failed. Please check errors above.")
        return 1

if __name__ == "__main__":
    exit(main())

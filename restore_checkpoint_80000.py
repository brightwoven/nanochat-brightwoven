#!/usr/bin/env python3
"""
Restore checkpoint 80000 from backup (e.g. portableCaerwen_) into the project
so Pass 3 on physics_clean can resume.

Needed files for step 80000:
  - model_080000.pt
  - meta_080000.json
  - optim_080000_rank0.pt  (required for resuming training)

Usage:
  export BACKUP_MOUNT=/path/to/your/backup/drive   # optional default search root
  python restore_checkpoint_80000.py
  python restore_checkpoint_80000.py /path/to/backup/root
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
CHECKPOINT_DIR = PROJECT_ROOT / ".cache-nanochat" / "base_checkpoints" / "d12"
STEP = 80000

FILES = {
    "model": f"model_{STEP:06d}.pt",
    "meta": f"meta_{STEP:06d}.json",
    "optim": f"optim_{STEP:06d}_rank0.pt",
}


def dirs_under(root: Path, *subdirs: str) -> list[Path]:
    out = [root]
    for s in subdirs:
        out.append(root / s)
    return out


def default_search_roots() -> list[Path]:
    env = os.environ.get("BACKUP_MOUNT", "").strip()
    if env:
        p = Path(env)
        return [p] if p.is_dir() else []
    return []


def search_backup(custom_root: Path | None) -> dict[str, Path] | None:
    if custom_root is not None:
        candidates = [
            custom_root,
            custom_root / "base_checkpoints" / "d12",
            custom_root / ".cache-nanochat" / "base_checkpoints" / "d12",
            custom_root / "d12",
            custom_root / "checkpoint_80000_backup",
            custom_root / "checkpoint_80000_backup" / "d12",
        ]
        # Add nanoChat-Brightwoven* backup d12 dirs if they exist
        try:
            for p in custom_root.iterdir():
                if p.is_dir() and "nanoChat" in p.name and "Brightwoven" in p.name:
                    d12 = p / ".cache-nanochat" / "base_checkpoints" / "d12"
                    if d12.exists():
                        candidates.append(d12)
        except OSError:
            pass
    else:
        candidates = []
        for r in default_search_roots():
            candidates.extend([
                r,
                r / "base_checkpoints" / "d12",
                r / ".cache-nanochat" / "base_checkpoints" / "d12",
                r / "project_backup_up_to_78000" / ".cache-nanochat" / "base_checkpoints" / "d12",
                r / "nanochat_cache" / "base_checkpoints" / "d12",
                r / "checkpoint_80000_backup",
                r / "checkpoint_80000_backup" / "d12",
                r / "checkpoint_78000_backup",
            ])
            try:
                for p in r.iterdir():
                    if p.is_dir() and "nanoChat" in p.name and "Brightwoven" in p.name:
                        d12 = p / ".cache-nanochat" / "base_checkpoints" / "d12"
                        if d12.exists():
                            candidates.append(d12)
            except OSError:
                pass

    seen = set()
    for d in candidates:
        d = d.resolve()
        if not d.exists() or d in seen:
            continue
        seen.add(d)
        found = {}
        for key, fname in FILES.items():
            path = d / fname
            if path.is_file():
                found[key] = path
        if len(found) == len(FILES):
            return found
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Restore checkpoint 80000 from backup")
    ap.add_argument(
        "backup_root",
        nargs="?",
        type=Path,
        default=None,
        help="Backup root directory (or set BACKUP_MOUNT)",
    )
    args = ap.parse_args()

    print("Restore checkpoint 80000")
    print("Target dir:", CHECKPOINT_DIR)
    print()

    backup = search_backup(args.backup_root)
    if backup is None:
        print("No full checkpoint 80000 found.")
        if args.backup_root is None:
            roots = default_search_roots()
            if roots:
                print("Searched under:", *roots, sep="\n  ")
            else:
                print("No BACKUP_MOUNT and no search roots — pass the backup path as an argument.")
            print()
            print("Example:")
            print("  export BACKUP_MOUNT=/run/media/you/your-drive")
            print("  python restore_checkpoint_80000.py")
            print("  # or: python restore_checkpoint_80000.py /run/media/you/your-drive")
        else:
            print("Searched under:", args.backup_root)
        return 1

    # Report where we found it
    parent = next(iter(backup.values())).parent
    print("Found at:", parent)
    for key, p in backup.items():
        print("  ", p.name, p.stat().st_size, "bytes")
    print()

    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    for key, src in backup.items():
        dst = CHECKPOINT_DIR / src.name
        print("Copying", src.name, "->", dst)
        shutil.copy2(src, dst)
    print()
    print("Checkpoint 80000 restored. You can run:")
    print("  PHYSICS_CLEAN=1 ./scripts/start_physics_complete_training.sh 80000 3")
    return 0


if __name__ == "__main__":
    sys.exit(main())

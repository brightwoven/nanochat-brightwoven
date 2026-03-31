#!/usr/bin/env python3
"""
Wrapper: delegates to extract_understanding.py --last
Preserved for compatibility with existing docs/scripts.
"""

import os
import sys
import subprocess
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_last_understanding.py <log_file> [state_file]")
        sys.exit(1)

    log_file = sys.argv[1]
    state_file = sys.argv[2] if len(sys.argv) > 2 else None

    script_dir = Path(__file__).parent
    unified = script_dir / "extract_understanding.py"
    cmd = [sys.executable, str(unified), "--last", log_file]
    if state_file:
        cmd += ["--output", state_file]

    subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()

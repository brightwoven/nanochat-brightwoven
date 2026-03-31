#!/usr/bin/env python3
"""
Simple monitor wrapper.

Purpose: keep the minimal UX but delegate to monitor_progress.py with a
--simple flag, so there's a single source of truth for monitoring logic.
"""

import os
import sys
import subprocess


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    monitor_path = os.path.join(script_dir, "monitor_progress.py")
    cmd = [sys.executable, monitor_path, "--simple"]
    try:
        subprocess.run(cmd, check=False)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

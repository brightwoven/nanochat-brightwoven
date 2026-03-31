#!/usr/bin/env python3
"""
Wrapper: delegates to extract_understanding.py --all
Preserved for compatibility.
"""

import sys
import subprocess
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        print("Usage: python extract_understanding_insights.py <log_file> <output_json>")
        sys.exit(1)

    log_file = sys.argv[1]
    output_file = sys.argv[2]

    script_dir = Path(__file__).parent
    unified = script_dir / "extract_understanding.py"
    cmd = [sys.executable, str(unified), "--all", log_file, "--output", output_file]
    subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()


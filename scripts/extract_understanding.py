#!/usr/bin/env python3
"""
Unified understanding extraction.

Modes:
  --last   Extract only the last understanding section (default)
  --all    Extract all understanding sections

Outputs JSON to stdout or to --output if provided.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional


def read_log(log_file: Path) -> str:
    try:
        return log_file.read_text(encoding="utf-8", errors="ignore")
    except FileNotFoundError:
        print(f"❌ Log file not found: {log_file}", file=sys.stderr)
        sys.exit(1)


def extract_all(content: str) -> List[Dict[str, Any]]:
    """Extract all understanding sections."""
    pattern = r'=== UNDERSTANDING.*?===(.*?)(?=\n\n|\n===|\Z)'
    matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)
    insights = []
    for m in matches:
        section = m.group(1).strip()
        if section:
            insights.append({"raw_content": section})
    return insights


def extract_last(content: str) -> Optional[Dict[str, Any]]:
    """Extract the last 'Step N: Understanding What's Happening' section."""
    matches = list(re.finditer(r'Step (\d+): Understanding What\'s Happening', content))
    if not matches:
        return None
    last_match = matches[-1]
    step = int(last_match.group(1))
    start = last_match.end()
    # Grab until next Step or end
    end_match = re.search(r'\nStep \d+: Understanding What\'s Happening', content[start:])
    end = start + end_match.start() if end_match else len(content)
    section = content[start:end].strip()
    return {"step": step, "raw_content": section}


def write_output(data, output: Optional[Path]):
    if output:
        output.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"✅ Wrote {output}")
    else:
        json.dump(data, sys.stdout, indent=2)
        sys.stdout.write("\n")


def parse_args():
    p = argparse.ArgumentParser(description="Extract understanding sections from training logs")
    p.add_argument("log_file", type=Path, help="Path to training log")
    p.add_argument("--output", "-o", type=Path, help="Optional output JSON file")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--last", action="store_true", help="Extract only the last understanding section (default)")
    mode.add_argument("--all", action="store_true", help="Extract all understanding sections")
    return p.parse_args()


def main():
    args = parse_args()
    content = read_log(args.log_file)

    if args.all:
        insights = extract_all(content)
        if not insights:
            print("No understanding sections found.", file=sys.stderr)
            sys.exit(1)
        write_output(insights, args.output)
    else:
        # default: last
        last = extract_last(content)
        if not last:
            print("No understanding sections found.", file=sys.stderr)
            sys.exit(1)
        write_output(last, args.output)


if __name__ == "__main__":
    main()


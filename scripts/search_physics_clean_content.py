#!/usr/bin/env python3
"""Search physics_clean parquet files for a string (e.g. Antenna Design and Construction)."""
import os
import sys
from pathlib import Path

import pyarrow.parquet as pq

def main():
    data_dir = Path(__file__).resolve().parent.parent / ".cache-nanochat" / "linear_data" / "physics_clean"
    if not data_dir.exists():
        print(f"Data dir not found: {data_dir}")
        sys.exit(1)

    search_terms = [
        "Antenna Design and Construction",
        "Science and Technology of Antenna",
        "Antenna Design",
    ]
    # Also search for number-range patterns that might appear in text
    number_line = "1, 194, 1-151, 572-585"

    parquet_files = sorted(data_dir.glob("*.parquet"))
    print(f"Searching {len(parquet_files)} parquet files in {data_dir}...")
    print()

    found = []
    for path in parquet_files:
        try:
            table = pq.read_table(path)
            text_col = None
            for col in ["text", "content", "data"]:
                if col in table.column_names:
                    text_col = col
                    break
            if not text_col:
                continue
            text = table[text_col][0].as_py() if len(table) > 0 else ""
            if not text:
                continue
            text_lower = text.lower()
            for term in search_terms:
                if term.lower() in text_lower:
                    # Get snippet around first occurrence
                    idx = text_lower.find(term.lower())
                    start = max(0, idx - 80)
                    end = min(len(text), idx + len(term) + 120)
                    snippet = text[start:end].replace("\n", " ")
                    found.append((path.name, term, snippet))
                    break
        except Exception as e:
            pass  # skip corrupted or unreadable

    if not found:
        print("No matches found in physics_clean for:")
        for t in search_terms:
            print(f"  - {t!r}")
        print()
        print("Trying base physics (non-clean) linear data...")
        base_dir = data_dir.parent / "physics"
        if base_dir.exists():
            parquet_files = sorted(base_dir.glob("*.parquet"))[:5000]
            for path in parquet_files:
                try:
                    table = pq.read_table(path)
                    text_col = next((c for c in ["text", "content", "data"] if c in table.column_names), None)
                    if not text_col:
                        continue
                    text = table[text_col][0].as_py() if len(table) > 0 else ""
                    if text and "Antenna" in text:
                        idx = text.find("Antenna")
                        snippet = text[max(0, idx - 80) : idx + 200].replace("\n", " ")
                        print(f"  Found in {path.name}: ...{snippet}...")
                        found.append((path.name, "Antenna", snippet))
                except Exception:
                    pass
    else:
        for fname, term, snippet in found:
            print(f"File: {fname}")
            print(f"Term: {term}")
            print(f"Snippet: ...{snippet}...")
            print()

    if not found:
        print("No matches in physics or physics_clean. The model output may be a blend or from a different dataset.")

if __name__ == "__main__":
    main()

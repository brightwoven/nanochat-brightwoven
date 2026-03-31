#!/usr/bin/env python3
"""Search parquet files in a directory for a string in the text column."""
import sys
from pathlib import Path

import pyarrow.parquet as pq

def search_dir(data_dir: Path, term: str, max_files: int = None, verbose: bool = True):
    data_dir = Path(data_dir)
    if not data_dir.exists():
        print(f"Dir not found: {data_dir}")
        return []
    parquet_files = sorted(data_dir.glob("*.parquet"))
    if max_files:
        parquet_files = parquet_files[:max_files]
    total = len(parquet_files)
    found = []
    term_lower = term.lower()
    for i, path in enumerate(parquet_files):
        if verbose and total > 10 and (i + 1) % 50 == 0:
            print(f"  ... scanned {i + 1}/{total} files, {len(found)} hit(s) so far", flush=True)
        try:
            table = pq.read_table(path)
            text_col = None
            for col in ["text", "content", "data"]:
                if col in table.column_names:
                    text_col = col
                    break
            if not text_col:
                continue
            for row_idx in range(len(table)):
                text = table[text_col][row_idx].as_py()
                if not text or not isinstance(text, str):
                    continue
                if term_lower in text.lower():
                    idx = text.lower().find(term_lower)
                    start = max(0, idx - 100)
                    end = min(len(text), idx + len(term) + 150)
                    snippet = text[start:end].replace("\n", " ")
                    found.append((path.name, row_idx, snippet))
        except Exception as e:
            pass
    return found

def main():
    term = sys.argv[1] if len(sys.argv) > 1 else "superp"
    base = Path(__file__).resolve().parent.parent
    # Optional: pass a single directory to search (e.g. .cache-nanochat/base_data)
    if len(sys.argv) >= 3:
        data_dir = Path(sys.argv[2])
        if not data_dir.is_absolute():
            data_dir = base / data_dir
        dirs_to_search = [data_dir]
    else:
        linear = base / ".cache-nanochat" / "linear_data"
        dirs_to_search = [linear / d for d in ("physics", "physics_clean", "physics_complete")]
    max_files = int(sys.argv[3]) if len(sys.argv) >= 4 else None
    if max_files:
        print(f"Limiting to first {max_files} parquet files per directory.")
    for data_dir in dirs_to_search:
        if not data_dir.exists():
            print(f"Skipping (not found): {data_dir}")
            continue
        print(f"Searching {data_dir} (all parquet files) for {term!r}...")
        found = search_dir(data_dir, term, max_files=max_files)
        print(f"  Found {len(found)} hit(s)")
        for fname, row_idx, snippet in found[:20]:
            print(f"  File: {fname} row={row_idx}")
            print(f"  Snippet: ...{snippet}...")
            print()
        if found and len(found) > 20:
            print(f"  ... and {len(found) - 20} more")
    print("Done.")

if __name__ == "__main__":
    main()

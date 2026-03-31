#!/usr/bin/env python3
"""
Inspect what parquet shards a training run actually went through, and preview their content.

Extracts shard order from the training log (DataLoader "Opening parquet file X/N: shard_*.parquet"
for the *train* split), then samples text from those shards and optionally counts
family-related (or other) phrases to see what's in the data the model was trained on.

Usage:
    python scripts/inspect_run_data.py [training_log]
    python scripts/inspect_run_data.py .cache-nanochat/logs/training_20260208_061803.log

If no log is given, uses the most recent training_*.log in .cache-nanochat/logs/.
"""

import os
import re
import sys
from pathlib import Path

# Add project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pyarrow.parquet as pq
except ImportError:
    print("Error: pyarrow required. pip install pyarrow")
    sys.exit(1)

from nanochat.common import get_base_dir
from nanochat.dataset import list_parquet_files


# Phrases to count (lowercase); model keeps latching onto family/teaching content
FAMILY_PHRASES = [
    "my wife", "my husband", "my kids", "my child", "my children",
    "my mother", "my father", "my mom", "my dad",
    "my daughter", "my son", "my sister", "my brother",
    "my family", "my parents", "my grandmother", "my grandfather",
    "my class", "my students", "my teacher", "my teaching",
    "teach me", "my friend", "my friends",
]


def find_latest_training_log():
    """Return path to most recent training_*.log in base_dir/logs."""
    base = get_base_dir()
    log_dir = Path(base) / "logs"
    if not log_dir.exists():
        return None
    logs = sorted(log_dir.glob("training_*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    return str(logs[0]) if logs else None


def extract_train_shards_from_log(log_path):
    """
    Parse training log for train-split parquet openings.
    Pattern: [DataLoader] Opening parquet file <K>/<N>: shard_XXXXX.parquet
    We only want train split: N should be 1340 (or similar); val is 1/1.
    Returns list of shard filenames in order (e.g. ['shard_00000.parquet', ...]).
    """
    shards = []
    # Train split lines look like: Opening parquet file 1/1340: shard_00000.parquet
    # Val split: Opening parquet file 1/1: shard_01340.parquet
    train_pattern = re.compile(r"Opening parquet file (\d+)/(\d+): (shard_\d+\.parquet)")
    with open(log_path, "r") as f:
        for line in f:
            m = train_pattern.search(line)
            if not m:
                continue
            k, n, name = m.groups()
            # Train has many files (e.g. 1340), val has 1
            if n != "1":
                shards.append(name)
    return shards


def count_phrases_in_text(text, phrases):
    """Return how many of the phrases (lowercase) appear in text (lowercased)."""
    if not text:
        return 0
    t = text.lower()
    return sum(1 for p in phrases if p in t)


def sample_shard_content(shard_path, max_row_groups=2, max_docs_per_rg=50, max_chars=400):
    """
    Read up to max_row_groups row groups, sample docs, return list of (text_snippet, phrase_count).
    """
    results = []
    try:
        pf = pq.ParquetFile(shard_path)
        n_rg = pf.num_row_groups
        for rg_idx in range(min(max_row_groups, n_rg)):
            rg = pf.read_row_group(rg_idx)
            texts = rg.column("text").to_pylist()
            for i, text in enumerate(texts[:max_docs_per_rg]):
                if not text or not isinstance(text, str):
                    continue
                snippet = text[:max_chars].replace("\n", " ")
                cnt = count_phrases_in_text(text, FAMILY_PHRASES)
                results.append((snippet, cnt))
    except Exception as e:
        results.append((f"(Error reading shard: {e})", 0))
    return results


def main():
    log_path = sys.argv[1] if len(sys.argv) > 1 else find_latest_training_log()
    if not log_path or not os.path.exists(log_path):
        print("Usage: python scripts/inspect_run_data.py [training_log]")
        print("  No log path given and no training_*.log found in .cache-nanochat/logs/")
        sys.exit(1)

    base_dir = Path(get_base_dir())
    data_dir = base_dir / "base_data"
    if not data_dir.exists():
        print(f"Data dir not found: {data_dir}")
        sys.exit(1)

    parquet_paths = list_parquet_files()
    if not parquet_paths:
        print("No parquet files found in base_data.")
        sys.exit(1)

    print(f"Log: {log_path}")
    shards = extract_train_shards_from_log(log_path)
    if not shards:
        print("No train shard openings found in log (look for 'Opening parquet file X/1340: shard_*.parquet').")
        sys.exit(0)

    print(f"Train shards seen in this run (in order): {len(shards)}")
    for name in shards[:20]:
        print(f"  {name}")
    if len(shards) > 20:
        print(f"  ... and {len(shards) - 20} more")

    # Resolve paths: we have shard filenames; match to full paths
    name_to_path = {os.path.basename(p): p for p in parquet_paths}

    # Limit how many shards we open (can be slow)
    max_shards_to_preview = 10
    to_preview = shards[:max_shards_to_preview]
    missing = [n for n in to_preview if n not in name_to_path]
    if missing:
        print(f"\nNote: Some shards not found on disk (may be from another machine): {missing}")

    print("\n" + "=" * 60)
    print("Content preview and family-phrase counts")
    print("(Phrases: my wife, my kids, my mother, my class, teach me, ...)")
    print("=" * 60)

    total_docs = 0
    total_with_family = 0
    all_snippets = []

    for name in to_preview:
        path = name_to_path.get(name)
        if not path:
            continue
        path = str(path)
        samples = sample_shard_content(path, max_row_groups=2, max_docs_per_rg=30, max_chars=350)
        n_with = sum(1 for _, c in samples if c > 0)
        total_docs += len(samples)
        total_with_family += n_with
        print(f"\n--- {name} ---")
        print(f"  Sampled {len(samples)} docs; {n_with} contain family/teaching phrases")
        # Show a couple of high-count snippets
        with_phrases = [(s, c) for s, c in samples if c > 0]
        for snippet, cnt in with_phrases[:3]:
            print(f"  [{cnt} phrases] {snippet[:200]}...")
        if not with_phrases and samples:
            print(f"  Sample (no phrases): {samples[0][0][:180]}...")
        all_snippets.extend(samples)

    if total_docs > 0:
        pct = 100.0 * total_with_family / total_docs
        print("\n" + "=" * 60)
        print(f"Summary (over {len(to_preview)} shards, {total_docs} sampled docs)")
        print(f"  Docs containing any family/teaching phrase: {total_with_family} ({pct:.1f}%)")
        print("=" * 60)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Helper script to convert your own text data (paragraph by paragraph) 
into parquet format for nanoChat base training.

Usage:
    python dev/create_custom_parquet.py \
        --input your_text_file.txt \
        --output ~/.cache/nanochat/base_data/custom_shard_00000.parquet \
        --chars_per_shard 250000000

Or read from stdin:
    cat your_text.txt | python dev/create_custom_parquet.py --output custom.parquet
"""
import argparse
import os
import sys
import pyarrow.parquet as pq
import pyarrow as pa
from pathlib import Path

def create_parquet_from_text(input_text, output_path, chars_per_shard=250_000_000, row_group_size=1024):
    """
    Convert text data into parquet format for nanoChat training.
    
    Args:
        input_text: String or list of strings (paragraphs/documents)
        output_path: Path to output parquet file
        chars_per_shard: Target characters per shard (default: 250M, matching Karpathy's format)
        row_group_size: Number of documents per row group (default: 1024)
    """
    # Handle different input types
    if isinstance(input_text, str):
        # Split by double newlines (paragraphs) or single newlines
        paragraphs = [p.strip() for p in input_text.split('\n\n') if p.strip()]
        if len(paragraphs) == 1:
            # If no double newlines, try single newlines
            paragraphs = [p.strip() for p in input_text.split('\n') if p.strip()]
    elif isinstance(input_text, list):
        paragraphs = [p.strip() for p in input_text if p.strip()]
    else:
        raise ValueError(f"Unsupported input type: {type(input_text)}")
    
    if not paragraphs:
        print("Warning: No paragraphs found in input!")
        return
    
    print(f"Processing {len(paragraphs)} paragraphs...")
    print(f"Total characters: {sum(len(p) for p in paragraphs):,}")
    
    # Create parquet file
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Write to parquet
    table = pa.Table.from_pydict({"text": paragraphs})
    pq.write_table(
        table,
        str(output_path),
        row_group_size=row_group_size,
        use_dictionary=False,
        compression="zstd",
        compression_level=3,
        write_statistics=False,
    )
    
    file_size = output_path.stat().st_size / (1024 * 1024)  # MB
    print(f"✅ Created {output_path}")
    print(f"   Size: {file_size:.2f} MB")
    print(f"   Documents: {len(paragraphs)}")
    print(f"   Characters: {sum(len(p) for p in paragraphs):,}")

def main():
    parser = argparse.ArgumentParser(
        description="Convert text data to parquet format for nanoChat base training"
    )
    parser.add_argument(
        "--input", "-i",
        type=str,
        help="Input text file (or use stdin with -)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="Output parquet file path"
    )
    parser.add_argument(
        "--chars_per_shard",
        type=int,
        default=250_000_000,
        help="Target characters per shard (default: 250M)"
    )
    parser.add_argument(
        "--row_group_size",
        type=int,
        default=1024,
        help="Documents per row group (default: 1024)"
    )
    
    args = parser.parse_args()
    
    # Read input
    if args.input:
        if args.input == "-":
            # Read from stdin
            input_text = sys.stdin.read()
        else:
            with open(args.input, 'r', encoding='utf-8') as f:
                input_text = f.read()
    else:
        # Default to stdin
        input_text = sys.stdin.read()
    
    # Create parquet
    create_parquet_from_text(
        input_text,
        args.output,
        chars_per_shard=args.chars_per_shard,
        row_group_size=args.row_group_size
    )

if __name__ == "__main__":
    main()


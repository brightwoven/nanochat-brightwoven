#!/usr/bin/env python3
"""
Download and add ArXiv Physics dataset to training data.

This script:
1. Downloads the ArXiv Physics dataset from Hugging Face
2. Converts it to parquet format compatible with nanoChat training
3. Adds it to the base_data directory

Usage:
    python -m scripts.add_arxiv_physics_dataset
    python -m scripts.add_arxiv_physics_dataset --max-examples 10000  # Limit for testing
"""

import os
import sys
import time
import argparse
import pyarrow.parquet as pq
import pyarrow as pa
from pathlib import Path

from nanochat.common import get_base_dir

def check_dataset_structure(ds):
    """Check what columns/format the dataset has."""
    print("📊 Dataset structure:")
    print(f"   Features: {ds.features}")
    print(f"   Num rows: {len(ds)}")
    if len(ds) > 0:
        print(f"   First example keys: {list(ds[0].keys())}")
        # Show first example (truncated)
        first_ex = ds[0]
        for key, value in first_ex.items():
            if isinstance(value, str):
                preview = value[:100] + "..." if len(value) > 100 else value
                print(f"   {key}: {preview}")
            else:
                print(f"   {key}: {type(value).__name__}")
    return ds

def extract_text_from_dataset(ds, max_examples=None):
    """Extract text content from the dataset, handling different possible formats."""
    texts = []
    
    # Check what columns are available
    if len(ds) == 0:
        print("⚠️  Warning: Dataset is empty!")
        return texts
    
    first_example = ds[0]
    columns = list(first_example.keys())
    print(f"📋 Available columns: {columns}")
    
    # Try to find text fields
    # ArXiv papers typically have: 'text', 'content', 'abstract', 'title', 'body'
    text_fields = []
    for field in ['text', 'content', 'body', 'article_text', 'paper_text']:
        if field in columns:
            text_fields.append(field)
    
    # Also check for metadata fields to combine
    metadata_fields = []
    for field in ['title', 'abstract', 'summary']:
        if field in columns:
            metadata_fields.append(field)
    
    print(f"   Text fields found: {text_fields}")
    print(f"   Metadata fields found: {metadata_fields}")
    print()
    
    # Limit examples if specified
    dataset_size = len(ds)
    if max_examples:
        dataset_size = min(dataset_size, max_examples)
        print(f"   Limiting to {max_examples:,} examples (out of {len(ds):,} total)")
    
    # Extract text from each example
    for i in range(dataset_size):
        example = ds[i]
        text_parts = []
        
        # Add metadata (title, abstract) first
        for field in metadata_fields:
            if field in example and example[field]:
                text_parts.append(f"{field.capitalize()}: {example[field]}")
        
        # Add main text content
        for field in text_fields:
            if field in example and example[field]:
                text_parts.append(example[field])
        
        # If we have text parts, combine them
        if text_parts:
            combined_text = "\n\n".join(text_parts)
            texts.append(combined_text)
        elif 'text' in example:
            # Fallback to 'text' field if it exists
            texts.append(str(example['text']))
        else:
            # Last resort: convert entire example to string
            texts.append(str(example))
        
        # Progress indicator
        if (i + 1) % 1000 == 0:
            print(f"   Processed {i + 1:,}/{dataset_size:,} examples...")
    
    return texts

def create_parquet_from_texts(texts, output_dir, shard_index_start, docs_per_shard=500):
    """Create parquet shards from text documents."""
    num_shards = 0
    current_shard_docs = []
    current_shard_index = shard_index_start
    
    print(f"📦 Creating parquet shards (max {docs_per_shard} docs per shard)...")
    
    for i, text in enumerate(texts):
        current_shard_docs.append(text)
        
        # Write shard when we reach the limit
        if len(current_shard_docs) >= docs_per_shard:
            output_path = os.path.join(output_dir, f"shard_{current_shard_index:05d}.parquet")
            write_parquet_shard(current_shard_docs, output_path)
            print(f"   ✅ Created shard_{current_shard_index:05d}.parquet ({len(current_shard_docs)} docs)")
            num_shards += 1
            current_shard_docs = []
            current_shard_index += 1
        
        # Progress indicator
        if (i + 1) % 5000 == 0:
            print(f"   Processed {i + 1:,}/{len(texts):,} documents...")
    
    # Write final shard if there are remaining documents
    if current_shard_docs:
        output_path = os.path.join(output_dir, f"shard_{current_shard_index:05d}.parquet")
        write_parquet_shard(current_shard_docs, output_path)
        print(f"   ✅ Created shard_{current_shard_index:05d}.parquet ({len(current_shard_docs)} docs)")
        num_shards += 1
    
    return num_shards

def write_parquet_shard(docs, output_path, row_group_size=1024):
    """Write a list of text documents to a parquet file."""
    # Create schema: single column 'text' of type string
    schema = pa.schema([('text', pa.string())])
    
    # Create table from documents
    table = pa.Table.from_arrays(
        [pa.array(docs)],
        schema=schema
    )
    
    # Write to parquet with compression
    pq.write_table(table, output_path, row_group_size=row_group_size, compression='zstd')

def main():
    parser = argparse.ArgumentParser(description="Download and add ArXiv Physics dataset")
    parser.add_argument('--max-examples', type=int, default=None, 
                       help='Maximum number of examples to process (for testing)')
    args = parser.parse_args()
    
    print("="*70)
    print("📥 DOWNLOADING ARXIV PHYSICS DATASET")
    print("="*70)
    print()
    
    try:
        from datasets import load_dataset
    except ImportError:
        print("❌ Error: 'datasets' library not installed")
        print("   Install with: pip install datasets")
        sys.exit(1)
    
    # Load dataset
    print("📥 Loading dataset from Hugging Face...")
    print("   Dataset: gallen881/arxiv-physics")
    print()
    
    try:
        ds = load_dataset("gallen881/arxiv-physics")
        print("✅ Dataset loaded successfully!")
        print()
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        print("   Make sure you have internet connection and the dataset name is correct")
        sys.exit(1)
    
    # Handle different splits
    if isinstance(ds, dict):
        print(f"📊 Dataset has {len(ds)} split(s): {list(ds.keys())}")
        # Use 'train' split if available, otherwise use first split
        if 'train' in ds:
            ds = ds['train']
            print("   Using 'train' split")
        else:
            first_key = list(ds.keys())[0]
            ds = ds[first_key]
            print(f"   Using '{first_key}' split")
        print()
    
    # Check dataset structure
    check_dataset_structure(ds)
    print()
    
    # Extract text content
    texts = extract_text_from_dataset(ds, max_examples=args.max_examples)
    
    if not texts:
        print("❌ Error: No text content extracted from dataset")
        sys.exit(1)
    
    print(f"✅ Extracted {len(texts):,} text documents")
    print()
    
    # Get output directory
    base_dir = get_base_dir()
    data_dir = os.path.join(base_dir, "base_data")
    os.makedirs(data_dir, exist_ok=True)
    
    # Find next shard index
    existing_shards = [f for f in os.listdir(data_dir) if f.startswith('shard_') and f.endswith('.parquet')]
    if existing_shards:
        # Extract numbers and find max
        shard_numbers = []
        for f in existing_shards:
            try:
                num = int(f.replace('shard_', '').replace('.parquet', ''))
                shard_numbers.append(num)
            except:
                pass
        shard_index_start = max(shard_numbers) + 1 if shard_numbers else 0
    else:
        shard_index_start = 0
    
    print(f"📁 Output directory: {data_dir}")
    print(f"   Starting shard index: {shard_index_start:05d}")
    print()
    
    # Create parquet shards
    num_shards = create_parquet_from_texts(texts, data_dir, shard_index_start)
    
    print()
    print("="*70)
    print("✅ DATASET ADDED SUCCESSFULLY!")
    print("="*70)
    print(f"   Added {num_shards} shard(s) to training data")
    print(f"   Total shards in data directory: {len([f for f in os.listdir(data_dir) if f.endswith('.parquet')])}")
    print()
    print("💡 The dataset will be included in the next training run!")

if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Download and add Turing-Open-Reasoning dataset to training data.

This script:
1. Downloads the Turing-Open-Reasoning dataset from Hugging Face
2. Converts it to parquet format compatible with nanoChat training
3. Adds it to the base_data directory

Usage:
    python -m scripts.add_turing_reasoning_dataset
"""

import os
import sys
import time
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

def extract_text_from_dataset(ds):
    """Extract text content from the dataset, handling different possible formats."""
    texts = []
    
    # Check what columns are available
    if len(ds) == 0:
        print("⚠️  Warning: Dataset is empty!")
        return texts
    
    first_example = ds[0]
    columns = list(first_example.keys())
    
    print(f"📋 Available columns: {columns}")
    
    # Try to find text content
    # Common column names: 'text', 'content', 'input', 'prompt', 'response', 'instruction', 'output'
    text_column = None
    for col in ['text', 'content', 'input', 'prompt', 'response', 'instruction', 'output', 'question', 'answer']:
        if col in columns:
            text_column = col
            print(f"✅ Found text column: '{text_column}'")
            break
    
    if not text_column:
        # If no obvious text column, try to combine multiple columns
        print("⚠️  No obvious 'text' column found. Checking for combinable columns...")
        # For reasoning datasets, might have 'question' + 'answer' or 'input' + 'output'
        if 'question' in columns and 'answer' in columns:
            print("   Combining 'question' + 'answer' columns")
            for ex in ds:
                question = ex.get('question', '')
                answer = ex.get('answer', '')
                combined = f"Question: {question}\n\nAnswer: {answer}"
                texts.append(combined)
            return texts
        elif 'input' in columns and 'output' in columns:
            print("   Combining 'input' + 'output' columns")
            for ex in ds:
                input_text = ex.get('input', '')
                output_text = ex.get('output', '')
                combined = f"{input_text}\n\n{output_text}"
                texts.append(combined)
            return texts
        else:
            print(f"❌ Error: Could not determine how to extract text from columns: {columns}")
            print("   Please check the dataset structure and update this script.")
            return texts
    
    # Extract text from the identified column
    print(f"📥 Extracting text from '{text_column}' column...")
    for ex in ds:
        text = ex.get(text_column, '')
        if text:
            texts.append(text)
    
    return texts

def create_parquet_from_texts(texts, output_dir, shard_index_start, chars_per_shard=250_000_000, row_group_size=1024):
    """
    Create parquet shards from text list.
    
    Args:
        texts: List of text strings
        output_dir: Directory to save parquet files
        shard_index_start: Starting index for shard filenames
        chars_per_shard: Target characters per shard (~100MB compressed)
        row_group_size: Number of documents per row group
    """
    os.makedirs(output_dir, exist_ok=True)
    
    shard_docs = []
    shard_index = shard_index_start
    shard_characters = 0
    total_docs_processed = 0
    
    print(f"\n📦 Creating parquet shards...")
    print(f"   Target: ~{chars_per_shard/1e6:.0f}MB per shard")
    print(f"   Row group size: {row_group_size}")
    
    t0 = time.time()
    
    for doc in texts:
        text = doc if isinstance(doc, str) else str(doc)
        doc_chars = len(text)
        
        shard_docs.append(text)
        shard_characters += doc_chars
        total_docs_processed += 1
        
        # Write shard when we reach target size
        if shard_characters >= chars_per_shard:
            # Write current shard
            shard_path = os.path.join(output_dir, f"shard_{shard_index:05d}.parquet")
            write_parquet_shard(shard_docs, shard_path, row_group_size)
            
            print(f"   ✅ Shard {shard_index:05d}: {len(shard_docs)} docs, {shard_characters/1e6:.1f}M chars")
            
            # Reset for next shard
            shard_docs = []
            shard_characters = 0
            shard_index += 1
    
    # Write final shard if there are remaining documents
    if shard_docs:
        shard_path = os.path.join(output_dir, f"shard_{shard_index:05d}.parquet")
        write_parquet_shard(shard_docs, shard_path, row_group_size)
        print(f"   ✅ Shard {shard_index:05d}: {len(shard_docs)} docs, {shard_characters/1e6:.1f}M chars")
        shard_index += 1
    
    total_time = time.time() - t0
    print(f"\n✅ Created {shard_index - shard_index_start} shard(s)")
    print(f"   Total documents: {total_docs_processed:,}")
    print(f"   Total time: {total_time:.1f}s")
    
    return shard_index - shard_index_start

def write_parquet_shard(docs, output_path, row_group_size=1024):
    """Write a list of documents to a parquet file."""
    # Split into row groups
    table_data = []
    for i in range(0, len(docs), row_group_size):
        batch = docs[i:i+row_group_size]
        table_data.append(pa.table({'text': batch}))
    
    # Combine all row groups
    if len(table_data) == 1:
        table = table_data[0]
    else:
        table = pa.concat_tables(table_data)
    
    # Write to parquet
    pq.write_table(table, output_path, row_group_size=row_group_size, compression='zstd')

def main():
    print("="*70)
    print("📥 DOWNLOADING TURING-OPEN-REASONING DATASET")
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
    print("   Dataset: TuringEnterprises/Turing-Open-Reasoning")
    print()
    
    try:
        ds = load_dataset("TuringEnterprises/Turing-Open-Reasoning")
        print("✅ Dataset loaded successfully!")
        print()
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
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
    texts = extract_text_from_dataset(ds)
    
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
    print(f"   Total shards in data directory: {len(os.listdir(data_dir))}")
    print()
    print("💡 The dataset will be included in the next training run!")

if __name__ == "__main__":
    main()

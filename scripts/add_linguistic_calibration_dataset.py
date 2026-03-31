#!/usr/bin/env python3
"""
Download and add Linguistic Calibration dataset to training data.

This script:
1. Downloads the linguistic_calibration dataset from Hugging Face
2. Converts it to parquet format compatible with nanoChat training
3. Adds it to the base_data directory

Dataset: tatsu-lab/linguistic_calibration
Paper: "Linguistic Calibration of Long-Form Generations" (arxiv:2404.00474)
License: CC-BY-NC-4.0 (Non-Commercial)

Usage:
    python -m scripts.add_linguistic_calibration_dataset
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
    
    # Linguistic Calibration dataset typically has paragraph generation prompts
    # Common fields: 'paragraph_generation_prompt', 'question', 'prompt', 'text'
    text_fields = []
    for field in ['paragraph_generation_prompt', 'prompt', 'question', 'text', 'input', 'instruction']:
        if field in columns:
            text_fields.append(field)
    
    # Also check for response/answer fields
    response_fields = []
    for field in ['response', 'answer', 'output', 'paragraph', 'generation']:
        if field in columns:
            response_fields.append(field)
    
    print(f"   Text/prompt fields found: {text_fields}")
    print(f"   Response fields found: {response_fields}")
    print()
    
    # Extract text from each example
    for i, example in enumerate(ds):
        text_parts = []
        
        # Add prompt/question text
        for field in text_fields:
            if field in example and example[field]:
                text_parts.append(str(example[field]))
        
        # Add response/answer text if available
        for field in response_fields:
            if field in example and example[field]:
                text_parts.append(f"\n\n{example[field]}")
        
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
            print(f"   Processed {i + 1:,} examples...")
    
    return texts

def create_parquet_from_texts(texts, output_dir, shard_index_start, docs_per_shard=1000):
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
    print("="*70)
    print("📥 DOWNLOADING LINGUISTIC CALIBRATION DATASET")
    print("="*70)
    print()
    print("Dataset: tatsu-lab/linguistic_calibration")
    print("Paper: 'Linguistic Calibration of Long-Form Generations' (arxiv:2404.00474)")
    print("License: CC-BY-NC-4.0 (Non-Commercial)")
    print()
    
    try:
        from datasets import load_dataset
    except ImportError:
        print("❌ Error: 'datasets' library not installed")
        print("   Install with: pip install datasets")
        sys.exit(1)
    
    # Load dataset - this dataset has multiple configs
    print("📥 Loading dataset from Hugging Face...")
    print()
    
    # List of available configs
    configs = [
        'trivia_qa_paragraph_generation',
        'jeopardy_paragraph_generation',
        'sft_training',
        'reward_model_training',
        'sciq_paragraph_generation',
        'bioasq_paragraph_generation'
    ]
    
    all_texts = []
    
    # Load each config separately
    for config_name in configs:
        try:
            print(f"📦 Loading config: {config_name}")
            ds = load_dataset("tatsu-lab/linguistic_calibration", config_name)
            print(f"   ✅ Loaded successfully!")
            
            # Handle splits
            if isinstance(ds, dict):
                # Use 'test' split if available, otherwise use first split
                if 'test' in ds:
                    subset_ds = ds['test']
                    print(f"   Using 'test' split ({len(subset_ds)} examples)")
                elif 'train' in ds:
                    subset_ds = ds['train']
                    print(f"   Using 'train' split ({len(subset_ds)} examples)")
                else:
                    first_key = list(ds.keys())[0]
                    subset_ds = ds[first_key]
                    print(f"   Using '{first_key}' split ({len(subset_ds)} examples)")
            else:
                subset_ds = ds
            
            # Check structure (only for first config to avoid repetition)
            if len(all_texts) == 0 and len(subset_ds) > 0:
                check_dataset_structure(subset_ds)
                print()
            
            # Extract text content
            if len(subset_ds) > 0:
                subset_texts = extract_text_from_dataset(subset_ds)
                all_texts.extend(subset_texts)
                print(f"   ✅ Extracted {len(subset_texts):,} text documents from {config_name}")
                print()
            else:
                print(f"   ⚠️  No data in {config_name}")
                print()
                
        except Exception as e:
            print(f"   ⚠️  Error loading {config_name}: {e}")
            print()
            continue
    
    if not all_texts:
        print("❌ Error: No text content extracted from dataset")
        sys.exit(1)
    
    print(f"✅ Total extracted: {len(all_texts):,} text documents")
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
    num_shards = create_parquet_from_texts(all_texts, data_dir, shard_index_start)
    
    print()
    print("="*70)
    print("✅ DATASET ADDED SUCCESSFULLY!")
    print("="*70)
    print(f"   Added {num_shards} shard(s) to training data")
    print(f"   Total shards in data directory: {len([f for f in os.listdir(data_dir) if f.endswith('.parquet')])}")
    print()
    print("💡 The dataset will be included in the next training run!")
    print()
    print("📝 Note: This dataset focuses on paragraph generation and linguistic")
    print("   calibration, which should help with natural language expression!")

if __name__ == "__main__":
    main()


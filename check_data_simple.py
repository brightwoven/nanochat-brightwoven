#!/usr/bin/env python3
"""Simple data contamination check using pyarrow directly."""
import os
import pyarrow.parquet as pq
from pathlib import Path

data_dir = Path('.cache-nanochat/linear_data/physics_complete')
parquet_files = sorted([f for f in data_dir.glob('*.parquet')])

print(f"Found {len(parquet_files)} files")
print("Sampling 5 files...\n")

# Sample indices
indices = [0, len(parquet_files)//4, len(parquet_files)//2, len(parquet_files)*3//4, len(parquet_files)-1]

contamination_keywords = ['essay', 'financial statement', 'balance sheet', 'chinese slave', 'roman', 'romans eating', 'training advice', 'hurricane sandy']

for idx in indices:
    filepath = parquet_files[idx]
    print(f"\n{'='*80}")
    print(f"File {idx+1}/{len(parquet_files)}: {filepath.name}")
    print('-'*80)
    
    try:
        pf = pq.ParquetFile(filepath)
        if pf.num_row_groups > 0:
            rg = pf.read_row_group(0)
            texts = rg.column('text').to_pylist()[:10]  # First 10 texts
            
            found_contamination = []
            for text in texts:
                text_lower = text.lower()
                for keyword in contamination_keywords:
                    if keyword in text_lower:
                        found_contamination.append(keyword)
                        print(f"⚠️  FOUND: '{keyword}' in text")
                        print(f"   Preview: {text[:200]}...")
                        break
            
            if not found_contamination:
                print("✅ No contamination detected")
                print(f"   Sample text: {texts[0][:200]}...")
        else:
            print("⚠️  No row groups")
    except Exception as e:
        print(f"❌ Error: {e}")

print(f"\n{'='*80}")
print("Check complete")


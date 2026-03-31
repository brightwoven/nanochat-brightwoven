#!/usr/bin/env python3
"""
Check physics training data for contamination.
Samples multiple files and searches for non-physics topics.
"""

import os
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path

# Keywords that should NOT be in physics data
CONTAMINATION_KEYWORDS = [
    'essay', 'financial statement', 'balance sheet', 'income statement',
    'chinese slave', 'roman', 'romans eating', 'training advice',
    'be your own agent', 'show your patience', 'church of jesus',
    'hurricane sandy', 'great lakes war'
]

# Physics keywords that SHOULD be present
PHYSICS_KEYWORDS = [
    'force', 'energy', 'momentum', 'acceleration', 'velocity',
    'electric', 'magnetic', 'field', 'wave', 'particle',
    'temperature', 'pressure', 'thermodynamics', 'quantum'
]

def check_file(filepath, sample_size=5):
    """Check a single parquet file for contamination."""
    try:
        df = pd.read_parquet(filepath)
        
        if 'text' in df.columns:
            texts = df['text'].head(sample_size).tolist()
            
            # Check for contamination
            contamination_found = []
            physics_found = []
            
            for text in texts:
                text_lower = text.lower()
                
                # Check for contamination keywords
                for keyword in CONTAMINATION_KEYWORDS:
                    if keyword in text_lower:
                        contamination_found.append(keyword)
                
                # Check for physics keywords
                for keyword in PHYSICS_KEYWORDS:
                    if keyword in text_lower:
                        physics_found.append(keyword)
            
            return {
                'rows': len(df),
                'samples_checked': len(texts),
                'contamination': list(set(contamination_found)),
                'physics_keywords': list(set(physics_found)),
                'sample_texts': [t[:300] for t in texts[:2]]  # First 2 samples, truncated
            }
        else:
            return {'error': 'No "text" column found'}
            
    except Exception as e:
        return {'error': str(e)}

def main():
    data_dir = Path('.cache-nanochat/linear_data/physics_complete')
    
    if not data_dir.exists():
        print(f"❌ Data directory not found: {data_dir}")
        return
    
    # Get all parquet files
    parquet_files = sorted([f for f in data_dir.glob('*.parquet')])
    
    if not parquet_files:
        print(f"❌ No parquet files found in {data_dir}")
        return
    
    print(f"📁 Found {len(parquet_files)} parquet files")
    print(f"🔍 Checking for contamination...\n")
    print("=" * 80)
    
    # Sample files: first, middle, last, and a few random ones
    sample_indices = [0, len(parquet_files)//4, len(parquet_files)//2, 
                      len(parquet_files)*3//4, len(parquet_files)-1]
    sample_indices = sorted(set(sample_indices))  # Remove duplicates
    
    contamination_count = 0
    total_checked = 0
    
    for idx in sample_indices:
        filepath = parquet_files[idx]
        filename = filepath.name
        
        print(f"\n📄 File {idx+1}/{len(parquet_files)}: {filename}")
        print("-" * 80)
        
        result = check_file(filepath, sample_size=10)
        
        if 'error' in result:
            print(f"  ❌ ERROR: {result['error']}")
            continue
        
        total_checked += 1
        print(f"  Rows: {result['rows']}")
        print(f"  Samples checked: {result['samples_checked']}")
        
        if result['contamination']:
            contamination_count += 1
            print(f"  ⚠️  CONTAMINATION FOUND: {', '.join(result['contamination'])}")
            print(f"\n  Sample text 1:")
            print(f"  {result['sample_texts'][0][:500]}...")
            if len(result['sample_texts']) > 1:
                print(f"\n  Sample text 2:")
                print(f"  {result['sample_texts'][1][:500]}...")
        else:
            print(f"  ✅ No contamination detected")
        
        if result['physics_keywords']:
            print(f"  📚 Physics keywords found: {', '.join(result['physics_keywords'][:5])}")
    
    print("\n" + "=" * 80)
    print(f"\n📊 SUMMARY:")
    print(f"  Files checked: {total_checked}")
    print(f"  Files with contamination: {contamination_count}")
    
    if contamination_count > 0:
        print(f"\n⚠️  WARNING: Contamination detected in {contamination_count} file(s)!")
        print(f"   This could explain the model's non-physics responses.")
    else:
        print(f"\n✅ No contamination detected in sampled files.")
        print(f"   The issue may be elsewhere (model hallucination, base data leakage, etc.)")

if __name__ == '__main__':
    main()


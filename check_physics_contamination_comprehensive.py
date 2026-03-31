#!/usr/bin/env python3
"""
Comprehensive physics data contamination check.
Samples multiple files, checks for non-physics topics, and provides detailed statistics.
"""

import os
import pyarrow.parquet as pq
from pathlib import Path
from collections import defaultdict
import re

# Keywords that should NOT be in physics data
CONTAMINATION_KEYWORDS = [
    # Essays and writing
    'essay', 'essays', 'write an essay', 'essay writing', 'how to write',
    'thesis statement', 'introduction paragraph', 'conclusion paragraph',
    
    # Financial topics
    'financial statement', 'balance sheet', 'income statement', 'cash flow',
    'accounting', 'ledger', 'debit', 'credit', 'revenue', 'expense',
    
    # History topics (that shouldn't be in physics)
    'chinese slave', 'roman', 'romans eating', 'ancient rome', 'roman empire',
    'slavery', 'antislavery', 'civil war', 'battle', 'war', 'soldier',
    'infantry', 'regiment', '13th century', 'medieval',
    
    # Training advice / self-help
    'training advice', 'be your own agent', 'show your patience',
    'self-help', 'motivational', 'life advice',
    
    # Religious topics
    'church of jesus', 'bible', 'scripture', 'gospel', 'prayer',
    
    # Events (that shouldn't be in physics)
    'hurricane sandy', 'great lakes war', 'natural disaster',
    
    # Education topics (non-physics)
    'reading comprehension', 'learning to read', 'kids reading',
    'anecdotal tales', 'story', 'narrative',
    
    # Legal topics
    'legal definition', 'family violence', 'law', 'legal case',
    
    # Entertainment
    'stunts and tricks', 'entertainment', 'movie', 'film',
]

# Physics keywords that SHOULD be present
PHYSICS_KEYWORDS = [
    'force', 'energy', 'momentum', 'acceleration', 'velocity', 'speed',
    'electric', 'magnetic', 'field', 'wave', 'particle', 'atom',
    'temperature', 'pressure', 'thermodynamics', 'quantum', 'mechanics',
    'gravity', 'gravitational', 'mass', 'weight', 'motion', 'kinetic',
    'potential', 'charge', 'current', 'voltage', 'resistance', 'circuit',
    'photon', 'electron', 'proton', 'neutron', 'nucleus', 'molecule',
    'friction', 'torque', 'angular', 'frequency', 'wavelength', 'amplitude',
    'newton', 'einstein', 'relativity', 'electromagnetic', 'radiation',
]

# Suspicious filename patterns
SUSPICIOUS_FILENAME_PATTERNS = [
    r'antislavery', r'slave', r'roman', r'infantry', r'regiment',
    r'13th century', r'century', r'legal', r'violence', r'stunt',
    r'anecdotal', r'tale', r'essay', r'financial', r'balance sheet',
    r'reading', r'kids', r'church', r'jesus', r'bible',
]

def check_filename(filename):
    """Check if filename suggests non-physics content."""
    filename_lower = filename.lower()
    suspicious = []
    for pattern in SUSPICIOUS_FILENAME_PATTERNS:
        if re.search(pattern, filename_lower):
            suspicious.append(pattern)
    return suspicious

def check_file(filepath, sample_size=20):
    """Check a single parquet file for contamination."""
    try:
        pf = pq.ParquetFile(filepath)
        
        if pf.num_row_groups == 0:
            return {'error': 'No row groups in file'}
        
        # Read first row group
        rg = pf.read_row_group(0)
        
        if 'text' not in rg.column_names:
            return {'error': 'No "text" column found'}
        
        texts = rg.column('text').to_pylist()[:sample_size]
        # Get total rows from metadata
        total_rows = rg.num_rows
        
        # Check for contamination
        contamination_found = defaultdict(int)
        physics_found = defaultdict(int)
        contamination_examples = []
        physics_examples = []
        
        for text in texts:
            if not isinstance(text, str):
                continue
                
            text_lower = text.lower()
            
            # Check for contamination keywords
            for keyword in CONTAMINATION_KEYWORDS:
                if keyword in text_lower:
                    contamination_found[keyword] += 1
                    if len(contamination_examples) < 3:  # Keep first 3 examples
                        contamination_examples.append({
                            'keyword': keyword,
                            'text_preview': text[:400]
                        })
            
            # Check for physics keywords
            for keyword in PHYSICS_KEYWORDS:
                if keyword in text_lower:
                    physics_found[keyword] += 1
                    if len(physics_examples) < 3:  # Keep first 3 examples
                        physics_examples.append({
                            'keyword': keyword,
                            'text_preview': text[:400]
                        })
        
        return {
            'total_rows': total_rows,
            'samples_checked': len(texts),
            'contamination': dict(contamination_found),
            'physics_keywords': dict(physics_found),
            'contamination_examples': contamination_examples,
            'physics_examples': physics_examples,
            'has_contamination': len(contamination_found) > 0,
            'has_physics': len(physics_found) > 0,
        }
            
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
    
    print("=" * 80)
    print("COMPREHENSIVE PHYSICS DATA CONTAMINATION CHECK")
    print("=" * 80)
    print(f"\n📁 Found {len(parquet_files)} parquet files")
    print(f"🔍 Checking for contamination...\n")
    
    # Check filenames first
    print("=" * 80)
    print("FILENAME CHECK")
    print("=" * 80)
    suspicious_filenames = []
    for filepath in parquet_files:
        suspicious = check_filename(filepath.name)
        if suspicious:
            suspicious_filenames.append({
                'filename': filepath.name,
                'patterns': suspicious
            })
    
    if suspicious_filenames:
        print(f"\n⚠️  Found {len(suspicious_filenames)} files with suspicious filenames:")
        for item in suspicious_filenames[:20]:  # Show first 20
            print(f"  - {item['filename']}")
            print(f"    Patterns: {', '.join(item['patterns'])}")
        if len(suspicious_filenames) > 20:
            print(f"  ... and {len(suspicious_filenames) - 20} more")
    else:
        print("\n✅ No suspicious filenames detected")
    
    # Sample files for content check
    print("\n" + "=" * 80)
    print("CONTENT CHECK")
    print("=" * 80)
    
    # Sample more files: first, 10%, 25%, 50%, 75%, 90%, last, and some random ones
    sample_indices = [
        0,
        len(parquet_files) // 10,
        len(parquet_files) // 4,
        len(parquet_files) // 2,
        len(parquet_files) * 3 // 4,
        len(parquet_files) * 9 // 10,
        len(parquet_files) - 1,
    ]
    # Add some random indices
    import random
    random.seed(42)  # For reproducibility
    for _ in range(5):
        sample_indices.append(random.randint(0, len(parquet_files) - 1))
    
    sample_indices = sorted(set(sample_indices))  # Remove duplicates
    
    # Also check suspicious filenames
    for item in suspicious_filenames[:10]:  # Check first 10 suspicious files
        try:
            idx = parquet_files.index(Path(data_dir, item['filename']))
            if idx not in sample_indices:
                sample_indices.append(idx)
        except ValueError:
            pass
    
    sample_indices = sorted(set(sample_indices))
    
    print(f"\n📊 Sampling {len(sample_indices)} files for content check...\n")
    
    contamination_count = 0
    total_checked = 0
    total_contamination_keywords = defaultdict(int)
    total_physics_keywords = defaultdict(int)
    contaminated_files = []
    
    for idx in sample_indices:
        filepath = parquet_files[idx]
        filename = filepath.name
        
        print(f"\n📄 File {idx+1}/{len(parquet_files)}: {filename}")
        print("-" * 80)
        
        result = check_file(filepath, sample_size=20)
        
        if 'error' in result:
            print(f"  ❌ ERROR: {result['error']}")
            continue
        
        total_checked += 1
        print(f"  Rows: {result['total_rows']:,}")
        print(f"  Samples checked: {result['samples_checked']}")
        
        if result['has_contamination']:
            contamination_count += 1
            contaminated_files.append({
                'filename': filename,
                'index': idx,
                'contamination': result['contamination'],
                'examples': result['contamination_examples']
            })
            
            print(f"  ⚠️  CONTAMINATION FOUND:")
            for keyword, count in sorted(result['contamination'].items(), key=lambda x: -x[1]):
                print(f"     - '{keyword}': {count} occurrence(s)")
                total_contamination_keywords[keyword] += count
            
            if result['contamination_examples']:
                print(f"\n  Example contamination:")
                for ex in result['contamination_examples'][:2]:
                    print(f"    Keyword: '{ex['keyword']}'")
                    print(f"    Preview: {ex['text_preview'][:300]}...")
        else:
            print(f"  ✅ No contamination detected")
        
        if result['has_physics']:
            physics_count = len(result['physics_keywords'])
            print(f"  📚 Physics keywords found: {physics_count} unique")
            for keyword, count in sorted(result['physics_keywords'].items(), key=lambda x: -x[1])[:5]:
                total_physics_keywords[keyword] += count
        else:
            print(f"  ⚠️  No physics keywords found (suspicious!)")
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"\n📊 Statistics:")
    print(f"  Total files in dataset: {len(parquet_files):,}")
    print(f"  Files checked: {total_checked}")
    print(f"  Files with contamination: {contamination_count}")
    print(f"  Contamination rate: {contamination_count/total_checked*100:.1f}%")
    print(f"  Files with suspicious filenames: {len(suspicious_filenames)}")
    
    if contamination_count > 0:
        print(f"\n⚠️  WARNING: Contamination detected!")
        print(f"\n  Most common contamination keywords:")
        for keyword, count in sorted(total_contamination_keywords.items(), key=lambda x: -x[1])[:10]:
            print(f"    - '{keyword}': {count} total occurrences")
        
        print(f"\n  Contaminated files:")
        for item in contaminated_files:
            print(f"    - {item['filename']} (index {item['index']})")
            print(f"      Keywords: {', '.join(item['contamination'].keys())}")
        
        print(f"\n  ⚠️  This contamination could explain the model's non-physics responses.")
        print(f"  Recommendation: Remove or filter contaminated files from the dataset.")
    else:
        print(f"\n✅ No contamination detected in sampled files.")
        print(f"   The issue may be elsewhere (model hallucination, base data leakage, etc.)")
    
    if total_physics_keywords:
        print(f"\n📚 Most common physics keywords found:")
        for keyword, count in sorted(total_physics_keywords.items(), key=lambda x: -x[1])[:10]:
            print(f"    - '{keyword}': {count} occurrences")
    
    print("\n" + "=" * 80)
    print("Check complete!")
    print("=" * 80)

if __name__ == '__main__':
    main()

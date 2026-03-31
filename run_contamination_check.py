#!/usr/bin/env python3
"""Run contamination check and save results to file."""
import os
import sys
import pyarrow.parquet as pq
from pathlib import Path

output_file = 'data_contamination_check_results.txt'

data_dir = Path('.cache-nanochat/linear_data/physics_complete')
if not data_dir.exists():
    with open(output_file, 'w') as f:
        f.write(f"❌ Data directory not found: {data_dir}\n")
    sys.exit(1)

parquet_files = sorted([f for f in data_dir.glob('*.parquet')])

with open(output_file, 'w') as f:
    f.write("="*80 + "\n")
    f.write("PHYSICS DATA CONTAMINATION CHECK\n")
    f.write("="*80 + "\n\n")
    f.write(f"Found {len(parquet_files)} parquet files\n")
    f.write("Sampling 5 files (first, 25%, 50%, 75%, last)...\n\n")
    
    # Sample indices
    indices = [0, len(parquet_files)//4, len(parquet_files)//2, len(parquet_files)*3//4, len(parquet_files)-1]
    indices = sorted(set(indices))  # Remove duplicates
    
    contamination_keywords = [
        'essay', 'financial statement', 'balance sheet', 'income statement',
        'chinese slave', 'roman', 'romans eating', 'training advice',
        'be your own agent', 'show your patience', 'hurricane sandy',
        'great lakes war', 'church of jesus'
    ]
    
    physics_keywords = ['force', 'energy', 'momentum', 'acceleration', 'electric', 'magnetic', 'field', 'wave', 'particle', 'temperature', 'pressure']
    
    contamination_count = 0
    
    for idx in indices:
        filepath = parquet_files[idx]
        f.write("\n" + "="*80 + "\n")
        f.write(f"File {idx+1}/{len(parquet_files)}: {filepath.name}\n")
        f.write("-"*80 + "\n")
        
        try:
            pf = pq.ParquetFile(filepath)
            if pf.num_row_groups > 0:
                rg = pf.read_row_group(0)
                texts = rg.column('text').to_pylist()[:10]  # First 10 texts
                
                found_contamination = []
                found_physics = []
                
                for text in texts:
                    text_lower = text.lower()
                    for keyword in contamination_keywords:
                        if keyword in text_lower:
                            if keyword not in found_contamination:
                                found_contamination.append(keyword)
                    for keyword in physics_keywords:
                        if keyword in text_lower:
                            if keyword not in found_physics:
                                found_physics.append(keyword)
                
                if found_contamination:
                    contamination_count += 1
                    f.write(f"⚠️  CONTAMINATION FOUND: {', '.join(found_contamination)}\n")
                    f.write(f"\nSample text with contamination:\n")
                    for text in texts:
                        text_lower = text.lower()
                        for keyword in found_contamination:
                            if keyword in text_lower:
                                f.write(f"  {text[:500]}...\n\n")
                                break
                else:
                    f.write("✅ No contamination detected\n")
                
                if found_physics:
                    f.write(f"📚 Physics keywords found: {', '.join(found_physics[:5])}\n")
                
                if not found_contamination:
                    f.write(f"\nSample text (first):\n  {texts[0][:300]}...\n")
            else:
                f.write("⚠️  No row groups in file\n")
        except Exception as e:
            f.write(f"❌ Error: {e}\n")
            import traceback
            f.write(traceback.format_exc() + "\n")
    
    f.write("\n" + "="*80 + "\n")
    f.write("SUMMARY\n")
    f.write("="*80 + "\n")
    f.write(f"Files checked: {len(indices)}\n")
    f.write(f"Files with contamination: {contamination_count}\n")
    
    if contamination_count > 0:
        f.write("\n⚠️  WARNING: Contamination detected!\n")
        f.write("   This could explain the model's non-physics responses.\n")
    else:
        f.write("\n✅ No contamination detected in sampled files.\n")
        f.write("   The issue may be elsewhere (model hallucination, base data leakage, etc.)\n")

print(f"Check complete! Results saved to: {output_file}")


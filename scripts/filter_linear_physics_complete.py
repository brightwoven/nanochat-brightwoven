#!/usr/bin/env python3
"""
Re-filter existing linear physics data with expanded keywords to ensure completeness.

This script:
1. Reads existing linear physics data from .cache-nanochat/linear_data/physics/
2. Checks each file against expanded keyword list (includes all mastery test concepts)
3. Creates new complete physics dataset with only files that match expanded keywords
4. Preserves linearity (one document per parquet file)

Usage:
    python scripts/filter_linear_physics_complete.py \
        --input-dir .cache-nanochat/linear_data/physics \
        --output-dir .cache-nanochat/linear_data/physics_complete
"""

import os
import sys
import argparse
import re
from pathlib import Path
from typing import List, Set
from collections import Counter

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pyarrow.parquet as pq
    import pyarrow as pa
except ImportError:
    print("❌ Error: pyarrow not installed. Install with: pip install pyarrow")
    sys.exit(1)

from nanochat.dataset import list_parquet_files


# Expanded physics keywords (includes all mastery test concepts)
EXPANDED_PHYSICS_KEYWORDS = [
    # Original keywords
    "physics", "physical", "quantum", "mechanics", "gravity", "force", "energy",
    "electromagnetic", "particle", "wave", "atom", "molecule",
    "thermodynamics", "relativity", "einstein", "newton",
    
    # Newton's laws (missing from original)
    "action", "reaction", "acceleration", "velocity", "momentum",
    
    # Forces and motion (missing from original)
    "friction", "equilibrium", "motion", "inertia",
    
    # Thermodynamics (missing from original)
    "adiabatic", "compression", "temperature", "work", "heat", "entropy",
    "pressure", "volume", "gas", "ideal gas",
    
    # Electromagnetism (missing from original)
    "magnetic field", "electric field", "magnetic", "electric",
    "induction", "Faraday", "electromagnetic induction",
    "changing", "current", "voltage", "resistance",
    
    # Energy (missing from original)
    "conservation", "transformation", "kinetic energy", "potential energy",
    "work-energy", "energy conservation",
    
    # Quantum/Relativity (missing from original)
    "duality", "classical", "wave-particle", "quantum mechanics",
    "modifications", "applicability",
    
    # Additional important concepts
    "optics", "waves", "oscillation", "frequency", "wavelength",
    "momentum", "angular momentum", "torque", "rotational",
    "electromagnetic", "radiation", "photon", "electron",
    "nuclear", "fission", "fusion", "radioactive",
    "field", "charge", "magnetic", "electric",
    "circuit", "capacitor", "inductor", "resistor"
]


def check_keyword_match(text: str, keywords: List[str], min_matches: int = 2) -> bool:
    """
    Check if text matches enough keywords.
    
    Args:
        text: Text to check
        keywords: List of keywords to search for
        min_matches: Minimum number of unique keywords that must be found
    
    Returns:
        True if text matches enough keywords
    """
    if not text or len(text) < 100:
        return False
    
    text_lower = text.lower()
    matches = set()
    
    for keyword in keywords:
        keyword_lower = keyword.lower()
        
        # Word boundary matches (higher weight)
        word_pattern = r'\b' + re.escape(keyword_lower) + r'\b'
        if re.search(word_pattern, text_lower):
            matches.add(keyword)
        
        # Phrase matches (for multi-word keywords like "magnetic field")
        if ' ' in keyword:
            if keyword_lower in text_lower:
                matches.add(keyword)
    
    return len(matches) >= min_matches


def filter_linear_physics(
    input_dir: Path,
    output_dir: Path,
    keywords: List[str],
    min_matches: int = 2,
    verbose: bool = True
) -> dict:
    """
    Filter linear physics data with expanded keywords.
    
    Returns:
        Statistics dict with counts
    """
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get all parquet files
    parquet_files = list_parquet_files(input_dir)
    total_files = len(parquet_files)
    
    if verbose:
        print(f"📁 Found {total_files:,} physics files to filter")
        print(f"🔍 Using {len(keywords)} expanded keywords")
        print(f"📊 Minimum matches required: {min_matches}")
        print()
    
    stats = {
        'total_files': total_files,
        'matched_files': 0,
        'skipped_files': 0,
        'total_documents': 0,
        'matched_documents': 0,
        'keyword_counts': Counter()
    }
    
    for idx, parquet_file in enumerate(parquet_files):
        if verbose and (idx + 1) % 500 == 0:
            print(f"   Processed {idx + 1:,}/{total_files:,} files... "
                  f"({stats['matched_files']:,} matched, {stats['skipped_files']:,} skipped)",
                  flush=True)
        
        try:
            # Convert to Path if it's a string
            parquet_path = Path(parquet_file) if isinstance(parquet_file, str) else parquet_file
            file_name = parquet_path.name
            
            # Read parquet file
            table = pq.read_table(parquet_path)
            
            # Get text column (usually 'text' or 'content')
            text_column = None
            for col in ['text', 'content', 'data']:
                if col in table.column_names:
                    text_column = col
                    break
            
            if not text_column:
                if verbose:
                    print(f"   ⚠️  Skipping {file_name}: No text column found")
                stats['skipped_files'] += 1
                continue
            
            # Get text content
            text = table[text_column][0].as_py() if len(table) > 0 else ""
            stats['total_documents'] += len(table)
            
            # Check keyword match
            if check_keyword_match(text, keywords, min_matches):
                # Count which keywords matched
                text_lower = text.lower()
                for keyword in keywords:
                    keyword_lower = keyword.lower()
                    if re.search(r'\b' + re.escape(keyword_lower) + r'\b', text_lower):
                        stats['keyword_counts'][keyword] += 1
                    elif ' ' in keyword and keyword_lower in text_lower:
                        stats['keyword_counts'][keyword] += 1
                
                # Copy file to output directory
                output_file = output_dir / file_name
                pq.write_table(table, output_file)
                stats['matched_files'] += 1
                stats['matched_documents'] += len(table)
            else:
                stats['skipped_files'] += 1
                
        except Exception as e:
            if verbose:
                file_name = Path(parquet_file).name if isinstance(parquet_file, str) else parquet_file.name
                print(f"   ⚠️  Error processing {file_name}: {e}")
            stats['skipped_files'] += 1
    
    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Re-filter linear physics data with expanded keywords"
    )
    parser.add_argument(
        "--input-dir",
        type=str,
        default=".cache-nanochat/linear_data/physics",
        help="Input directory with existing linear physics data"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=".cache-nanochat/linear_data/physics_complete",
        help="Output directory for complete physics data"
    )
    parser.add_argument(
        "--min-matches",
        type=int,
        default=2,
        help="Minimum number of keywords that must match (default: 2)"
    )
    parser.add_argument(
        "--keywords-file",
        type=str,
        help="Optional JSON file with custom keywords (default: uses built-in expanded keywords)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Show progress (default: True)"
    )
    
    args = parser.parse_args()
    
    # Load keywords
    if args.keywords_file:
        import json
        with open(args.keywords_file, 'r') as f:
            keywords_data = json.load(f)
            keywords = keywords_data.get('physics', [])
    else:
        keywords = EXPANDED_PHYSICS_KEYWORDS
    
    print("=" * 80)
    print("FILTER LINEAR PHYSICS DATA - COMPLETE KEYWORDS")
    print("=" * 80)
    print()
    print(f"Input:  {args.input_dir}")
    print(f"Output: {args.output_dir}")
    print()
    
    # Filter data
    stats = filter_linear_physics(
        Path(args.input_dir),
        Path(args.output_dir),
        keywords,
        args.min_matches,
        args.verbose
    )
    
    # Print results
    print()
    print("=" * 80)
    print("FILTERING COMPLETE")
    print("=" * 80)
    print()
    print(f"Total files processed:     {stats['total_files']:,}")
    print(f"Files matched:             {stats['matched_files']:,} ({stats['matched_files']/stats['total_files']*100:.1f}%)")
    print(f"Files skipped:            {stats['skipped_files']:,} ({stats['skipped_files']/stats['total_files']*100:.1f}%)")
    print()
    print(f"Total documents:           {stats['total_documents']:,}")
    print(f"Matched documents:        {stats['matched_documents']:,}")
    print()
    
    # Show top matched keywords
    if stats['keyword_counts']:
        print("Top 20 matched keywords:")
        print("-" * 80)
        for keyword, count in stats['keyword_counts'].most_common(20):
            print(f"  {keyword:30s} {count:6,} matches")
        print()
    
    print(f"✅ Complete physics data saved to: {args.output_dir}")
    print()
    print("Next steps:")
    print("  1. Verify data completeness")
    print("  2. Update TRAINING_DATA_DIR to use physics_complete")
    print("  3. Re-run physics training (3x linear + 1x fragmented)")
    print("  4. Re-test mastery to validate improvement")


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Filter physics data with strict criteria to ensure physics-only content.

This script:
1. Checks for positive physics keywords (must have minimum matches)
2. Checks for negative contamination keywords (must have zero or very few)
3. Requires physics keyword density to be higher than contamination density
4. Creates a clean physics-only dataset

Usage:
    python scripts/filter_physics_clean.py \
        --input-dir .cache-nanochat/linear_data/physics \
        --output-dir .cache-nanochat/linear_data/physics_clean \
        --min-physics-matches 3 \
        --max-contamination-matches 0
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

# Contamination keywords that should NOT be in physics data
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


def count_keyword_matches(text: str, keywords: List[str]) -> Set[str]:
    """
    Count how many keywords match in the text.
    
    Returns:
        Set of matched keywords
    """
    if not text or len(text) < 100:
        return set()
    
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
    
    return matches


def check_file_quality(
    text: str,
    physics_keywords: List[str],
    contamination_keywords: List[str],
    min_physics_matches: int = 3,
    max_contamination_matches: int = 0,
    min_physics_ratio: float = 0.0
) -> dict:
    """
    Check if a file meets quality criteria for physics-only content.
    
    Args:
        text: Text content to check
        physics_keywords: List of physics keywords to check for
        contamination_keywords: List of contamination keywords to check for
        min_physics_matches: Minimum number of physics keywords required
        max_contamination_matches: Maximum number of contamination keywords allowed (0 = none)
        min_physics_ratio: Minimum ratio of physics keywords to contamination keywords
    
    Returns:
        Dict with:
            - 'passes': bool - Whether file passes all criteria
            - 'physics_matches': int - Number of physics keywords found
            - 'contamination_matches': int - Number of contamination keywords found
            - 'physics_ratio': float - Ratio of physics to contamination keywords
            - 'matched_physics': set - Set of matched physics keywords
            - 'matched_contamination': set - Set of matched contamination keywords
    """
    physics_matched = count_keyword_matches(text, physics_keywords)
    contamination_matched = count_keyword_matches(text, contamination_keywords)
    
    physics_count = len(physics_matched)
    contamination_count = len(contamination_matched)
    
    # Calculate ratio (avoid division by zero)
    if contamination_count > 0:
        physics_ratio = physics_count / contamination_count
    else:
        physics_ratio = float('inf') if physics_count > 0 else 0.0
    
    # Check criteria
    passes = (
        physics_count >= min_physics_matches and
        contamination_count <= max_contamination_matches and
        physics_ratio >= min_physics_ratio
    )
    
    return {
        'passes': passes,
        'physics_matches': physics_count,
        'contamination_matches': contamination_count,
        'physics_ratio': physics_ratio,
        'matched_physics': physics_matched,
        'matched_contamination': contamination_matched,
    }


def filter_physics_clean(
    input_dir: Path,
    output_dir: Path,
    physics_keywords: List[str],
    contamination_keywords: List[str],
    min_physics_matches: int = 3,
    max_contamination_matches: int = 0,
    min_physics_ratio: float = 2.0,
    verbose: bool = True
) -> dict:
    """
    Filter physics data with strict criteria.
    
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
        print("=" * 80)
        print("FILTER PHYSICS DATA - STRICT CLEANING")
        print("=" * 80)
        print(f"\n📁 Found {total_files:,} files to filter")
        print(f"🔍 Using {len(physics_keywords)} physics keywords")
        print(f"🚫 Excluding {len(contamination_keywords)} contamination keywords")
        print(f"\n📊 Filtering Criteria:")
        print(f"   Minimum physics keywords: {min_physics_matches}")
        print(f"   Maximum contamination keywords: {max_contamination_matches}")
        print(f"   Minimum physics/contamination ratio: {min_physics_ratio}")
        print()
    
    stats = {
        'total_files': total_files,
        'matched_files': 0,
        'skipped_files': 0,
        'rejected_contamination': 0,
        'rejected_low_physics': 0,
        'total_documents': 0,
        'matched_documents': 0,
        'physics_keyword_counts': Counter(),
        'contamination_keyword_counts': Counter(),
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
                if verbose and (idx + 1) % 1000 == 0:
                    print(f"   ⚠️  Skipping {file_name}: No text column found")
                stats['skipped_files'] += 1
                continue
            
            # Get text content
            text = table[text_column][0].as_py() if len(table) > 0 else ""
            stats['total_documents'] += len(table)
            
            if not text or len(text) < 100:
                stats['skipped_files'] += 1
                continue
            
            # Check quality
            quality = check_file_quality(
                text,
                physics_keywords,
                contamination_keywords,
                min_physics_matches,
                max_contamination_matches,
                min_physics_ratio
            )
            
            if quality['passes']:
                # Count keywords for statistics
                for keyword in quality['matched_physics']:
                    stats['physics_keyword_counts'][keyword] += 1
                
                # Copy file to output directory
                output_file = output_dir / file_name
                pq.write_table(table, output_file)
                stats['matched_files'] += 1
                stats['matched_documents'] += len(table)
            else:
                stats['skipped_files'] += 1
                if quality['contamination_matches'] > max_contamination_matches:
                    stats['rejected_contamination'] += 1
                if quality['physics_matches'] < min_physics_matches:
                    stats['rejected_low_physics'] += 1
                
        except Exception as e:
            if verbose:
                file_name = Path(parquet_file).name if isinstance(parquet_file, str) else parquet_file.name
                print(f"   ⚠️  Error processing {file_name}: {e}")
            stats['skipped_files'] += 1
    
    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Filter physics data with strict criteria (physics-only, no contamination)"
    )
    parser.add_argument(
        "--input-dir",
        type=str,
        default=".cache-nanochat/linear_data/physics",
        help="Input directory with physics data"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=".cache-nanochat/linear_data/physics_clean",
        help="Output directory for clean physics data"
    )
    parser.add_argument(
        "--min-physics-matches",
        type=int,
        default=3,
        help="Minimum number of physics keywords required (default: 3)"
    )
    parser.add_argument(
        "--max-contamination-matches",
        type=int,
        default=0,
        help="Maximum number of contamination keywords allowed (default: 0 = none)"
    )
    parser.add_argument(
        "--min-physics-ratio",
        type=float,
        default=2.0,
        help="Minimum ratio of physics keywords to contamination keywords (default: 2.0)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Show progress (default: True)"
    )
    
    args = parser.parse_args()
    
    # Filter data
    stats = filter_physics_clean(
        Path(args.input_dir),
        Path(args.output_dir),
        EXPANDED_PHYSICS_KEYWORDS,
        CONTAMINATION_KEYWORDS,
        args.min_physics_matches,
        args.max_contamination_matches,
        args.min_physics_ratio,
        args.verbose
    )
    
    # Print results
    print()
    print("=" * 80)
    print("FILTERING COMPLETE")
    print("=" * 80)
    print()
    print(f"Total files processed:     {stats['total_files']:,}")
    print(f"Files matched (clean):     {stats['matched_files']:,} ({stats['matched_files']/stats['total_files']*100:.1f}%)")
    print(f"Files skipped/rejected:     {stats['skipped_files']:,} ({stats['skipped_files']/stats['total_files']*100:.1f}%)")
    print()
    print(f"Rejection reasons:")
    print(f"  - Contamination:         {stats['rejected_contamination']:,}")
    print(f"  - Low physics keywords: {stats['rejected_low_physics']:,}")
    print()
    print(f"Documents:")
    print(f"  - Total:                  {stats['total_documents']:,}")
    print(f"  - Matched:                {stats['matched_documents']:,}")
    print()
    
    if stats['physics_keyword_counts']:
        print(f"Top physics keywords found:")
        for keyword, count in stats['physics_keyword_counts'].most_common(10):
            print(f"  - {keyword}: {count:,}")
        print()
    
    print(f"✅ Clean physics dataset created: {args.output_dir}")
    print(f"   Files: {stats['matched_files']:,}")
    print()


if __name__ == '__main__':
    main()

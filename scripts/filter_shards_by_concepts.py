#!/usr/bin/env python3
"""
Filter training shards by topics/concepts to create focused training data.

This script:
1. Scans existing shards for documents matching specific topics/concepts
2. Creates new filtered shard files containing only matching documents
3. Allows focused training on 2-3 specific concepts (as the model requested)

Usage:
    python scripts/filter_shards_by_concepts.py --concepts "gravity,physics,force" --output-dir filtered_data
    python scripts/filter_shards_by_concepts.py --concepts "gravity" --min-match-score 0.3
    python scripts/filter_shards_by_concepts.py --concepts-file concepts.txt

Examples:
    # Filter for gravity-related content
    python scripts/filter_shards_by_concepts.py --concepts "gravity,gravitational,force,mass,acceleration" --output-dir .cache-nanochat/filtered_data/gravity
    
    # Filter for multiple related concepts
    python scripts/filter_shards_by_concepts.py --concepts "gravity,physics,mechanics" --output-dir .cache-nanochat/filtered_data/physics_mechanics
    
    # Use a file with concepts (one per line)
    python scripts/filter_shards_by_concepts.py --concepts-file concepts.txt
"""

import os
import sys
import argparse
import re
from pathlib import Path
from collections import Counter

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pyarrow.parquet as pq
    import pyarrow as pa
except ImportError:
    print("Error: pyarrow not installed. Install with: pip install pyarrow")
    sys.exit(1)

from nanochat.dataset import list_parquet_files
from nanochat.common import get_base_dir

def load_concepts(concepts_arg=None, concepts_file=None):
    """Load concepts from argument or file."""
    concepts = []
    
    if concepts_file:
        if not os.path.exists(concepts_file):
            print(f"❌ Concepts file not found: {concepts_file}")
            return None
        with open(concepts_file, 'r', encoding='utf-8') as f:
            concepts = [line.strip() for line in f if line.strip()]
    elif concepts_arg:
        concepts = [c.strip() for c in concepts_arg.split(',') if c.strip()]
    else:
        print("❌ No concepts provided. Use --concepts or --concepts-file")
        return None
    
    if not concepts:
        print("❌ No valid concepts found")
        return None
    
    return concepts

def score_document_relevance(text, concepts, min_score=0.1):
    """
    Score how relevant a document is to the target concepts.
    
    Returns:
        float: Relevance score (0.0 to 1.0)
        list: Matched concepts
    """
    if not text:
        return 0.0, []
    
    text_lower = text.lower()
    matched_concepts = []
    score = 0.0
    
    for concept in concepts:
        concept_lower = concept.lower()
        
        # Exact word match (higher weight)
        word_pattern = r'\b' + re.escape(concept_lower) + r'\b'
        word_matches = len(re.findall(word_pattern, text_lower))
        if word_matches > 0:
            score += min(word_matches * 0.1, 0.3)  # Cap at 0.3 per concept
            matched_concepts.append(concept)
        
        # Substring match (lower weight)
        elif concept_lower in text_lower:
            score += 0.05
            if concept not in matched_concepts:
                matched_concepts.append(concept)
    
    # Normalize score (divide by number of concepts, cap at 1.0)
    normalized_score = min(score / len(concepts), 1.0)
    
    return normalized_score, matched_concepts

def filter_shard_by_concepts(shard_path, concepts, min_match_score=0.1, max_docs_per_shard=None):
    """
    Filter a shard file to extract documents matching the concepts.
    
    Returns:
        list: Filtered documents (text strings)
        dict: Statistics about filtering
    """
    filtered_docs = []
    stats = {
        'total_docs': 0,
        'matched_docs': 0,
        'total_row_groups': 0,
        'matched_row_groups': 0,
        'concept_matches': Counter()
    }
    
    try:
        pf = pq.ParquetFile(shard_path)
        stats['total_row_groups'] = pf.num_row_groups
        
        for rg_idx in range(pf.num_row_groups):
            rg = pf.read_row_group(rg_idx)
            texts = rg.column('text').to_pylist()
            stats['total_docs'] += len(texts)
            
            rg_matched = False
            for text in texts:
                score, matched_concepts = score_document_relevance(text, concepts, min_match_score)
                
                if score >= min_match_score:
                    filtered_docs.append(text)
                    stats['matched_docs'] += 1
                    stats['concept_matches'].update(matched_concepts)
                    rg_matched = True
                    
                    if max_docs_per_shard and len(filtered_docs) >= max_docs_per_shard:
                        break
            
            if rg_matched:
                stats['matched_row_groups'] += 1
            
            if max_docs_per_shard and len(filtered_docs) >= max_docs_per_shard:
                break
                
    except Exception as e:
        print(f"❌ Error processing shard {shard_path}: {e}")
        import traceback
        traceback.print_exc()
        return None, None
    
    return filtered_docs, stats

def create_filtered_shard(docs, output_path, row_group_size=1024):
    """Create a new parquet shard file from filtered documents."""
    if not docs:
        return False
    
    try:
        # Create table from documents
        table = pa.Table.from_arrays([pa.array(docs)], names=['text'])
        
        # Write to parquet
        pq.write_table(table, output_path, row_group_size=row_group_size, compression='zstd')
        return True
    except Exception as e:
        print(f"❌ Error creating shard {output_path}: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(description='Filter training shards by concepts/topics')
    parser.add_argument('--concepts', type=str, help='Comma-separated list of concepts (e.g., "gravity,physics,force")')
    parser.add_argument('--concepts-file', type=str, help='File with concepts (one per line)')
    parser.add_argument('--output-dir', type=str, default=None, help='Output directory for filtered shards (default: .cache-nanochat/filtered_data/{concepts})')
    parser.add_argument('--min-match-score', type=float, default=0.1, help='Minimum relevance score to include document (0.0-1.0, default: 0.1)')
    parser.add_argument('--max-docs-per-shard', type=int, default=None, help='Maximum documents per filtered shard (default: no limit)')
    parser.add_argument('--shard-prefix', type=str, default='filtered', help='Prefix for filtered shard filenames (default: filtered)')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be filtered without creating files')
    parser.add_argument('--max-shards', type=int, default=None, help='Maximum number of input shards to process (for testing)')
    
    args = parser.parse_args()
    
    # Load concepts
    concepts = load_concepts(args.concepts, args.concepts_file)
    if not concepts:
        return 1
    
    print("="*70)
    print("Filter Shards by Concepts")
    print("="*70)
    print(f"\nTarget Concepts: {', '.join(concepts)}")
    print(f"Min Match Score: {args.min_match_score}")
    if args.max_docs_per_shard:
        print(f"Max Docs per Shard: {args.max_docs_per_shard}")
    print(f"Dry Run: {args.dry_run}")
    
    # Determine output directory
    if args.output_dir:
        output_dir = Path(args.output_dir)
    else:
        # Default: use concept names as directory
        concept_dir = "_".join([c.lower().replace(' ', '_')[:20] for c in concepts[:3]])
        base_dir = get_base_dir()
        output_dir = Path(base_dir) / "filtered_data" / concept_dir
    
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"\nOutput Directory: {output_dir}")
    
    # Get all shard files
    parquet_paths = list_parquet_files()
    if not parquet_paths:
        print("❌ No parquet files found!")
        return 1
    
    # Limit shards if specified
    if args.max_shards:
        parquet_paths = parquet_paths[:args.max_shards]
    
    print(f"\nProcessing {len(parquet_paths)} shard(s)...")
    print("="*70)
    
    # Process each shard
    total_stats = {
        'total_docs': 0,
        'matched_docs': 0,
        'total_shards': len(parquet_paths),
        'matched_shards': 0,
        'concept_matches': Counter()
    }
    
    filtered_shard_idx = 0
    
    for shard_idx, shard_path in enumerate(parquet_paths):
        shard_name = os.path.basename(shard_path)
        print(f"\n[{shard_idx+1}/{len(parquet_paths)}] Processing: {shard_name}")
        
        filtered_docs, stats = filter_shard_by_concepts(
            shard_path, 
            concepts, 
            args.min_match_score,
            args.max_docs_per_shard
        )
        
        if filtered_docs is None:
            print(f"   ⚠️  Skipping due to error")
            continue
        
        total_stats['total_docs'] += stats['total_docs']
        total_stats['matched_docs'] += stats['matched_docs']
        total_stats['concept_matches'].update(stats['concept_matches'])
        
        if stats['matched_docs'] > 0:
            total_stats['matched_shards'] += 1
            print(f"   ✅ Matched: {stats['matched_docs']}/{stats['total_docs']} documents")
            print(f"      Row groups: {stats['matched_row_groups']}/{stats['total_row_groups']}")
            print(f"      Top matches: {', '.join([f'{c}({count})' for c, count in stats['concept_matches'].most_common(3)])}")
            
            if not args.dry_run:
                # Create filtered shard
                output_filename = f"{args.shard_prefix}_{filtered_shard_idx:05d}.parquet"
                output_path = output_dir / output_filename
                
                if create_filtered_shard(filtered_docs, output_path):
                    print(f"   💾 Saved: {output_filename} ({len(filtered_docs)} documents)")
                    filtered_shard_idx += 1
                else:
                    print(f"   ❌ Failed to save filtered shard")
        else:
            print(f"   ⚠️  No matches")
    
    # Summary
    print("\n" + "="*70)
    print("Filtering Summary")
    print("="*70)
    print(f"Total Shards Processed: {total_stats['total_shards']}")
    print(f"Shards with Matches: {total_stats['matched_shards']}")
    print(f"Total Documents Scanned: {total_stats['total_docs']:,}")
    print(f"Documents Matched: {total_stats['matched_docs']:,}")
    if total_stats['total_docs'] > 0:
        match_rate = (total_stats['matched_docs'] / total_stats['total_docs']) * 100
        print(f"Match Rate: {match_rate:.2f}%")
    
    print(f"\nTop Concept Matches:")
    for concept, count in total_stats['concept_matches'].most_common(10):
        print(f"  {concept}: {count} documents")
    
    if not args.dry_run:
        print(f"\n✅ Filtered shards saved to: {output_dir}")
        print(f"   Total filtered shards: {filtered_shard_idx}")
        print(f"\nTo use these shards for training:")
        print(f"   1. Copy them to your data directory, OR")
        print(f"   2. Point training to: {output_dir}")
        print(f"   3. Update dataloader to use filtered directory")
    else:
        print(f"\n💡 This was a dry run. Remove --dry-run to create filtered shards.")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())


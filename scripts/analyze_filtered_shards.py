#!/usr/bin/env python3
"""Analyze filtered shards to assess concept coverage and completeness."""

import pyarrow.parquet as pq
from pathlib import Path
from collections import Counter
import sys

def analyze_filtered_shards(filtered_dir):
    """Analyze filtered shards for concept coverage."""
    filtered_dir = Path(filtered_dir)
    shard_files = sorted(filtered_dir.glob('focused_*.parquet'))
    
    if not shard_files:
        print(f"❌ No filtered shards found in {filtered_dir}")
        return
    
    print(f"Analyzing {len(shard_files)} filtered shards...")
    print("="*70)
    
    total_docs = 0
    total_size = 0
    concept_counts = Counter()
    shard_sizes = []
    doc_lengths = []
    
    # Concepts we're looking for
    concepts = {
        'communication': ['communication', 'conversation', 'dialogue', 'talking', 'speaking', 'discuss', 'chat', 'interact', 'exchange', 'respond'],
        'physics': ['physics', 'physical', 'force', 'gravity', 'motion', 'energy', 'mechanics', 'acceleration', 'velocity', 'momentum', 'newton', 'einstein', 'quantum', 'particle', 'wave'],
        'fiction': ['fiction', 'story', 'narrative', 'character', 'plot', 'novel', 'tale', 'storytelling', 'creative', 'imagination', 'literary']
    }
    
    concept_docs = {cat: 0 for cat in concepts.keys()}
    mixed_docs = 0
    
    for shard_file in shard_files:
        try:
            pf = pq.ParquetFile(shard_file)
            size = shard_file.stat().st_size
            total_size += size
            shard_sizes.append(size)
            
            for rg_idx in range(pf.num_row_groups):
                rg = pf.read_row_group(rg_idx)
                texts = rg.column('text').to_pylist()
                
                for text in texts:
                    total_docs += 1
                    doc_lengths.append(len(text))
                    text_lower = text.lower()
                    
                    # Count which concept categories appear
                    found_categories = []
                    for cat, terms in concepts.items():
                        if any(term in text_lower for term in terms):
                            found_categories.append(cat)
                            concept_docs[cat] += 1
                    
                    # Count individual concept matches
                    for cat, terms in concepts.items():
                        for term in terms:
                            if term in text_lower:
                                concept_counts[term] += 1
                    
                    if len(found_categories) > 1:
                        mixed_docs += 1
        except Exception as e:
            print(f"⚠️  Error reading {shard_file.name}: {e}")
    
    print(f"\n📊 Summary Statistics")
    print("="*70)
    print(f"Total Filtered Shards: {len(shard_files)}")
    print(f"Total Documents: {total_docs:,}")
    print(f"Total Size: {total_size / (1024*1024):.2f} MB")
    if shard_sizes:
        print(f"Average Shard Size: {sum(shard_sizes) / len(shard_sizes) / 1024:.2f} KB")
    if doc_lengths:
        print(f"Average Document Length: {sum(doc_lengths) / len(doc_lengths):.0f} characters")
        print(f"Min Document Length: {min(doc_lengths):,} characters")
        print(f"Max Document Length: {max(doc_lengths):,} characters")
    
    print(f"\n📚 Documents by Concept Category")
    print("="*70)
    for cat, count in concept_docs.items():
        pct = (count / total_docs * 100) if total_docs > 0 else 0
        print(f"{cat.capitalize():20s}: {count:6,} documents ({pct:5.1f}%)")
    print(f"{'Mixed (multiple)':20s}: {mixed_docs:6,} documents")
    
    print(f"\n🔍 Top Concept Matches")
    print("="*70)
    for concept, count in concept_counts.most_common(20):
        pct = (count / total_docs * 100) if total_docs > 0 else 0
        print(f"{concept:20s}: {count:5,} documents ({pct:5.1f}%)")
    
    print(f"\n💡 Assessment")
    print("="*70)
    if total_docs < 1000:
        print("⚠️  LOW document count - may need more shards for complete concepts")
        print("   Recommendation: Continue filtering or lower match score")
    elif total_docs < 10000:
        print("✅ MODERATE document count - should be sufficient for focused training")
        print("   Recommendation: This should work for a focused run")
    else:
        print("✅ GOOD document count - should be sufficient for focused training")
        print("   Recommendation: This is plenty for focused training")
    
    # Estimate tokens (rough: ~4 chars per token)
    if doc_lengths:
        estimated_tokens = sum(doc_lengths) / 4
        print(f"\nEstimated tokens: {estimated_tokens:,.0f}")
        print(f"At 32K tokens/batch, this is ~{estimated_tokens / 32000:.0f} batches")
        print(f"At 1000 steps, this would be ~{estimated_tokens / 32000 / 1000:.1f} epochs")
    
    # Show sample documents
    print(f"\n📄 Sample Documents")
    print("="*70)
    samples_shown = 0
    for shard_file in shard_files[:3]:  # First 3 shards
        try:
            pf = pq.ParquetFile(shard_file)
            for rg_idx in range(pf.num_row_groups):
                rg = pf.read_row_group(rg_idx)
                texts = rg.column('text').to_pylist()
                for text in texts[:1]:  # First doc from each
                    print(f"\nSample {samples_shown + 1} (from {shard_file.name}):")
                    print("-" * 70)
                    print(text[:400] + "..." if len(text) > 400 else text)
                    samples_shown += 1
                    if samples_shown >= 3:
                        break
                if samples_shown >= 3:
                    break
            if samples_shown >= 3:
                break
        except Exception as e:
            print(f"Error reading sample from {shard_file}: {e}")

if __name__ == "__main__":
    filtered_dir = sys.argv[1] if len(sys.argv) > 1 else ".cache-nanochat/filtered_data/communication_physics_fiction"
    analyze_filtered_shards(filtered_dir)


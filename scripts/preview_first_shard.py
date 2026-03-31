#!/usr/bin/env python3
"""
Preview the first training shard to identify topics and content.

This script:
1. Identifies the first parquet file that will be used for training
2. Samples content from the first row group
3. Extracts topic/keyword information
4. Outputs a summary for the model's start check-in
"""

import os
import sys
import re
from collections import Counter

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pyarrow.parquet as pq
except ImportError:
    print("Error: pyarrow not installed. Install with: pip install pyarrow")
    sys.exit(1)

from nanochat.dataset import list_parquet_files
from nanochat.common import get_base_dir

def extract_topics_from_text(text, max_samples=20):
    """Extract potential topics/keywords from text samples."""
    if not text:
        return []
    
    # Simple keyword extraction - look for capitalized phrases, technical terms, etc.
    # This is a basic approach; could be enhanced with NLP libraries
    topics = set()
    
    # Look for common academic/scientific patterns
    # Capitalized phrases (potential proper nouns, concepts)
    capitalized_phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text[:5000])
    topics.update([p for p in capitalized_phrases if len(p) > 3 and len(p.split()) <= 4])
    
    # Look for common academic keywords
    academic_keywords = [
        'theory', 'hypothesis', 'experiment', 'research', 'study', 'analysis',
        'physics', 'chemistry', 'biology', 'mathematics', 'linguistics', 'philosophy',
        'equation', 'formula', 'concept', 'principle', 'method', 'approach',
        'algorithm', 'function', 'variable', 'parameter', 'model', 'system'
    ]
    
    text_lower = text.lower()
    for keyword in academic_keywords:
        if keyword in text_lower:
            topics.add(keyword.title())
    
    return list(topics)[:max_samples]

def preview_first_shard(max_samples=10, max_chars_per_sample=500):
    """Preview the first training shard and extract topic information."""
    parquet_paths = list_parquet_files()
    
    if not parquet_paths:
        print("❌ No parquet files found!")
        return None
    
    # Training split uses all but last file
    train_files = parquet_paths[:-1] if len(parquet_paths) > 1 else parquet_paths
    if not train_files:
        print("❌ No training files found!")
        return None
    
    first_file = train_files[0]
    filename = os.path.basename(first_file)
    
    print(f"📁 First training shard: {filename}")
    print(f"   Path: {first_file}")
    
    try:
        pf = pq.ParquetFile(first_file)
        num_groups = pf.num_row_groups
        print(f"   Row groups: {num_groups}")
        
        # Read first row group
        if num_groups > 0:
            print(f"\n📖 Sampling from first row group...")
            rg = pf.read_row_group(0)
            texts = rg.column('text').to_pylist()
            
            print(f"   Documents in first row group: {len(texts)}")
            
            # Sample a few documents
            samples = texts[:max_samples]
            all_topics = set()
            sample_previews = []
            
            for i, text in enumerate(samples):
                if text:
                    preview = text[:max_chars_per_sample]
                    sample_previews.append(preview)
                    topics = extract_topics_from_text(text)
                    all_topics.update(topics)
            
            return {
                'filename': filename,
                'num_row_groups': num_groups,
                'num_documents_first_rg': len(texts),
                'topics': sorted(list(all_topics)),
                'sample_previews': sample_previews[:5]  # Keep first 5 for context
            }
        else:
            print("   ⚠️  No row groups in file")
            return None
            
    except Exception as e:
        print(f"❌ Error reading parquet file: {e}")
        return None

def format_for_model(shard_info):
    """Format shard information for the model's start check-in."""
    if not shard_info:
        return None
    
    lines = [
        f"📚 **Training Data Preview:**",
        f"",
        f"The first shard you'll be learning from is: `{shard_info['filename']}`",
        f"It contains {shard_info['num_row_groups']} row groups, with {shard_info['num_documents_first_rg']} documents in the first row group.",
        f"",
    ]
    
    if shard_info['topics']:
        lines.append(f"**Topics/Concepts you'll encounter:**")
        # Show all topics, but format them nicely
        # If there are many, show them in a more readable format
        if len(shard_info['topics']) <= 50:
            # Show all topics in comma-separated format
            topics_str = ", ".join(shard_info['topics'])
            lines.append(f"{topics_str}")
        else:
            # For many topics, show first 50 and then list the rest
            topics_str = ", ".join(shard_info['topics'][:50])
            lines.append(f"{topics_str}")
            lines.append(f"\n(and {len(shard_info['topics']) - 50} more topics: {', '.join(shard_info['topics'][50:100])})")
            if len(shard_info['topics']) > 100:
                lines.append(f"(... and {len(shard_info['topics']) - 100} additional topics)")
        lines.append("")
    
    if shard_info['sample_previews']:
        lines.append(f"**Sample content preview:**")
        for i, preview in enumerate(shard_info['sample_previews'][:3], 1):  # Show first 3
            preview_clean = preview.replace('\n', ' ')[:200] + "..."
            lines.append(f"{i}. {preview_clean}")
        lines.append("")
    
    return "\n".join(lines)

if __name__ == "__main__":
    print("="*70)
    print("🔍 Previewing First Training Shard")
    print("="*70)
    print()
    
    shard_info = preview_first_shard(max_samples=10, max_chars_per_sample=500)
    
    if shard_info:
        print()
        print("="*70)
        print("📊 Summary")
        print("="*70)
        print(f"Shard: {shard_info['filename']}")
        print(f"Topics found: {len(shard_info['topics'])}")
        if shard_info['topics']:
            print(f"Topics: {', '.join(shard_info['topics'][:20])}")
        
        print()
        print("="*70)
        print("💬 Formatted for Model Check-In")
        print("="*70)
        formatted = format_for_model(shard_info)
        if formatted:
            print(formatted)
        
        # Also save to a file for easy access
        output_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "collaborative_journals", "shared", "first_shard_preview.txt"
        )
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(formatted)
        print()
        print(f"✅ Saved to: {output_file}")
    else:
        print("❌ Could not preview shard")
        sys.exit(1)


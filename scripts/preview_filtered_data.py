#!/usr/bin/env python3
"""
Preview filtered training data to show the model what it will be learning.

This script:
1. Checks if TRAINING_DATA_DIR is set to filtered data
2. Samples content from multiple filtered shards
3. Extracts topics/concepts from the filtered data
4. Creates a preview for the pre-training conversation
"""

import os
import sys
import re
from collections import Counter
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pyarrow.parquet as pq
except ImportError:
    print("Error: pyarrow not installed. Install with: pip install pyarrow")
    sys.exit(1)

def extract_topics_from_text(text, max_samples=50):
    """Extract potential topics/keywords from text samples."""
    if not text:
        return []
    
    topics = set()
    
    # Look for capitalized phrases (potential proper nouns, concepts)
    capitalized_phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text[:5000])
    topics.update([p for p in capitalized_phrases if len(p) > 3 and len(p.split()) <= 4])
    
    # Look for common academic keywords
    academic_keywords = [
        'theory', 'hypothesis', 'experiment', 'research', 'study', 'analysis',
        'physics', 'chemistry', 'biology', 'mathematics', 'linguistics', 'philosophy',
        'equation', 'formula', 'concept', 'principle', 'method', 'approach',
        'algorithm', 'function', 'variable', 'parameter', 'model', 'system',
        'communication', 'conversation', 'dialogue', 'discussion', 'interaction',
        'force', 'gravity', 'motion', 'energy', 'mechanics', 'acceleration',
        'story', 'narrative', 'character', 'plot', 'fiction', 'literature'
    ]
    
    text_lower = text.lower()
    for keyword in academic_keywords:
        if keyword in text_lower:
            topics.add(keyword.title())
    
    return list(topics)[:max_samples]

def preview_filtered_data(data_dir, max_shards=5, max_samples_per_shard=10, max_chars_per_sample=500):
    """Preview filtered training data."""
    data_path = Path(data_dir)
    
    if not data_path.exists():
        print(f"❌ Data directory not found: {data_dir}")
        return None
    
    # Find all filtered shard files
    shard_files = sorted(data_path.glob("focused_*.parquet"))
    
    if not shard_files:
        print(f"❌ No filtered shard files found in {data_dir}")
        return None
    
    print(f"📁 Found {len(shard_files)} filtered shards")
    print(f"   Sampling from first {min(max_shards, len(shard_files))} shards...")
    
    all_topics = set()
    all_samples = []
    total_docs = 0
    
    # Sample from multiple shards
    for shard_file in shard_files[:max_shards]:
        try:
            pf = pq.ParquetFile(shard_file)
            
            # Sample from first row group
            if pf.num_row_groups > 0:
                rg = pf.read_row_group(0)
                texts = rg.column('text').to_pylist()
                total_docs += len(texts)
                
                # Sample documents
                samples = texts[:max_samples_per_shard]
                for text in samples:
                    if text:
                        preview = text[:max_chars_per_sample]
                        all_samples.append(preview)
                        topics = extract_topics_from_text(text)
                        all_topics.update(topics)
        except Exception as e:
            print(f"⚠️  Error reading {shard_file.name}: {e}")
            continue
    
    return {
        'total_shards': len(shard_files),
        'sampled_shards': min(max_shards, len(shard_files)),
        'total_docs': total_docs,
        'topics': sorted(list(all_topics)),
        'sample_previews': all_samples[:10]  # Keep first 10 for context
    }

def format_for_model(shard_info, concepts_string=None):
    """Format filtered data information for the model's pre-training conversation."""
    if not shard_info:
        return None
    
    lines = [
        f"📚 **FOCUSED TRAINING DATA PREVIEW:**",
        f"",
        f"You'll be learning from {shard_info['total_shards']} filtered shards, containing focused content.",
        f"",
    ]
    
    if concepts_string:
        lines.append(f"**Concepts this run focuses on:**")
        lines.append(f"{concepts_string}")
        lines.append("")
    
    if shard_info['topics']:
        lines.append(f"**Topics/Concepts you'll encounter in the data:**")
        # Show up to 50 topics
        if len(shard_info['topics']) <= 50:
            topics_str = ", ".join(shard_info['topics'])
            lines.append(f"{topics_str}")
        else:
            topics_str = ", ".join(shard_info['topics'][:50])
            lines.append(f"{topics_str}")
            lines.append(f"\n(and {len(shard_info['topics']) - 50} more topics)")
        lines.append("")
    
    if shard_info['sample_previews']:
        lines.append(f"**Sample content from the filtered data:**")
        for i, preview in enumerate(shard_info['sample_previews'][:5], 1):  # Show first 5
            preview_clean = preview.replace('\n', ' ')[:300] + "..."
            lines.append(f"{i}. {preview_clean}")
        lines.append("")
    
    lines.append("This focused data has been filtered to help you learn these concepts deeply")
    lines.append("and see clear connections between them, rather than processing many fragmented topics.")
    
    return "\n".join(lines)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Preview filtered training data")
    parser.add_argument("--data-dir", help="Path to filtered data directory (default: from TRAINING_DATA_DIR env var)")
    parser.add_argument("--max-shards", type=int, default=5, help="Max shards to sample from (default: 5)")
    parser.add_argument("--output", help="Save output to file (default: first_shard_preview.txt)")
    
    args = parser.parse_args()
    
    # Get data directory
    if args.data_dir:
        data_dir = args.data_dir
    else:
        data_dir = os.environ.get('TRAINING_DATA_DIR', '')
        if not data_dir:
            print("❌ TRAINING_DATA_DIR not set and --data-dir not provided")
            print("   Usage: export TRAINING_DATA_DIR='.cache-nanochat/filtered_data/communication_physics_fiction'")
            sys.exit(1)
    
    print("="*70)
    print("🔍 Previewing Filtered Training Data")
    print("="*70)
    print()
    
    shard_info = preview_filtered_data(data_dir, max_shards=args.max_shards)
    
    if shard_info:
        print()
        print("="*70)
        print("📊 Summary")
        print("="*70)
        print(f"Total filtered shards: {shard_info['total_shards']}")
        print(f"Sampled from: {shard_info['sampled_shards']} shards")
        print(f"Total documents sampled: {shard_info['total_docs']}")
        print(f"Topics found: {len(shard_info['topics'])}")
        if shard_info['topics']:
            print(f"Sample topics: {', '.join(shard_info['topics'][:20])}")
        
        # Get concepts from directory name or concepts.txt
        concepts_string = None
        data_path = Path(data_dir)
        concepts_file = data_path / "concepts.txt"
        if concepts_file.exists():
            try:
                with open(concepts_file, 'r') as f:
                    concepts = [line.strip() for line in f if line.strip()]
                if concepts:
                    concepts_string = ", ".join(concepts)
            except:
                pass
        
        if not concepts_string:
            # Try to extract from directory name
            dir_name = data_path.name
            concepts_string = dir_name.replace('-', '_').replace('_', ', ')
        
        print()
        print("="*70)
        print("💬 Formatted for Pre-Training Conversation")
        print("="*70)
        formatted = format_for_model(shard_info, concepts_string)
        if formatted:
            print(formatted)
            
            # Save to file
            if args.output:
                output_file = args.output
            else:
                script_dir = Path(__file__).parent.parent
                output_file = script_dir / "collaborative_journals" / "shared" / "first_shard_preview.txt"
            
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(formatted)
            print()
            print(f"✅ Saved to: {output_file}")
    else:
        print("❌ Could not preview filtered data")
        sys.exit(1)


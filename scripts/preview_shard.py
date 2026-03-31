#!/usr/bin/env python3
"""
Preview any training shard to identify topics and content.

Usage:
    python scripts/preview_shard.py [shard_number_or_filename]
    
Examples:
    python scripts/preview_shard.py 1317          # Preview shard_01317.parquet
    python scripts/preview_shard.py shard_01317.parquet
    python scripts/preview_shard.py               # Preview current shard from logs
"""

import os
import sys
import re
import argparse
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

def extract_topics_from_text(text, max_samples=50):
    """Extract potential topics/keywords from text samples."""
    if not text:
        return []
    
    topics = set()
    
    # Look for capitalized phrases (potential proper nouns, concepts)
    capitalized_phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text[:10000])
    topics.update([p for p in capitalized_phrases if len(p) > 3 and len(p.split()) <= 4])
    
    # Look for common academic keywords
    academic_keywords = [
        'theory', 'hypothesis', 'experiment', 'research', 'study', 'analysis',
        'physics', 'chemistry', 'biology', 'mathematics', 'linguistics', 'philosophy',
        'equation', 'formula', 'concept', 'principle', 'method', 'approach',
        'algorithm', 'function', 'variable', 'parameter', 'model', 'system',
        'philosophy', 'ethics', 'history', 'literature', 'art', 'culture',
        'technology', 'engineering', 'medicine', 'law', 'economics', 'politics'
    ]
    
    text_lower = text.lower()
    for keyword in academic_keywords:
        if keyword in text_lower:
            topics.add(keyword.title())
    
    # Look for domain-specific terms (longer phrases)
    domain_patterns = [
        r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}\b',  # Multi-word capitalized phrases
    ]
    
    for pattern in domain_patterns:
        matches = re.findall(pattern, text[:10000])
        topics.update([m for m in matches if len(m.split()) >= 2 and len(m.split()) <= 4])
    
    return sorted(list(topics))[:max_samples]

def find_shard_file(shard_identifier, parquet_paths):
    """Find a shard file by number or filename."""
    if not shard_identifier:
        return None
    
    # If it's already a filename, find it directly
    if shard_identifier.endswith('.parquet'):
        for path in parquet_paths:
            if os.path.basename(path) == shard_identifier:
                return path
        return None
    
    # If it's a number, construct the filename
    try:
        shard_num = int(shard_identifier)
        target_filename = f"shard_{shard_num:05d}.parquet"
        for path in parquet_paths:
            if os.path.basename(path) == target_filename:
                return path
    except ValueError:
        # Not a number, try as partial filename match
        for path in parquet_paths:
            if shard_identifier in os.path.basename(path):
                return path
    
    return None

def get_current_shard_from_logs():
    """Try to find the current shard from training logs."""
    log_dir = os.path.join(get_base_dir(), "logs")
    if not os.path.exists(log_dir):
        return None
    
    # Find most recent log file
    log_files = [f for f in os.listdir(log_dir) if f.startswith("training_") and f.endswith(".log")]
    if not log_files:
        return None
    
    latest_log = max(log_files, key=lambda f: os.path.getmtime(os.path.join(log_dir, f)))
    log_path = os.path.join(log_dir, latest_log)
    
    # Search for shard references in log
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            # Look for recent shard references (last 1000 lines)
            for line in reversed(lines[-1000:]):
                if 'shard_' in line and '.parquet' in line:
                    match = re.search(r'shard_\d+\.parquet', line)
                    if match:
                        return match.group(0)
    except:
        pass
    
    return None

def preview_shard(shard_identifier=None, max_samples=20, max_chars_per_sample=500, sample_all_row_groups=False):
    """Preview a training shard and extract topic information."""
    parquet_paths = list_parquet_files()
    
    if not parquet_paths:
        print("❌ No parquet files found!")
        return None
    
    # If no shard specified, try to get current from logs
    if not shard_identifier:
        current_shard = get_current_shard_from_logs()
        if current_shard:
            print(f"📋 Found current shard from logs: {current_shard}")
            shard_identifier = current_shard
        else:
            # Default to first shard
            shard_identifier = "0"
    
    # Find the shard file
    shard_file = find_shard_file(shard_identifier, parquet_paths)
    
    if not shard_file:
        print(f"❌ Shard '{shard_identifier}' not found!")
        print(f"   Available shards: {len(parquet_paths)} total")
        if parquet_paths:
            print(f"   First: {os.path.basename(parquet_paths[0])}")
            print(f"   Last: {os.path.basename(parquet_paths[-1])}")
        return None
    
    filename = os.path.basename(shard_file)
    
    print(f"📁 Shard: {filename}")
    print(f"   Path: {shard_file}")
    
    try:
        pf = pq.ParquetFile(shard_file)
        num_groups = pf.num_row_groups
        print(f"   Row groups: {num_groups}")
        
        if num_groups == 0:
            print("   ⚠️  No row groups in file")
            return None
        
        # Sample from multiple row groups if requested
        row_groups_to_sample = range(num_groups) if sample_all_row_groups else [0]
        
        all_topics = set()
        sample_previews = []
        total_docs = 0
        
        for rg_idx in row_groups_to_sample:
            print(f"\n📖 Sampling from row group {rg_idx + 1}/{num_groups}...")
            rg = pf.read_row_group(rg_idx)
            texts = rg.column('text').to_pylist()
            total_docs += len(texts)
            
            print(f"   Documents in row group {rg_idx + 1}: {len(texts)}")
            
            # Sample documents from this row group
            samples = texts[:max_samples] if not sample_all_row_groups else texts
            
            for i, text in enumerate(samples):
                if text:
                    preview = text[:max_chars_per_sample]
                    if len(sample_previews) < 10:  # Keep max 10 previews
                        sample_previews.append(preview)
                    topics = extract_topics_from_text(text, max_samples=100)
                    all_topics.update(topics)
        
        return {
            'filename': filename,
            'num_row_groups': num_groups,
            'total_documents': total_docs,
            'topics': sorted(list(all_topics)),
            'sample_previews': sample_previews
        }
            
    except Exception as e:
        print(f"❌ Error reading parquet file: {e}")
        import traceback
        traceback.print_exc()
        return None

def format_shard_info(shard_info, show_all_topics=True):
    """Format shard information for display."""
    if not shard_info:
        return None
    
    lines = [
        f"📚 **Shard Information:**",
        f"",
        f"Shard: `{shard_info['filename']}`",
        f"Row groups: {shard_info['num_row_groups']}",
        f"Total documents sampled: {shard_info['total_documents']}",
        f"",
    ]
    
    if shard_info['topics']:
        lines.append(f"**Topics/Concepts found ({len(shard_info['topics'])} total):**")
        lines.append("")
        
        if show_all_topics:
            # Show all topics, grouped for readability
            topics = shard_info['topics']
            # Group into chunks of 10 for readability
            for i in range(0, len(topics), 10):
                chunk = topics[i:i+10]
                lines.append(", ".join(chunk))
        else:
            # Show first 50
            topics_str = ", ".join(shard_info['topics'][:50])
            lines.append(f"{topics_str}")
            if len(shard_info['topics']) > 50:
                lines.append(f"\n(and {len(shard_info['topics']) - 50} more topics)")
        lines.append("")
    
    if shard_info['sample_previews']:
        lines.append(f"**Sample content preview ({len(shard_info['sample_previews'])} samples):**")
        for i, preview in enumerate(shard_info['sample_previews'], 1):
            preview_clean = preview.replace('\n', ' ').strip()
            if len(preview_clean) > 300:
                preview_clean = preview_clean[:300] + "..."
            lines.append(f"\n{i}. {preview_clean}")
        lines.append("")
    
    return "\n".join(lines)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Preview any training shard")
    parser.add_argument("shard", nargs="?", help="Shard number (e.g., 1317) or filename (e.g., shard_01317.parquet). If not provided, tries to find current shard from logs.")
    parser.add_argument("--max-samples", type=int, default=20, help="Max documents to sample per row group (default: 20)")
    parser.add_argument("--all-row-groups", action="store_true", help="Sample from all row groups (slower but more comprehensive)")
    parser.add_argument("--output", help="Save output to file")
    parser.add_argument("--no-all-topics", action="store_true", help="Don't show all topics (limit to 50)")
    
    args = parser.parse_args()
    
    print("="*70)
    print("🔍 Previewing Training Shard")
    print("="*70)
    print()
    
    shard_info = preview_shard(
        shard_identifier=args.shard,
        max_samples=args.max_samples,
        sample_all_row_groups=args.all_row_groups
    )
    
    if shard_info:
        print()
        print("="*70)
        print("📊 Summary")
        print("="*70)
        print(f"Shard: {shard_info['filename']}")
        print(f"Topics found: {len(shard_info['topics'])}")
        print(f"Sample previews: {len(shard_info['sample_previews'])}")
        print()
        
        formatted = format_shard_info(shard_info, show_all_topics=not args.no_all_topics)
        if formatted:
            print("="*70)
            print("📋 Full Details")
            print("="*70)
            print()
            print(formatted)
        
        # Save to file if requested
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(formatted)
            print(f"✅ Saved to: {args.output}")
        else:
            # Also save to default location for current shard
            if not args.shard or args.shard == get_current_shard_from_logs():
                output_file = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "collaborative_journals", "shared", f"current_shard_preview.txt"
                )
                os.makedirs(os.path.dirname(output_file), exist_ok=True)
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(formatted)
                print(f"✅ Also saved to: {output_file}")
    else:
        print("❌ Could not preview shard")
        sys.exit(1)


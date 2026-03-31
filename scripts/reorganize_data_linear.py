#!/usr/bin/env python3
"""
Multi-pass script to reorganize fragmented parquet data into linear, structured format.

Process:
1. First pass: Identify what books/data are in parquet files
2. Second pass: One shard at a time, identify subjects (e.g., physics)
3. Third pass: Within that shard, stitch books back together
4. Fourth pass: Identify next subject, repeat, move to next shard

This incremental approach allows checking linearity as we go and avoids massive upfront processing.

Usage:
    # Process all shards
    python scripts/reorganize_data_linear.py --input-dir .cache-nanochat/base_data --output-dir .cache-nanochat/linear_data
    
    # Process single shard for testing
    python scripts/reorganize_data_linear.py --input-dir .cache-nanochat/base_data --output-dir .cache-nanochat/linear_data --shard shard_00000.parquet
    
    # With subject filtering
    python scripts/reorganize_data_linear.py --input-dir .cache-nanochat/base_data --output-dir .cache-nanochat/linear_data --subjects "physics,communication,fiction"
"""

import os
import sys
import argparse
import re
import json
from pathlib import Path
from collections import defaultdict, Counter
from typing import List, Dict, Tuple, Optional

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import pyarrow.parquet as pq
    import pyarrow as pa
except ImportError:
    print("❌ Error: pyarrow not installed. Install with: pip install pyarrow")
    sys.exit(1)

from nanochat.dataset import list_parquet_files
from nanochat.common import get_base_dir


# ============================================================================
# PASS 1: Identify Books and Data
# ============================================================================

def extract_book_title(text: str) -> Optional[str]:
    """
    Try to extract book title from text.
    Looks for common patterns like "Title by Author", "CHAPTER 1", etc.
    """
    if not text or len(text) < 50:
        return None
    
    # Look for Project Gutenberg headers
    pg_pattern = r'Project Gutenberg.*?of\s+([^\n]+)'
    match = re.search(pg_pattern, text[:2000], re.IGNORECASE)
    if match:
        return match.group(1).strip()
    
    # Look for title patterns in first 500 chars
    first_lines = text[:500].split('\n')[:10]
    for line in first_lines:
        line = line.strip()
        # Skip empty lines, metadata
        if not line or line.startswith('***') or line.startswith('==='):
            continue
        # Look for "Title by Author" pattern
        if ' by ' in line and len(line) < 200:
            return line
        # Look for all-caps titles
        if line.isupper() and 10 < len(line) < 100:
            return line
    
    return None


def identify_book_fragments(documents: List[str]) -> Dict[str, List[Tuple[int, str]]]:
    """
    Group documents that appear to be fragments of the same book.
    
    Returns:
        Dict mapping book_id -> list of (doc_index, text) tuples
    """
    book_groups = defaultdict(list)
    unidentified = []
    
    total = len(documents)
    print(f"   Scanning {total:,} documents for book titles...", flush=True)
    
    for idx, doc in enumerate(documents):
        if idx > 0 and idx % 5000 == 0:
            print(f"   Processed {idx:,}/{total:,} documents...", flush=True)
        
        title = extract_book_title(doc)
        if title:
            # Normalize title for grouping
            book_id = re.sub(r'[^\w\s]', '', title.lower())[:50]
            book_groups[book_id].append((idx, doc))
        else:
            # Try to match by content similarity (first/last sentences)
            # For now, mark as unidentified
            unidentified.append((idx, doc))
    
    print(f"   Found {len(book_groups)} book(s) with titles, {len(unidentified)} unidentified fragments", flush=True)
    
    # Try to match unidentified fragments to known books
    # by checking if they continue from previous fragments
    # OPTIMIZATION: Limit matching for very large shards to avoid O(n×m) complexity
    MAX_FRAGMENTS_TO_MATCH = 50000  # Limit matching to first 50k fragments for performance
    fragments_to_match = unidentified[:MAX_FRAGMENTS_TO_MATCH] if len(unidentified) > MAX_FRAGMENTS_TO_MATCH else unidentified
    fragments_to_skip = len(unidentified) - len(fragments_to_match)
    
    if fragments_to_match:
        if fragments_to_skip > 0:
            print(f"   Matching {len(fragments_to_match):,} of {len(unidentified):,} unidentified fragments (skipping {fragments_to_skip:,} for performance)...", flush=True)
        else:
            print(f"   Matching {len(fragments_to_match):,} unidentified fragments...", flush=True)
        
        for i, (idx, doc) in enumerate(fragments_to_match):
            if i > 0 and i % 1000 == 0:
                print(f"   Matched {i:,}/{len(fragments_to_match):,} fragments...", flush=True)
            
            matched = False
            # Only check the most recent fragment from each book (faster)
            for book_id, fragments in book_groups.items():
                if not fragments:
                    continue
                last_fragment = fragments[-1][1]
                # Check for continuation patterns
                if (doc.startswith((' ', '\t')) or 
                    re.search(r'^(Chapter|CHAPTER|Part|PART)\s+\d+', doc, re.IGNORECASE) or
                    (last_fragment.endswith(('.', '!', '?')) and doc and not doc[0].isupper())):
                    book_groups[book_id].append((idx, doc))
                    matched = True
                    break
            
            if not matched:
                # Create new group for this fragment
                book_groups[f"fragment_{idx}"].append((idx, doc))
        
        # Add remaining unmatched fragments as individual groups (if we skipped some)
        if fragments_to_skip > 0:
            for idx, doc in unidentified[MAX_FRAGMENTS_TO_MATCH:]:
                book_groups[f"fragment_{idx}"].append((idx, doc))
            print(f"   Added {fragments_to_skip:,} remaining fragments as individual groups", flush=True)
    
    return dict(book_groups)


# ============================================================================
# PASS 2: Identify Subjects
# ============================================================================

def identify_subject(text: str, subject_keywords: Dict[str, List[str]]) -> Optional[str]:
    """
    Identify the primary subject of a text based on keyword matching.
    
    Returns:
        Subject name (e.g., "physics") or None
    """
    text_lower = text.lower()
    subject_scores = {}
    
    for subject, keywords in subject_keywords.items():
        score = 0
        for keyword in keywords:
            # Word boundary matches (higher weight)
            word_pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            matches = len(re.findall(word_pattern, text_lower))
            score += matches * 2
            # Substring matches (lower weight)
            if keyword.lower() in text_lower:
                score += 1
        
        if score > 0:
            subject_scores[subject] = score
    
    if subject_scores:
        return max(subject_scores.items(), key=lambda x: x[1])[0]
    return None


def get_default_subjects() -> Dict[str, List[str]]:
    """Get default subject keywords."""
    return {
        "physics": [
            "physics", "quantum", "mechanics", "gravity", "force", "energy",
            "electromagnetic", "particle", "wave", "atom", "molecule",
            "thermodynamics", "relativity", "einstein", "newton"
        ],
        "communication": [
            "communication", "language", "speech", "dialogue", "conversation",
            "rhetoric", "discourse", "linguistic", "grammar", "syntax",
            "semantic", "pragmatic", "phonetic", "phonology"
        ],
        "fiction": [
            "fiction", "novel", "story", "narrative", "character", "plot",
            "chapter", "protagonist", "antagonist", "dialogue", "scene"
        ],
        "philosophy": [
            "philosophy", "philosophical", "metaphysics", "epistemology",
            "ethics", "logic", "reasoning", "argument", "thesis", "dialectic"
        ],
        "mathematics": [
            "mathematics", "mathematical", "equation", "theorem", "proof",
            "algebra", "calculus", "geometry", "number", "formula"
        ]
    }


# ============================================================================
# PASS 3: Stitch Books Together
# ============================================================================

def stitch_book_fragments(fragments: List[Tuple[int, str]]) -> str:
    """
    Stitch together book fragments into a single linear document.
    
    Args:
        fragments: List of (original_index, text) tuples, should be in order
    
    Returns:
        Stitched together text
    """
    if not fragments:
        return ""
    
    # Sort by original index to maintain order
    fragments = sorted(fragments, key=lambda x: x[0])
    
    # Combine fragments with appropriate spacing
    stitched = []
    for i, (idx, text) in enumerate(fragments):
        text = text.strip()
        if not text:
            continue
        
        # Add spacing between fragments
        if i > 0:
            prev_text = fragments[i-1][1].strip()
            # Check if previous fragment ended with punctuation
            if prev_text and prev_text[-1] in '.!?':
                stitched.append('\n\n')
            else:
                stitched.append('\n')
        
        stitched.append(text)
    
    return ''.join(stitched)


def verify_linearity(text: str, min_length: int = 1000) -> Dict[str, any]:
    """
    Verify that a stitched document has linear structure.
    
    Returns:
        Dict with linearity metrics
    """
    metrics = {
        "length": len(text),
        "is_linear": len(text) >= min_length,
        "has_structure": False,
        "paragraph_count": len([p for p in text.split('\n\n') if p.strip()]),
        "sentence_count": len(re.findall(r'[.!?]+', text)),
    }
    
    # Check for structure indicators
    has_chapters = bool(re.search(r'(?i)(chapter|part|section)\s+\d+', text))
    has_paragraphs = metrics["paragraph_count"] > 5
    has_narrative_flow = metrics["sentence_count"] > 20
    
    metrics["has_structure"] = has_chapters or (has_paragraphs and has_narrative_flow)
    metrics["is_linear"] = metrics["is_linear"] and metrics["has_structure"]
    
    return metrics


# ============================================================================
# PASS 0: Quick Scan to Identify Relevant Shards
# ============================================================================

def quick_scan_shard_for_subject(
    shard_path: Path,
    subject_keywords: Dict[str, List[str]],
    target_subjects: List[str],
    sample_size: int = 100
) -> Tuple[bool, Dict[str, int]]:
    """
    Quickly scan a shard to see if it contains content relevant to target subjects.
    Also tracks ALL subjects found (two birds, one stone!).
    Only samples a few documents instead of processing everything.
    
    Returns:
        Tuple of (has_target_subject, all_subjects_found)
        - has_target_subject: True if shard likely contains target subject content
        - all_subjects_found: Dict of subject -> count found in sample
    """
    all_subjects_found = Counter()
    target_matches = 0
    
    try:
        pf = pq.ParquetFile(shard_path)
        if pf.num_row_groups == 0:
            return False, {}
        
        # Sample from first row group only
        rg = pf.read_row_group(0)
        docs = rg.column('text').to_pylist()
        
        # Sample up to sample_size documents
        sample_docs = docs[:min(sample_size, len(docs))]
        
        # Track ALL subjects found, not just target ones
        for doc in sample_docs:
            if not doc or len(doc) < 50:
                continue
            subject = identify_subject(doc, subject_keywords)
            if subject:
                all_subjects_found[subject] += 1
                if subject in target_subjects:
                    target_matches += 1
            else:
                all_subjects_found["unclassified"] += 1
        
        # If at least 1% of samples match target subjects, consider it relevant
        threshold = max(1, len(sample_docs) // 100)
        has_target = target_matches >= threshold
        
        return has_target, dict(all_subjects_found)
        
    except Exception as e:
        # If we can't read it, assume it might be relevant (safer)
        print(f"   ⚠️  Error scanning {shard_path.name}: {e}")
        return True, {}


def identify_relevant_shards(
    input_dir: Path,
    subject_keywords: Dict[str, List[str]],
    target_subjects: List[str],
    max_row_groups: Optional[int] = None,
    output_dir: Optional[Path] = None
) -> Tuple[List[Path], Dict[str, Dict[str, int]]]:
    """
    First pass: Quickly identify which shards contain relevant subject content.
    Also builds complete subject inventory as we scan (two birds, one stone!).
    
    Returns:
        Tuple of (relevant_shard_paths, shard_subject_mapping)
        - relevant_shard_paths: List of shard paths that likely contain target subject content
        - shard_subject_mapping: Dict mapping shard_name -> {subject: count} for ALL subjects found
    """
    print(f"\n{'='*70}")
    print(f"🔍 PASS 0: Quick Scan - Identifying Shards & Building Subject Inventory")
    print(f"{'='*70}")
    print(f"   Target subjects: {', '.join(target_subjects)}")
    print(f"   Scanning shards for relevant content AND tracking all subjects...")
    print()
    
    all_shards = sorted(input_dir.glob("shard_*.parquet"))
    relevant_shards = []
    shard_subject_mapping = {}  # Track ALL subjects found in each shard
    
    total = len(all_shards)
    for idx, shard_path in enumerate(all_shards):
        if (idx + 1) % 100 == 0 or idx == 0:
            print(f"   Scanning {idx+1}/{total} shards... (found {len(relevant_shards)} relevant)", end='\r')
        
        has_target, subjects_found = quick_scan_shard_for_subject(
            shard_path, subject_keywords, target_subjects
        )
        
        # Track all subjects found (even if not target subjects)
        if subjects_found:
            shard_subject_mapping[shard_path.name] = subjects_found
        
        if has_target:
            relevant_shards.append(shard_path)
    
    print(f"\n   ✅ Quick scan complete!")
    print(f"   Found {len(relevant_shards)}/{total} shards with target subject content")
    print(f"   Built subject inventory for {len(shard_subject_mapping)} shards")
    print(f"   Will process {len(relevant_shards)} shards in detail")
    
    # Save the subject mapping from quick scan
    if output_dir and shard_subject_mapping:
        mapping_file = output_dir / "shard_subject_mapping_quick_scan.json"
        with open(mapping_file, 'w') as f:
            json.dump(shard_subject_mapping, f, indent=2, sort_keys=True)
        print(f"   💾 Saved quick scan subject mapping to: {mapping_file}")
    
    print()
    
    return relevant_shards, shard_subject_mapping


# ============================================================================
# PASS 4: Process Shard
# ============================================================================

def process_shard(
    shard_path: Path,
    output_dir: Path,
    subject_keywords: Dict[str, List[str]],
    target_subjects: Optional[List[str]] = None,
    min_linear_length: int = 1000,
    max_row_groups: Optional[int] = None
) -> Dict[str, any]:
    """
    Process a single shard through all passes.
    
    Returns:
        Dict with processing statistics
    """
    print(f"\n{'='*70}", flush=True)
    print(f"📦 Processing: {shard_path.name}", flush=True)
    print(f"{'='*70}", flush=True)
    
    stats = {
        "shard": shard_path.name,
        "total_documents": 0,
        "books_identified": 0,
        "books_stitched": 0,
        "subjects_found": Counter(),
        "linear_documents": 0,
        "errors": []
    }
    
    try:
        # Read all documents from shard
        pf = pq.ParquetFile(shard_path)
        all_documents = []
        
        num_row_groups = pf.num_row_groups
        if max_row_groups:
            num_row_groups = min(num_row_groups, max_row_groups)
            print(f"📖 Reading {num_row_groups} of {pf.num_row_groups} row group(s) (limited for testing)...", flush=True)
        else:
            print(f"📖 Reading {num_row_groups} row group(s)...", flush=True)
        
        for rg_idx in range(num_row_groups):
            if rg_idx % 10 == 0 or rg_idx == num_row_groups - 1:
                print(f"   Reading row group {rg_idx+1}/{num_row_groups}...", flush=True)
            rg = pf.read_row_group(rg_idx)
            docs = rg.column('text').to_pylist()
            all_documents.extend(docs)
        
        stats["total_documents"] = len(all_documents)
        print(f"   Found {len(all_documents)} documents", flush=True)
        
        # PASS 1: Identify books
        print(f"\n🔍 PASS 1: Identifying books...", flush=True)
        print(f"   Processing {len(all_documents)} documents (this may take a moment)...", flush=True)
        book_groups = identify_book_fragments(all_documents)
        stats["books_identified"] = len(book_groups)
        print(f"   Identified {len(book_groups)} book(s)/group(s)", flush=True)
        
        # PASS 2 & 3: Identify subjects and stitch books
        print(f"\n📚 PASS 2 & 3: Identifying subjects and stitching books...", flush=True)
        print(f"   Processing {len(book_groups)} book group(s)...", flush=True)
        
        subject_books = defaultdict(list)  # subject -> list of (book_id, stitched_text)
        
        processed = 0
        for book_id, fragments in book_groups.items():
            processed += 1
            if processed % 100 == 0:
                print(f"   Processed {processed}/{len(book_groups)} book groups...", flush=True)
            # Stitch fragments together
            stitched = stitch_book_fragments(fragments)
            
            if len(stitched) < 100:  # Skip very short fragments
                continue
            
            # Identify subject
            subject = identify_subject(stitched, subject_keywords)
            
            # Track ALL subjects found (for metadata), not just target ones
            if subject:
                stats["subjects_found"][subject] += 1
            else:
                stats["subjects_found"]["unclassified"] += 1
            
            # Filter by target subjects if specified (for writing files)
            if target_subjects and subject not in target_subjects:
                continue
            
            if subject:
                subject_books[subject].append((book_id, stitched))
        
        # PASS 4: Write linear data organized by subject
        print(f"\n💾 PASS 4: Writing linear data by subject...", flush=True)
        
        for subject, books in subject_books.items():
            if not books:
                continue
            
            # Create output directory for subject
            subject_dir = output_dir / subject
            subject_dir.mkdir(parents=True, exist_ok=True)
            
            # Write each book as a separate parquet file (linear structure)
            for book_id, stitched_text in books:
                # Verify linearity
                metrics = verify_linearity(stitched_text, min_linear_length)
                
                if not metrics["is_linear"]:
                    print(f"   ⚠️  Skipping {book_id[:30]}... (not linear enough: {metrics['length']} chars)", flush=True)
                    continue
                
                # Create parquet with single document (linear structure)
                output_path = subject_dir / f"{shard_path.stem}_{book_id[:30]}.parquet"
                
                table = pa.Table.from_pydict({"text": [stitched_text]})
                pq.write_table(
                    table,
                    str(output_path),
                    row_group_size=1,  # One document per row group (preserves linearity)
                    compression="zstd",
                    compression_level=3,
                )
                
                stats["books_stitched"] += 1
                stats["linear_documents"] += 1
                print(f"   ✅ {subject}/{output_path.name} ({metrics['length']:,} chars, {metrics['paragraph_count']} paragraphs)", flush=True)
        
        print(f"\n📊 Statistics:", flush=True)
        print(f"   Books identified: {stats['books_identified']}", flush=True)
        print(f"   Books stitched: {stats['books_stitched']}", flush=True)
        print(f"   Subjects: {dict(stats['subjects_found'])}", flush=True)
        print(f"   Linear documents: {stats['linear_documents']}", flush=True)
        
    except Exception as e:
        error_msg = f"Error processing {shard_path.name}: {e}"
        print(f"   ❌ {error_msg}")
        stats["errors"].append(error_msg)
    
    return stats


# ============================================================================
# Main
# ============================================================================

def main():
    print("🚀 Starting reorganize_data_linear.py...", flush=True)
    parser = argparse.ArgumentParser(
        description="Reorganize fragmented parquet data into linear, structured format"
    )
    parser.add_argument(
        "--input-dir", "-i",
        type=str,
        help="Input directory containing parquet shards"
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=str,
        required=True,
        help="Output directory for linear data (organized by subject)"
    )
    parser.add_argument(
        "--shard",
        type=str,
        help="Process only a specific shard (e.g., 'shard_00000.parquet')"
    )
    parser.add_argument(
        "--subjects",
        type=str,
        help="Comma-separated list of target subjects (e.g., 'physics,communication,fiction')"
    )
    parser.add_argument(
        "--subject-keywords-file",
        type=str,
        help="JSON file with subject keywords (default: uses built-in subjects)"
    )
    parser.add_argument(
        "--min-linear-length",
        type=int,
        default=1000,
        help="Minimum length for a document to be considered linear (default: 1000)"
    )
    parser.add_argument(
        "--max-row-groups",
        type=int,
        help="Limit processing to first N row groups (for testing)"
    )
    parser.add_argument(
        "--skip-quick-scan",
        action="store_true",
        help="Skip the quick scan phase and process all shards (original behavior)"
    )
    
    args = parser.parse_args()
    print(f"✅ Arguments parsed successfully", flush=True)
    
    # Determine input directory
    if args.input_dir:
        input_dir = Path(args.input_dir)
    else:
        base_dir = get_base_dir()
        input_dir = Path(base_dir) / "base_data"
    
    if not input_dir.exists():
        print(f"❌ Input directory not found: {input_dir}")
        sys.exit(1)
    
    # Determine output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load subject keywords
    if args.subject_keywords_file:
        with open(args.subject_keywords_file, 'r') as f:
            subject_keywords = json.load(f)
    else:
        subject_keywords = get_default_subjects()
    
    # Parse target subjects
    target_subjects = None
    if args.subjects:
        target_subjects = [s.strip() for s in args.subjects.split(',')]
        print(f"🎯 Target subjects: {target_subjects}")
    
    # Get shards to process
    quick_scan_mapping = {}  # Initialize for all code paths
    
    if args.shard:
        shard_paths = [input_dir / args.shard]
        if not shard_paths[0].exists():
            print(f"❌ Shard not found: {shard_paths[0]}")
            sys.exit(1)
        print(f"🚀 Starting linear data reorganization")
        print(f"   Input: {input_dir}")
        print(f"   Output: {output_dir}")
        print(f"   Shards to process: 1 (specific shard)")
        print(f"   Subjects: {list(subject_keywords.keys())}")
    elif args.skip_quick_scan:
        # Original behavior: process all shards
        shard_paths = sorted(input_dir.glob("shard_*.parquet"))
        if not shard_paths:
            print(f"❌ No shard files found in {input_dir}")
            sys.exit(1)
        print(f"🚀 Starting linear data reorganization (processing all shards)")
        print(f"   Input: {input_dir}")
        print(f"   Output: {output_dir}")
        print(f"   Shards to process: {len(shard_paths)}")
        print(f"   Subjects: {list(subject_keywords.keys())}")
    else:
        # New behavior: quick scan first, then process only relevant shards
        if not target_subjects:
            print("❌ Error: --subjects required for quick scan mode")
            print("   Use --skip-quick-scan to process all shards without filtering")
            sys.exit(1)
        
        print(f"🚀 Starting linear data reorganization (with quick scan)")
        print(f"   Input: {input_dir}")
        print(f"   Output: {output_dir}")
        print(f"   Subjects: {list(subject_keywords.keys())}")
        
        # PASS 0: Quick scan to identify relevant shards AND build subject inventory
        shard_paths, quick_scan_mapping = identify_relevant_shards(
            input_dir,
            subject_keywords,
            target_subjects,
            args.max_row_groups,
            output_dir
        )
        
        if not shard_paths:
            print(f"❌ No shards found with relevant content for subjects: {target_subjects}")
            print(f"   Try different subjects or use --skip-quick-scan to process all shards")
            sys.exit(1)
    
    # Process each shard
    all_stats = []
    # Initialize shard_subject_map with quick scan data (if available)
    shard_subject_map = quick_scan_mapping.copy() if quick_scan_mapping else {}
    
    for shard_path in shard_paths:
        stats = process_shard(
            shard_path,
            output_dir,
            subject_keywords,
            target_subjects,
            args.min_linear_length,
            args.max_row_groups
        )
        all_stats.append(stats)
        
        # Update shard-subject mapping with detailed processing results
        # (overwrites quick scan estimates with actual counts)
        shard_name = shard_path.name
        subjects_in_shard = dict(stats["subjects_found"])
        # Only include subjects that have at least 1 document
        shard_subject_map[shard_name] = {s: c for s, c in subjects_in_shard.items() if c > 0}
    
    # Save shard-subject mapping to JSON file
    mapping_file = output_dir / "shard_subject_mapping.json"
    with open(mapping_file, 'w') as f:
        json.dump(shard_subject_map, f, indent=2, sort_keys=True)
    print(f"\n💾 Saved shard-subject mapping to: {mapping_file}")
    
    # Summary
    print(f"\n{'='*70}")
    print(f"📊 SUMMARY")
    print(f"{'='*70}")
    
    total_docs = sum(s["total_documents"] for s in all_stats)
    total_books = sum(s["books_stitched"] for s in all_stats)
    total_linear = sum(s["linear_documents"] for s in all_stats)
    
    print(f"   Total documents processed: {total_docs:,}")
    print(f"   Books stitched: {total_books:,}")
    print(f"   Linear documents created: {total_linear:,}")
    
    # Subject breakdown (all subjects found, not just target ones)
    all_subjects = Counter()
    for stats in all_stats:
        all_subjects.update(stats["subjects_found"])
    
    print(f"\n   All subjects found (across all shards):")
    for subject, count in all_subjects.most_common():
        print(f"      {subject}: {count} documents")
    
    # Shard coverage by subject
    print(f"\n   Shards containing each subject:")
    subject_shard_count = defaultdict(int)
    for shard_name, subjects in shard_subject_map.items():
        for subject in subjects.keys():
            subject_shard_count[subject] += 1
    
    for subject, shard_count in sorted(subject_shard_count.items(), key=lambda x: x[1], reverse=True):
        print(f"      {subject}: {shard_count} shards")
    
    # Errors
    all_errors = [e for s in all_stats for e in s["errors"]]
    if all_errors:
        print(f"\n   ⚠️  Errors: {len(all_errors)}")
        for error in all_errors[:5]:
            print(f"      {error}")
    
    print(f"\n✅ Done! Linear data written to: {output_dir}")
    print(f"   Organized by subject in subdirectories")


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Process all books from a directory and add them to training dataset.
Handles both .txt files and Kiwix ZIM (.img/.zim) files.

Usage:
    python scripts/process_all_books.py --books-dir /path/to/books
    # or a folder next to the repo: $BRIGHTWOVEN_WORKSPACE/books
"""

import argparse
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from nanochat.common import get_base_dir
from dev.create_custom_parquet import create_parquet_from_text

def extract_text_from_zim(zim_path):
    """Extract text content from a Kiwix ZIM file."""
    try:
        # Try using zim library if available
        try:
            import zim
            print(f"   Using zim library to extract...")
            # This is a placeholder - actual implementation depends on zim library API
            # For now, we'll try a different approach
        except ImportError:
            pass
        
        # Try using kiwix-tools if available
        import subprocess
        import tempfile
        
        print(f"   Attempting to extract with kiwix-tools...")
        with tempfile.TemporaryDirectory() as tmpdir:
            # Try to dump content
            result = subprocess.run(
                ["kiwix-dump", str(zim_path), "--dir", tmpdir],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                # Collect all text files
                text_content = []
                for root, dirs, files in os.walk(tmpdir):
                    for file in files:
                        if file.endswith('.html') or file.endswith('.txt'):
                            filepath = os.path.join(root, file)
                            try:
                                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                                    content = f.read()
                                    # Basic HTML stripping
                                    if file.endswith('.html'):
                                        # Simple HTML tag removal
                                        import re
                                        content = re.sub(r'<[^>]+>', '', content)
                                    text_content.append(content)
                            except:
                                pass
                
                return '\n\n'.join(text_content)
            else:
                print(f"   ⚠️  kiwix-dump failed: {result.stderr[:200]}")
                return None
                
    except FileNotFoundError:
        print(f"   ⚠️  kiwix-tools not found. Install with: sudo apt install kiwix-tools")
        return None
    except Exception as e:
        print(f"   ⚠️  Error extracting ZIM: {e}")
        return None

def process_book_file(book_path, data_dir):
    """Process a single book file (txt or ZIM)."""
    book_path = Path(book_path)
    
    if book_path.suffix.lower() == '.txt':
        # Plain text file - read directly
        try:
            with open(book_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            return text
        except Exception as e:
            print(f"   ❌ Error reading {book_path.name}: {e}")
            return None
    
    elif book_path.suffix.lower() in ['.img', '.zim']:
        # Kiwix ZIM file - extract text
        print(f"   📦 Extracting from ZIM file...")
        text = extract_text_from_zim(book_path)
        if text and len(text.strip()) > 1000:  # Make sure we got substantial content
            return text
        else:
            print(f"   ⚠️  Could not extract text from ZIM file")
            return None
    
    else:
        print(f"   ⚠️  Unsupported file type: {book_path.suffix}")
        return None

def find_next_shard_number(data_dir):
    """Find the next available shard number."""
    existing = [f for f in os.listdir(data_dir) if f.startswith('shard_') and f.endswith('.parquet')]
    if not existing:
        return 0
    
    numbers = []
    for f in existing:
        try:
            num = int(f.replace('shard_', '').replace('.parquet', ''))
            numbers.append(num)
        except:
            continue
    
    return max(numbers) + 1 if numbers else 0

def main():
    parser = argparse.ArgumentParser(
        description="Process all books from a directory and add to training dataset"
    )
    parser.add_argument(
        "--books-dir", "-d",
        type=str,
        required=True,
        help="Directory containing book files"
    )
    parser.add_argument(
        "--skip-zim",
        action="store_true",
        help="Skip ZIM files (only process .txt files)"
    )
    
    args = parser.parse_args()
    
    books_dir = Path(args.books_dir)
    if not books_dir.exists():
        print(f"❌ Error: Directory not found: {books_dir}")
        sys.exit(1)
    
    base_dir = get_base_dir()
    data_dir = os.path.join(base_dir, "base_data")
    os.makedirs(data_dir, exist_ok=True)
    
    print(f"📚 Processing books from: {books_dir}")
    print(f"   Output directory: {data_dir}")
    print()
    
    # Find all book files
    txt_files = list(books_dir.glob("*.txt"))
    zim_files = [] if args.skip_zim else list(books_dir.glob("*.img")) + list(books_dir.glob("*.zim"))
    
    all_files = txt_files + zim_files
    
    if not all_files:
        print("❌ Error: No book files found (.txt, .img, or .zim)")
        sys.exit(1)
    
    print(f"Found {len(txt_files)} .txt file(s) and {len(zim_files)} ZIM file(s)")
    print(f"Total: {len(all_files)} file(s) to process")
    print()
    
    # Process each file
    success_count = 0
    skipped_count = 0
    shard_num = find_next_shard_number(data_dir)
    
    for book_path in sorted(all_files):
        print(f"📖 [{success_count + skipped_count + 1}/{len(all_files)}] {book_path.name}")
        
        text = process_book_file(book_path, data_dir)
        
        if not text or len(text.strip()) < 100:  # Skip if too short
            print(f"   ⚠️  Skipped (no content or too short)")
            skipped_count += 1
            continue
        
        # Create parquet file
        output_path = os.path.join(data_dir, f"shard_{shard_num:05d}.parquet")
        
        try:
            create_parquet_from_text(text, output_path)
            print(f"   ✅ Added as: shard_{shard_num:05d}.parquet ({len(text):,} chars)")
            success_count += 1
            shard_num += 1
        except Exception as e:
            print(f"   ❌ Error creating parquet: {e}")
            skipped_count += 1
        
        print()
    
    print("=" * 60)
    print(f"✅ Successfully processed: {success_count} book(s)")
    if skipped_count > 0:
        print(f"⚠️  Skipped: {skipped_count} file(s)")
    print()
    
    # Show final status
    parquet_files = [f for f in os.listdir(data_dir) if f.endswith('.parquet')]
    print(f"📊 Training dataset now contains:")
    print(f"   Total shards: {len(parquet_files)}")
    print(f"   Latest: {sorted(parquet_files)[-5:] if len(parquet_files) >= 5 else sorted(parquet_files)}")
    print()
    print("🚀 Ready to start training!")

if __name__ == "__main__":
    main()


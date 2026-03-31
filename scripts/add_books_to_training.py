#!/usr/bin/env python3
"""
Helper script to add your book files to the training dataset.

Usage:
    # Add a single book
    python scripts/add_books_to_training.py --book path/to/book.txt
    
    # Add multiple books
    python scripts/add_books_to_training.py --book book1.txt --book book2.txt --book book3.txt
    
    # Add all books from a directory
    python scripts/add_books_to_training.py --directory /path/to/books/
"""

import argparse
import os
import sys
from pathlib import Path
from nanochat.common import get_base_dir
from dev.create_custom_parquet import create_parquet_from_text

def find_next_shard_number(data_dir):
    """Find the next available shard number."""
    existing = [f for f in os.listdir(data_dir) if f.startswith('shard_') and f.endswith('.parquet')]
    if not existing:
        return 0
    
    # Extract numbers and find max
    numbers = []
    for f in existing:
        try:
            # shard_00000.parquet -> 0
            num = int(f.replace('shard_', '').replace('.parquet', ''))
            numbers.append(num)
        except:
            continue
    
    return max(numbers) + 1 if numbers else 0

def add_book_to_training(book_path, data_dir=None):
    """Add a book file to the training dataset."""
    if data_dir is None:
        base_dir = get_base_dir()
        data_dir = os.path.join(base_dir, "base_data")
    
    os.makedirs(data_dir, exist_ok=True)
    
    book_path = Path(book_path)
    if not book_path.exists():
        print(f"❌ Error: Book file not found: {book_path}")
        return False
    
    print(f"📖 Processing: {book_path.name}")
    
    # Read the book
    try:
        with open(book_path, 'r', encoding='utf-8') as f:
            text = f.read()
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False
    
    if not text.strip():
        print(f"⚠️  Warning: File is empty")
        return False
    
    # Find next shard number
    shard_num = find_next_shard_number(data_dir)
    output_path = os.path.join(data_dir, f"shard_{shard_num:05d}.parquet")
    
    # Convert to parquet
    try:
        create_parquet_from_text(text, output_path)
        print(f"✅ Added to training data as: {os.path.basename(output_path)}")
        return True
    except Exception as e:
        print(f"❌ Error creating parquet: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(
        description="Add book files to nanoChat training dataset"
    )
    parser.add_argument(
        "--book", "-b",
        action="append",
        help="Path to a book file (can be used multiple times)"
    )
    parser.add_argument(
        "--directory", "-d",
        type=str,
        help="Directory containing book files (will process all .txt files)"
    )
    
    args = parser.parse_args()
    
    if not args.book and not args.directory:
        print("❌ Error: Must provide either --book or --directory")
        parser.print_help()
        sys.exit(1)
    
    base_dir = get_base_dir()
    data_dir = os.path.join(base_dir, "base_data")
    
    print(f"📚 Adding books to training dataset")
    print(f"   Data directory: {data_dir}")
    print()
    
    books_to_process = []
    
    # Collect books from --book arguments
    if args.book:
        books_to_process.extend(args.book)
    
    # Collect books from directory
    if args.directory:
        dir_path = Path(args.directory)
        if not dir_path.exists():
            print(f"❌ Error: Directory not found: {dir_path}")
            sys.exit(1)
        
        txt_files = list(dir_path.glob("*.txt"))
        if not txt_files:
            print(f"⚠️  Warning: No .txt files found in {dir_path}")
        else:
            books_to_process.extend([str(f) for f in txt_files])
    
    if not books_to_process:
        print("❌ Error: No books to process")
        sys.exit(1)
    
    print(f"Found {len(books_to_process)} book(s) to add:")
    for book in books_to_process:
        print(f"  - {book}")
    print()
    
    # Process each book
    success_count = 0
    for book_path in books_to_process:
        if add_book_to_training(book_path, data_dir):
            success_count += 1
        print()
    
    print(f"✅ Successfully added {success_count}/{len(books_to_process)} book(s)")
    print()
    print("📊 Current training data:")
    parquet_files = [f for f in os.listdir(data_dir) if f.endswith('.parquet')]
    print(f"   Total shards: {len(parquet_files)}")
    print(f"   Files: {', '.join(sorted(parquet_files)[-5:])}...")
    print()
    print("🚀 Ready to start training!")

if __name__ == "__main__":
    main()


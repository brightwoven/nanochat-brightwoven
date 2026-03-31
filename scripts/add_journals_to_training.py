#!/usr/bin/env python3
"""
Convert collaborative journal entries to training data.

Usage:
    # Add all journal entries
    python -m scripts.add_journals_to_training
    
    # Add entries from specific source
    python -m scripts.add_journals_to_training --source hegel_lectures
    
    # Add entries with minimum threshold
    python -m scripts.add_journals_to_training --min-entries 50
    
    # Dry run (see what would be added)
    python -m scripts.add_journals_to_training --dry-run
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from nanochat.common import get_base_dir
from nanochat.journal_manager import JournalManager, JournalEntry
from dev.create_custom_parquet import create_parquet_from_text

# Track which entries have been added to training
TRAINING_STATUS_FILE = ".training_status.json"

def load_training_status(base_dir: Path) -> Dict[str, Any]:
    """Load training status (which entries have been added)."""
    status_file = base_dir / TRAINING_STATUS_FILE
    if status_file.exists():
        with open(status_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "added_entry_ids": [],
        "last_added_timestamp": None,
        "total_entries_added": 0,
        "total_tokens_added": 0
    }

def save_training_status(base_dir: Path, status: Dict[str, Any]):
    """Save training status."""
    status_file = base_dir / TRAINING_STATUS_FILE
    with open(status_file, 'w', encoding='utf-8') as f:
        json.dump(status, f, indent=2, ensure_ascii=False)

def find_next_shard_number(data_dir: Path) -> int:
    """Find the next available shard number."""
    if not data_dir.exists():
        return 0
    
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

def format_journal_entry_for_training(entry: JournalEntry, context: Optional[Dict[str, Any]] = None) -> str:
    """Format a journal entry for training data.
    
    Maintains conversation flow by including context and entry type.
    """
    lines = []
    
    # Add source context if available
    if context:
        if "page_range" in context:
            lines.append(f"[Source: {entry.source}, Pages: {context['page_range']}]")
        if "topics" in context and context["topics"]:
            lines.append(f"[Topics: {', '.join(context['topics'])}]")
    
    # Add entry header
    entry_type_label = "Model" if entry.entry_type == "model" else "Human"
    lines.append(f"\n[{entry_type_label} Journal Entry - {entry.timestamp}]")
    
    # Add content
    lines.append(entry.content)
    
    # Add patterns if noted
    if entry.patterns_noted:
        lines.append(f"\n[Patterns noted: {', '.join(entry.patterns_noted)}]")
    
    # Add BRB indicator if used
    if entry.brb_used:
        lines.append("\n[Model used BRB signal]")
    
    return "\n".join(lines)

def format_conversation_flow(entries: List[JournalEntry]) -> str:
    """Format a sequence of journal entries as a conversation flow.
    
    Groups entries by source and maintains chronological order.
    """
    if not entries:
        return ""
    
    # Group by source
    by_source: Dict[str, List[JournalEntry]] = {}
    for entry in entries:
        if entry.source not in by_source:
            by_source[entry.source] = []
        by_source[entry.source].append(entry)
    
    sections = []
    for source, source_entries in by_source.items():
        # Sort by timestamp
        source_entries.sort(key=lambda e: e.timestamp)
        
        # Format as conversation
        source_lines = [f"\n=== Collaborative Journal: {source} ==="]
        for entry in source_entries:
            source_lines.append(format_journal_entry_for_training(entry, entry.context))
        sections.append("\n".join(source_lines))
    
    return "\n\n".join(sections)

def add_journals_to_training(
    journal_manager: JournalManager,
    source: Optional[str] = None,
    min_entries: int = 0,
    min_tokens: int = 0,
    dry_run: bool = False
) -> Dict[str, Any]:
    """Add journal entries to training data.
    
    Args:
        journal_manager: JournalManager instance
        source: Filter by source (None = all sources)
        min_entries: Minimum number of new entries required
        min_tokens: Minimum number of new tokens required
        dry_run: If True, don't actually add, just report what would be added
        
    Returns:
        Dictionary with results: added_count, tokens_added, shards_created, etc.
    """
    base_dir = Path(journal_manager.base_dir).parent  # nanoChat-Brightwoven/
    data_dir = base_dir / ".cache-nanochat" / "base_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Load training status
    status = load_training_status(base_dir)
    added_entry_ids = set(status.get("added_entry_ids", []))
    
    # Get all entries (or filtered by source)
    all_entries = journal_manager.get_entries(source=source)
    
    # Filter out already-added entries
    new_entries = [e for e in all_entries if e.entry_id not in added_entry_ids]
    
    if not new_entries:
        return {
            "added_count": 0,
            "tokens_added": 0,
            "shards_created": 0,
            "message": "No new entries to add"
        }
    
    # Check thresholds
    total_chars = sum(len(e.content) for e in new_entries)
    total_tokens = total_chars // 4  # Rough estimate
    
    if len(new_entries) < min_entries:
        return {
            "added_count": 0,
            "tokens_added": 0,
            "shards_created": 0,
            "message": f"Only {len(new_entries)} new entries (minimum: {min_entries})"
        }
    
    if total_tokens < min_tokens:
        return {
            "added_count": 0,
            "tokens_added": 0,
            "shards_created": 0,
            "message": f"Only ~{total_tokens} tokens (minimum: {min_tokens})"
        }
    
    if dry_run:
        return {
            "added_count": len(new_entries),
            "tokens_added": total_tokens,
            "shards_created": 1,  # Would create 1 shard
            "message": f"DRY RUN: Would add {len(new_entries)} entries (~{total_tokens} tokens)"
        }
    
    # Format entries as training text
    training_text = format_conversation_flow(new_entries)
    
    if not training_text.strip():
        return {
            "added_count": 0,
            "tokens_added": 0,
            "shards_created": 0,
            "message": "No content to add"
        }
    
    # Find next shard number
    shard_num = find_next_shard_number(data_dir)
    output_path = data_dir / f"shard_{shard_num:05d}.parquet"
    
    # Convert to parquet
    try:
        create_parquet_from_text(training_text, str(output_path))
        
        # Update training status
        new_entry_ids = [e.entry_id for e in new_entries]
        status["added_entry_ids"].extend(new_entry_ids)
        status["last_added_timestamp"] = new_entries[-1].timestamp if new_entries else None
        status["total_entries_added"] += len(new_entries)
        status["total_tokens_added"] += total_tokens
        
        save_training_status(base_dir, status)
        
        return {
            "added_count": len(new_entries),
            "tokens_added": total_tokens,
            "shards_created": 1,
            "shard_path": str(output_path),
            "message": f"✅ Added {len(new_entries)} entries (~{total_tokens} tokens) to {output_path.name}"
        }
    except Exception as e:
        return {
            "added_count": 0,
            "tokens_added": 0,
            "shards_created": 0,
            "message": f"❌ Error creating parquet: {e}"
        }

def main():
    parser = argparse.ArgumentParser(
        description="Add collaborative journal entries to training dataset"
    )
    parser.add_argument(
        "--source", "-s",
        type=str,
        help="Only add entries from this source"
    )
    parser.add_argument(
        "--min-entries",
        type=int,
        default=0,
        help="Minimum number of new entries required (default: 0)"
    )
    parser.add_argument(
        "--min-tokens",
        type=int,
        default=0,
        help="Minimum number of new tokens required (default: 0)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be added without actually adding"
    )
    
    args = parser.parse_args()
    
    # Initialize journal manager
    journal_manager = JournalManager()
    
    # Get metrics
    metrics = journal_manager.get_metrics()
    print(f"📊 Journal Metrics:")
    print(f"   Total entries: {metrics['total_entries']}")
    print(f"   Total tokens: ~{metrics['total_tokens']}")
    print(f"   Sources: {', '.join(metrics['entries_by_source'].keys())}")
    print()
    
    # Add to training
    result = add_journals_to_training(
        journal_manager,
        source=args.source,
        min_entries=args.min_entries,
        min_tokens=args.min_tokens,
        dry_run=args.dry_run
    )
    
    print(result["message"])
    if result["added_count"] > 0:
        print(f"   Entries: {result['added_count']}")
        print(f"   Tokens: ~{result['tokens_added']}")
        if "shard_path" in result:
            print(f"   Shard: {result['shard_path']}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Journal Management Utilities

Handles collaborative journal entries, shared dictionary, and pattern logging.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Literal
from dataclasses import dataclass, asdict
from collections import defaultdict

# Entry types
EntryType = Literal["model", "human"]

@dataclass
class JournalEntry:
    """A single journal entry."""
    timestamp: str
    source: str
    entry_type: EntryType
    content: str
    context: Optional[Dict[str, Any]] = None
    patterns_noted: Optional[List[str]] = None
    brb_used: bool = False
    entry_id: Optional[str] = None
    
    def __post_init__(self):
        if self.entry_id is None:
            # Generate entry ID from timestamp and source
            self.entry_id = f"{self.source}_{self.timestamp.replace(':', '').replace('-', '')}"
        if self.context is None:
            self.context = {}
        if self.patterns_noted is None:
            self.patterns_noted = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> JournalEntry:
        """Create from dictionary.
        
        Handles migration from old format (with 'role') to new format (with 'entry_type').
        """
        # Migrate old format: 'role' -> 'entry_type'
        if 'role' in data and 'entry_type' not in data:
            data = data.copy()  # Don't modify original
            data['entry_type'] = data.pop('role')
        
        # Remove any unexpected keys that might cause issues
        expected_keys = {'timestamp', 'source', 'entry_type', 'content', 'context', 
                        'patterns_noted', 'brb_used', 'entry_id'}
        filtered_data = {k: v for k, v in data.items() if k in expected_keys}
        
        return cls(**filtered_data)


class JournalManager:
    """Manages collaborative journal entries."""
    
    def __init__(self, base_dir: Optional[Path] = None):
        """Initialize journal manager.
        
        Args:
            base_dir: Base directory for journals. Defaults to {base_dir}/collaborative_journals/
                     where base_dir comes from get_base_dir() (standardized location).
        """
        if base_dir is None:
            # Use standardized location via get_base_dir()
            from nanochat.common import get_base_dir
            base_dir = Path(get_base_dir()) / "collaborative_journals"
        self.base_dir = Path(base_dir)
        self.books_dir = self.base_dir / "books"
        self.shared_dir = self.base_dir / "shared"
        
        # Ensure directories exist
        self.books_dir.mkdir(parents=True, exist_ok=True)
        self.shared_dir.mkdir(parents=True, exist_ok=True)
        
        # Compatibility: Track old location for reading during transition
        script_dir = Path(__file__).parent.parent
        self._old_base_dir = script_dir / "collaborative_journals"
    
    def get_source_dir(self, source: str) -> Path:
        """Get directory for a specific source/book.
        
        Returns new location (for writing). Use _find_source_dir() for reading (checks both locations).
        """
        return self.books_dir / source
    
    def _find_source_dir(self, source: str) -> tuple[Path, bool]:
        """Find source directory, checking both new and old locations.
        
        Returns: (source_dir_path, is_old_location)
        - Checks new location first
        - Falls back to old location if new doesn't exist
        - Returns True if using old location (for compatibility logging)
        """
        new_dir = self.books_dir / source
        if new_dir.exists():
            return (new_dir, False)
        
        # Compatibility: Check old location during transition
        old_dir = self._old_base_dir / "books" / source
        if old_dir.exists():
            return (old_dir, True)
        
        # Neither exists, return new location (will be created)
        return (new_dir, False)
    
    def add_entry(
        self,
        source: str,
        entry_type: EntryType,
        content: str,
        context: Optional[Dict[str, Any]] = None,
        patterns_noted: Optional[List[str]] = None,
        brb_used: bool = False
    ) -> JournalEntry:
        """Add a journal entry.
        
        Args:
            source: Source identifier (e.g., "hegel_lectures", "plato_republic")
            entry_type: "model" or "human"
            content: Entry content
            context: Optional context (page_range, topics, related_entries, etc.)
            patterns_noted: List of patterns observed
            brb_used: Whether BRB was used in this entry
            
        Returns:
            Created JournalEntry
        """
        timestamp = datetime.now().isoformat()
        entry = JournalEntry(
            timestamp=timestamp,
            source=source,
            entry_type=entry_type,
            content=content,
            context=context or {},
            patterns_noted=patterns_noted or [],
            brb_used=brb_used
        )
        
        # Ensure source directory exists
        source_dir = self.get_source_dir(source)
        source_dir.mkdir(parents=True, exist_ok=True)
        
        # Write to appropriate file
        filename = f"{entry_type}_entries.jsonl"
        filepath = source_dir / filename
        
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")
        
        # Also write to conversation log
        conv_log_path = source_dir / "conversation_log.jsonl"
        with open(conv_log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")
        
        return entry
    
    def get_entries(
        self,
        source: Optional[str] = None,
        entry_type: Optional[EntryType] = None,
        limit: Optional[int] = None
    ) -> List[JournalEntry]:
        """Get journal entries.
        
        Compatibility: Reads from both new and old locations during transition.
        Merges entries and deduplicates by entry_id.
        
        Args:
            source: Filter by source (None = all sources)
            entry_type: Filter by entry type (None = all types)
            limit: Maximum number of entries to return
            
        Returns:
            List of JournalEntry objects
        """
        entries = []
        seen_entry_ids = set()  # For deduplication
        
        def read_entries_from_file(file_path: Path):
            """Helper to read entries from a file, deduplicating."""
            if not file_path.exists():
                return
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            data = json.loads(line)
                            entry = JournalEntry.from_dict(data)
                            if entry.entry_id not in seen_entry_ids:
                                entries.append(entry)
                                seen_entry_ids.add(entry.entry_id)
                        except (json.JSONDecodeError, KeyError) as e:
                            # Skip malformed entries, but log for debugging
                            import logging
                            logging.warning(f"Skipping malformed journal entry in {file_path}: {e}")
                            continue
        
        if source:
            # Get entries from specific source - check both locations
            source_dir, is_old = self._find_source_dir(source)
            conv_log_path = source_dir / "conversation_log.jsonl"
            read_entries_from_file(conv_log_path)
            
            # Compatibility: Also check other location
            if is_old:
                # Already read from old, also check new
                new_dir = self.books_dir / source
                new_conv_log = new_dir / "conversation_log.jsonl"
                read_entries_from_file(new_conv_log)
            else:
                # Already read from new, also check old
                old_dir = self._old_base_dir / "books" / source
                old_conv_log = old_dir / "conversation_log.jsonl"
                read_entries_from_file(old_conv_log)
        else:
            # Get entries from all sources - check both locations
            sources_found = set()
            
            # Check new location
            if self.books_dir.exists():
                for source_dir in self.books_dir.iterdir():
                    if source_dir.is_dir():
                        sources_found.add(source_dir.name)
            
            # Compatibility: Also check old location
            old_books_dir = self._old_base_dir / "books"
            if old_books_dir.exists():
                for source_dir in old_books_dir.iterdir():
                    if source_dir.is_dir():
                        sources_found.add(source_dir.name)
            
            # Read from all found sources (both locations)
            for source_name in sources_found:
                # Check new location
                new_conv_log = self.books_dir / source_name / "conversation_log.jsonl"
                read_entries_from_file(new_conv_log)
                
                # Also check old location
                old_conv_log = old_books_dir / source_name / "conversation_log.jsonl"
                read_entries_from_file(old_conv_log)
        
        # Filter by entry_type if specified
        if entry_type:
            entries = [e for e in entries if e.entry_type == entry_type]
        
        # Sort by timestamp (newest first)
        entries.sort(key=lambda e: e.timestamp, reverse=True)
        
        # Apply limit
        if limit:
            entries = entries[:limit]
        
        return entries
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get journal metrics.
        
        Returns:
            Dictionary with metrics: total_entries, total_tokens (estimate),
            sources_completed, last_updated, entries_by_source, entries_by_type
        """
        entries = self.get_entries()
        
        # Count entries by source
        entries_by_source = defaultdict(int)
        entries_by_type = defaultdict(int)
        
        for entry in entries:
            entries_by_source[entry.source] += 1
            entries_by_type[entry.entry_type] += 1
        
        # Estimate tokens (rough: ~4 chars per token)
        total_chars = sum(len(e.content) for e in entries)
        total_tokens = total_chars // 4
        
        # Get last updated timestamp
        last_updated = None
        if entries:
            last_updated = max(e.timestamp for e in entries)
        
        # Determine completed sources (sources with >= 10 entries as a heuristic)
        sources_completed = [
            source for source, count in entries_by_source.items()
            if count >= 10
        ]
        
        return {
            "total_entries": len(entries),
            "total_tokens": total_tokens,
            "sources_completed": sources_completed,
            "last_updated": last_updated,
            "entries_by_source": dict(entries_by_source),
            "entries_by_type": dict(entries_by_type)
        }
    
    def list_sources(self) -> List[str]:
        """List all available sources.
        
        Compatibility: Checks both new and old locations.
        """
        sources = set()
        
        # Check new location
        if self.books_dir.exists():
            for source_dir in self.books_dir.iterdir():
                if source_dir.is_dir():
                    sources.add(source_dir.name)
        
        # Compatibility: Also check old location
        old_books_dir = self._old_base_dir / "books"
        if old_books_dir.exists():
            for source_dir in old_books_dir.iterdir():
                if source_dir.is_dir():
                    sources.add(source_dir.name)
        
        return sorted(sources)


class SharedDictionary:
    """Manages the shared dictionary for collaborative knowledge building."""
    
    def __init__(self, base_dir: Optional[Path] = None):
        """Initialize shared dictionary.
        
        Args:
            base_dir: Base directory. Defaults to {base_dir}/collaborative_journals/shared/
                     where base_dir comes from get_base_dir() (standardized location).
        """
        if base_dir is None:
            from nanochat.common import get_base_dir
            base_dir = Path(get_base_dir()) / "collaborative_journals" / "shared"
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.dict_file = self.base_dir / "dictionary.jsonl"
        
        # Compatibility: Track old location for reading during transition
        script_dir = Path(__file__).parent.parent
        self._old_base_dir = script_dir / "collaborative_journals" / "shared"
    
    def add_term(
        self,
        term: str,
        definition: str,
        contributor: str,
        context: Optional[str] = None,
        related_terms: Optional[List[str]] = None,
        examples: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Add or update a dictionary term.
        
        Args:
            term: The term/concept
            definition: Definition or interpretation
            contributor: "model" or "human"
            context: Where this term was encountered
            related_terms: Related terms/concepts
            examples: Example usages or observations
            
        Returns:
            Dictionary entry
        """
        timestamp = datetime.now().isoformat()
        entry = {
            "timestamp": timestamp,
            "term": term,
            "definition": definition,
            "contributor": contributor,
            "context": context,
            "related_terms": related_terms or [],
            "examples": examples or [],
            "evolutions": []  # Track how definition evolves
        }
        
        # Check if term already exists
        existing = self.get_term(term)
        if existing:
            # Add evolution entry
            entry["evolutions"] = existing.get("evolutions", [])
            entry["evolutions"].append({
                "timestamp": existing["timestamp"],
                "definition": existing["definition"],
                "contributor": existing["contributor"]
            })
        
        # Write to dictionary file
        with open(self.dict_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        
        return entry
    
    def get_term(self, term: str) -> Optional[Dict[str, Any]]:
        """Get the latest definition for a term.
        
        Compatibility: Checks both new and old locations.
        """
        latest = None
        
        # Check new location first
        if self.dict_file.exists():
            with open(self.dict_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        if data["term"].lower() == term.lower():
                            if latest is None or data["timestamp"] > latest["timestamp"]:
                                latest = data
        
        # Compatibility: Also check old location
        old_dict_file = self._old_base_dir / "dictionary.jsonl"
        if old_dict_file.exists():
            with open(old_dict_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        if data["term"].lower() == term.lower():
                            if latest is None or data["timestamp"] > latest["timestamp"]:
                                latest = data
        
        return latest
    
    def search_terms(self, query: str) -> List[Dict[str, Any]]:
        """Search for terms matching query (case-insensitive substring match).
        
        Compatibility: Checks both new and old locations, deduplicates.
        """
        matches = []
        seen_terms = set()  # For deduplication (by term + timestamp)
        query_lower = query.lower()
        
        def search_in_file(file_path: Path):
            """Helper to search in a file."""
            if not file_path.exists():
                return
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            data = json.loads(line)
                            if (query_lower in data["term"].lower() or 
                                query_lower in data["definition"].lower()):
                                # Deduplicate by term+timestamp
                                term_key = (data["term"].lower(), data["timestamp"])
                                if term_key not in seen_terms:
                                    matches.append(data)
                                    seen_terms.add(term_key)
                        except (json.JSONDecodeError, KeyError):
                            continue
        
        # Check new location
        search_in_file(self.dict_file)
        
        # Compatibility: Also check old location
        old_dict_file = self._old_base_dir / "dictionary.jsonl"
        search_in_file(old_dict_file)
        
        # Sort by timestamp (newest first)
        matches.sort(key=lambda x: x["timestamp"], reverse=True)
        return matches
    
    def link_terms(self, term1: str, term2: str, relationship: str = "related"):
        """Link two terms together."""
        # Get both terms
        t1 = self.get_term(term1)
        t2 = self.get_term(term2)
        
        if not t1 or not t2:
            return
        
        # Add to related_terms if not already present
        if term2 not in t1.get("related_terms", []):
            t1["related_terms"].append(term2)
        if term1 not in t2.get("related_terms", []):
            t2["related_terms"].append(term1)
        
        # Note: This is a simplified implementation. A full implementation
        # would need to update the JSONL file, which is more complex.
        # For now, this serves as a conceptual placeholder.
    
    def list_all_terms(self) -> List[str]:
        """List all terms in the dictionary.
        
        Compatibility: Checks both new and old locations.
        """
        terms = set()
        
        # Check new location
        if self.dict_file.exists():
            with open(self.dict_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            data = json.loads(line)
                            terms.add(data["term"])
                        except (json.JSONDecodeError, KeyError):
                            continue
        
        # Compatibility: Also check old location
        old_dict_file = self._old_base_dir / "dictionary.jsonl"
        if old_dict_file.exists():
            with open(old_dict_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            data = json.loads(line)
                            terms.add(data["term"])
                        except (json.JSONDecodeError, KeyError):
                            continue
        
        return sorted(terms)


def log_pattern_observation(
    pattern: str,
    description: str,
    source: Optional[str] = None,
    contributor: str = "human",
    base_dir: Optional[Path] = None
):
    """Log a pattern observation to shared/pattern_observations.jsonl.
    
    Uses standardized location via get_base_dir().
    """
    if base_dir is None:
        from nanochat.common import get_base_dir
        base_dir = Path(get_base_dir()) / "collaborative_journals" / "shared"
    base_dir = Path(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)
    
    pattern_file = base_dir / "pattern_observations.jsonl"
    
    entry = {
        "timestamp": datetime.now().isoformat(),
        "pattern": pattern,
        "description": description,
        "source": source,
        "contributor": contributor
    }
    
    with open(pattern_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

# Data Consolidation Migration Plan

**Date:** 2025-12-22  
**Goal:** Consolidate all data into a single location (`{base_dir}/collaborative_journals/`)  
**Status:** Planning - DO NOT EXECUTE until reviewed and approved  
**Risk Level:** HIGH - Involves moving existing data

---

## Current State

### Data Locations (Split)

**Location 1: Project Root**
```
$NANOCHAT_ROOT/collaborative_journals/
├── shared/
│   ├── memory_constellation.json ✅ (ACTIVE - has data)
│   └── dictionary.jsonl ✅
└── books/
    ├── exploration_chat/ ✅ (ACTIVE - has entries)
    ├── test_source/ ✅
    └── training_selfplay/ ✅
```

**Location 2: Cache Directory**
```
$NANOCHAT_ROOT/.cache-nanochat/
├── collaborative_journals/
│   ├── shared/
│   │   ├── memory_constellation.json ⚠️ (DUPLICATE - may have different data)
│   │   └── memory_constellation_backups/ ✅
│   └── books/ (may be empty or have duplicates)
├── logs/
├── training_state/
├── benchmark_results/
└── ... (other cache data)
```

### Code References

**Uses Project Root (needs updating):**
- `nanochat/journal_manager.py` - `JournalManager.__init__()` defaults to project root
- `nanochat/journal_manager.py` - `SharedDictionary.__init__()` defaults to project root
- `nanochat/journal_manager.py` - `log_pattern_observation()` defaults to project root

**Uses Cache Directory (correct):**
- `nanochat/common.py` - `get_memory_constellation_path()` uses `get_base_dir()`
- `scripts/exploration_server.py` - Uses `get_memory_constellation_path()`
- `scripts/base_train.py` - Uses `get_memory_constellation_path()`

---

## Target State

### Single Location

**All data in:**
```
{base_dir}/collaborative_journals/  (where base_dir = .cache-nanochat/ by default)
├── shared/
│   ├── memory_constellation.json ✅ (merged from both locations)
│   ├── memory_constellation_backups/ ✅
│   ├── dictionary.jsonl ✅
│   ├── training_self_play_traces.jsonl ✅
│   ├── self_play_traces.jsonl ✅
│   └── pattern_observations.jsonl ✅
└── books/
    ├── exploration_chat/ ✅
    ├── test_source/ ✅
    └── training_selfplay/ ✅
```

**All other data stays in:**
```
{base_dir}/
├── logs/
├── training_state/
├── benchmark_results/
├── chat_eval_results/
├── uploads/
└── ... (other cache data)
```

---

## Migration Strategy

### Phase 1: Audit & Backup (SAFETY FIRST)

**Before touching anything:**

1. **Create full backup:**
   ```bash
   # Backup both locations
   cp -r collaborative_journals/ collaborative_journals_BACKUP_$(date +%Y%m%d_%H%M%S)/
   cp -r .cache-nanochat/collaborative_journals/ .cache-nanochat/collaborative_journals_BACKUP_$(date +%Y%m%d_%H%M%S)/
   ```

2. **Document current state:**
   - Count files in each location
   - Check file sizes
   - List all unique files
   - Identify duplicates

3. **Verify backups:**
   - Confirm backups created
   - Test that backups are readable
   - Document backup locations

### Phase 2: Merge Memory Constellation (CRITICAL)

**Memory constellation exists in BOTH locations - must merge carefully:**

1. **Load both files:**
   ```python
   # Load project root version
   with open('collaborative_journals/shared/memory_constellation.json') as f:
       root_data = json.load(f)
   
   # Load cache version
   with open('.cache-nanochat/collaborative_journals/shared/memory_constellation.json') as f:
       cache_data = json.load(f)
   ```

2. **Merge by node ID:**
   ```python
   # Merge nodes (keep most recent if duplicate ID)
   merged_nodes = {}
   for node in root_data.get("nodes", []):
       merged_nodes[node["id"]] = node
   for node in cache_data.get("nodes", []):
       # Keep cache version if newer, or if root doesn't have it
       if node["id"] not in merged_nodes or node.get("timestamp", "") > merged_nodes[node["id"]].get("timestamp", ""):
           merged_nodes[node["id"]] = node
   
   # Merge connections (deduplicate)
   merged_connections = []
   seen_connections = set()
   for conn in root_data.get("connections", []) + cache_data.get("connections", []):
       conn_key = (conn.get("from"), conn.get("to"))
       if conn_key not in seen_connections:
           merged_connections.append(conn)
           seen_connections.add(conn_key)
   ```

3. **Save merged result:**
   ```python
   merged_data = {
       "nodes": list(merged_nodes.values()),
       "connections": merged_connections,
       "lastUpdated": datetime.now().isoformat()
   }
   # Save to target location
   target_path = Path(get_base_dir()) / "collaborative_journals" / "shared" / "memory_constellation.json"
   with open(target_path, 'w') as f:
       json.dump(merged_data, f, indent=2)
   ```

4. **Verify merge:**
   - Count nodes before and after
   - Verify no data loss
   - Check that all unique nodes preserved

### Phase 3: Migrate Journal Entries

**Journal entries are in project root - move to cache:**

1. **For each source directory:**
   ```bash
   # Move books directories
   mv collaborative_journals/books/* .cache-nanochat/collaborative_journals/books/
   ```

2. **Merge if duplicates exist:**
   - Check if same source exists in both locations
   - If yes, merge JSONL files (append, deduplicate by entry_id)
   - If no, just move

3. **Verify migration:**
   - Count entries before and after
   - Verify all files moved
   - Test that entries are readable

### Phase 4: Migrate Shared Files

**Move shared files (dictionary, pattern observations):**

1. **Dictionary:**
   ```bash
   # If exists in project root, move to cache
   if [ -f collaborative_journals/shared/dictionary.jsonl ]; then
       # Append to cache version if exists, otherwise move
       if [ -f .cache-nanochat/collaborative_journals/shared/dictionary.jsonl ]; then
           cat collaborative_journals/shared/dictionary.jsonl >> .cache-nanochat/collaborative_journals/shared/dictionary.jsonl
       else
           mv collaborative_journals/shared/dictionary.jsonl .cache-nanochat/collaborative_journals/shared/
       fi
   fi
   ```

2. **Pattern observations:**
   - Same approach - append if exists, move if not

### Phase 5: Update Code References

**Update all code to use `get_base_dir()`:**

1. **Update `JournalManager`:**
   ```python
   def __init__(self, base_dir: Optional[Path] = None):
       if base_dir is None:
           from nanochat.common import get_base_dir
           base_dir = Path(get_base_dir()) / "collaborative_journals"
       self.base_dir = Path(base_dir)
   ```

2. **Update `SharedDictionary`:**
   ```python
   def __init__(self, base_dir: Optional[Path] = None):
       if base_dir is None:
           from nanochat.common import get_base_dir
           base_dir = Path(get_base_dir()) / "collaborative_journals" / "shared"
       self.base_dir = Path(base_dir)
   ```

3. **Update `log_pattern_observation`:**
   ```python
   if base_dir is None:
       from nanochat.common import get_base_dir
       base_dir = Path(get_base_dir()) / "collaborative_journals" / "shared"
   ```

4. **Test all code:**
   - Verify JournalManager works
   - Verify SharedDictionary works
   - Verify pattern logging works
   - Verify exploration server can read/write

### Phase 6: Cleanup (CAREFUL!)

**Only after everything is verified:**

1. **Rename old location (don't delete!):**
   ```bash
   mv collaborative_journals/ collaborative_journals_MIGRATED_$(date +%Y%m%d_%H%M%S)/
   ```

2. **Verify nothing breaks:**
   - Test exploration server
   - Test journal creation
   - Test memory constellation access
   - Test training self-play

3. **Keep backups for at least 30 days:**
   - Don't delete backups immediately
   - Verify everything works for a while
   - Then archive backups

---

## Migration Script

**Create a safe migration script:**

```python
#!/usr/bin/env python3
"""
Data Consolidation Migration Script

CAREFULLY migrates data from project root to cache directory.
DO NOT RUN without reviewing and backing up first!
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from nanochat.common import get_base_dir

def create_backup(source: Path, backup_name: str) -> Path:
    """Create a timestamped backup."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = source.parent / f"{backup_name}_BACKUP_{timestamp}"
    shutil.copytree(source, backup_path)
    print(f"✅ Backup created: {backup_path}")
    return backup_path

def merge_memory_constellation(root_file: Path, cache_file: Path, target_file: Path):
    """Merge memory constellation files."""
    # Load both
    with open(root_file, 'r') as f:
        root_data = json.load(f)
    with open(cache_file, 'r') as f:
        cache_data = json.load(f)
    
    # Merge nodes by ID
    merged_nodes = {}
    for node in root_data.get("nodes", []):
        merged_nodes[node["id"]] = node
    for node in cache_data.get("nodes", []):
        if node["id"] not in merged_nodes or node.get("timestamp", "") > merged_nodes[node["id"]].get("timestamp", ""):
            merged_nodes[node["id"]] = node
    
    # Merge connections
    merged_connections = []
    seen = set()
    for conn in root_data.get("connections", []) + cache_data.get("connections", []):
        conn_key = (conn.get("from"), conn.get("to"))
        if conn_key not in seen:
            merged_connections.append(conn)
            seen.add(conn_key)
    
    # Save merged
    merged_data = {
        "nodes": list(merged_nodes.values()),
        "connections": merged_connections,
        "lastUpdated": datetime.now().isoformat()
    }
    target_file.parent.mkdir(parents=True, exist_ok=True)
    with open(target_file, 'w') as f:
        json.dump(merged_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Merged memory constellation: {len(merged_nodes)} nodes, {len(merged_connections)} connections")

def merge_jsonl_files(source_file: Path, target_file: Path):
    """Append source JSONL to target JSONL."""
    if not source_file.exists():
        return
    
    if target_file.exists():
        # Append
        with open(source_file, 'r') as src, open(target_file, 'a') as tgt:
            for line in src:
                tgt.write(line)
        print(f"✅ Appended {source_file.name} to {target_file}")
    else:
        # Move
        target_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source_file), str(target_file))
        print(f"✅ Moved {source_file.name} to {target_file}")

def main():
    """Main migration function."""
    project_root = Path(__file__).parent.parent
    root_journals = project_root / "collaborative_journals"
    cache_dir = Path(get_base_dir())
    cache_journals = cache_dir / "collaborative_journals"
    
    print("=" * 60)
    print("DATA CONSOLIDATION MIGRATION")
    print("=" * 60)
    print(f"Project root: {project_root}")
    print(f"Cache dir: {cache_dir}")
    print()
    
    # Step 1: Create backups
    print("Step 1: Creating backups...")
    if root_journals.exists():
        create_backup(root_journals, "collaborative_journals")
    if cache_journals.exists():
        create_backup(cache_journals, "cache_collaborative_journals")
    print()
    
    # Step 2: Merge memory constellation
    print("Step 2: Merging memory constellation...")
    root_memory = root_journals / "shared" / "memory_constellation.json"
    cache_memory = cache_journals / "shared" / "memory_constellation.json"
    target_memory = cache_journals / "shared" / "memory_constellation.json"
    
    if root_memory.exists() and cache_memory.exists():
        merge_memory_constellation(root_memory, cache_memory, target_memory)
    elif root_memory.exists():
        target_memory.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(root_memory), str(target_memory))
        print(f"✅ Moved memory constellation to {target_memory}")
    print()
    
    # Step 3: Migrate books
    print("Step 3: Migrating journal entries...")
    root_books = root_journals / "books"
    cache_books = cache_journals / "books"
    cache_books.mkdir(parents=True, exist_ok=True)
    
    if root_books.exists():
        for source_dir in root_books.iterdir():
            if source_dir.is_dir():
                cache_source = cache_books / source_dir.name
                if cache_source.exists():
                    # Merge JSONL files
                    for jsonl_file in source_dir.glob("*.jsonl"):
                        cache_jsonl = cache_source / jsonl_file.name
                        merge_jsonl_files(jsonl_file, cache_jsonl)
                else:
                    # Move entire directory
                    shutil.move(str(source_dir), str(cache_source))
                    print(f"✅ Moved {source_dir.name} to cache")
    print()
    
    # Step 4: Migrate shared files
    print("Step 4: Migrating shared files...")
    root_shared = root_journals / "shared"
    cache_shared = cache_journals / "shared"
    cache_shared.mkdir(parents=True, exist_ok=True)
    
    if root_shared.exists():
        for shared_file in root_shared.glob("*.jsonl"):
            if shared_file.name != "memory_constellation.json":  # Already handled
                cache_file = cache_shared / shared_file.name
                merge_jsonl_files(shared_file, cache_file)
    print()
    
    print("=" * 60)
    print("MIGRATION COMPLETE")
    print("=" * 60)
    print("Next steps:")
    print("1. Verify all data migrated correctly")
    print("2. Test exploration server")
    print("3. Test journal creation")
    print("4. Test memory constellation access")
    print("5. Update code references (Phase 5)")
    print("6. After verification, rename old location (don't delete!)")

if __name__ == "__main__":
    main()
```

---

## Verification Checklist

**Before considering migration complete:**

- [ ] All backups created and verified
- [ ] Memory constellation merged (check node count)
- [ ] All journal entries migrated (check entry count)
- [ ] All shared files migrated
- [ ] Code updated to use `get_base_dir()`
- [ ] Exploration server starts without errors
- [ ] Can create new journal entries
- [ ] Can read existing journal entries
- [ ] Memory constellation loads correctly
- [ ] Can add new memories
- [ ] Can fetch memories with `[memory:get:ID]`
- [ ] Training can access self-play traces
- [ ] No data loss (compare counts before/after)
- [ ] Old location renamed (not deleted)
- [ ] Backups preserved for 30+ days

---

## Rollback Plan

**If something goes wrong:**

1. **Stop all processes** (exploration server, training)
2. **Restore from backup:**
   ```bash
   # Restore project root
   rm -rf collaborative_journals/
   cp -r collaborative_journals_BACKUP_YYYYMMDD_HHMMSS/ collaborative_journals/
   
   # Restore cache
   rm -rf .cache-nanochat/collaborative_journals/
   cp -r cache_collaborative_journals_BACKUP_YYYYMMDD_HHMMSS/ .cache-nanochat/collaborative_journals/
   ```
3. **Revert code changes** (git checkout if using version control)
4. **Verify everything works**
5. **Document what went wrong**

---

## Risks & Mitigations

### Risk 1: Data Loss During Merge
**Mitigation:**
- Create backups first
- Verify merge logic carefully
- Test on copies before real migration
- Keep backups for 30+ days

### Risk 2: Code Breaks After Update
**Mitigation:**
- Update code incrementally
- Test each component after update
- Keep old code as backup
- Can revert code changes independently

### Risk 3: Duplicate Data
**Mitigation:**
- Merge logic handles duplicates
- Verify no data loss
- Check counts before/after

### Risk 4: Path Issues
**Mitigation:**
- Use `Path` objects consistently
- Test path resolution
- Verify `get_base_dir()` works correctly

---

## Execution Order

**DO NOT EXECUTE until:**
1. ✅ Plan reviewed and approved
2. ✅ Backups created and verified
3. ✅ Migration script tested on copies
4. ✅ Rollback plan understood
5. ✅ Verification checklist ready

**Then execute in order:**
1. Phase 1: Audit & Backup
2. Phase 2: Merge Memory Constellation
3. Phase 3: Migrate Journal Entries
4. Phase 4: Migrate Shared Files
5. Phase 5: Update Code References
6. Phase 6: Cleanup (after verification)

---

## Post-Migration

**After successful migration:**

1. **Update documentation:**
   - Update `DEVELOPMENT_GUIDELINES.md` with new structure
   - Document that all data is now in `{base_dir}/collaborative_journals/`
   - Remove references to split locations

2. **Monitor for issues:**
   - Watch for any path errors
   - Verify data is being saved correctly
   - Check that nothing is writing to old location

3. **Archive old location:**
   - After 30 days of successful operation
   - Rename to archive (don't delete)
   - Keep as reference

---

**Remember: This is a HIGH-RISK operation. Take it slow, verify everything, and keep backups. The collaborative knowledge system depends on this data - losing it breaks everything.**


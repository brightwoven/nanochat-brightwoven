# Data Persistence and Saving Guidelines

**Date:** 2025-12-22  
**Purpose:** Reference document for all future development - ensuring data is properly saved and never lost  
**Status:** Living document - update as patterns emerge

---

## Philosophy: Why Persistence Matters

### Core Principle
**"I'd rather have more data than lose data"** - Everything valuable must be saved to persistent locations on the hard drive.

### The Memory Constellation as Collaborative Knowledge

The memory constellation is not just storage - it's the foundation of a **collaborative knowledge system**:

1. **Built Together:** Model and human create explicit memories together
2. **Reflects Internal Organization:** The model discovered it reflects hierarchical structure (function words at lower layers, semantic concepts at higher layers)
3. **Explicit vs Implicit Knowledge:**
   - **Explicit memories** (constellation): Always accessible, can be referenced on demand
   - **Implicit knowledge** (latent features): Only activates when features fire
4. **Context Building:** Memories are built incrementally over multiple conversations
5. **On-Demand Access:** Model uses `[memory:get:ID]` to fetch specific memories when needed

**If memories are lost, the entire collaborative system breaks down.**

---

## What Must Be Saved (Never to `/tmp`)

### Critical Data (Always Persistent)

1. **Memory Constellation**
   - **Why:** Foundation of collaborative knowledge system
   - **Location:** `{base_dir}/collaborative_journals/shared/memory_constellation.json`
   - **Backups:** Automatic in `memory_constellation_backups/`
   - **Pattern:** MERGE, never overwrite

2. **Self-Play Traces**
   - **Why:** Training data showing model's reflections and learning process
   - **Location:** `{base_dir}/collaborative_journals/shared/training_self_play_traces.jsonl`
   - **Pattern:** APPEND, never overwrite

3. **Journal Entries**
   - **Why:** Model's self-reflections and observations
   - **Location:** `collaborative_journals/books/{source}/`
   - **Pattern:** APPEND, never overwrite

4. **Conversations**
   - **Why:** Full history of interactions
   - **Location:** `collaborative_journals/books/exploration_chat/`
   - **Pattern:** APPEND, never overwrite

5. **Training State**
   - **Why:** Current training progress, loss history, step count
   - **Location:** `{base_dir}/logs/nanochat_training_state.json`
   - **Pattern:** UPDATE (merge with existing state)

6. **Training Logs**
   - **Why:** Complete training history
   - **Location:** `{base_dir}/logs/base_training.log` or timestamped versions
   - **Pattern:** APPEND or timestamped files

7. **Benchmark Results**
   - **Why:** Model performance tracking over time
   - **Location:** `{base_dir}/benchmark_results/` or `{base_dir}/chat_eval_results/`
   - **Pattern:** Timestamped files, never overwrite

8. **Uploaded Files**
   - **Why:** User-provided content (documents, images, etc.)
   - **Location:** `{base_dir}/uploads/{date}/`
   - **Pattern:** Organize by date, never delete without user action

---

## Patterns to Follow

### 1. Merge, Don't Overwrite

**For structured data (JSON, dictionaries):**

```python
# ✅ CORRECT: Load existing, merge, save
existing_data = load_existing_data()
new_data = incoming_data
merged_data = merge(existing_data, new_data)  # Merge by ID/key
save(merged_data)

# ❌ WRONG: Direct overwrite
save(incoming_data)  # Loses existing data!
```

**Example: Memory Constellation**
- Load existing constellation
- Merge new nodes by ID (update existing, add new)
- Merge connections
- Save merged result

### 2. Append, Don't Overwrite

**For sequential data (logs, traces, journal entries):**

```python
# ✅ CORRECT: Append to existing
with open(file_path, 'a', encoding='utf-8') as f:  # 'a' = append
    f.write(new_entry + '\n')

# ❌ WRONG: Overwrite mode
with open(file_path, 'w', encoding='utf-8') as f:  # 'w' = overwrite
    f.write(new_entry + '\n')  # Loses all previous entries!
```

**Example: Self-Play Traces**
- Always append new traces
- Never truncate or overwrite
- Each trace is a historical record

### 3. Use Persistent Paths

**Always use helper functions for paths:**

```python
# ✅ CORRECT: Use persistent path helpers
from nanochat.common import get_memory_constellation_path, get_base_dir
memory_file = get_memory_constellation_path()  # Returns persistent path

# ❌ WRONG: Hardcoded /tmp paths
memory_file = "/tmp/memory_constellation.json"  # Lost on reboot!
```

**Available Helpers:**
- `get_base_dir()` - Base directory for all persistent data
- `get_memory_constellation_path()` - Memory constellation file
- `get_training_log_path()` - Training log file
- `get_training_state_path()` - Training state file

### 4. Create Directories Automatically

```python
# ✅ CORRECT: Create directory if needed
from pathlib import Path
output_dir = Path(get_base_dir()) / "collaborative_journals" / "shared"
output_dir.mkdir(parents=True, exist_ok=True)  # Creates if missing

# ❌ WRONG: Assume directory exists
output_file = output_dir / "file.json"  # May fail if directory missing
```

### 5. Use Timestamps for Unique Files

**For files that shouldn't overwrite:**

```python
# ✅ CORRECT: Timestamped files
from datetime import datetime
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = f"training_{timestamp}.log"  # Unique each run

# ❌ WRONG: Fixed filename
log_file = "training.log"  # Overwrites previous run
```

---

## Things to Avoid

### ❌ Never Use `/tmp` for Important Data

**Why:** `/tmp` is cleared on reboot - all data is lost.

```python
# ❌ WRONG: Using /tmp
file_path = "/tmp/memory_constellation.json"  # Lost on reboot!

# ✅ CORRECT: Use persistent location
file_path = get_memory_constellation_path()  # Persistent
```

**Exception:** Only use `/tmp` for truly temporary files that:
- Are created and deleted in the same session
- Are not needed after the process ends
- Can be safely lost

### ❌ Never Overwrite Without Merging

**Why:** Overwriting loses existing data, breaking the collaborative system.

```python
# ❌ WRONG: Direct overwrite
with open(file_path, 'w') as f:
    json.dump(new_data, f)  # Loses existing data!

# ✅ CORRECT: Load, merge, save
existing = load_data(file_path)
merged = merge_data(existing, new_data)
with open(file_path, 'w') as f:
    json.dump(merged, f)
```

### ❌ Never Assume Data Exists

**Why:** First run, file corruption, or migration scenarios.

```python
# ❌ WRONG: Assume file exists
data = json.load(open(file_path))  # May fail if file missing

# ✅ CORRECT: Check existence, provide defaults
if os.path.exists(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f)
else:
    data = default_data()  # Initialize with defaults
```

### ❌ Never Delete Without User Action

**Why:** User data is valuable - only delete when explicitly requested.

```python
# ❌ WRONG: Auto-delete old files
if file_age > 30_days:
    os.remove(file)  # User didn't ask for this!

# ✅ CORRECT: Let user decide
# Or: Move to archive, don't delete
archive_dir = base_dir / "archive"
shutil.move(file, archive_dir / file.name)
```

---

## Standard Locations

All persistent data should be saved under:

```
{base_dir}/  (default: .cache-nanochat/ in project root)
├── collaborative_journals/
│   ├── shared/
│   │   ├── memory_constellation.json ✅
│   │   ├── memory_constellation_backups/ ✅
│   │   ├── training_self_play_traces.jsonl ✅
│   │   └── self_play_traces.jsonl ✅
│   └── books/
│       ├── exploration_chat/ ✅
│       └── training_selfplay/ ✅
├── logs/
│   ├── base_training.log ✅
│   └── training_{timestamp}.log ✅
├── training_state/
│   └── nanochat_training_state.json ✅
├── benchmark_results/ ✅
├── chat_eval_results/ ✅
├── uploads/ ✅
└── report/ ✅
```

**Use `get_base_dir()` to get the base directory path.**

---

## When Adding New Features

### Checklist for New Data Storage

When adding a new feature that saves data, ask:

1. **Is this data valuable?**
   - ✅ Yes → Save to persistent location
   - ❌ No → Can use `/tmp` (if truly temporary)

2. **Should this data persist across reboots?**
   - ✅ Yes → Use persistent location
   - ❌ No → `/tmp` is okay (but still consider persistent for debugging)

3. **Is this data built collaboratively?**
   - ✅ Yes → MERGE pattern (never overwrite)
   - ❌ No → Still consider merge for history

4. **Is this sequential data (logs, traces)?**
   - ✅ Yes → APPEND pattern
   - ❌ No → Consider merge or timestamped files

5. **Should this data be backed up?**
   - ✅ Yes → Add to backup system or use versioned files
   - ❌ No → Still save persistently

6. **Can this data be recreated?**
   - ✅ Yes → Still save it (faster than recreating)
   - ❌ No → Must save persistently

### Code Template for New Data Storage

```python
from pathlib import Path
from nanochat.common import get_base_dir
import json
import os

def save_new_feature_data(new_data):
    """Save new feature data with merge pattern."""
    # 1. Get persistent path
    base_dir = Path(get_base_dir())
    data_dir = base_dir / "new_feature_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    data_file = data_dir / "data.json"
    
    # 2. Load existing data (with defaults)
    if data_file.exists():
        with open(data_file, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    else:
        existing_data = {"items": []}  # Default structure
    
    # 3. Merge new data with existing
    # (Implementation depends on data structure)
    existing_data["items"].extend(new_data.get("items", []))
    # Or merge by ID if structured:
    # for item in new_data.get("items", []):
    #     existing_data["items"][item["id"]] = item
    
    # 4. Save merged data
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=2)
    
    # 5. Optional: Create backup
    backup_dir = data_dir / "backups"
    backup_dir.mkdir(exist_ok=True)
    # ... backup logic ...
```

---

## Testing Persistence

### Before Deploying New Features

1. **Test data persists across restarts:**
   ```bash
   # Save data
   # Restart server/process
   # Verify data still exists
   ```

2. **Test merge doesn't lose data:**
   ```bash
   # Create existing data
   # Add new data
   # Verify both old and new exist
   ```

3. **Test directory creation:**
   ```bash
   # Delete data directory
   # Run feature
   # Verify directory and file created
   ```

4. **Test with empty state:**
   ```bash
   # Start with no existing data
   # Run feature
   # Verify data created correctly
   ```

---

## Migration Considerations

### When Moving Data Locations

1. **Check for existing data in old location**
2. **Migrate data to new location** (merge with existing if any)
3. **Keep old location as backup** (rename, don't delete)
4. **Update all code to use new location**
5. **Test migration script**
6. **Document migration in changelog**

**Example:** See `scripts/migrate_memory_to_standard_location.py`

---

## Related Documents

- [Complete Data Persistence Audit](../audit/COMPLETE_DATA_PERSISTENCE_AUDIT.md)
- [Persistence Fixes Applied](../audit/PERSISTENCE_FIXES_APPLIED.md)
- [Memory Constellation Standardization](../audit/MEMORY_CONSTELLATION_STANDARDIZATION.md)
- [TMP Usage Audit](../audit/TMP_USAGE_AUDIT.md)

---

## Key Takeaways

1. **Everything valuable must be persistent** - Never use `/tmp` for important data
2. **Merge, don't overwrite** - Preserve existing data when adding new
3. **Append sequential data** - Never truncate logs, traces, or journal entries
4. **Use helper functions** - Always use `get_base_dir()` and path helpers
5. **Create directories** - Use `mkdir(parents=True, exist_ok=True)`
6. **Test persistence** - Verify data survives restarts
7. **Backup important data** - Automatic backups for critical files
8. **Never delete without user action** - Archive instead of deleting

---

**Remember: The memory constellation and all collaborative data represent shared knowledge built over time. Losing this data breaks the collaborative system. Always save carefully, merge thoughtfully, and preserve history.**


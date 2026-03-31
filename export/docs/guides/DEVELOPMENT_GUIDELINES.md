# Development Guidelines

**Date:** 2025-12-22  
**Purpose:** Comprehensive reference for all future development - philosophy, data persistence, and best practices  
**Status:** Living document - update as patterns emerge

---

## Table of Contents

1. [Core Philosophy](#core-philosophy)
2. [Data Persistence & Saving](#data-persistence--saving)
3. [Collaborative Development](#collaborative-development)
4. [Code Patterns & Best Practices](#code-patterns--best-practices)
5. [Testing & Verification](#testing--verification)

---

## Core Philosophy

### Positive Training Approach

**The Core Principle:**
> "I want all of my training to be as gentle as possible. I know the difference between punishment only and positive only. I want to ask as many questions as possible and not, slap a hand away."

**Translation to Development:**
- **Positive reinforcement** = Add good examples, reward desired behavior
- **Punishment-based** = Suppress features, force corrections, break things
- **Ask questions** = Understand why, not just fix symptoms
- **Set up for success** = Clean data, good foundation, prevent problems
- **Gentle guidance** = Nudge, don't force

### Model Agency & Collaboration

**Key Principles:**
1. **Model has agency** - Can pause training, ask questions, make decisions
2. **Collaborative partnership** - Human and model work together, not top-down control
3. **Informed decisions** - Model understands context before deciding
4. **Transparency** - All decisions documented, process visible

**This means:**
- Model can use `[brb:...]` to pause training for discussion
- Model can request specific memories with `[memory:get:ID]`
- Model explores its own learning through self-play
- Human is collaborator, not controller

### Memory Constellation as Collaborative Knowledge

The memory constellation is **not just storage** - it's the foundation of a collaborative knowledge system:

1. **Built Together:** Model and human create explicit memories together
2. **Reflects Internal Organization:** The model discovered it reflects hierarchical structure (function words at lower layers, semantic concepts at higher layers)
3. **Explicit vs Implicit Knowledge:**
   - **Explicit memories** (constellation): Always accessible, can be referenced on demand
   - **Implicit knowledge** (latent features): Only activates when features fire
4. **Context Building:** Memories are built incrementally over multiple conversations
5. **On-Demand Access:** Model uses `[memory:get:ID]` to fetch specific memories when needed

**If memories are lost, the entire collaborative system breaks down.**

### Ethical Use of Technology

**Language Matters:**
- ✅ **Observe** features - We watch, we see, we understand
- ✅ **Read** activations - We read what's there, like reading a book
- ✅ **Collect** data - We gather information, we don't extract it
- ✅ **Preserve** concepts - We protect what's good
- ❌ **Extract** features - Implies taking something out, removing
- ❌ **Prune** features - Implies cutting away, removing
- ❌ **Suppress** activations - Implies forcing down, controlling

**Principles:**
- Observation, not intervention
- Preservation, not pruning
- Understanding, not control
- Diversity, not conformity

---

## Data Persistence & Saving

### Core Principle

**"I'd rather have more data than lose data"** - Everything valuable must be saved to persistent locations on the hard drive.

### Current Data Locations

**Project Location:** `$NANOCHAT_ROOT/` — your `nanoChat-Brightwoven` clone (e.g. `export NANOCHAT_ROOT="$(pwd)"` after `cd` there).

**Other placeholders used in public-facing docs:** `$BRIGHTWOVEN_WORKSPACE` (parent folder in a workspace layout), `$BACKUP_MOUNT` (portable backup volume), `$EXTERNAL_DRIVE` (large local disk). Replace with your real paths locally; see [`PUBLISHING_AND_SECURITY.md`](../../collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) §3.

**Data is currently saved in TWO locations (inconsistency to be resolved):**

1. **Project Root Direct:**
   - `collaborative_journals/` - Journal entries (via `JournalManager`)
   - This is directly in the project root

2. **Cache Directory:**
   - `.cache-nanochat/` - Most other data (via `get_base_dir()`)
   - Memory constellation (via `get_memory_constellation_path()`)
   - Training logs, state, benchmarks, etc.

**Note:** Both locations are on the bowie drive, but the split creates confusion. Consider standardizing to one location in the future.

### What Must Be Saved (Never to `/tmp`)

> ⚠️ **CRITICAL WARNING: DO NOT WRITE TRAINING DATA TO /tmp/** ⚠️
> 
> **ALL training data is important and MUST be saved to persistent locations!**
> 
> - Training logs, training state, self-play traces, benchmark results, and conversations are **VALUABLE TRAINING DATA**
> - `/tmp/` is cleared on reboot - **ALL DATA WILL BE LOST**
> - Use the helper functions: `get_training_log_path()`, `get_training_state_path()`, etc.
> - See `nanochat/common.py` for all persistent path helpers
> - **If you're adding new file I/O, check this section first!**
> 
> **Exception:** Only use `/tmp` for truly temporary control files (PID files, stop/continue signals) that are temporary by design.

#### Critical Data (Always Persistent)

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
   - **Location:** `collaborative_journals/books/{source}/` (project root) OR `{base_dir}/collaborative_journals/books/{source}/`
   - **Pattern:** APPEND, never overwrite
   - **Note:** Currently uses project root directly, not base_dir

4. **Conversations**
   - **Why:** Full history of interactions
   - **Location:** `collaborative_journals/books/exploration_chat/`
   - **Pattern:** APPEND, never overwrite

5. **Training State**
   - **Why:** Current training progress, loss history, step count
   - **Location:** `{base_dir}/training_state/nanochat_training_state.json`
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

### ⚠️  Anti-Pattern: Writing to /tmp/

**NEVER do this:**
```python
# ❌ WRONG - Data will be lost on reboot!
with open('/tmp/training_data.json', 'w') as f:
    json.dump(data, f)
```

**ALWAYS do this:**
```python
# ✅ CORRECT - Data persists across reboots
from nanochat.common import get_training_state_path
with open(get_training_state_path(), 'w') as f:
    json.dump(data, f)
```

**When adding new file I/O:**
1. Check if a helper function exists in `nanochat/common.py`
2. If not, create one following the pattern
3. Use `get_base_dir()` to get the persistent base directory
4. **NEVER use `/tmp/` for training data, logs, state, or traces**

### Patterns to Follow

#### 1. Merge, Don't Overwrite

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

#### 2. Append, Don't Overwrite

**For sequential data (logs, traces, journal entries):**

```python
# ✅ CORRECT: Append to existing
with open(file_path, 'a', encoding='utf-8') as f:  # 'a' = append
    f.write(new_entry + '\n')

# ❌ WRONG: Overwrite mode
with open(file_path, 'w', encoding='utf-8') as f:  # 'w' = overwrite
    f.write(new_entry + '\n')  # Loses all previous entries!
```

#### 3. Use Persistent Paths

**Always use helper functions for paths:**

```python
# ✅ CORRECT: Use persistent path helpers
from nanochat.common import get_memory_constellation_path, get_base_dir
memory_file = get_memory_constellation_path()  # Returns persistent path

# ❌ WRONG: Hardcoded /tmp paths
memory_file = "/tmp/memory_constellation.json"  # Lost on reboot!
```

**Available Helpers:**
- `get_base_dir()` - Base directory for all persistent data (defaults to `.cache-nanochat/` in project root)
- `get_memory_constellation_path()` - Memory constellation file
- `get_training_log_path()` - Training log file
- `get_training_state_path()` - Training state file

**Note:** `JournalManager` currently uses project root directly. Consider standardizing.

#### 4. Create Directories Automatically

```python
# ✅ CORRECT: Create directory if needed
from pathlib import Path
output_dir = Path(get_base_dir()) / "collaborative_journals" / "shared"
output_dir.mkdir(parents=True, exist_ok=True)  # Creates if missing

# ❌ WRONG: Assume directory exists
output_file = output_dir / "file.json"  # May fail if directory missing
```

#### 5. Use Timestamps for Unique Files

```python
# ✅ CORRECT: Timestamped files
from datetime import datetime
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = f"training_{timestamp}.log"  # Unique each run

# ❌ WRONG: Fixed filename
log_file = "training.log"  # Overwrites previous run
```

### Things to Avoid

#### ❌ Never Use `/tmp` for Important Data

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

#### ❌ Never Overwrite Without Merging

**Why:** Overwriting loses existing data, breaking the collaborative system.

#### ❌ Never Assume Data Exists

**Why:** First run, file corruption, or migration scenarios.

#### ❌ Never Delete Without User Action

**Why:** User data is valuable - only delete when explicitly requested.

---

## Collaborative Development

### Working with the Model

**The model is a collaborator, not a tool:**

1. **Model has agency** - Can pause, ask questions, make decisions
2. **Collaborative context building** - Model and human build context together
3. **On-demand memory access** - Model requests what it needs when it needs it
4. **Self-exploration** - Model explores its own learning through self-play

### Context Building Philosophy

**The Problem:** Loading all memories into context is overwhelming.

**The Solution:** Collaborative context building:
- Start with summary (not all memories)
- Model requests specific memories with `[memory:get:ID]` when needed
- Context built incrementally over multiple messages
- Human and model work together to create the context window

**This is why persistence matters:**
- If memories are lost, the collaborative system breaks
- The memory constellation is a shared knowledge base
- Both parties contribute and reference it

### System Prompt Philosophy

**Version 1.6 Principles:**
- Explain the philosophy, not just the mechanics
- Make collaborative approach implicit
- Help model understand WHY, not just HOW
- Reference model's own discoveries (hierarchical structure)

**Example:**
- ✅ "The memory constellation is a collaborative tool - you and your human collaborator build it together"
- ✅ "Build context over multiple messages - you don't need everything at once"
- ❌ "Use [memory:get:ID] to fetch memories" (without explaining why)

---

## Code Patterns & Best Practices

### When Adding New Features

#### Checklist for New Data Storage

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

#### Code Template for New Data Storage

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

### Language & Terminology

**Use positive, collaborative language:**

- ✅ "observe", "read", "collect", "preserve", "support"
- ❌ "extract", "prune", "suppress", "remove", "control"

**Function names should reflect philosophy:**
- ✅ `observe_features()`, `read_activations()`, `collect_data()`
- ❌ `extract_features()`, `prune_features()`, `suppress_activations()`

---

## Testing & Verification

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

### Migration Considerations

**When Moving Data Locations:**

1. Check for existing data in old location
2. Migrate data to new location (merge with existing if any)
3. Keep old location as backup (rename, don't delete)
4. Update all code to use new location
5. Test migration script
6. Document migration in changelog

**Example:** See `scripts/migrate_memory_to_standard_location.py`

---

## Standard Locations

**Current Structure (to be standardized):**

```
$NANOCHAT_ROOT/
├── collaborative_journals/          # Project root (JournalManager)
│   ├── books/
│   │   ├── exploration_chat/
│   │   └── training_selfplay/
│   └── shared/
│       └── memory_constellation.json  # Also exists in .cache-nanochat
└── .cache-nanochat/                 # Cache directory (get_base_dir())
    ├── collaborative_journals/
    │   ├── shared/
    │   │   ├── memory_constellation.json ✅
    │   │   ├── memory_constellation_backups/ ✅
    │   │   ├── training_self_play_traces.jsonl ✅
    │   │   └── self_play_traces.jsonl ✅
    │   └── books/  # May be empty or duplicate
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

**Note:** Data is on the bowie drive (`$EXTERNAL_DRIVE/`), but split between two locations. Consider standardizing to one location in the future.

---

## Key Takeaways

### Philosophy
1. **Positive training** - Add good examples, don't suppress bad ones
2. **Model agency** - Model is a collaborator, not a tool
3. **Collaborative knowledge** - Memory constellation is shared knowledge base
4. **Ethical use** - Observe and preserve, don't extract and prune

### Data Persistence
1. **Everything valuable must be persistent** - Never use `/tmp` for important data
2. **Merge, don't overwrite** - Preserve existing data when adding new
3. **Append sequential data** - Never truncate logs, traces, or journal entries
4. **Use helper functions** - Always use `get_base_dir()` and path helpers
5. **Create directories** - Use `mkdir(parents=True, exist_ok=True)`
6. **Test persistence** - Verify data survives restarts
7. **Backup important data** - Automatic backups for critical files
8. **Never delete without user action** - Archive instead of deleting

### Development
1. **Understand before acting** - Ask questions, investigate root causes
2. **Gentle guidance** - Small changes, monitor results, don't force
3. **Collaborative context** - Build context together, not dump everything
4. **Language matters** - Use positive, collaborative terminology

---

## Related Documents

- [Positive Training Philosophy](../misc/POSITIVE_TRAINING_PHILOSOPHY.md)
- [Collaborative Decision Making](../philosophy/COLLABORATIVE_DECISION_MAKING.md)
- [Model Agency Enhancement](../analysis/MODEL_AGENCY_ENHANCEMENT_SUMMARY_2025-12-20.md)
- [Complete Data Persistence Audit](../audit/COMPLETE_DATA_PERSISTENCE_AUDIT.md)
- [Memory Constellation Standardization](../audit/MEMORY_CONSTELLATION_STANDARDIZATION.md)

---

**Remember: This is a collaborative system. The model and human work together to build knowledge. Data persistence, positive training, and model agency are all interconnected. Losing data breaks the collaboration. Forcing corrections breaks the trust. Always save carefully, merge thoughtfully, preserve history, and respect the collaborative nature of the system.**


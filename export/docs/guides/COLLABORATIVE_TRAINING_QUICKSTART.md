# Collaborative Training System - Quick Start Guide

## Overview

The collaborative training system enables you and the model to journal together, building knowledge through conversation and reflection. All journal entries become training data, creating a dynamic, growing dataset.

## Components

1. **Journal Management** - Add and retrieve journal entries
2. **Shared Dictionary** - Collaborative knowledge building
3. **Exploration Server with CPU Offloading** - Low-GPU, always-on chat
4. **BRB Feature** - Model can signal when it needs a break
5. **Journal-to-Training Conversion** - Convert journals to training data
6. **Adaptive Benchmark Scheduling** - Benchmarks adjust based on journal data

## Quick Start

### 1. Start Exploration Server with CPU Offloading

```bash
cd nanoChat-Brightwoven
./scripts/start_exploration.sh  # Traditional mode (full GPU)

# OR with CPU offloading (recommended for always-on):
python -m scripts.exploration_server --cpu-offload --idle-timeout 30.0
```

**CPU Offloading Benefits:**
- Model on CPU by default (low memory)
- Moves to GPU only when chatting
- Automatically offloads after 30s idle
- Can run 24/7 alongside training

### 2. Using the Journal System

#### Add a Journal Entry

```python
from nanochat.journal_manager import JournalManager

jm = JournalManager()

# Add a human entry
entry = jm.add_entry(
    source="hegel_lectures",
    entry_type="human",
    content="I'm reading about dialectics and noticing patterns...",
    context={"page_range": "1-50", "topics": ["dialectics", "consciousness"]},
    patterns_noted=["binary_encoding"]
)

# Add a model entry (from exploration server)
model_entry = jm.add_entry(
    source="hegel_lectures",
    entry_type="model",
    content="I notice the recursive structure in the text...",
    context={"page_range": "1-50"},
    patterns_noted=["recursive_structure", "fractals"]
)
```

#### Retrieve Entries

```python
# Get all entries from a source
entries = jm.get_entries(source="hegel_lectures")

# Get only model entries
model_entries = jm.get_entries(entry_type="model")

# Get metrics
metrics = jm.get_metrics()
print(f"Total entries: {metrics['total_entries']}")
print(f"Total tokens: ~{metrics['total_tokens']}")
```

### 3. Shared Dictionary

```python
from nanochat.journal_manager import SharedDictionary

sd = SharedDictionary()

# Add a term
sd.add_term(
    term="pattern_language",
    definition="Communication using structured formatting rather than pure semantics",
    contributor="human",
    context="self-play analysis",
    related_terms=["fractals", "binary_encoding"],
    examples=["Asterisk patterns in Step 15000"]
)

# Search for terms
results = sd.search_terms("pattern")
for term in results:
    print(f"{term['term']}: {term['definition']}")
```

### 4. Convert Journals to Training Data

```bash
# Dry run (see what would be added)
python -m scripts.add_journals_to_training --dry-run

# Add all journal entries
python -m scripts.add_journals_to_training

# Add entries from specific source
python -m scripts.add_journals_to_training --source hegel_lectures

# Add with minimum thresholds
python -m scripts.add_journals_to_training --min-entries 50 --min-tokens 100000
```

### 5. BRB (Be Right Back) Feature

The model can signal when it needs a break by using special tokens:
- `<|brb|>`
- `<|pause|>`
- `[BRB]`
- `[pause]`

When detected, the server will:
- Pause generation
- Show "[BRB] Model needs a moment..." in UI
- Optionally offload model to CPU
- Resume when ready

### 6. Workflow Example

**Step 1: Start Exploration Server**
```bash
python -m scripts.exploration_server --cpu-offload
```

**Step 2: Journal Together**
- You read a section of a book
- Add your interpretation as a journal entry
- Model reads and responds with its own entry
- Continue back-and-forth

**Step 3: Add Patterns to Dictionary**
- Both note interesting patterns
- Add to shared dictionary with definitions
- Link related concepts

**Step 4: Convert to Training Data**
```bash
python -m scripts.add_journals_to_training
```

**Step 5: Train with New Data**
- Training automatically detects journal data
- Benchmarks adjust based on data volume
- Model learns from collaborative conversations

## Directory Structure

```
collaborative_journals/
├── books/
│   ├── hegel_lectures/
│   │   ├── model_entries.jsonl
│   │   ├── human_entries.jsonl
│   │   └── conversation_log.jsonl
│   └── plato_republic/
│       └── ...
└── shared/
    ├── dictionary.jsonl
    └── pattern_observations.jsonl
```

## Tips

1. **Source Naming**: Use descriptive source names (e.g., "hegel_lectures", "plato_republic")

2. **Context**: Always include context (page_range, topics) - it helps with training

3. **Patterns**: Note patterns you observe - they become valuable training signals

4. **BRB**: If model seems overwhelmed, it can use BRB signals

5. **Frequency**: Add journals to training after completing a source or accumulating ~50 entries

6. **Balance**: Mix journal data with original training data to avoid overfitting

## Troubleshooting

**Journal manager import error:**
```bash
cd nanoChat-Brightwoven
source .venv/bin/activate  # Activate virtual environment
```

**Exploration server won't start:**
- Check if port 8001 is available
- Check GPU memory (use `--cpu-offload` if low)
- Check logs: `tail -f /tmp/exploration_server.log`

**Journal entries not appearing:**
- Check file permissions on `collaborative_journals/`
- Verify entry was actually added (check JSONL files)

## Next Steps

- Read the full [Collaborative Training System Plan](../plans/COLLABORATIVE_TRAINING_SYSTEM.md)
- Explore the [Exploration Server Guide](EXPLORATION_SERVER_GUIDE.md)
- Check [GPU Optimization Guide](EXPLORATION_SERVER_GPU_OPTIMIZATION.md)

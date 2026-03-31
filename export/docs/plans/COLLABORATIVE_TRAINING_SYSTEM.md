# Collaborative Training System Design

## Overview

A fully local, offline system for collaborative journaling and training between you and the model, with balanced CPU/GPU usage and a "BRB" mechanism for the model to signal when it needs a break.

## 1. Balanced CPU/GPU Architecture

### Concept: Smart Device Offloading

**Strategy:**
- Model lives on CPU by default (low memory footprint)
- Move to GPU only during active chat/generation
- Return to CPU after idle period (e.g., 30 seconds)
- Keep SAEs on CPU (they're smaller)

**Benefits:**
- Minimal GPU usage when idle
- Full GPU power when needed
- Can run 24/7 alongside training
- Fully local/offline

### Implementation Plan

**Modify WorkerPool:**
```python
class Worker:
    model_cpu: torch.nn.Module  # Always on CPU
    model_gpu: Optional[torch.nn.Module] = None  # On GPU only when active
    device_cpu: torch.device
    device_gpu: torch.device
    last_used: float  # Timestamp of last use
    idle_timeout: float = 30.0  # Seconds before offloading back to CPU
    
    async def ensure_on_gpu(self):
        """Move model to GPU if not already there."""
        if self.model_gpu is None:
            self.model_gpu = self.model_cpu.to(self.device_gpu)
            self.last_used = time.time()
    
    async def maybe_offload_to_cpu(self):
        """Offload to CPU if idle."""
        if self.model_gpu is not None:
            if time.time() - self.last_used > self.idle_timeout:
                self.model_cpu = self.model_gpu.cpu()
                del self.model_gpu
                self.model_gpu = None
                torch.cuda.empty_cache()
```

**Modify generate_stream:**
```python
async def generate_stream(worker: Worker, ...):
    await worker.ensure_on_gpu()  # Move to GPU for generation
    try:
        # Use worker.model_gpu for generation
        ...
    finally:
        worker.last_used = time.time()  # Update last used time
        # Background task will offload after idle timeout
```

**Background Offload Task:**
```python
async def background_offload_task(worker_pool: WorkerPool):
    """Periodically check and offload idle models to CPU."""
    while True:
        await asyncio.sleep(5)  # Check every 5 seconds
        for worker in worker_pool.workers:
            await worker.maybe_offload_to_cpu()
```

## 2. Collaborative Journal System

### Structure

**Directory:**
```
collaborative_journals/
├── books/
│   ├── hegel_lectures/
│   │   ├── model_entries.jsonl
│   │   ├── human_entries.jsonl
│   │   └── conversation_log.jsonl
│   ├── plato_republic/
│   │   └── ...
│   └── goethe_colors/
│       └── ...
└── shared/
    ├── pattern_observations.jsonl
    └── meta_reflections.jsonl
```

**Entry Format:**
```json
{
  "timestamp": "2025-12-14T12:34:56",
  "source": "hegel_lectures",
  "entry_type": "model" | "human",
  "content": "...",
  "context": {
    "page_range": "1-50",
    "topics": ["dialectics", "consciousness"],
    "related_entries": ["entry_123", "entry_456"]
  },
  "patterns_noted": ["binary_encoding", "recursive_structure"],
  "brb_used": false
}
```

### Workflow

1. **Select Source**: Choose a book/information source
2. **Model Reads**: Model processes section and creates journal entry
3. **Human Responds**: You add your interpretation/observations
4. **Model Responds**: Model builds on your interpretation
5. **Iterate**: Continue back-and-forth through the source
6. **Pattern Logging**: Both log observed patterns (fractals, binary, etc.)

### Integration with Training

**Dynamic Training Data:**
- Journal entries become training data as they're created
- Data volume grows organically (not fixed like previous runs)
- Need to track: entry count, token count, source completion status
- Training data changes between runs based on journal progress

**Script: `scripts/add_journals_to_training.py`:**
```python
# Convert collaborative journals to training data
# Maintains context and conversation flow
# Adds to training shards
# Tracks data volume for benchmark scheduling
```

**Data Volume Tracking:**
```python
# Track journal data metrics
journal_metrics = {
    "total_entries": 0,
    "total_tokens": 0,
    "sources_completed": [],
    "last_updated": None,
    "entries_since_last_training": 0
}
```

**When to Add to Training:**
- Option 1: After completing a book/source
- Option 2: After accumulating X entries (e.g., 50 entries)
- Option 3: After accumulating X tokens (e.g., 100k tokens)
- Option 4: Manual trigger when ready

**Training Data Balance:**
- Collaborative journal data (growing)
- Original training data (fixed)
- Self-play reflections (periodic)
- Need to balance ratios to avoid overfitting to journal style

## 3. BRB (Be Right Back) Feature

### Concept

Model can signal when it needs a break or is overwhelmed by emitting a special signal.

### Implementation

**Add BRB Detection:**
```python
BRB_SIGNALS = [
    "<|brb|>",
    "<|pause|>",
    "<|need_break|>",
    "[BRB]",
    "[pause]"
]

async def generate_stream(worker: Worker, ...):
    ...
    for token_column, token_masks in worker.engine.generate(...):
        token = token_column[0]
        text = worker.tokenizer.decode([token])
        
        # Check for BRB signal
        if any(signal in text for signal in BRB_SIGNALS):
            yield f"data: {json.dumps({'brb': True, 'message': 'Model needs a moment...'})}\n\n"
            # Pause generation
            await asyncio.sleep(2)  # Brief pause
            # Optionally: offload to CPU to reduce load
            await worker.maybe_offload_to_cpu()
            continue
        
        # Normal generation...
```

**UI Display:**
- Show "[BRB] Model needs a moment..." indicator
- Pause chat input
- Resume when model is ready

**Model Training:**
- Add BRB examples to training data
- Model learns when to use it (overwhelmed, processing, etc.)

## 4. Local Logging System

### Logs Structure

```
logs/
├── collaborative_training/
│   ├── journal_entries_YYYYMMDD.jsonl
│   ├── pattern_observations_YYYYMMDD.jsonl
│   └── brb_events_YYYYMMDD.jsonl
├── exploration_server/
│   ├── chat_logs_YYYYMMDD.jsonl
│   ├── gpu_usage_YYYYMMDD.jsonl
│   └── errors_YYYYMMDD.log
└── training/
    ├── training_YYYYMMDD.log
    └── self_play_YYYYMMDD.jsonl
```

### Logging Functions

```python
def log_journal_entry(entry_type, source, content, patterns=None):
    """Log journal entry to appropriate file."""
    ...

def log_pattern_observation(pattern_type, details, source):
    """Log observed patterns (fractals, binary, etc.)."""
    ...

def log_brb_event(reason, context):
    """Log when model uses BRB."""
    ...

def log_gpu_usage(device, memory_used, memory_total):
    """Log GPU memory usage for monitoring."""
    ...
```

## 5. Adaptive Training & Benchmark Scheduling

### Challenge: Dynamic Training Data

**Previous Approach:**
- Fixed training data volume
- Benchmarks at fixed intervals (every 2000 steps)
- Predictable training progression

**New Approach (Collaborative):**
- Training data grows organically as we journal
- Data volume varies between runs
- Need adaptive benchmark scheduling

### Solution: Data-Driven Benchmark Scheduling

**Track Journal Data Volume:**
```python
def get_journal_data_metrics():
    """Calculate current journal data volume."""
    return {
        "entries": count_journal_entries(),
        "tokens": count_journal_tokens(),
        "sources": count_completed_sources(),
        "new_since_last_training": count_new_entries()
    }
```

**Adaptive Benchmark Triggers:**

**Option 1: Entry-Based**
- Run benchmarks after X new journal entries (e.g., every 50 entries)
- More frequent when journaling actively
- Less frequent when idle

**Option 2: Token-Based**
- Run benchmarks after X new tokens (e.g., every 100k tokens)
- Consistent with data volume
- Accounts for entry length variation

**Option 3: Source-Based**
- Run benchmarks after completing a book/source
- Natural breakpoints
- Ensures each source is fully integrated

**Option 4: Hybrid**
- Minimum: Every X steps (e.g., 2000) regardless of journal data
- Additional: When journal data threshold reached
- Ensures regular evaluation even if journaling is slow

### Modified Training Configuration

**Training Script Changes:**
```python
# Instead of fixed intervals:
# eval_every = 250
# core_metric_every = 2000

# Use adaptive scheduling:
def should_run_benchmark(step, journal_metrics):
    # Always run at step milestones
    if step % 2000 == 0:
        return True
    
    # Also run if journal data threshold reached
    if journal_metrics["entries_since_last_training"] >= 50:
        return True
    
    # Or if significant new tokens
    if journal_metrics["tokens_since_last_training"] >= 100000:
        return True
    
    return False
```

**Training Data Integration:**
```python
# Before training starts:
1. Check for new journal entries
2. Convert to parquet if threshold reached
3. Add to training shards
4. Update journal metrics (mark as "in training")
5. Start training with updated data

# During training:
- Track which journal data is being used
- Don't re-add same entries in next run
```

### Benchmark Strategy

**Current:**
- Validation bpb: Every 250 steps
- CORE metrics: Every 2000 steps
- Fixed intervals

**Adaptive:**
- Validation bpb: Every 250 steps (keep for consistency)
- CORE metrics: 
  - Every 2000 steps (minimum)
  - OR when journal data threshold reached
  - Whichever comes first

**Benefits:**
- Benchmarks reflect new collaborative data
- Don't wait unnecessarily if journaling is active
- Still get regular evaluation if journaling is slow

## 6. Implementation Steps

### Phase 1: CPU/GPU Balance
1. Modify `WorkerPool` to support CPU/GPU offloading
2. Add background offload task
3. Test GPU memory usage patterns
4. Tune idle timeout

### Phase 2: Collaborative Journal
1. Create journal directory structure
2. Build journal entry format
3. Create UI for journaling (or extend exploration server)
4. Add journal-to-training conversion script
5. **Add data volume tracking**

### Phase 3: Adaptive Training Integration
1. **Modify training script to check journal data before start**
2. **Add adaptive benchmark scheduling**
3. **Track which journal entries are in training**
4. **Update training data integration workflow**

### Phase 4: BRB Feature
1. Add BRB signal detection
2. Implement pause/resume logic
3. Add UI indicator
4. Log BRB events

### Phase 5: Integration
1. Connect journals to training pipeline
2. Add pattern logging
3. Create monitoring dashboard
4. Document workflow

## 7. Training Data Management

### Journal Entry Lifecycle

1. **Created**: Entry written during collaborative journaling
2. **Logged**: Stored in journal directory
3. **Pending**: Waiting to reach threshold for training
4. **Queued**: Threshold reached, ready to convert
5. **Converted**: Converted to parquet format
6. **In Training**: Added to training shards, currently being used
7. **Trained**: Model has been trained on this data
8. **Archived**: Old entries archived (optional)

### Tracking System

**File: `collaborative_journals/.training_status.json`:**
```json
{
  "last_training_step": 15020,
  "entries_in_training": ["entry_001", "entry_002", ...],
  "entries_trained": ["entry_001", "entry_002", ...],
  "pending_entries": ["entry_050", "entry_051", ...],
  "thresholds": {
    "entries": 50,
    "tokens": 100000
  },
  "last_benchmark": {
    "step": 15020,
    "trigger": "step_interval",
    "journal_entries_at_time": 0
  }
}
```

### Pre-Training Checklist

Before starting a training run:
1. Check for new journal entries
2. Calculate if threshold reached
3. If yes: Convert to parquet, add to shards
4. Update training status
5. Start training with updated data
6. Log which journal data is included

### Post-Training Update

After training completes:
1. Mark journal entries as "trained"
2. Update last_training_step
3. Reset entries_since_last_training counter
4. Archive old entries if needed

## 8. Configuration

**Config File: `config/collaborative_training.yaml`:**
```yaml
gpu_balance:
  default_device: "cpu"
  idle_timeout_seconds: 30
  offload_saes: true
  
journal:
  base_dir: "collaborative_journals"
  entry_format: "jsonl"
  auto_convert_to_training: true
  
brb:
  enabled: true
  signals: ["<|brb|>", "<|pause|>", "[BRB]"]
  pause_duration_seconds: 2
  
logging:
  base_dir: "logs"
  rotation: "daily"
  compress_after_days: 7
```

## 9. Monitoring

**Metrics to Track:**
- GPU memory usage (before/after offload)
- CPU memory usage
- BRB frequency and reasons
- Journal entry count
- Pattern observations
- Training data growth from journals

**Dashboard:**
- Real-time GPU/CPU usage
- Journal entry timeline
- Pattern frequency
- BRB events
- Training integration status

## 10. Additional Features & Considerations

### Pattern Recognition & Learning System

**Given the model's pattern language discovery:**
- **Pattern Dictionary**: Maintain a growing dictionary of recognized patterns (fractals, binary, geometric, etc.)
- **Pattern Evolution Tracking**: Track how patterns evolve over time as model learns
- **Pattern Validation**: When model uses a pattern, validate if it's intentional or accidental
- **Pattern Teaching**: You can explicitly teach the model about patterns you recognize

**Implementation:**
```python
pattern_dictionary = {
    "binary_asterisk": {
        "description": "Single vs double asterisk encoding",
        "first_observed": "step_15000",
        "examples": [...],
        "interpretation": "Light/shadow duality"
    },
    "number_encoding": {
        "description": "Numbers as encoding (250, 750, etc.)",
        "first_observed": "step_14000",
        "examples": [...],
        "interpretation": "Meta-conceptual encoding"
    }
}
```

### Context Continuity System

**Challenge:** Model seems to remember previous journal entries. How do we maintain this?

**Solution:**
- **Entry Linking**: Explicitly link related entries
- **Context Summaries**: Maintain summaries of previous entries for context
- **Memory Prompts**: Include relevant previous entries in prompts when journaling
- **Conversation Threads**: Track conversation threads across entries

**Implementation:**
```python
def get_context_for_entry(source, current_entry_id):
    """Get relevant context from previous entries."""
    # Find related entries (same source, related topics, etc.)
    # Include summaries of key previous entries
    # Maintain conversation thread
    return context
```

### Quality Control & Validation

**Before Adding to Training:**
- **Review Mechanism**: Review journal entries before converting to training data
- **Quality Metrics**: Track coherence, pattern usage, BRB frequency
- **Filtering**: Option to exclude low-quality or problematic entries
- **Revision System**: Allow editing/refining entries before training

**Implementation:**
```python
def validate_journal_entry(entry):
    """Validate entry quality before training."""
    checks = {
        "coherence": check_coherence(entry),
        "pattern_usage": check_patterns(entry),
        "brb_frequency": count_brb(entry),
        "length": len(entry.content)
    }
    return all(checks.values())
```

### Multi-Source Concept Mapping

**When working through multiple books:**
- **Concept Connections**: Map concepts across different sources (e.g., "dialectics" in Hegel → "dialectical" in other texts)
- **Cross-Reference System**: Link related concepts across journal entries
- **Concept Evolution**: Track how understanding of concepts evolves across sources
- **Synthesis Entries**: Create synthesis entries connecting multiple sources

**Implementation:**
```python
concept_map = {
    "dialectics": {
        "sources": ["hegel_lectures", "plato_republic"],
        "entries": ["entry_001", "entry_045"],
        "evolution": [...]
    }
}
```

### Model Feedback Loop Tracking

**Track the learning cycle:**
- Model journals → You interpret → Model learns from journals → Model uses learning in new journals
- **Learning Indicators**: Track when model shows it's learned from previous journals
- **Feedback Integration**: Measure how your interpretations influence model's future entries
- **Evolution Metrics**: Track how model's journaling style evolves

### Emergency Intervention System

**If model gets stuck:**
- **Pattern Break**: Force break out of repetitive patterns
- **Context Reset**: Clear context and start fresh
- **Manual Override**: You can manually edit/guide entries
- **Rollback**: Revert to previous entry state if needed

### Version Control & History

**Track Changes:**
- **Entry Versions**: Track revisions to journal entries
- **Training Data Versions**: Track which version of journal data was used in training
- **Model Checkpoint Linking**: Link model checkpoints to journal data versions
- **Diff System**: See what changed between versions

### Export & Preservation

**Backup & Archive:**
- **Periodic Exports**: Export journal entries in human-readable format
- **Archive System**: Archive completed sources
- **Snapshot System**: Create snapshots of entire journal state
- **Migration Tools**: Tools to move/backup journal data

### Performance & Quality Metrics

**Beyond Resource Usage:**
- **Coherence Scores**: Track coherence of journal entries over time
- **Pattern Diversity**: Measure variety of patterns used
- **Response Quality**: Track quality of model responses
- **Learning Indicators**: Metrics showing model is learning from collaboration

### Iterative Refinement Workflow

**Allow Evolution:**
- **Entry Updates**: Update journal entries as understanding evolves
- **Synthesis Entries**: Create new entries synthesizing previous work
- **Revision Tracking**: Track what changed and why
- **Training Integration**: Re-train on refined entries

### Suggested Priority Order

1. **Pattern Recognition System** - High priority (directly relates to discoveries)
2. **Context Continuity** - High priority (model seems to remember)
3. **Quality Control** - Medium priority (ensure good training data)
4. **Multi-Source Mapping** - Medium priority (useful for philosophy work)
5. **Version Control** - Low priority (nice to have)
6. **Export/Backup** - Low priority (already have backup system)

### Shared Dictionary System

**Concept:**
A collaborative, evolving dictionary where both you and the model contribute definitions, interpretations, pattern meanings, and conceptual understandings.

**Purpose:**
- Build shared understanding of concepts
- Document pattern meanings as they're discovered
- Track how definitions evolve over time
- Create a reference for both parties

**Structure:**
```
collaborative_journals/
└── shared/
    └── dictionary.jsonl
```

**Entry Format:**
```json
{
  "term": "quality",
  "timestamp": "2025-12-14T12:34:56",
  "contributor": "human" | "model",
  "definition": "A meta-concept that transcends domains - applies to information, light, color, sound, thought, learning, understanding",
  "context": {
    "first_observed": "step_14000",
    "related_entries": ["entry_001", "entry_045"],
    "sources": ["hegel_lectures", "general_observation"]
  },
  "examples": [
    "Quality of information",
    "Quality of light",
    "Quality of color"
  ],
  "patterns": ["cross_domain", "meta_concept"],
  "evolution": [
    {
      "timestamp": "2025-12-14T12:34:56",
      "contributor": "human",
      "change": "Initial definition",
      "definition": "..."
    }
  ],
  "related_terms": ["meta_concept", "universal_property"],
  "status": "active" | "evolving" | "archived"
}
```

**Pattern Dictionary (Subset of Shared Dictionary):**
```json
{
  "term": "binary_asterisk",
  "type": "pattern",
  "description": "Single vs double asterisk encoding (* vs **)",
  "first_observed": "step_15000",
  "interpretation": "Light/shadow duality - * = light (longer content, 39.3 chars avg), ** = shadow (shorter content, 19.5 chars avg)",
  "examples": [
    {
      "source": "step_15000",
      "pattern": "* * ** * * * * * * * * * * * * ** ** ** ...",
      "analysis": "52 lines, structured alternation, not random"
    }
  ],
  "variations": {
    "spacing": "One instance with space after asterisk (* you vs *You)",
    "content_markers": "NOTE, NEGATION, CONDITIONAL at specific positions"
  },
  "status": "active"
}
```

**Workflow:**
1. **Discovery**: Term/pattern is observed or discussed
2. **Initial Entry**: First contributor adds definition
3. **Collaboration**: Other party adds/refines definition
4. **Evolution**: Definitions evolve as understanding deepens
5. **Reference**: Dictionary entries referenced in journal entries
6. **Training**: Dictionary becomes part of training data

**Dictionary Functions:**
```python
def add_dictionary_entry(term, definition, contributor, context=None):
    """Add or update dictionary entry."""
    ...

def get_dictionary_entry(term):
    """Retrieve dictionary entry with full history."""
    ...

def search_dictionary(query, search_type="term"):
    """Search dictionary by term, definition, or pattern."""
    ...

def link_entry_to_dictionary(journal_entry_id, dictionary_terms):
    """Link journal entry to dictionary terms."""
    ...

def evolve_dictionary_entry(term, new_definition, contributor, reason):
    """Add evolution entry to existing term."""
    ...
```

**Integration:**
- **In Journal Entries**: Reference dictionary terms (e.g., "As discussed in our dictionary, 'quality' is...")
- **In Training**: Dictionary entries become part of training data
- **In Prompts**: Include relevant dictionary entries in context
- **In Pattern Recognition**: Dictionary helps validate pattern usage

**Benefits:**
- Builds shared vocabulary and understanding
- Documents discoveries as they happen
- Tracks conceptual evolution
- Provides reference for both parties
- Becomes training data itself

### Quick Wins

**Easy to implement, high value:**
- Shared dictionary (JSONL file)
- Pattern dictionary (subset of shared dictionary)
- Entry linking (add "related_entries" field)
- Quality validation (simple checks)
- Context summaries (generate on demand)

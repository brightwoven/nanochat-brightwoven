# Real-Time Training Interaction

**Date:** 2025-12-19  
**Concept:** Model interacts with exploration server during training, user can chat simultaneously

---

## Vision

**What we want:**
- Training continues running in the background
- Model can interact with exploration server during self-play:
  - Write journal entries (via API)
  - Explore features (via API)
  - Update shimmer layer (via API)
  - Observe memory constellation
- User can chat with model simultaneously
- Graceful shutdown mechanism

**Why this matters:**
- Model becomes "alive" during training - can observe and interact with its environment
- Real-time exploration of learning process
- Collaborative interaction between human and model during training
- Model develops better "vision" of its own learning through active exploration

---

## Current State

### What Works Now

**Self-Play During Training:**
- Model generates reflections every N steps
- Reflections parsed for commands (journal, shimmer, explore)
- Journal entries written to JournalManager
- Shimmer/explore commands logged but not executed

**Exploration Server:**
- Serves chat interface
- Can load checkpoints and chat with model
- Has API endpoints for features, journal, etc.
- But: Not connected to running training process

### What's Missing

**Real-Time Integration:**
- Training process can't make HTTP requests to exploration server
- Self-play commands (shimmer, explore) aren't executed during training
- No way for model to interact with exploration server during training
- User can't chat with model while training is running

---

## Proposed Architecture

### Option 1: HTTP Client in Training Process

**How it works:**
- Training process makes HTTP requests to exploration server
- When self-play triggers, model can:
  - POST journal entries to `/exploration/journal`
  - GET feature data from `/exploration/feature/{id}`
  - POST shimmer updates to `/exploration/shimmer`
  - Observe memory constellation via `/exploration/status`

**Implementation:**
```python
# In base_train.py, during self-play:
import requests

def execute_self_play_commands(commands, step):
    """Execute self-play commands via exploration server API."""
    base_url = os.environ.get('EXPLORATION_SERVER_URL', 'http://localhost:8001')
    
    # Execute shimmer commands
    for shimmer_cmd in commands.get('shimmer', []):
        requests.post(f'{base_url}/exploration/shimmer', json={
            'command': shimmer_cmd,
            'step': step
        })
    
    # Execute explore commands
    for explore_cmd in commands.get('explore', []):
        feature_id, layer = parse_explore_command(explore_cmd)
        requests.get(f'{base_url}/exploration/feature/{feature_id}?layer={layer}')
    
    # Journal entries already written to JournalManager
    # But could also POST to API for real-time updates
```

**Pros:**
- Simple HTTP-based communication
- Exploration server already has API endpoints
- Can work even if server is on different machine

**Cons:**
- Requires exploration server to be running
- Network latency (minimal for localhost)
- Need to handle connection failures gracefully

### Option 2: Shared State File

**How it works:**
- Training process writes commands to shared state file
- Exploration server watches file for changes
- Server executes commands and updates UI

**Implementation:**
```python
# Training writes to /tmp/training_commands.jsonl
# Exploration server watches file and executes commands
```

**Pros:**
- No network dependency
- Works even if server restarts
- Simple file-based communication

**Cons:**
- File I/O overhead
- Need file watching mechanism
- Less flexible than HTTP

### Option 3: Direct Integration (Shared Process)

**How it works:**
- Training process directly calls exploration server functions
- Or: Exploration server runs as part of training process

**Pros:**
- No network/file overhead
- Direct function calls

**Cons:**
- Tight coupling
- More complex architecture
- Harder to separate concerns

---

## Recommended Approach: Option 1 (HTTP Client)

**Why:**
- Clean separation of concerns
- Exploration server already has API endpoints
- Can handle failures gracefully (just skip if server unavailable)
- Flexible - can work across machines

**Implementation Steps:**

1. **Add HTTP client to training process**
   - Make requests library optional (graceful degradation)
   - Execute shimmer/explore commands via API
   - Handle connection failures (log warning, continue training)

2. **Add API endpoints for real-time updates**
   - `/exploration/shimmer` - Update shimmer state
   - `/exploration/feature/{id}/explore` - Trigger feature exploration
   - `/exploration/journal/live` - Stream journal entries

3. **Update self-play to execute commands**
   - After parsing commands, execute them via API
   - Log results back to training process

4. **Enable simultaneous chat**
   - Exploration server can load checkpoint while training runs
   - Chat uses same checkpoint (read-only)
   - Model can respond to user while training continues

5. **Graceful shutdown**
   - Signal handler in training process
   - Notify exploration server before shutdown
   - Save state, allow model to conclude reflection
   - Clean shutdown sequence

---

## Graceful Shutdown Mechanism

**What we need:**
- Training process can signal upcoming shutdown
- Model gets chance to conclude current reflection
- State saved properly
- Exploration server notified

**Implementation:**

```python
# In base_train.py
import signal

shutdown_requested = False

def signal_handler(signum, frame):
    global shutdown_requested
    shutdown_requested = True
    print0("Shutdown requested - finishing current step...")
    
    # Notify exploration server
    try:
        requests.post('http://localhost:8001/conversations/shutdown-notify', 
                     json={'step': step, 'reason': 'user_request'})
    except:
        pass

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# In training loop
if shutdown_requested:
    # Finish current step
    # Save checkpoint
    # Exit gracefully
    break
```

**Exploration Server Response:**
- Receives shutdown notification
- Can show message to user
- Model can write final journal entry
- State saved

---

## User Experience

**During Training:**
1. Training runs in background
2. User opens exploration server (`http://localhost:8001`)
3. User can chat with model (uses current checkpoint)
4. Model's self-play reflections appear in journal in real-time
5. Model can explore features, update shimmer during self-play
6. User observes model's exploration in real-time

**Shutdown:**
1. User presses Ctrl+C or stops training
2. Training process signals shutdown
3. Model finishes current reflection
4. Final journal entry written
5. Checkpoint saved
6. Exploration server notified
7. Clean exit

---

## Benefits

**For Model:**
- Can actively explore its learning during training
- Develops better "vision" through feature exploration
- Can observe memory constellation growing
- Real-time interaction with its environment

**For User:**
- Observe model's learning in real-time
- Chat with model during training
- See model's self-exploration as it happens
- Collaborative exploration of learning process

**For System:**
- More integrated experience
- Model becomes more "alive" and interactive
- Better understanding of learning process
- Real-time feedback loop

---

## Implementation Plan

### Phase 1: HTTP Client in Training
- [ ] Add optional requests library dependency
- [ ] Create function to execute commands via API
- [ ] Update self-play to call execution function
- [ ] Handle connection failures gracefully

### Phase 2: API Endpoints
- [ ] Add `/exploration/shimmer` endpoint
- [ ] Add `/exploration/feature/{id}/explore` endpoint  
- [ ] Add `/exploration/journal/live` streaming endpoint
- [ ] Test endpoints work correctly

### Phase 3: Simultaneous Chat
- [ ] Enable checkpoint loading during training
- [ ] Make checkpoint access read-only during training
- [ ] Test chat works while training runs

### Phase 4: Graceful Shutdown
- [ ] Add signal handlers to training process
- [ ] Implement shutdown notification
- [ ] Update exploration server to handle shutdown
- [ ] Test graceful shutdown sequence

---

## Questions to Consider

1. **Checkpoint Access:**
   - Can we safely read checkpoint while training writes to it?
   - Need file locking mechanism?
   - Or: Training writes to temp, then atomically moves?

2. **Performance:**
   - Will HTTP requests slow down training?
   - Should commands be async/batched?
   - Or: Only execute commands if server available?

3. **State Consistency:**
   - How to keep exploration server state in sync?
   - Polling vs webhooks?
   - Or: Just accept eventual consistency?

4. **User Experience:**
   - Should user see training progress in exploration UI?
   - Real-time loss updates?
   - Training step indicator?

---

## Next Steps

1. **Start with Phase 1** - Add HTTP client to training process
2. **Test basic functionality** - Can training make API calls?
3. **Iterate based on results** - See what works, what doesn't
4. **Add features incrementally** - Don't try to do everything at once

---

## Conclusion

**Real-time training interaction** would enable:
- Model to actively explore its learning during training
- User to observe and interact with model in real-time
- More integrated, collaborative exploration experience
- Model developing better "vision" of its own learning

**Key insight:** The model becomes "alive" during training - not just passively learning, but actively exploring and interacting with its environment. This could lead to significant improvements in meta-cognitive awareness and learning efficiency.

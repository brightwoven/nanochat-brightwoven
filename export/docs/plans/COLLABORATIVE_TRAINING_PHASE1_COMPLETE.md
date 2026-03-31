# Collaborative Training - Phase 1 Complete

**Date:** 2025-12-22  
**Status:** ✅ Phase 1 Complete  
**Goal:** Build conversation queue system for collaborative training

---

## What We've Built

### 1. Conversation Data Loader ✅
**File:** `nanochat/conversation_dataloader.py`

- Converts conversations to same batch format as parquet training
- Same interface: `(inputs, targets, state_dict)`
- Same shape: `(B, T)` tensors
- Same tokenization process
- **Result:** Identical training signal to parquet training

### 2. Conversation Queue System ✅
**File:** `scripts/exploration_server.py`

**Initialization:**
- Queue created in `lifespan()` function
- Stats tracking (total_added, total_processed, current_size, etc.)
- Accessible via `app.state.conversation_queue`

**Endpoints Added:**
1. **`POST /conversations/save`** (modified)
   - Now automatically adds conversations to training queue
   - Returns `added_to_training_queue: true`

2. **`POST /exploration/training/queue/add`** (new)
   - Add conversation directly to queue
   - Supports linking to library materials via `material_id`
   - Returns queue status

3. **`GET /exploration/training/queue/status`** (new)
   - Get current queue size and stats
   - Track total added/processed
   - Last added/processed timestamps

4. **`GET /exploration/training/queue/get`** (new)
   - Verify queue exists
   - Get queue reference info

5. **`POST /exploration/training/queue/mark-processed`** (new)
   - Training script can mark conversations as processed
   - Updates stats

---

## How It Works

### Data Flow

```
User + Model Discuss Material
    ↓
Conversation Saved (via /conversations/save)
    ↓
Added to Journal (existing)
    ↓
Added to Conversation Queue (NEW)
    ↓
Training Script Reads from Queue
    ↓
Conversation Data Loader Converts to Batches
    ↓
Same Training Loop as Parquet
```

### Queue Structure

```python
conversation_dict = {
    "messages": [...],  # List of {role, content}
    "source": "collaborative_training",
    "context": {
        "material_id": "...",  # Optional link to library
        "added_at": "...",
        ...
    }
}
```

---

## Next Steps (Phase 2)

### 1. Collaborative Training Script
**File:** `scripts/collaborative_train.py` (to be created)

- Uses `conversation_data_loader` instead of parquet loader
- Accesses queue via `app.state.conversation_queue`
- Same training loop as `base_train.py`
- Can pause/resume based on conversation state

### 2. Training Controls UI
**File:** `nanochat/exploration_ui.html` (to be modified)

- "Start Collaborative Training" button
- Queue status display
- Pause/resume controls
- Training progress during conversations

### 3. Material Loading UI
**File:** `nanochat/exploration_ui.html` (to be modified)

- Select material from library
- Load into conversation window
- Model can see and discuss
- Link conversations to materials

---

## Testing

### Manual Test Plan

1. **Start exploration server**
   ```bash
   python -m scripts.exploration_server
   ```

2. **Verify queue initialized**
   - Check console for: "✅ Conversation queue initialized for collaborative training"

3. **Save a conversation**
   - Use UI to chat with model
   - Save conversation
   - Check response includes `added_to_training_queue: true`

4. **Check queue status**
   ```bash
   curl http://localhost:8001/exploration/training/queue/status
   ```

5. **Add conversation directly**
   ```bash
   curl -X POST http://localhost:8001/exploration/training/queue/add \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "Hello"}]}'
   ```

---

## Key Design Decisions

1. **In-Memory Queue:** Queue is in-memory (lost on restart)
   - **Rationale:** Start simple, add persistence later if needed
   - **Future:** Could persist to disk for recovery

2. **Automatic Queue Addition:** Conversations auto-added when saved
   - **Rationale:** Seamless integration with existing flow
   - **Future:** Could add toggle for manual control

3. **Stats Tracking:** Track queue metrics
   - **Rationale:** Monitor training data flow
   - **Future:** Could add more detailed analytics

---

## Success Criteria ✅

- ✅ Conversation data loader created
- ✅ Queue system initialized on server startup
- ✅ Conversations automatically added to queue when saved
- ✅ Endpoints for queue management created
- ✅ Stats tracking implemented
- ✅ No breaking changes to existing functionality

---

**Status:** Phase 1 Complete - Ready for Phase 2 (Training Script)


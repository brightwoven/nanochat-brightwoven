# Collaborative Training - Phase 2 Complete

**Date:** 2025-12-23  
**Status:** ✅ Phase 2 Complete  
**Goal:** Create collaborative training script that uses conversation queue

---

## What We've Built

### 1. HTTP Conversation Queue Client ✅
**File:** `nanochat/conversation_queue_client.py`

- Provides Queue-like interface for accessing conversations via HTTP
- Handles authentication using shared training secret
- Implements polling when queue is empty (waits for conversations)
- Retry logic for connection errors
- Queue status monitoring

**Key Features:**
- `get()` - Blocking get with timeout (polls server)
- `qsize()` - Get current queue size
- `empty()` - Check if queue is empty
- `mark_processed()` - Mark conversations as processed
- Automatic authentication via training secret

### 2. Collaborative Training Script ✅
**File:** `scripts/collaborative_train.py`

- Uses `conversation_data_loader_with_state` instead of parquet loader
- Connects to exploration server via HTTP
- Same training loop structure as `base_train.py`
- Real-time training as conversations are added to queue

**Key Features:**
- Connects to exploration server on startup
- Waits for conversations from queue
- Converts conversations to training batches in real-time
- Same loss calculation, gradients, optimizer as parquet training
- Supports evaluation, sampling, checkpointing
- Training state file for UI monitoring

---

## How It Works

### Data Flow

```
User + Model Discuss Material (in Exploration UI)
    ↓
Conversation Saved → Added to Queue
    ↓
Collaborative Training Script Polls Queue
    ↓
Conversation Data Loader Converts to Batches
    ↓
Same Training Loop as Parquet Training
    ↓
Model Updates in Real-Time
```

### Architecture

1. **Exploration Server** (separate process)
   - Runs conversation queue
   - Serves HTTP endpoints for queue access
   - Requires authentication (shared secret)

2. **Training Script** (separate process)
   - Connects to server via HTTP
   - Uses `HTTPConversationQueue` client
   - Feeds conversations to data loader
   - Trains model in real-time

3. **Data Loader**
   - Converts conversations to same batch format as parquet
   - Same tokenization, same shape, same training signal
   - Blocks waiting for conversations when queue is empty

---

## Usage

### Start Exploration Server
```bash
cd $NANOCHAT_ROOT
./scripts/start_exploration.sh
```

### Start Collaborative Training
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate
python -m scripts.collaborative_train
```

### With Custom Settings
```bash
python -m scripts.collaborative_train \
    --depth=12 \
    --device_batch_size=16 \
    --max_seq_len=2048 \
    --exploration_server_url=http://localhost:8001 \
    --num_iterations=1000
```

---

## Configuration

### Training Script Settings

- `exploration_server_url` - URL of exploration server (default: `http://localhost:8001`)
- `num_iterations` - Number of training steps (-1 = train indefinitely)
- `device_batch_size` - Batch size per device
- `total_batch_size` - Total batch size (for gradient accumulation)
- All other settings same as `base_train.py`

### Queue Client Settings

- `timeout` - Timeout for queue.get() operations (default: 60s)
- `retry_delay` - Delay between retries (default: 1.0s)
- `max_retries` - Maximum retries on connection errors (default: 3)

---

## Testing

### Manual Test Plan

1. **Start exploration server**
   ```bash
   ./scripts/start_exploration.sh
   ```

2. **Start collaborative training**
   ```bash
   python -m scripts.collaborative_train --num_iterations=10
   ```

3. **Add conversations via UI**
   - Open exploration UI
   - Chat with model
   - Save conversations
   - Watch training script process them

4. **Verify training**
   - Check training script logs
   - Verify batches are created
   - Check loss decreases
   - Verify model updates

---

## Key Design Decisions

1. **HTTP-Based Queue Access**
   - Training script runs in separate process
   - HTTP allows cross-process communication
   - Shared secret authentication for security
   - Polling when queue is empty (waits for conversations)

2. **Same Training Signal**
   - Identical batch format to parquet training
   - Same loss calculation
   - Same gradients and optimizer
   - Result: Equivalent training signal

3. **Real-Time Training**
   - Trains as conversations are added
   - Blocks waiting for conversations
   - No need to pre-process data
   - Immediate feedback loop

---

## Next Steps (Phase 3)

### 1. Training Controls UI
- Start/stop collaborative training button
- Pause/resume controls
- Queue status display
- Training progress monitoring

### 2. Material Loading UI
- Select material from library
- Load into conversation window
- Link conversations to materials
- Track progress through materials

---

## Success Criteria ✅

- ✅ HTTP queue client created
- ✅ Collaborative training script created
- ✅ Connects to exploration server
- ✅ Reads conversations from queue
- ✅ Converts to training batches
- ✅ Same training loop as base_train.py
- ✅ No breaking changes to existing functionality

---

**Status:** Phase 2 Complete - Ready for Phase 3 (UI Controls)


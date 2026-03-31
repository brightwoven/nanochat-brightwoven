# Collaborative Training Implementation Plan

**Date:** 2025-12-22  
**Status:** Design Phase  
**Goal:** Redesign training to be real-time, collaborative, conversation-based

---

## Understanding Current Training

### Batch Format
- **Input:** `x` - shape `(B, T)` - token IDs
- **Target:** `y` - shape `(B, T)` - token IDs (shifted by 1)
- **B:** batch size (e.g., 32)
- **T:** sequence length (e.g., 2048)
- **needed_tokens:** `B * T + 1` (extra token for target)

### Data Flow (Current)
1. Parquet files → document batches (list of text strings)
2. Tokenize documents → token lists
3. Accumulate tokens in buffer until `needed_tokens`
4. Create `x` and `y` tensors from buffer
5. Yield batch to training loop

### Training Loop (Current)
```python
for step in range(num_steps):
    x, y, state = next(train_loader)  # Get batch
    loss = model(x, y)                 # Forward pass
    loss.backward()                    # Backward pass
    optimizer.step()                   # Update weights
    if step % 100 == 0:
        pause_for_self_play()
```

---

## New Collaborative Training Design

### Core Concept
**Conversations ARE the training data.** Instead of parquet files, we:
1. Load material into conversation
2. Discuss it together
3. Convert conversations to same batch format
4. Feed to same training loop
5. Maintain steady training signal

### Architecture: Hybrid Data Loader

**Option: Conversation Queue + Hybrid Loader**

```python
# Conversation queue (shared between UI and training)
conversation_queue = Queue()

# Hybrid data loader
def hybrid_data_loader(B, T, mode="collaborative"):
    if mode == "collaborative":
        # Feed from conversation queue
        return conversation_data_loader(B, T, conversation_queue)
    else:
        # Feed from parquet (existing)
        return tokenizing_distributed_data_loader_with_state(B, T, "train")
```

### Conversation → Batch Conversion

**Step 1: Format Conversation**
```
User: [material text here]
Assistant: [model's questions/thoughts]
User: [discussion]
Assistant: [more discussion]
...
```

**Step 2: Tokenize**
- Same tokenizer as parquet
- Same BOS token prepending
- Same tokenization process

**Step 3: Create Batches**
- Same format: `(B, T)` tensors
- Same sequence length T
- Same batch size B
- Same target shifting

**Step 4: Feed to Training**
- Same training loop
- Same loss calculation
- Same gradient updates
- Same optimizer

---

## Implementation Plan

### Phase 1: Conversation Data Loader

**File:** `nanochat/conversation_dataloader.py`

```python
def conversation_data_loader(B, T, conversation_queue, tokenizer=None):
    """
    Create training batches from conversation queue.
    
    Same interface as tokenizing_distributed_data_loader_with_state:
    - Yields (x, y) tensors
    - Same shape: (B, T)
    - Same format as parquet loader
    """
    needed_tokens = B * T + 1
    token_buffer = deque()
    
    while True:
        # Wait for conversations in queue
        while len(token_buffer) < needed_tokens:
            # Get conversation from queue (blocking)
            conversation = conversation_queue.get()
            
            # Format as text
            text = format_conversation(conversation)
            
            # Tokenize
            tokens = tokenizer.encode(text, prepend=bos_token)
            
            # Add to buffer
            token_buffer.extend(tokens)
        
        # Create batch (same as parquet loader)
        x, y = create_batch_from_buffer(token_buffer, B, T)
        yield x, y
```

### Phase 2: Conversation Queue Management

**Backend:** `scripts/exploration_server.py`
- Add conversation queue
- Add endpoint to add conversations to queue
- Track conversation state

**Frontend:** `nanochat/exploration_ui.html`
- When conversation saved → add to queue
- When material discussed → add to queue
- Link conversations to materials

### Phase 3: Hybrid Training Mode

**File:** `scripts/collaborative_train.py` (new)

```python
# New training script for collaborative mode
# Same as base_train.py but:
# - Uses conversation_data_loader instead of parquet loader
# - Can pause/resume based on conversation state
# - Real-time training as conversations happen
```

### Phase 4: Real-Time Training Interface

**UI Features:**
1. Material selector (from library)
2. Load material into conversation
3. "Start Collaborative Training" button
4. Training status during conversation
5. Pause/resume controls
6. Memory anchoring UI
7. Progress tracking

---

## Key Design Decisions

### 1. **Training Frequency**
- **Option A:** Train after each conversation (real-time)
- **Option B:** Batch multiple conversations, train periodically
- **Recommendation:** Option B - batch every N conversations or every M minutes

### 2. **Sequence Length**
- **Same as parquet:** T = 2048 (or whatever max_seq_len is)
- Conversations may be shorter → pad or combine multiple conversations
- Conversations may be longer → split into multiple sequences

### 3. **Batch Size**
- **Same as parquet:** B = device_batch_size
- May need to combine multiple conversations to fill batch

### 4. **Loss Calculation**
- **Exactly the same:** Standard language modeling loss
- No special treatment for conversations

### 5. **Gradient Updates**
- **Same optimizer:** Same learning rate, same schedule
- Same gradient clipping, same everything

### 6. **Pausing**
- **Manual pause:** User clicks "Pause Training"
- **Automatic pause:** When conversation ends, pause for discussion
- **Resume:** User clicks "Resume" or starts new conversation

### 7. **Memory Anchoring**
- **Automatic:** When key concepts discussed, create memory
- **Manual:** User can create memory during conversation
- **Link:** Memories linked to material sections

---

## Data Flow (New)

```
Library Material
    ↓
Load into Conversation Window
    ↓
User + Model Discuss
    ↓
Conversation Saved
    ↓
Add to Conversation Queue
    ↓
Conversation Data Loader
    ↓
Tokenize → Create Batches
    ↓
Training Loop (same as before)
    ↓
Model Updates
    ↓
Continue Conversation
```

---

## Files to Create/Modify

### New Files
1. `nanochat/conversation_dataloader.py` - Conversation → batch converter
2. `scripts/collaborative_train.py` - Collaborative training script
3. `nanochat/conversation_queue.py` - Queue management

### Modified Files
1. `scripts/exploration_server.py` - Add conversation queue, endpoints
2. `nanochat/exploration_ui.html` - Add collaborative training UI
3. `scripts/base_train.py` - Maybe add hybrid mode option

---

## Success Criteria

- ✅ Conversations can be converted to training batches
- ✅ Batch format identical to parquet batches
- ✅ Training signal equivalent (same loss, gradients)
- ✅ Can train in real-time during conversations
- ✅ Can pause/resume training
- ✅ Material selection and loading works
- ✅ Memory anchoring works
- ✅ Multiple conversation windows supported
- ✅ Steady training signal maintained

---

## Next Steps

1. **Design conversation → batch converter** (Phase 1)
2. **Implement conversation queue** (Phase 2)
3. **Create hybrid training mode** (Phase 3)
4. **Build UI for collaborative training** (Phase 4)
5. **Test training signal equivalence** (verification)

---

**Status:** Ready to implement Phase 1


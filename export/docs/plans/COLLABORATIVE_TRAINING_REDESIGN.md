# Collaborative Training Redesign

**Date:** 2025-12-22  
**Status:** Planning  
**Goal:** Redesign training to be real-time, collaborative, conversation-based

---

## Current Training (Batch Mode)

**How it works:**
1. Load parquet files → tokenize → create batches
2. Train for N steps (e.g., 100)
3. Pause → self-play → check understanding → check bias
4. Continue training
5. Benchmark at end

**Training signal:** Steady stream of tokenized text from parquet files

---

## New Training (Collaborative Mode)

**How it should work:**
1. User picks material from library (novel, textbook, concept)
2. Load material into conversation window
3. Model and user discuss it together in real-time
4. Model asks questions, explores concepts
5. Conversations become training data (same format as parquet batches)
6. Training happens in real-time as we discuss
7. Knowledge anchored in memory constellation
8. Open new conversation windows to continue
9. Maintain steady training signal (same as parquet training)

---

## Key Requirements

### 1. **Material Selection & Loading**
- Pick section from library
- Load into conversation window
- Model can see the text
- Both can discuss it

### 2. **Real-Time Training from Conversations**
- Conversations become training batches
- Same tokenization and batch format as parquet
- Training happens as we discuss (or in small chunks)
- Maintain steady training signal

### 3. **Question-Asking & Exploration**
- Model can ask questions about what it's learning
- Repetition is okay (per philosophy)
- Explore concepts together
- Build understanding incrementally

### 4. **Memory Anchoring**
- Anchor key concepts in memory constellation
- Link memories to material sections
- Build knowledge graph as we learn

### 5. **Multi-Conversation Windows**
- Open new conversations to continue
- Each conversation can be a training session
- Link conversations to materials
- Track progress through material

### 6. **Training Signal Consistency**
- Same batch format as parquet training
- Same loss calculation
- Same gradient updates
- Same training mechanics
- Just different data source (conversations vs parquet)

---

## Architecture Design

### Training Data Source Options

**Option A: Conversation Queue**
- Conversations saved to queue
- Training loop processes queue
- Convert conversations to batches
- Train on batches
- Real-time: process as conversations happen

**Option B: Hybrid Mode**
- Can switch between parquet mode and conversation mode
- Conversation mode: feed from conversation queue
- Parquet mode: feed from parquet files (existing)
- Same training loop, different data source

**Option C: Streaming Conversations**
- Conversations stream directly into training
- Tokenize on-the-fly
- Create batches from conversation stream
- Train immediately

---

## Implementation Plan

### Phase 1: Conversation → Training Data Pipeline
1. Create conversation batch generator
2. Convert conversations to same format as parquet batches
3. Integrate with existing training loop
4. Test that training signal is equivalent

### Phase 2: Real-Time Training Interface
1. Material selection UI
2. Load material into conversation
3. Real-time training toggle
4. Training status during conversation
5. Memory anchoring UI

### Phase 3: Multi-Conversation Support
1. Conversation windows for different materials
2. Link conversations to materials
3. Track progress through materials
4. Resume conversations

### Phase 4: Training Signal Verification
1. Compare loss curves (parquet vs conversation)
2. Verify gradient updates are equivalent
3. Ensure steady training signal
4. Benchmark comparison

---

## Technical Details

### Conversation → Batch Format

**Parquet format:**
- Tokenized text sequences
- Batches of sequences
- Fixed sequence length (T)
- Batch size (B)

**Conversation format:**
- User: "..."
- Assistant: "..."
- Need to convert to: tokenized sequences

**Conversion:**
1. Format conversation as text
2. Tokenize (same tokenizer as parquet)
3. Split into sequences of length T
4. Create batches of size B
5. Feed to training loop (same as parquet)

### Training Loop Integration

**Current:**
```python
for step in range(num_steps):
    batch = next(parquet_loader)  # Get batch from parquet
    loss = train_step(batch)      # Train on batch
    if step % 100 == 0:
        pause_for_self_play()
```

**New:**
```python
conversation_queue = []
for step in range(num_steps):
    # Get batch from conversation queue OR parquet (hybrid)
    if conversation_queue:
        batch = next(conversation_loader)  # From conversations
    else:
        batch = next(parquet_loader)       # From parquet (fallback)
    loss = train_step(batch)               # Same training step
    if step % 100 == 0:
        pause_for_self_play()
```

---

## Questions to Answer

1. **Training frequency:** Train after each conversation? Or batch multiple conversations?
2. **Sequence length:** Same as parquet (T)? Or adjust for conversations?
3. **Batch size:** Same as parquet (B)? Or adjust?
4. **Loss calculation:** Exactly the same? Or conversation-specific?
5. **Gradient updates:** Same optimizer? Same learning rate?
6. **Pausing:** How to pause for discussion? Manual? Automatic?
7. **Memory anchoring:** When to create memories? Automatic? Manual?

---

## Success Criteria

- ✅ Conversations can be converted to training batches
- ✅ Training signal is equivalent to parquet training
- ✅ Can train in real-time during conversations
- ✅ Model can ask questions and explore
- ✅ Knowledge anchored in memory constellation
- ✅ Multiple conversation windows supported
- ✅ Steady training signal maintained

---

**Status:** Ready to design and implement


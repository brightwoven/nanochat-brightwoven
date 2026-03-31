# Collaborative Training - Next Steps

**Date:** 2025-12-22  
**Status:** Design Complete, Ready for Implementation  
**Goal:** Implement collaborative training system

---

## What We've Designed

### 1. Conversation Data Loader ✅
- **File:** `nanochat/conversation_dataloader.py` (created)
- Converts conversations to same batch format as parquet
- Same interface: `(inputs, targets, state_dict)`
- Same shape: `(B, T)` tensors
- Same tokenization process

### 2. Training Signal Equivalence ✅
- Same batch format
- Same loss calculation
- Same gradient updates
- Same optimizer
- **Result:** Identical training signal to parquet training

---

## What Needs to Be Built

### Phase 1: Conversation Queue System
1. **Backend Queue** (`scripts/exploration_server.py`)
   - Shared conversation queue
   - Endpoint to add conversations
   - Queue status endpoint

2. **Frontend Integration** (`nanochat/exploration_ui.html`)
   - When conversation saved → add to queue
   - When material discussed → add to queue
   - Queue status display

### Phase 2: Hybrid Training Mode
1. **New Training Script** (`scripts/collaborative_train.py`)
   - Uses `conversation_data_loader` instead of parquet loader
   - Same training loop as `base_train.py`
   - Can pause/resume based on conversation state
   - Real-time training as conversations happen

2. **Training Controls**
   - Start/stop collaborative training
   - Pause for discussion
   - Resume training
   - Status display

### Phase 3: Material Integration
1. **Material Loading UI**
   - Select material from library
   - Load into conversation window
   - Display material text
   - Model can see and discuss

2. **Memory Anchoring**
   - Auto-create memories during discussion
   - Link memories to material sections
   - Build knowledge graph

### Phase 4: Multi-Conversation Support
1. **Conversation Windows**
   - Multiple conversations for different materials
   - Link conversations to materials
   - Track progress through materials
   - Resume conversations

---

## Implementation Priority

### Immediate (Core Functionality)
1. ✅ Conversation data loader (DONE)
2. ⏳ Conversation queue system
3. ⏳ Hybrid training script
4. ⏳ Basic UI for starting collaborative training

### Next (Enhanced Features)
5. Material loading UI
6. Memory anchoring
7. Multi-conversation windows
8. Progress tracking

---

## Key Design Decisions Made

1. **Batch Format:** Identical to parquet (same B, T, tokenization)
2. **Training Signal:** Same loss, gradients, optimizer
3. **Queue System:** Blocking queue, waits for conversations
4. **Frequency:** Train as conversations are added (real-time)
5. **Pausing:** Manual pause/resume controls

---

## Questions to Resolve

1. **Training Mode Selection:**
   - Separate script (`collaborative_train.py`)?
   - Or add mode flag to `base_train.py`?
   - **Recommendation:** Separate script for clarity

2. **Queue Management:**
   - In-memory queue (lost on restart)?
   - Or persistent queue (survives restart)?
   - **Recommendation:** Start with in-memory, add persistence later

3. **Conversation Format:**
   - Include material text in conversation?
   - Or just discussion?
   - **Recommendation:** Include material + discussion

4. **Training Frequency:**
   - Train after each conversation?
   - Or batch multiple conversations?
   - **Recommendation:** Batch multiple (more efficient)

---

## Testing Plan

1. **Unit Test:** Conversation → batch conversion
2. **Integration Test:** Queue → loader → training loop
3. **Equivalence Test:** Compare loss curves (parquet vs conversation)
4. **End-to-End Test:** Full collaborative training session

---

**Status:** Ready to implement Phase 1 (Conversation Queue System)


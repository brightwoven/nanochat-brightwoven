# Collaborative Training Architecture Decision

**Date:** 2025-12-22  
**Status:** Design Decision  
**Issue:** Training script runs in separate process, can't access in-memory queue

---

## Problem

- **Exploration Server:** Runs in one process, has `app.state.conversation_queue` (in-memory)
- **Training Script:** Runs in separate process (via `start_training.sh`)
- **Data Loader:** Needs a `Queue` object to read from

**Challenge:** How does the training script access the queue?

---

## Solution Options

### Option A: HTTP-Based Queue Client ✅ (RECOMMENDED)

**Approach:**
- Add endpoint: `GET /exploration/training/queue/get-next` (returns next conversation)
- Create `conversation_queue_client.py` that provides Queue-like interface
- Client fetches from HTTP, data loader uses it like a normal Queue

**Pros:**
- ✅ Simple HTTP interface
- ✅ Works across processes
- ✅ Queue stays in exploration server
- ✅ Can monitor/control via server

**Cons:**
- ⚠️ Network overhead (but minimal for localhost)
- ⚠️ Need to handle server not running

**Implementation:**
```python
# nanochat/conversation_queue_client.py
class HTTPConversationQueue:
    """Queue-like interface that fetches from HTTP."""
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get(self, timeout=60):
        """Get next conversation from server."""
        response = self.session.get(
            f"{self.base_url}/exploration/training/queue/get-next",
            timeout=timeout
        )
        if response.status_code == 204:  # No content (queue empty)
            raise Empty("Queue is empty")
        return response.json()
    
    def qsize(self):
        """Get queue size."""
        response = self.session.get(
            f"{self.base_url}/exploration/training/queue/status"
        )
        return response.json()["queue_size"]
```

### Option B: File-Based Queue

**Approach:**
- Write conversations to file (JSONL)
- Training script reads from file
- Both processes can access same file

**Pros:**
- ✅ No network overhead
- ✅ Persistent (survives restarts)
- ✅ Simple file I/O

**Cons:**
- ⚠️ File locking complexity
- ⚠️ Need to manage file rotation
- ⚠️ Slower than in-memory

### Option C: Shared Memory Queue

**Approach:**
- Use `multiprocessing.Queue` with shared memory
- Both processes access same queue

**Pros:**
- ✅ Fast (shared memory)
- ✅ Native Queue interface

**Cons:**
- ⚠️ Complex setup (need to share queue object)
- ⚠️ Requires both processes to start together
- ⚠️ Doesn't work if training starts separately

---

## Decision: Option A (HTTP-Based) ✅

**Why:**
1. **Flexibility:** Training can start/stop independently
2. **Simplicity:** Standard HTTP interface
3. **Monitoring:** Can check queue status via UI
4. **Future-proof:** Can add features like priority, filtering

---

## Implementation Plan

### Step 1: Add HTTP Endpoint
```python
@app.get("/exploration/training/queue/get-next")
async def get_next_conversation(timeout: int = 60):
    """Get next conversation from queue (for training script)."""
    try:
        conversation = app.state.conversation_queue.get(timeout=timeout)
        return conversation
    except Empty:
        raise HTTPException(status_code=204, detail="Queue is empty")
```

### Step 2: Create Queue Client
**File:** `nanochat/conversation_queue_client.py`
- HTTPConversationQueue class
- Queue-like interface
- Handles timeouts, errors

### Step 3: Update Training Script
**File:** `scripts/collaborative_train.py`
- Use HTTPConversationQueue instead of direct Queue
- Pass to conversation_data_loader
- Rest of training loop same as base_train.py

---

## Testing Strategy

1. **Phase 1 Test (Now):**
   - Start exploration server
   - Save conversation via UI
   - Check queue status endpoint
   - Verify conversation added

2. **Phase 2 Test (After Implementation):**
   - Start exploration server
   - Add conversations to queue
   - Start training script
   - Verify training reads from queue
   - Check training batches are correct

---

## Next Steps

1. ✅ Test Phase 1 (queue system)
2. ⏳ Add HTTP endpoint for getting conversations
3. ⏳ Create HTTPConversationQueue client
4. ⏳ Build collaborative_train.py
5. ⏳ Test end-to-end

---

**Status:** Ready to test Phase 1, then implement Phase 2 with HTTP approach


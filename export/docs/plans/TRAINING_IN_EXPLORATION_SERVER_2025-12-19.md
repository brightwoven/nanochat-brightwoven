# Training Through Exploration Server

**Date:** 2025-12-19  
**Concept:** Run training through exploration server, view terminal output in UI

---

## Vision

**What we want:**
- Training runs as subprocess of exploration server
- Terminal output streams to UI in real-time
- Can start/stop training from UI
- See all training logs in browser
- No need for separate terminal window

**Benefits:**
- Everything in one place
- Easy to monitor training
- Can control training from UI
- Better for remote access

---

## Current State

**How training works now:**
- Training runs as separate process (`base_train.py`)
- Output goes to `/tmp/base_training.log`
- Exploration server reads training state JSON
- No direct connection between them

**How exploration server works:**
- FastAPI server with WebSocket/SSE support
- Already has streaming endpoints (chat)
- Can read training state file
- Can spawn subprocesses

---

## Implementation Options

### Option 1: Training as Subprocess (Recommended)

**How it works:**
- Exploration server spawns training as subprocess
- Captures stdout/stderr
- Streams output to UI via WebSocket/SSE
- Training writes to log file as before

**Pros:**
- Full control over training process
- Can start/stop from UI
- Real-time output streaming
- Training still writes logs independently

**Cons:**
- Exploration server must stay running
- More complex process management

**Implementation:**
```python
# In exploration_server.py
import subprocess
import asyncio
from fastapi import WebSocket

training_process = None
training_log_queue = asyncio.Queue()

async def start_training(config):
    global training_process
    training_process = subprocess.Popen(
        ['python', '-m', 'scripts.base_train', *config_args],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1  # Line buffered
    )
    
    # Stream output
    async def stream_output():
        while training_process.poll() is None:
            line = training_process.stdout.readline()
            if line:
                await training_log_queue.put(line)
                # Also write to log file
                with open('/tmp/base_training.log', 'a') as f:
                    f.write(line)
    
    asyncio.create_task(stream_output())

@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket):
    await websocket.accept()
    while True:
        line = await training_log_queue.get()
        await websocket.send_text(line)
```

**UI Side:**
```javascript
// Terminal-like view in exploration UI
const logWebSocket = new WebSocket('ws://localhost:8001/training/logs');
const terminalDiv = document.getElementById('trainingTerminal');

logWebSocket.onmessage = (event) => {
    const line = event.data;
    terminalDiv.innerHTML += escapeHtml(line) + '\n';
    terminalDiv.scrollTop = terminalDiv.scrollHeight;
};
```

---

### Option 2: Tail Log File (Simpler)

**How it works:**
- Training runs independently (as now)
- Exploration server tails `/tmp/base_training.log`
- Streams new lines to UI

**Pros:**
- Simpler - no process management
- Training can run independently
- Works even if server restarts

**Cons:**
- Can't start/stop training from UI
- Must start training separately
- Slight delay (file I/O)

**Implementation:**
```python
# In exploration_server.py
import asyncio
from pathlib import Path

async def tail_log_file(log_path, queue):
    """Tail a log file and put new lines in queue."""
    log_file = Path(log_path)
    if not log_file.exists():
        await asyncio.sleep(1)
        return
    
    with open(log_path, 'r') as f:
        # Seek to end
        f.seek(0, 2)
        
        while True:
            line = f.readline()
            if line:
                await queue.put(line)
            else:
                await asyncio.sleep(0.1)  # Small delay

@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket):
    await websocket.accept()
    log_queue = asyncio.Queue()
    
    # Start tailing log file
    asyncio.create_task(tail_log_file('/tmp/base_training.log', log_queue))
    
    while True:
        line = await log_queue.get()
        await websocket.send_text(line)
```

---

### Option 3: Hybrid Approach (Best of Both)

**How it works:**
- Can start training from UI (Option 1)
- Can also tail existing log file (Option 2)
- UI shows both options

**Pros:**
- Flexible - works both ways
- Can start new training or monitor existing
- Best user experience

**Cons:**
- More complex to implement
- Need to handle both cases

---

## Recommended Approach: Option 3 (Hybrid)

**Why:**
- Maximum flexibility
- Can start training from UI
- Can also monitor training started elsewhere
- Best user experience

**Implementation Plan:**

### Phase 1: Log Streaming (Tail File)
1. Add WebSocket endpoint for log streaming
2. Tail `/tmp/base_training.log` file
3. Stream to UI
4. Add terminal view in UI

### Phase 2: Training Control
1. Add endpoint to start training
2. Spawn training as subprocess
3. Stream output in real-time
4. Add start/stop buttons in UI

### Phase 3: Integration
1. Combine both approaches
2. UI detects if training is running
3. Shows appropriate controls
4. Seamless experience

---

## UI Design

### Terminal View Component

**Location:** New tab or panel in exploration UI

**Features:**
- Terminal-like display (monospace font, dark background)
- Auto-scroll to bottom
- Clear button
- Pause/resume scrolling
- Filter/search
- Copy selected text

**Design:**
```
┌─────────────────────────────────────────┐
│ Training Terminal              [Clear]  │
├─────────────────────────────────────────┤
│ Step 1000 | Loss: 3.456                 │
│ Step 1001 | Loss: 3.452                 │
│ Step 1002 | Loss: 3.448                 │
│ ...                                      │
│ [Auto-scroll: ✓] [Pause]                │
└─────────────────────────────────────────┘
```

### Training Control Panel

**Features:**
- Start training button
- Stop training button
- Training status indicator
- Configuration form (optional)
- View logs button

---

## Technical Considerations

### GPU/CPU Setup

**Question:** Will this work with your GPU/CPU setup?

**Answer:** Yes! Here's why:

1. **Training subprocess:**
   - Runs independently
   - Uses GPU/CPU as configured
   - No interference with exploration server

2. **Exploration server:**
   - Can run on CPU
   - Only needs GPU for chat (if enabled)
   - Can use CPU offloading

3. **Resource management:**
   - Training gets priority for GPU
   - Exploration server can use CPU
   - Or: Exploration server uses GPU only when chatting

**Your setup:**
- Training: Uses GPU ✅
- Exploration server: Can use CPU for serving, GPU only when chatting ✅
- Both can coexist ✅

### Process Management

**Challenges:**
- Need to handle training process lifecycle
- Signal handling (SIGTERM, SIGINT)
- Clean shutdown
- Error recovery

**Solutions:**
- Use `subprocess.Popen` with proper signal handling
- Store process reference
- Handle cleanup on server shutdown
- Restart training if it crashes (optional)

### Log File Management

**Considerations:**
- Log file can get large
- Need rotation or truncation
- Multiple training runs = multiple logs

**Solutions:**
- Rotate logs (keep last N runs)
- Or: One log file, append mode
- Or: Timestamped log files
- UI can show "latest" or select specific run

---

## Implementation Details

### Backend (exploration_server.py)

**New endpoints:**
```python
@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket):
    """Stream training logs via WebSocket."""
    # Tail log file and stream to client
    pass

@app.post("/training/start")
async def start_training(config: TrainingConfig):
    """Start training process."""
    # Spawn training subprocess
    # Return process info
    pass

@app.post("/training/stop")
async def stop_training():
    """Stop training process."""
    # Send SIGTERM to training process
    # Wait for clean shutdown
    pass

@app.get("/training/status")
async def training_status():
    """Get training process status."""
    # Check if process is running
    # Return status
    pass
```

### Frontend (exploration_ui.html)

**New components:**
- Terminal view (monospace, scrollable)
- Training control panel
- Log streaming via WebSocket
- Status indicators

**JavaScript:**
```javascript
// WebSocket connection for logs
let logWebSocket = null;

function connectTrainingLogs() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    logWebSocket = new WebSocket(`${protocol}//${window.location.host}/training/logs`);
    
    logWebSocket.onmessage = (event) => {
        appendToTerminal(event.data);
    };
    
    logWebSocket.onerror = (error) => {
        console.error('Log stream error:', error);
    };
    
    logWebSocket.onclose = () => {
        // Reconnect after delay
        setTimeout(connectTrainingLogs, 1000);
    };
}

function appendToTerminal(text) {
    const terminal = document.getElementById('trainingTerminal');
    terminal.textContent += text;
    terminal.scrollTop = terminal.scrollHeight;
}
```

---

## Benefits

**For User:**
- ✅ Everything in one place (browser)
- ✅ Real-time training output
- ✅ Can start/stop training from UI
- ✅ No need for terminal window
- ✅ Easy to monitor remotely

**For System:**
- ✅ Better integration
- ✅ Centralized control
- ✅ Easier to manage
- ✅ Better UX

---

## Potential Issues & Solutions

### Issue 1: Training Process Dies

**Solution:**
- Monitor process health
- Show error in UI
- Allow restart from UI

### Issue 2: Log File Missing

**Solution:**
- Check if file exists
- Show message if not found
- Create file if starting training

### Issue 3: WebSocket Connection Drops

**Solution:**
- Auto-reconnect logic
- Show connection status
- Buffer logs if disconnected

### Issue 4: Large Log Files

**Solution:**
- Only stream recent lines (last 1000)
- Or: Stream from current position
- Or: Truncate old logs

---

## Testing Strategy

**Phase 1 Testing:**
- Start training manually
- Verify log streaming works
- Check UI updates correctly

**Phase 2 Testing:**
- Start training from UI
- Verify process starts correctly
- Check output streams

**Phase 3 Testing:**
- Stop training from UI
- Verify clean shutdown
- Check logs are saved

---

## Next Steps

1. **Start with Phase 1** (log tailing)
   - Simplest to implement
   - Low risk
   - Immediate value

2. **Test thoroughly**
   - Verify streaming works
   - Check performance
   - Test with real training

3. **Add Phase 2** (training control)
   - More complex
   - Requires process management
   - Higher value

4. **Iterate based on feedback**
   - See what works
   - Improve based on usage
   - Add features as needed

---

## Conclusion

**Yes, this is definitely possible!** And it would be really useful.

**Recommended approach:**
- Start with log tailing (simple, low risk)
- Add training control later (more complex, higher value)
- Hybrid approach gives best flexibility

**Your GPU/CPU setup:**
- ✅ Will work fine
- Training uses GPU
- Exploration server can use CPU (or GPU when chatting)
- No conflicts

**Benefits:**
- Everything in browser
- Real-time monitoring
- Better UX
- Easier remote access

Want me to start implementing Phase 1 (log tailing)? It's straightforward and would give you immediate value!

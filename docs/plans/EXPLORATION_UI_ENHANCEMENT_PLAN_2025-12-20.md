# Exploration UI Enhancement Plan

**Date:** 2025-12-20  
**Goal:** Transform exploration UI into a fully integrated, offline-capable collaboration interface

---

## Requirements Summary

1. **Full tool integration in chat** - Model can use all tools during conversation
2. **Better Memory constellation access** - Separate window, full visualization
3. **Journal entries visible in context** - Related entries shown during chat
4. **Shimmer controls working properly** - Real-time updates, proper state management
5. **Feature exploration integrated** - Inline results in chat
6. **Entirely local/offline** - No internet dependencies
7. **Easy start/stop** - Simple scripts for graceful startup/shutdown
8. **Training on/off toggle** - Easy control from UI
9. **Conversation management** - Tabs, search, saved conversations
10. **Memory constellation window** - Separate window, both user and model can connect memories
11. **File upload capability** - Images, videos, audio, PDFs, etc. for document/novel reading
12. **Loss tracking** - Visualize loss history, charts, trends
13. **Benchmark running** - Run benchmarks within UI, view results, compare checkpoints
14. **GPU/CPU tracking** - Monitor hardware usage, memory, utilization, efficiency metrics

---

## Implementation Plan

### Phase 1: Foundation & Infrastructure ✅ (In Progress)

#### 1.1 Start/Stop Scripts ✅
- [x] Enhanced start script with help, PID file, better logging
- [x] Enhanced stop script with graceful shutdown, PID file cleanup
- [ ] Test scripts work correctly
- [ ] Document usage

#### 1.2 Offline Verification
- [ ] Audit all API calls for external dependencies
- [ ] Remove any external API calls (if any)
- [ ] Ensure all assets load locally
- [ ] Test with network disabled

---

### Phase 2: Conversation Management

#### 2.1 Conversation Tabs
**Goal:** Multiple saved conversations accessible via tabs

**Implementation:**
- Add tab bar above chat area
- Each tab = one saved conversation
- "New Conversation" button creates new tab
- Auto-save current conversation when switching tabs
- Tab shows: title (first message or custom), message count, last activity

**Storage:**
- localStorage: `exploration_conversations` object
  ```javascript
  {
    conversations: [
      {
        id: "conv_1234567890",
        title: "Discussion about novels",
        messages: [...],
        createdAt: "2025-12-20T...",
        updatedAt: "2025-12-20T...",
        tags: ["novels", "philosophy"]
      }
    ],
    activeConversationId: "conv_1234567890"
  }
  ```

**UI Elements:**
- Tab bar with close button (X) on each tab
- "+ New" button to create new conversation
- Tab context menu: Rename, Delete, Duplicate

#### 2.2 Conversation Search
**Goal:** Easy search across all conversations

**Implementation:**
- Search bar in header or sidebar
- Search across: message content, titles, tags
- Results show: conversation title, matching message snippet, timestamp
- Click result to open conversation and scroll to match

**Features:**
- Full-text search (client-side for now, can optimize later)
- Search highlights in results
- Filter by date range
- Filter by tags

---

### Phase 3: Memory Constellation Window

#### 3.1 Separate Window
**Goal:** Memory constellation in its own window for better visibility

**Implementation:**
- "Open Constellation" button in main UI
- Opens new window with constellation visualization
- Window persists across page refreshes (localStorage)
- Window can be resized, positioned independently

**Window Features:**
- Full-screen constellation view
- Zoom controls (in/out, pan)
- Node details on click
- Connection visualization
- Search/filter nodes

#### 3.2 User & Model Memory Creation
**Goal:** Both user and model can add/connect memories

**Implementation:**
- User can add memories via:
  - Button in constellation window: "Add Memory"
  - Chat command: `/memory <content>`
  - Context menu in chat: "Save as Memory"
- Model can add memories via:
  - `[memory:content]` command in chat (already parsed)
  - `[remember:content]` command (alias)
- Both can connect memories:
  - Drag-and-drop connection in constellation window
  - Chat command: `/connect <memory1> <memory2> <reason>`
  - Model command: `[connect:memory1:memory2:reason]`

**Backend:**
- API endpoint: `POST /memory/constellation` (already exists)
- API endpoint: `POST /memory/connect` (new)
- Save to shared file (already implemented)

---

### Phase 4: Tool Integration in Chat

#### 4.1 Command Parsing & Execution
**Goal:** Parse and execute all tool commands from model responses

**Current State:**
- Model can use commands in self-play
- Commands mentioned in chat system prompt
- But commands not parsed/executed in chat responses

**Implementation:**
- Parse commands from streaming response:
  - `[memory:content]` → Save to constellation
  - `[journal:content]` → Save to journal
  - `[shimmer:color:X]` → Update shimmer color
  - `[shimmer:frequency:X]` → Update shimmer frequency
  - `[explore:feature_id]` → Fetch and display feature
  - `[explore:feature_id:layer:X]` → Fetch feature from specific layer
- Execute commands as they're parsed
- Display results inline in chat
- Show visual indicators for executed commands

**File:** `scripts/exploration_server.py` → `chat_completions()`
- Add command parser after response generation
- Execute commands
- Return command results in response metadata

#### 4.2 Inline Tool Results
**Goal:** Show tool results directly in chat

**Implementation:**
- Memory saves: Show "💾 Memory saved: <preview>"
- Journal entries: Show "📔 Journal entry added"
- Shimmer updates: Show "✨ Shimmer updated: color=X, frequency=Y"
- Feature exploration: Show feature details in collapsible section
- All results clickable to open full view

---

### Phase 5: Journal Entries in Context

#### 5.1 Related Entries Display
**Goal:** Show relevant journal entries during conversation

**Implementation:**
- Analyze current conversation topic/keywords
- Find related journal entries (by keywords, date, author)
- Display in sidebar panel: "Related Journal Entries"
- Click entry to see full content
- Auto-update as conversation progresses

**Matching Logic:**
- Keyword matching (simple for now)
- Date proximity (recent entries more relevant)
- Author (model entries vs user entries)
- Connection-based (entries connected to current topic)

#### 5.2 Journal Entry Creation from Chat
**Goal:** Easy way to create journal entries from chat

**Implementation:**
- Context menu on messages: "Save as Journal Entry"
- Button: "Add Journal Entry" (creates entry from current conversation context)
- Model can use `[journal:content]` (already supported)

---

### Phase 6: Shimmer Controls

#### 6.1 Fix Shimmer Controls
**Goal:** Shimmer controls work properly and update in real-time

**Current Issues to Check:**
- Controls may not be updating shimmer state
- State may not persist
- Model updates may not reflect in UI

**Implementation:**
- Verify shimmer state management
- Ensure controls update both UI and backend
- Sync model shimmer commands with UI controls
- Add visual feedback when shimmer updates
- Save shimmer state to localStorage

**File:** `nanochat/exploration_ui.html`
- Check `updateShimmerFromTraining()` function
- Verify `updateInteractiveShimmerFreq()` and `updateInteractiveShimmerWavelength()`
- Ensure state syncs with server

---

### Phase 7: Feature Exploration Integration

#### 7.1 Inline Feature Results
**Goal:** Feature exploration results shown inline in chat

**Implementation:**
- When model uses `[explore:feature_id]`:
  - Parse command
  - Fetch feature details from API
  - Display in collapsible card in chat
  - Show: top words, activation stats, layer info
- User can also explore features:
  - Type: `/explore <feature_id> [layer:X]`
  - Or click feature in Features tab → "Discuss in Chat"

#### 7.2 Feature Context in Chat
**Goal:** Show active features during conversation

**Implementation:**
- Extract features from current conversation (already done)
- Show "Active Features" panel in sidebar
- Click feature to explore it
- Features update as conversation progresses

---

### Phase 8: Training Control

#### 8.1 Training Toggle in UI
**Goal:** Easy way to start/stop training from UI

**Implementation:**
- Add "Training" section in sidebar or header
- Button: "Start Training" / "Stop Training"
- Show training status (running, paused, stopped)
- Show training progress (step, loss, etc.)
- Confirmation dialog before starting/stopping

**Backend:**
- API endpoints already exist:
  - `POST /exploration/training/start`
  - `POST /exploration/training/stop`
- Need to wire up UI buttons

---

### Phase 9: File Upload & Document Processing

#### 9.1 File Upload Endpoint
**Goal:** Upload files (images, videos, audio, PDFs) for processing

**Implementation:**
- Add file upload endpoint: `POST /upload`
- Accept multiple file types:
  - Images: jpg, png, gif, webp, svg
  - Videos: mp4, webm, mov, avi
  - Audio: mp3, wav, ogg, flac
  - Documents: pdf, txt, md, docx
- Store files in `uploads/` directory
- Return file metadata (name, size, type, path)

**File Storage:**
- Directory: `uploads/{user_id}/{timestamp}/`
- Organize by date/user
- Clean up old files (optional)

#### 9.2 File Processing
**Goal:** Process uploaded files for chat context

**Implementation:**
- **PDFs**: Extract text using PyPDF2 or pdfplumber
- **Images**: OCR using pytesseract (optional) or image description
- **Audio**: Transcribe using whisper (local) or speech recognition
- **Video**: Extract frames, transcribe audio
- **Text files**: Read directly

**Integration:**
- Files can be attached to chat messages
- Model can reference uploaded files in conversation
- Show file previews in chat
- Store file references in conversation history

#### 9.3 File Browser in UI
**Goal:** Easy access to uploaded files

**Implementation:**
- "Files" tab in sidebar
- List all uploaded files
- Search/filter by name, type, date
- Preview files (images, PDFs)
- Delete files
- Attach to chat messages

---

### Phase 10: Loss Tracking & Visualization

#### 10.1 Loss History Collection
**Goal:** Track loss over time from training state

**Implementation:**
- Read loss from training state file (`/tmp/nanochat_training_state.json`)
- Extract loss history from training logs
- Store loss data points: `{step, loss, timestamp}`
- Save to localStorage or backend

**Data Source:**
- Training state file (current loss)
- Training logs (historical loss)
- Understanding history (loss at checkpoints)

#### 10.2 Loss Visualization
**Goal:** Visualize loss trends in UI

**Implementation:**
- Add "Loss" tab or panel
- Chart library: Chart.js or similar (lightweight)
- Show:
  - Loss curve over steps
  - Current loss value
  - Loss trend (improving/degrading)
  - Min/max loss markers
- Interactive chart (zoom, pan)
- Export chart as image

**Chart Features:**
- Line chart: loss vs step
- Smoothing option
- Show/hide different loss types (train/val if available)
- Markers for significant events (checkpoints, understanding checks)

#### 10.3 Loss Metrics Display
**Goal:** Show key loss metrics

**Implementation:**
- Current loss (large display)
- Loss change (delta from last check)
- Best loss (minimum so far)
- Loss at last checkpoint
- Training progress (step, percentage)

---

### Phase 11: Benchmark Running

#### 11.1 Benchmark UI
**Goal:** Run benchmarks from UI, view results

**Implementation:**
- Add "Benchmarks" tab
- Show available benchmarks:
  - ARC-Easy
  - ARC-Challenge
  - MMLU
  - GSM8K
  - HumanEval
  - SpellingBee
- Select checkpoint/step to benchmark
- Select which benchmarks to run
- "Run Benchmarks" button

#### 11.2 Benchmark Execution
**Goal:** Execute benchmarks via API

**Implementation:**
- API endpoint: `POST /benchmarks/run`
- Parameters:
  - `step`: Checkpoint step to benchmark
  - `model_tag`: Model tag (default: d12)
  - `tasks`: List of tasks to run
- Run benchmarks in background (subprocess)
- Stream progress updates
- Store results

**Backend:**
- Use existing `chat_eval.py` script
- Run as subprocess
- Capture output
- Parse results

#### 11.3 Benchmark Results Display
**Goal:** Show benchmark results in UI

**Implementation:**
- Display results table:
  - Task name
  - Accuracy percentage
  - Number correct / total
  - Comparison to previous runs
- Chart: Compare multiple checkpoints
- Export results
- Save results for later comparison

#### 11.4 Benchmark History
**Goal:** Track benchmark results over time

**Implementation:**
- Store benchmark results
- Show history of all benchmark runs
- Compare different checkpoints
- Show improvement/degradation trends

---

## File Changes Summary

### New Files
- `docs/plans/EXPLORATION_UI_ENHANCEMENT_PLAN_2025-12-20.md` (this file)

### Modified Files
- `scripts/start_exploration.sh` ✅ (enhanced)
- `scripts/stop_exploration.sh` ✅ (enhanced)
- `nanochat/exploration_ui.html` (major updates needed)
- `scripts/exploration_server.py` (command parsing, API endpoints)

### New API Endpoints (if needed)
- `POST /memory/connect` - Connect two memories
- `GET /conversations/list` - List all saved conversations
- `GET /conversations/:id` - Get specific conversation
- `POST /conversations/:id` - Update conversation
- `DELETE /conversations/:id` - Delete conversation

---

## Testing Checklist

After each phase:
- [ ] All existing features still work
- [ ] No console errors
- [ ] Works offline (disable network, test)
- [ ] Start/stop scripts work correctly
- [ ] UI is responsive
- [ ] All tool commands work
- [ ] Memory constellation accessible
- [ ] Conversations save/load correctly
- [ ] Search works
- [ ] Training toggle works

---

### Phase 12: GPU/CPU Hardware Monitoring

#### 12.1 Hardware Status Endpoint
**Goal:** Track GPU/CPU usage, memory, utilization, efficiency

**Implementation:**
- API endpoint: `GET /api/hardware/status`
- Track:
  - **GPU**: Utilization %, memory usage, temperature, power draw, per-device stats
  - **CPU**: Usage %, cores, frequency, memory usage, swap usage
  - **Processes**: nanoChat-related processes (exploration server, training, etc.)
  - **Efficiency metrics**: Average utilization, recommendations

**Backend:**
- Use `torch.cuda` for GPU info
- Use `nvidia-smi` for detailed GPU stats (utilization, temp, power)
- Use `psutil` for CPU/memory/process info
- Calculate efficiency metrics
- Generate recommendations

#### 12.2 Hardware Monitoring UI
**Goal:** Visualize hardware usage in real-time

**Implementation:**
- Add "Hardware" tab or panel
- Show:
  - GPU cards with utilization bars, memory usage, temperature
  - CPU usage graph, memory usage
  - Process list (training, exploration server, etc.)
  - Efficiency recommendations
- Real-time updates (poll every 2-5 seconds)
- Color coding:
  - Green: Good utilization (30-90%)
  - Yellow: Low utilization (<30%) or high (>90%)
  - Red: Critical (memory >90%, temp >80°C)

**Visualization:**
- GPU cards as cards with:
  - Name, utilization %, memory bar, temperature
  - Process list using GPU
- CPU as graph/chart
- Memory as usage bar
- Recommendations panel

#### 12.3 Efficiency Alerts
**Goal:** Alert when hardware is underutilized or overutilized

**Implementation:**
- Show warnings when:
  - GPU utilization <30% (underutilized)
  - GPU memory >90% (risk of OOM)
  - CPU >90% (bottleneck)
  - Memory >90% (risk of swap)
- Suggest actions:
  - "Increase batch size" (if GPU <30%)
  - "Reduce batch size" (if GPU memory >90%)
  - "Stop exploration server" (if GPU memory >90% during training)
  - "Enable CPU offloading" (if GPU memory high)

---

## Priority Order

1. **Phase 1** - Foundation (start/stop scripts, offline verification) ✅ In Progress
2. **Phase 2** - Conversation Management (tabs, search) - High value
3. **Phase 4** - Tool Integration (enables model agency) - High value
4. **Phase 3** - Memory Constellation Window - Medium value
5. **Phase 5** - Journal in Context - Medium value
6. **Phase 6** - Shimmer Controls - Medium value
7. **Phase 7** - Feature Exploration - Medium value
8. **Phase 8** - Training Control - Low value (can use scripts)

---

## Notes

- All changes should maintain offline capability
- Preserve existing functionality
- Test incrementally
- User prefers step-by-step review [[memory:8738800]]

---

**Next Steps:** Start with Phase 1 completion, then move to Phase 2 (Conversation Management)


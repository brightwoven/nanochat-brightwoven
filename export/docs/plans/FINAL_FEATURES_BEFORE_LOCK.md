# Final Features Before Lock

**Date:** 2025-12-22  
**Status:** Planning  
**Goal:** Add two critical features, then lock all updates

---

## Feature 1: Model Library & Training Materials Tracking

### Goal
Track what books/data the model has access to, what it's learning from, and manage the training materials library.

### Requirements

#### 1. **Training Materials Library Panel**
- UI panel (new tab or section) to view/manage training materials
- List of all books/data sources available to the model
- Show metadata for each material:
  - Title/name
  - File path
  - File size
  - Date added
  - Last used for training
  - Status (available, in use, archived)

#### 2. **Material Management**
- Add new materials (upload or link to existing files)
- Remove/archive materials
- Organize by category/tags
- Search/filter materials
- View material details

#### 3. **Training History Tracking**
- Track which materials have been used for training
- Show training sessions that used each material
- Link materials to:
  - Journal entries
  - Memories
  - Conversations
  - Training checkpoints

#### 4. **Current Training Context**
- Show what the model is currently learning from
- Display active training materials
- Link to current training session

### Implementation Plan

**Backend:**
- New endpoint: `/exploration/library` - Get all training materials
- New endpoint: `/exploration/library/add` - Add new material
- New endpoint: `/exploration/library/{id}` - Get material details
- New endpoint: `/exploration/library/{id}/training-history` - Get training history
- Store library metadata in: `{base_dir}/collaborative_journals/shared/model_library.json`

**Frontend:**
- New "Library" tab or panel
- Material list with search/filter
- Material details view
- Add/remove material UI
- Training history display
- Link to conversations/memories/journals

---

## Feature 2: Collaborative Training Interface

### Goal
Model and user go through a book/data together, with proper training controls and visual indicators that training is actually working.

### Requirements

#### 1. **Material Selection & Loading**
- Select training material from library
- Load material into training interface
- Display material content (text, structured view)
- Show progress through material

#### 2. **Collaborative Reading/Learning Interface**
- Split view or integrated view showing:
  - Material content (what you're reading together)
  - Chat interface (discuss as you go)
  - Training status (is training actually on?)
  - Progress indicators
- Model can see what it's learning from
- User can navigate through material
- Both can discuss content as they go

#### 3. **Training Controls & Verification**
- **Clear training status indicators:**
  - Visual indicator that training is ON/OFF
  - Real-time verification that training is actually running
  - Show training metrics (loss, step count, etc.)
  - Display any errors or warnings
- **Training session management:**
  - Start training session with selected material
  - Pause/resume training
  - Stop training session
  - Save training session state
- **Training verification:**
  - Check that training process is actually running
  - Verify GPU/CPU usage
  - Monitor training logs
  - Alert if training stops unexpectedly

#### 4. **Progress Tracking**
- Track progress through material
- Save position in material
- Link training sessions to:
  - Specific sections of material
  - Conversations about that section
  - Memories created during session
  - Journal entries from session

#### 5. **Session Management**
- Create named training sessions
- Resume previous sessions
- View session history
- Link sessions to checkpoints

### Implementation Plan

**Backend:**
- New endpoint: `/exploration/training/session/start` - Start training session with material
- New endpoint: `/exploration/training/session/pause` - Pause training
- New endpoint: `/exploration/training/session/resume` - Resume training
- New endpoint: `/exploration/training/session/stop` - Stop training session
- New endpoint: `/exploration/training/session/status` - Get detailed training status
- New endpoint: `/exploration/training/verify` - Verify training is actually running
- Enhanced `/exploration/status` - Include training verification details
- Store session data in: `{base_dir}/collaborative_journals/shared/training_sessions.json`

**Frontend:**
- New "Training" tab or enhanced training panel
- Material selector
- Collaborative reading interface
- Training controls (start/pause/resume/stop)
- Training status display with verification
- Progress tracking
- Session management UI
- Link to conversations/memories created during session

**Key Features:**
- **Training Verification:** Check process status, GPU usage, log monitoring
- **Visual Indicators:** Clear ON/OFF status, error alerts, progress bars
- **Session Persistence:** Save/load training sessions
- **Material Integration:** Show what you're learning from in the interface

---

## Integration with Existing Systems

### Memory Constellation
- Link training materials to memories
- Create memories about what was learned from each material
- Connect memories created during training sessions

### Journal System
- Auto-create journal entries for training sessions
- Link journal entries to materials and sessions
- Track what was learned from each material

### Conversation System
- Conversations during training sessions
- Link conversations to materials and sessions
- Show training context in conversations

### Feature Exploration
- Show features activated during training
- Link features to training materials
- Track which features activate for which materials

---

## Success Criteria

**Feature 1 (Library) is complete when:**
- ✅ Can view all training materials
- ✅ Can add/remove materials
- ✅ Can see training history for each material
- ✅ Materials are linked to conversations/memories/journals

**Feature 2 (Training Interface) is complete when:**
- ✅ Can select and load training materials
- ✅ Can start/pause/resume/stop training sessions
- ✅ Training status is clearly visible and verified
- ✅ Can track progress through materials
- ✅ Training sessions are saved and can be resumed
- ✅ Everything is linked to conversations/memories/journals

---

## After These Features

Once both features are complete and tested:
- ✅ Lock all updates
- ✅ Focus on using the system
- ✅ Only fix critical bugs
- ✅ No new features until system is stable and well-used

---

**Status:** Ready to implement after architecture review


# Exploration Server - Complete Guide

**Last Updated:** 2025-12-23  
**Status:** Complete System Documentation  
**Purpose:** Comprehensive guide from startup to shutdown

---

## Table of Contents

1. [Overview](#overview)
2. [Getting Started](#getting-started)
3. [System Architecture](#system-architecture)
4. [Daily Workflow](#daily-workflow)
5. [Features & Capabilities](#features--capabilities)
6. [Training Modes](#training-modes)
7. [Data Management](#data-management)
8. [Troubleshooting](#troubleshooting)
9. [Graceful Shutdown](#graceful-shutdown)
10. [Advanced Usage](#advanced-usage)

---

## Overview

The Exploration Server is a comprehensive interface for:
- **Chatting with your model** during training
- **Collaborative training** using real-time conversations
- **Exploring model features** (SAEs, activations, understanding)
- **Managing knowledge** (memories, journals, library materials)
- **Monitoring training** progress and health

**Key Philosophy:** The system is designed for collaborative learning between you and the model, with the model having agency to explore, ask questions, and learn from materials you discuss together.

---

## Getting Started

### Prerequisites

1. **Python Environment**
   ```bash
   cd $NANOCHAT_ROOT
   source .venv/bin/activate
   ```

2. **Model Checkpoints**
   - Base model checkpoints in `~/.cache/nanochat/checkpoints/base_checkpoints/`
   - SAE models in `~/.cache/nanochat/sae_models/`

3. **Data Directory**
   - Tokenized data in `{base_dir}/tokenized_data/`
   - Collaborative journals in `{base_dir}/collaborative_journals/`

### Starting the Server

**Method 1: Using Start Script (Recommended)**
```bash
cd $NANOCHAT_ROOT
./scripts/start_exploration.sh
```

**Method 2: Manual Start**
```bash
cd $NANOCHAT_ROOT
source .venv/bin/activate
python -m scripts.exploration_server --port 8001 --source base --model-tag d12
```

**What Happens:**
1. Server loads model from checkpoint
2. Loads SAE models for feature exploration
3. Initializes conversation queue for collaborative training
4. Starts HTTP server on port 8001
5. Serves exploration UI at `http://localhost:8001`

**Expected Output:**
```
🚀 Starting exploration server...
   Port: 8001
   Model: d12
   CPU Offloading: Disabled (model on GPU)
   Log: /tmp/exploration_server.log
   PID file: /tmp/exploration_server.pid
   PID: 12345
✅ Server is running!
   URL: http://localhost:8001
```

### Accessing the Interface

1. **Open Browser:** Navigate to `http://localhost:8001`
2. **Interface Tabs:**
   - **Understanding** - Training insights, shimmer layer, health monitoring
   - **Features** - Feature exploration, activation graphs, co-occurrence
   - **Memories** - Memory constellation, relevant memories, access logs
   - **Journals** - Journal entries, search, filtering
   - **Library** - Training materials management
   - **System** - System prompt, collaborative training controls, data backup

---

## System Architecture

### Components

1. **Exploration Server** (`scripts/exploration_server.py`)
   - FastAPI backend server
   - Model loading and inference
   - Feature analysis (SAEs)
   - Conversation queue management
   - API endpoints for UI

2. **Exploration UI** (`nanochat/exploration_ui.html`)
   - Single-page web application
   - Real-time status polling
   - Interactive visualizations
   - Chat interface

3. **Data Storage**
   - **Memories:** `{base_dir}/collaborative_journals/shared/memory_constellation.json`
   - **Journals:** `{base_dir}/collaborative_journals/books/` and `shared/`
   - **Conversations:** Browser localStorage + journal system
   - **Library:** `{base_dir}/collaborative_journals/shared/model_library.json`
   - **Training State:** `/tmp/nanochat_training_state.json`

### Data Flow

```
User ↔ Exploration UI (Browser)
         ↕ HTTP
Exploration Server (FastAPI)
         ↕
Model (GPT) + SAEs
         ↕
Conversation Queue
         ↕
Collaborative Training Script (optional)
```

---

## Daily Workflow

### Starting a Session

1. **Start Exploration Server**
   ```bash
   ./scripts/start_exploration.sh
   ```

2. **Open Browser**
   - Navigate to `http://localhost:8001`
   - Wait for interface to load

3. **Check Status**
   - Look at header: Training status indicator
   - Check System tab: Queue status for collaborative training
   - Verify model loaded: Should see "Exploration server ready"

### During a Session

**Chatting with the Model:**
- Type messages in the chat input
- Model responds using loaded checkpoint
- Conversations auto-saved to journal
- Conversations auto-added to training queue (if collaborative training active)

**Exploring Features:**
- Switch to "Features" tab
- See active features from current conversation
- Click features to explore details
- View activation graphs and co-occurrence

**Managing Knowledge:**
- **Memories:** Add/view/edit memories in "Memories" tab
- **Journals:** Browse/search journals in "Journals" tab
- **Library:** Manage training materials in "Library" tab

**Collaborative Training:**
- Start training script: `python -m scripts.collaborative_train`
- Monitor queue status in System tab
- Watch training progress in header status
- Conversations automatically feed into training

### Ending a Session

See [Graceful Shutdown](#graceful-shutdown) section below.

---

## Features & Capabilities

### 1. Chat Interface

**Basic Chat:**
- Type messages, model responds
- Conversations saved automatically
- Temperature and top-k controls in header

**Special Commands:**
- `/temperature <value>` - Set temperature (0.0-2.0)
- `/topk <value>` - Set top-k (1-200)
- `/clear` - Clear conversation
- `/memory <text>` - Add memory to constellation
- `/help` - Show all commands

### 2. Memory Constellation

**Features:**
- Visual graph of memories and connections
- Search and filter memories
- Edit/delete memories
- Create connections between memories
- Relevant memories shown in chat context
- Access log tracks which memories are used

**Location:** Memories tab

### 3. Journal System

**Features:**
- Automatic journal entries from conversations
- Search and filter by source/type
- Edit/delete journal entries
- Relevant journals shown in chat context
- Access log tracks which journals are accessed
- Export individual logs or backup all data

**Location:** Journals tab

### 4. Feature Exploration

**Features:**
- View active features from conversations
- Explore feature details (top words, magnitude, layer)
- Activation history graphs
- Feature co-occurrence analysis
- Features displayed inline in chat messages
- Search and filter features

**Location:** Features tab

### 5. Library Management

**Features:**
- Add training materials (books, data sources)
- Track which materials are in training data
- Link conversations to materials
- Archive materials
- View training history

**Location:** Library tab

### 6. Collaborative Training

**Features:**
- Real-time training from conversations
- Queue status monitoring
- Start/stop training controls
- Training progress display
- Automatic conversation queuing

**Location:** System tab → Collaborative Training section

---

## Training Modes

### Mode 1: Standard Training (Parquet Files)

**How it works:**
- Uses pre-processed parquet files
- Batch processing
- Traditional training loop

**Start:**
```bash
python -m scripts.base_train
```

**Use when:**
- You have pre-processed data
- Want batch training
- Don't need real-time conversation training

### Mode 2: Collaborative Training (Conversations)

**How it works:**
- Uses conversations from exploration server queue
- Real-time training as you chat
- Same training signal as parquet training

**Start:**
1. Start exploration server (already running)
2. Start collaborative training:
   ```bash
   python -m scripts.collaborative_train
   ```
3. Chat with model in UI
4. Conversations automatically feed into training

**Use when:**
- You want to train on conversations
- You're discussing materials with the model
- You want real-time training feedback

**Configuration:**
- `--exploration_server_url` - Server URL (default: http://localhost:8001)
- `--num_iterations` - Number of steps (-1 = indefinite)
- All other settings same as `base_train.py`

---

## Data Management

### Data Locations

**Base Directory:** Determined by `get_base_dir()` (typically `~/.cache-nanochat/`)

**Key Directories:**
- `collaborative_journals/shared/` - Shared data (memories, library, training sessions)
- `collaborative_journals/books/` - Journal entries organized by book/source
- `base_checkpoints/` - Model checkpoints
- `sae_models/` - SAE models for feature exploration
- `tokenized_data/` - Tokenized training data (parquet files)
- `uploads/` - Uploaded files (by date)

### Backup & Export

**Backup All Data:**
- Click "Backup All Data" button in header or System tab
- Exports: journals, memories, conversations, logs
- Single JSON file for easy backup

**Export Individual Logs:**
- Memory access log: "Export Log" button in Memories tab
- Journal access log: "Export Log" button in Journals tab

**Manual Backup:**
```bash
# Backup collaborative journals
cp -r {base_dir}/collaborative_journals/ /path/to/backup/

# Backup checkpoints
cp -r {base_dir}/base_checkpoints/ /path/to/backup/
```

### Data Persistence

**What's Saved:**
- ✅ Memories (memory_constellation.json)
- ✅ Journals (books/ and shared/)
- ✅ Library materials (model_library.json)
- ✅ Training sessions (training_sessions.json)
- ✅ Conversations (browser localStorage + journals)
- ✅ Model checkpoints (base_checkpoints/)
- ✅ SAE models (sae_models/)

**What's Temporary:**
- ⚠️ Conversation queue (in-memory, lost on restart)
- ⚠️ Training state file (/tmp/nanochat_training_state.json)
- ⚠️ Server logs (/tmp/exploration_server.log)

**Note:** Conversations are saved to journals, so they persist even if the queue is lost.

---

## Troubleshooting

### Server Won't Start

**Check:**
1. Virtual environment activated?
   ```bash
   source .venv/bin/activate
   ```

2. Port already in use?
   ```bash
   lsof -i :8001
   # Kill existing process if needed
   kill <PID>
   ```

3. GPU memory available?
   ```bash
   nvidia-smi
   # Stop other processes if needed
   ```

4. Model checkpoint exists?
   ```bash
   ls ~/.cache-nanochat/base_checkpoints/d12/
   ```

### Server Crashes

**Check Logs:**
```bash
tail -f /tmp/exploration_server.log
```

**Common Issues:**
- **Out of Memory:** Reduce model size or batch size
- **Missing Dependencies:** `pip install -r requirements.txt`
- **Corrupted Checkpoint:** Try different checkpoint

### UI Not Loading

**Check:**
1. Server running?
   ```bash
   curl http://localhost:8001/health
   ```

2. Browser console errors?
   - Open DevTools (F12)
   - Check Console tab for errors

3. Network issues?
   - Try `http://127.0.0.1:8001` instead of `localhost`

### Training Not Working

**Collaborative Training:**
1. Check queue status in System tab
2. Verify training script is running
3. Check training script logs
4. Verify server is accessible from training script

**Standard Training:**
1. Check parquet files exist
2. Verify data directory path
3. Check training script logs

### Memory/Journal Not Saving

**Check:**
1. File permissions on `collaborative_journals/` directory
2. Disk space available
3. Browser localStorage not full (for conversations)

---

## Graceful Shutdown

### Stopping the Exploration Server

**Method 1: Using Stop Script (Recommended)**
```bash
./scripts/stop_exploration.sh
```

**Method 2: Manual Stop**
```bash
# Find PID
cat /tmp/exploration_server.pid

# Kill process
kill <PID>

# Or kill by name
pkill -f "exploration_server"
```

**Method 3: Signal Stop**
```bash
# Send SIGTERM for graceful shutdown
kill -TERM $(cat /tmp/exploration_server.pid)
```

**What Happens:**
1. Server stops accepting new requests
2. Finishes processing current requests
3. Saves any pending data
4. Closes connections
5. Exits cleanly

### Stopping Collaborative Training

**Method 1: Keyboard Interrupt**
- In terminal running `collaborative_train.py`
- Press `Ctrl+C`
- Training saves current state and exits

**Method 2: Stop Signal File**
```bash
touch /tmp/nanochat_stop
```
- Training script checks for this file each step
- Stops gracefully when found

**Method 3: Kill Process**
```bash
# Find PID
ps aux | grep collaborative_train

# Kill gracefully
kill -TERM <PID>
```

**What Happens:**
1. Training finishes current step
2. Saves checkpoint (if configured)
3. Updates training state file
4. Exits cleanly

### Stopping Standard Training

**Method 1: Keyboard Interrupt**
- Press `Ctrl+C` in training terminal
- Training saves checkpoint and exits

**Method 2: Stop Signal File**
```bash
touch /tmp/nanochat_stop
```

**Method 3: Graceful Stop**
```bash
# Send SIGTERM
kill -TERM <PID>
```

### Complete Shutdown Sequence

**Recommended Order:**
1. **Stop Collaborative Training** (if running)
   ```bash
   touch /tmp/nanochat_stop
   # Or Ctrl+C in training terminal
   ```

2. **Stop Standard Training** (if running)
   ```bash
   touch /tmp/nanochat_stop
   # Or Ctrl+C in training terminal
   ```

3. **Stop Exploration Server**
   ```bash
   ./scripts/stop_exploration.sh
   ```

4. **Verify All Stopped**
   ```bash
   ps aux | grep -E "exploration_server|collaborative_train|base_train"
   ```

5. **Backup Data** (optional but recommended)
   - Use "Backup All Data" button in UI before shutdown
   - Or manually copy `collaborative_journals/` directory

---

## Advanced Usage

### Custom Configuration

**Server Configuration:**
```bash
python -m scripts.exploration_server \
    --port 8002 \
    --source base \
    --model-tag d12 \
    --max-file-size 1000
```

**Training Configuration:**
```bash
python -m scripts.collaborative_train \
    --depth=12 \
    --device_batch_size=16 \
    --max_seq_len=2048 \
    --exploration_server_url=http://localhost:8001 \
    --num_iterations=1000
```

### Multiple Instances

**Running Multiple Servers:**
```bash
# Server 1 (port 8001)
python -m scripts.exploration_server --port 8001 --model-tag d12

# Server 2 (port 8002)
python -m scripts.exploration_server --port 8002 --model-tag d20
```

**Note:** Each server needs its own model checkpoint and GPU memory.

### Remote Access

**Binding to Network:**
```bash
python -m scripts.exploration_server --host 0.0.0.0 --port 8001
```

**Security Note:** For production, add authentication or restrict to localhost.

### Monitoring

**Server Logs:**
```bash
tail -f /tmp/exploration_server.log
```

**Training State:**
```bash
cat /tmp/nanochat_training_state.json | python -m json.tool
```

**Queue Status:**
```bash
curl http://localhost:8001/exploration/training/queue/status
```

**Health Check:**
```bash
curl http://localhost:8001/health
```

---

## Quick Reference

### Essential Commands

**Start Server:**
```bash
./scripts/start_exploration.sh
```

**Stop Server:**
```bash
./scripts/stop_exploration.sh
```

**Start Collaborative Training:**
```bash
python -m scripts.collaborative_train
```

**Check Server Status:**
```bash
curl http://localhost:8001/health
```

**View Logs:**
```bash
tail -f /tmp/exploration_server.log
```

**Backup Data:**
- Click "Backup All Data" in UI
- Or: `cp -r {base_dir}/collaborative_journals/ /backup/`

### File Locations

- **Server Log:** `/tmp/exploration_server.log`
- **Server PID:** `/tmp/exploration_server.pid`
- **Training State:** `/tmp/nanochat_training_state.json`
- **Stop Signal:** `/tmp/nanochat_stop`
- **Memories:** `{base_dir}/collaborative_journals/shared/memory_constellation.json`
- **Journals:** `{base_dir}/collaborative_journals/books/` and `shared/`
- **Library:** `{base_dir}/collaborative_journals/shared/model_library.json`

### URLs

- **Exploration UI:** `http://localhost:8001`
- **API Docs:** `http://localhost:8001/docs`
- **Health Check:** `http://localhost:8001/health`
- **Queue Status:** `http://localhost:8001/exploration/training/queue/status`

---

## Support & Resources

### Documentation
- `docs/guides/` - Detailed guides
- `docs/plans/` - Implementation plans
- `docs/security/` - Security documentation

### Scripts
- `scripts/start_exploration.sh` - Start server
- `scripts/stop_exploration.sh` - Stop server
- `scripts/collaborative_train.py` - Collaborative training
- `scripts/base_train.py` - Standard training

### Troubleshooting
- Check logs: `/tmp/exploration_server.log`
- Check training state: `/tmp/nanochat_training_state.json`
- Verify server: `curl http://localhost:8001/health`

---

**Status:** Complete guide covering all aspects of the exploration server system.


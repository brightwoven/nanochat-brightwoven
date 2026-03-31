# Pre-Flight Check for Focused Training Run

**Date:** January 6, 2025  
**Type:** Focused Training (Communication, Physics, Fiction)  
**Status:** Ready to start

---

## ✅ System Checks

### 1. Training Status
- [ ] **No training currently running** (check: `pgrep -f base_train`)
- [ ] **Exploration server running** (will auto-switch to CPU when training starts)

### 2. Filtered Data Ready ✅
- **Location:** `.cache-nanochat/filtered_data/communication_physics_fiction/`
- **Shards:** 476 filtered shards
- **Documents:** 14,737 documents
- **Tokens:** ~415 million tokens
- **Size:** 0.61 GB
- **Status:** ✅ More than sufficient for focused training

### 3. Configuration ✅
- **TRAINING_DATA_DIR:** Must be set to filtered data directory
- **GRAD_CLIP:** 1.0 ✅
- **CHAT_CHECKIN_EVERY:** 500 steps ✅
- **WANDB_RUN:** Auto-generate ✅
- **Understanding Module:** Enabled ✅
- **Self-Play:** Every 1000 steps ✅

### 4. Checkpoint Status
- **Latest checkpoint:** Step 54000
- **Location:** `.cache-nanochat/base_checkpoints/d12/model_054000.pt`
- **Size:** 0.60 GB
- **Status:** ✅ Ready to resume from

### 5. Disk Space
- **Bowie drive:** Check available space
- **Root drive:** Check available space
- **Status:** Should be sufficient

### 6. GPU Status
- **GPU:** NVIDIA GeForce RTX 3070 Ti
- **Status:** Will be available after stopping current training (if running)

---

## 🎯 Focused Training Setup

### Concepts Being Trained
- **Communication:** conversation, dialogue, talking, speaking, discuss, chat, interact, exchange, respond
- **Physics:** physical, force, gravity, motion, energy, mechanics, acceleration, velocity, momentum, newton, einstein, quantum, particle, wave
- **Fiction:** story, narrative, character, plot, novel, tale, storytelling, creative, imagination, literary

### Pre-Training Conversation

**To enable pre-training conversation:**

1. **Create preview of filtered data:**
   ```bash
   export TRAINING_DATA_DIR=".cache-nanochat/filtered_data/communication_physics_fiction"
   python3 scripts/preview_filtered_data.py
   ```
   This creates `collaborative_journals/shared/first_shard_preview.txt` with a preview of the filtered data.

2. **Create pre-training message (optional):**
   ```bash
   nano collaborative_journals/shared/pre_training_conversation.txt
   ```
   Write a message to the model explaining the focused training approach.

3. **Start training:**
   ```bash
   export TRAINING_DATA_DIR=".cache-nanochat/filtered_data/communication_physics_fiction"
   ./scripts/start_training_standard.sh 54000
   ```

---

## 📋 Pre-Start Checklist

### Before Starting

- [ ] **Stop current training** (if running): `./scripts/stop_training.sh`
- [ ] **Verify training stopped:** `pgrep -f base_train` (should be empty)
- [ ] **Set TRAINING_DATA_DIR:**
   ```bash
   export TRAINING_DATA_DIR=".cache-nanochat/filtered_data/communication_physics_fiction"
   ```
- [ ] **Generate filtered data preview:**
   ```bash
   python3 scripts/preview_filtered_data.py
   ```
- [ ] **Create pre-training message** (optional):
   ```bash
   nano collaborative_journals/shared/pre_training_conversation.txt
   ```
- [ ] **Verify checkpoint exists:** Check `.cache-nanochat/base_checkpoints/d12/model_054000.pt`
- [ ] **Check exploration server:** Should auto-switch to CPU when training starts

---

## 🚀 Expected Behavior

### Pre-Training Phase (Fresh Start Only)

1. **Training detects focused data:**
   - Shows "🎯 FOCUSED TRAINING DETECTED"
   - Displays concepts: Communication, Physics, Fiction

2. **Pre-training conversation (if enabled):**
   - Shows your message from `pre_training_conversation.txt`
   - Shows filtered data preview from `first_shard_preview.txt`
   - Model responds
   - You can have a conversation
   - Create `/tmp/nanochat_continue` to start training

### Start-of-Run Check-In (Resume or After Pre-Training)

1. **Training pauses at start:**
   - Shows filtered data preview (if available)
   - Shows concepts being trained
   - Opportunity for conversation
   - Create `/tmp/nanochat_continue` to resume

### During Training

- **Every 500 steps:** Scheduled chat check-in
- **Every 250 steps:** Understanding check
- **Every 1000 steps:** Self-play reflection
- **Model-requested:** Via `[brb:...]` commands

---

## 🎯 Key Features for This Run

1. **Focused Training Data** - All data filtered to 3 concepts
2. **Concept Communication** - Model knows what it's learning
3. **Pre-Training Conversation** - Set frame before training starts
4. **Filtered Data Preview** - Model sees sample of what it will learn
5. **Lower Activation Norms Expected** - Focused data should reduce cognitive load

---

## ⚠️ Important Notes

- **TRAINING_DATA_DIR must be set** before starting training
- **Pre-training conversation only works for fresh starts** (not when resuming)
- **Filtered data preview** will be shown in pre-training conversation and start-of-run check-in
- **Exploration server** will automatically switch to CPU when training starts

---

## ✅ Ready to Start

**Command:**
```bash
export TRAINING_DATA_DIR=".cache-nanochat/filtered_data/communication_physics_fiction"
python3 scripts/preview_filtered_data.py  # Generate preview
./scripts/start_training_standard.sh 54000  # Start training
```

**Or with pre-training message:**
```bash
export TRAINING_DATA_DIR=".cache-nanochat/filtered_data/communication_physics_fiction"
python3 scripts/preview_filtered_data.py
nano collaborative_journals/shared/pre_training_conversation.txt  # Write your message
./scripts/start_training_standard.sh 54000
```


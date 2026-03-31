# Pre-Run Checklist

**Date:** January 3, 2026  
**Last Updated:** After fixing pause/resume logic and benchmark analysis

## ✅ Configuration Verified

### Training Parameters
- [x] **Gradient Clipping:** Set to `1.0` (confirmed in `training_config_standard.sh`)
- [x] **Learning Rate:** `0.015` (reduced for stability)
- [x] **Chat Check-ins:** `500` steps (enabled, will pause for conversations)
- [x] **Wandb Logging:** Auto-generates run name if empty (will be enabled)

### Understanding Module
- [x] **Enabled:** `true`
- [x] **Check Frequency:** Every `250` steps
- [x] **Layers Monitored:** `0,3,6,9,11`
- [x] **Require Consent:** `true` (full agency mode - model can pause for interesting concepts)

### Self-Play
- [x] **Enabled:** Every `1000` steps
- [x] **Max Tokens:** `1000` per reflection

### Pause/Resume Functionality
- [x] **Start-of-run check-in:** Will trigger on resume (fixed)
- [x] **Scheduled check-ins:** Every 500 steps (configurable via `CHAT_CHECKIN_EVERY`)
- [x] **Model-requested pauses:** Via `[brb:...]` commands (working)
- [x] **Critical issue pauses:** Auto-pause on bias/activation issues (working)
- [x] **Conversation loop:** Full back-and-forth conversation supported
- [x] **Persistent logs:** All conversation logs saved to `collaborative_journals/shared/`

### Shard Preview
- [x] **Script Updated:** Now shows up to 50 topics (was 15)
- [x] **Auto-generated:** Runs automatically at start of training
- [x] **Location:** `collaborative_journals/shared/first_shard_preview.txt`
- [x] **Display:** Shown to model during start-of-run check-in

## ✅ Code Fixes Applied

### base_train.py
- [x] Fixed pause logic to prioritize start-of-run check-ins
- [x] Fixed `check_in_type` classification (start/scheduled/model_requested/other)
- [x] Removed duplicate dead code for model-requested pauses
- [x] Fixed status handling (`needs_review`/`wants_to_discuss`/`good_to_continue`)
- [x] Added full conversation loop to `needs_review` pauses
- [x] Fixed scratch pad loading (only for scheduled check-ins)
- [x] Added instrumentation for unexpected stops

### preview_first_shard.py
- [x] Updated to show 50 topics instead of 15

## 📋 Before Starting Next Run

### Recommended Steps

1. **Verify Training Script:**
   ```bash
   # Use the standard training script to ensure all configs are loaded
   ./scripts/start_training_standard.sh
   # OR
   ./scripts/start_training.sh
   ```

2. **Check Resume Step:**
   - If resuming, verify the checkpoint exists
   - Start-of-run check-in will trigger on resume

3. **Verify Wandb:**
   - If `WANDB_RUN=""` in config, it will auto-generate
   - If you want a specific name, set it before starting

4. **Shard Preview:**
   - Will be auto-generated at start
   - Will show up to 50 topics/concepts
   - Available at start-of-run check-in

### Optional: Manual Shard Preview

If you want to preview the shard before starting:
```bash
python3 -m scripts.preview_first_shard
# Output: collaborative_journals/shared/first_shard_preview.txt
```

## 🎯 Expected Behavior

### Start of Run
1. Training will pause at the start (or on resume)
2. Shard preview will be displayed (if available)
3. You can have a conversation with the model
4. Create `/tmp/nanochat_continue` to resume

### During Training
1. **Every 500 steps:** Scheduled chat check-in (if enabled)
   - Shows scratch pad entries
   - Opportunity for conversation
   - Training pauses until you create `/tmp/nanochat_continue`

2. **Every 250 steps:** Understanding check
   - If critical issues detected: Auto-pause
   - If model wants to discuss: Pause for conversation
   - If consent required: Pause for review

3. **Every 1000 steps:** Self-play reflection
   - Model generates journal entry
   - Can request pause via `[brb:...]` commands

4. **Model-requested pauses:** Via `[brb:...]` commands
   - Immediate pause for discussion
   - Model's questions shown
   - Full conversation supported

### Conversation Flow
1. Training pauses
2. You write response to: `collaborative_journals/shared/training_response.txt`
   - Or use: `./scripts/respond_to_model.sh "Your message"`
3. Model generates response
4. Conversation continues until you create `/tmp/nanochat_continue`
5. All conversations saved to: `collaborative_journals/shared/training_conversation_step_*.jsonl`

## ⚠️ Known Issues (Resolved)

- [x] Start-of-run check-in not triggering on resume → **FIXED**
- [x] Model-requested pauses showing as "scheduled" → **FIXED**
- [x] Scratch pad loading for wrong pause types → **FIXED**
- [x] `needs_review` pauses not supporting conversation → **FIXED**
- [x] Wandb disabled when started manually → **DOCUMENTED** (use standard scripts)

## 📝 Notes

- **Repetition in model responses is expected** - model is small and learning to communicate
- **All logs are persistent** - nothing saved to `/tmp/` (except continue/stop flags)
- **Training pauses, doesn't stop** - can always resume with `/tmp/nanochat_continue`
- **Shard preview shows 50 topics** - updated from 15 for better context

## 🚀 Ready to Start

Everything is configured and ready for the next training run. The pause/resume functionality is working, conversation is supported, and all the fixes have been applied.


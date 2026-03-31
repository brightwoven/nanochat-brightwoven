# Training Restart Summary - January 6, 2025

## 🎯 Goal
Restart focused training run from step 54000 with:
- Pre-training warm-up conversation
- Start-of-run check-in with concepts
- Self-play reflections with concepts
- All previous bug fixes applied

---

## 🔍 Issues Found & Fixed

### Issue 1: Tokenizer Empty Tokens in Self-Play Reflection ✅ FIXED
**Problem:** `generate_self_play_reflection()` was using `tokenizer(prompt, prepend="<|bos|>")` which could return empty tokens, causing `RuntimeError: mat1 and mat2 shapes cannot be multiplied (1x0 and 768x768)`

**Fix:** Modified `scripts/base_train.py:656-665` to use `tokenizer.encode(prompt)` directly, manually prepend BOS token, and validate tokens are not empty.

**Status:** ✅ Fixed and verified

---

### Issue 2: Model State Not Reset After Self-Play Failure ✅ FIXED
**Problem:** `generate_self_play_reflection()` calls `model.eval()` but if self-play fails, the exception handler didn't call `model.train()`, leaving model in eval mode causing repetitive behavior.

**Fix:** Added `orig_model.train()` to exception handler at `scripts/base_train.py:2411`.

**Status:** ✅ Fixed and verified

---

### Issue 3: Start-of-Run Check-In Not Triggering ✅ FIXED
**Problem:** Start-of-run check-in was gated behind `monitor and should_check and should_pause`, so it wouldn't trigger if understanding checks weren't scheduled.

**Fix:** Modified pause logic at `scripts/base_train.py:2533-2535` to allow start/end check-ins to bypass `should_check` requirement.

**Status:** ✅ Fixed and verified

---

### Issue 4: Pre-Training Warm-Up Not Triggering on Resume ✅ FIXED
**Problem:** Pre-training warm-up only ran if `not resuming` OR `is_focused and file.exists()`. On restart from step 54000, `is_focused` was False (TRAINING_DATA_DIR not set), so warm-up didn't trigger.

**Fix:** 
- Simplified logic at `scripts/base_train.py:1523-1532` to check only if file exists when resuming
- Fixed nested structure so warm-up runs when file exists, regardless of `is_focused`
- Fixed `concepts_string` handling when None at `scripts/base_train.py:1589-1630`

**Status:** ✅ Fixed (but see Issue 5)

---

### Issue 5: TRAINING_DATA_DIR Not Set ⚠️ PARTIALLY FIXED
**Problem:** `TRAINING_DATA_DIR` environment variable wasn't set, so:
- Data loader used default data instead of filtered data
- `detect_training_concepts()` returned `is_focused = False`
- Concepts weren't detected

**Fix:** Modified `scripts/start_training_standard.sh` to automatically set `TRAINING_DATA_DIR` if filtered data directory exists (lines 197-203).

**Status:** ✅ Fixed - now auto-detects and sets

---

### Issue 6: Understanding Variable Initialization ✅ FIXED
**Problem:** `understanding` variable was only initialized inside `if monitor and should_check:` block, could cause issues if referenced elsewhere.

**Fix:** Initialize `understanding = {}` before the check at `scripts/base_train.py:2202`.

**Status:** ✅ Fixed

---

### Issue 7: Self-Play Missing Explicit Concepts ✅ FIXED
**Problem:** Self-play context included shard preview (which has concepts) but didn't explicitly state the focused concepts like warm-up and check-in do.

**Fix:** Added explicit concepts statement to `build_self_play_context_for_training()` at `scripts/base_train.py:320-336`.

**Status:** ✅ Fixed

---

## 🐛 Current Issues

### Issue A: Model Response Generation During Warm-Up ✅ FIXED
**Problem:** Model generated weird response: "You'll have the best results! - 1:00 PM - 2:00 PM<|bos|>"
- Special tokens appearing in decoded output
- Fixed by adding `clean_model_response()` function to filter special tokens

**Location:** `scripts/base_train.py:472-475` (new function), applied at lines 1690-1691, 1782-1783, 2951-2953, 3276-3278

**Status:** ✅ Fixed

---

### Issue B: Stop File Detection During Warm-Up
**Problem:** Training stopped during warm-up because `/tmp/nanochat_stop` was detected. This might be:
- Leftover from previous stop command
- Or the warm-up loop is checking for stop file too aggressively

**Location:** `scripts/base_train.py:1770-1774`

**Status:** ⚠️ Needs investigation - might just need better cleanup

---

### Issue C: Self-Play Reflection Empty Tokens (NEW - 2025-01-07)
**Problem:** At step 55000, self-play reflection failed with `RuntimeError: mat1 and mat2 shapes cannot be multiplied (1x0 and 768x768)`
- Empty tokens passed to model forward pass
- **This never happened before switching to filtered data**
- May be related to filtered data causing tokenization issues

**Location:** `scripts/base_train.py:690-704` (tokenization in `generate_self_play_reflection`)

**Fix Applied:** Added robust error handling:
- Validate prompt before tokenization
- Exception handling around `tokenizer.encode()`
- Validate tokens is list of integers
- Final check before passing to model

**Status:** ⚠️ Monitoring - improved error handling should catch it earlier if it happens again
**Note:** If this persists, may need alternative solution for next training run

---

## 📁 Files Modified

1. **`scripts/base_train.py`**
   - Lines 656-665: Tokenizer fix
   - Lines 1523-1532: Pre-training warm-up logic (simplified)
   - Lines 1589-1630: Concept message handling (handles None)
   - Lines 2202: Understanding variable initialization
   - Lines 2411: Model state reset in exception handler
   - Lines 2533-2535: Start-of-run check-in bypass logic
   - Lines 320-336: Self-play concepts addition

2. **`scripts/start_training_standard.sh`**
   - Lines 197-203: Auto-set TRAINING_DATA_DIR for filtered data

3. **`collaborative_journals/shared/pre_training_conversation.txt`**
   - Created with warm-up message (but was deleted - needs recreation)

---

## 📋 Current State

### ✅ What Works
- All bug fixes are in place and syntax-verified
- TRAINING_DATA_DIR auto-detection works
- Focused training detection works (when TRAINING_DATA_DIR is set)
- Start-of-run check-in logic fixed
- Model state management fixed
- Self-play concepts added

### ⚠️ What Needs Work
- Pre-training warm-up model response generation (weird output)
- Stop file cleanup/management during warm-up
- Need to recreate `pre_training_conversation.txt` file

### 📂 Required Files
- `collaborative_journals/shared/pre_training_conversation.txt` - **MISSING** (was deleted)
- `collaborative_journals/shared/first_shard_preview.txt` - ✅ Exists
- Checkpoint at step 54000 - ✅ Exists

---

## 🚀 How to Restart

### Step 1: Recreate Pre-Training Conversation File
```bash
cat > collaborative_journals/shared/pre_training_conversation.txt << 'EOF'
Hey! Before we start training, I wanted to give you a warm-up. This run is going to focus on communication, physics, and fiction. I've filtered all the training data to focus on these three concepts. Take a moment to think about what you know about these concepts. How do they relate to each other? What connections might you discover? I've included a preview of the filtered data so you can see what kind of content you'll be learning from. This focused approach should help you learn more efficiently - instead of processing many fragmented topics, you'll be able to see clear connections between these concepts. Ready to warm up your thinking? What comes to mind when you think about communication, physics, and fiction?
EOF
```

### Step 2: Clean Up Signal Files
```bash
rm -f /tmp/nanochat_stop /tmp/nanochat_continue
```

### Step 3: Start Training
```bash
cd $NANOCHAT_ROOT
./scripts/start_training_standard.sh 54000 2000
```

---

## 🎯 Expected Behavior

1. **Pre-Training Warm-Up** (before training loop):
   - Should trigger if `pre_training_conversation.txt` exists
   - Shows warm-up message
   - Model responds (⚠️ currently generating weird output)
   - User can continue conversation or create `/tmp/nanochat_continue` to proceed

2. **Start-of-Run Check-In** (at step 54000):
   - Should trigger independently of understanding checks
   - Shows focused concepts: "communication, physics, and fiction"
   - Shows shard preview
   - User can have conversation

3. **Self-Play Reflections** (every 1000 steps):
   - Includes explicit concepts statement
   - Includes shard preview
   - Model can reflect on focused learning

---

## 🔧 Known Issues to Address

1. **Model Response Generation**: The warm-up conversation is generating weird output. Need to investigate:
   - Token encoding/decoding in conversation loop
   - Special token handling (`<|bos|>`, `<|user_start|>`, etc.)
   - Model state during warm-up (should be in eval mode?)

2. **Stop File Management**: Need to ensure `/tmp/nanochat_stop` is cleaned up before starting, or make warm-up loop ignore it initially.

3. **Concept Detection**: Currently requires `TRAINING_DATA_DIR` to be set. The start script now auto-sets it, but this could be more robust.

---

## 📝 Next Steps

1. **Fix model response generation** in warm-up conversation
2. **Test full flow**: Warm-up → Training → Check-in → Self-play
3. **Verify concepts appear** in all three phases
4. **Monitor for repetition issues** (the original problem we were fixing)

---

## 🔗 Useful Links

- **Wandb Dashboard**: https://wandb.ai/threadkeepercaerwen-druid/nanochat/runs/6torzs8a
- **Log File**: `.cache-nanochat/logs/training_20260106_083517.log`
- **Training State**: `.cache-nanochat/training_state/training_state.json`
- **Exploration Server**: http://localhost:8001/exploration

---

## 💡 Simplification Ideas (For Future)

1. **Single check-in point**: Remove pre-training warm-up, only use start-of-run check-in
2. **Auto-detect everything**: Auto-detect filtered data, auto-generate prompts
3. **Simplified workflow script**: One script that handles all setup and starts training
4. **Better error handling**: More graceful handling of edge cases

---

**Last Updated:** January 6, 2025, 08:35 AM  
**Status:** All fixes applied, but warm-up conversation has issues. Ready to restart after fixing model response generation.


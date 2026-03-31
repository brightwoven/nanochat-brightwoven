# Testing Checklist for Persistence Fixes

**Date:** 2025-12-22  
**Status:** Ready for Testing

---

## ✅ Core Fixes Applied

### 1. Self-Play Traces
- **Location:** `collaborative_journals/shared/`
- **Files:** 
  - `self_play_traces.jsonl` (exploration server)
  - `training_self_play_traces.jsonl` (training)
- **Test:** Trigger self-play in chat or during training, verify files are created

### 2. Training State File
- **Location:** `{base_dir}/training_state/training_state.json`
- **Test:** Start training, verify file is created and updated

### 3. Training Logs
- **Location:** `{base_dir}/logs/training_{timestamp}.log`
- **Test:** Start training, verify log file is created with timestamp

### 4. Chat Evaluation Results
- **Location:** `{base_dir}/chat_eval_results/chat_eval_{source}_{step}_{timestamp}.json`
- **Test:** Run `chat_eval.py`, verify JSON file is created

### 5. Memory Constellation
- **Location:** `collaborative_journals/shared/memory_constellation.json`
- **Test:** Add a memory via UI, verify it merges (doesn't overwrite existing)

---

## 🧪 Test Scenarios

### Test 1: Memory Constellation Merge
1. Load existing memory constellation (should have nodes)
2. Add a new memory via UI
3. Reload memory constellation
4. **Expected:** New memory added, old memories still present

### Test 2: Training State Persistence
1. Start training (if not already running)
2. Check `{base_dir}/training_state/training_state.json` exists
3. Stop training
4. Restart training
5. **Expected:** State file persists, training resumes from last state

### Test 3: Training Log Persistence
1. Start training
2. Check `{base_dir}/logs/training_*.log` exists
3. Reboot system (or simulate)
4. **Expected:** Log file still exists

### Test 4: Self-Play Trace Creation
1. Send a chat message that triggers self-play
2. Check `collaborative_journals/shared/self_play_traces.jsonl`
3. **Expected:** File created with trace entry

### Test 5: Chat Eval Results
1. Run: `python scripts/chat_eval.py --source customjson`
2. Check `{base_dir}/chat_eval_results/` directory
3. **Expected:** JSON file created with results

---

## 🔍 Verification Commands

```bash
# Check persistent directories exist
ls -lah .cache-nanochat/{logs,training_state,collaborative_journals/shared}/

# Check training state file
cat .cache-nanochat/training_state/training_state.json

# Check most recent training log
ls -lt .cache-nanochat/logs/training_*.log | head -1

# Check self-play traces
wc -l collaborative_journals/shared/self_play_traces.jsonl
wc -l collaborative_journals/shared/training_self_play_traces.jsonl

# Check memory constellation
cat collaborative_journals/shared/memory_constellation.json | jq '.nodes | length'
```

---

## ⚠️ Known Issues / Remaining Work

1. **Other training scripts** still reference `/tmp/base_training.log`:
   - `start_training_standard.sh`
   - `start_training_31000_layer0_test.sh`
   - `start_training_30000_sae_test.sh`
   - `start_training_28000.sh`
   - `start_training_25020.sh`
   - `start_training_23020.sh`
   - `start_training_agency_test.sh`
   - Various monitoring scripts

2. **These can be updated incrementally** - main training script is fixed

---

## ✅ Server Status Check

- **Server running:** ✅ (checked via `/health`)
- **Memory constellation endpoint:** ✅ (working)
- **Training status endpoint:** `/exploration/status` (not `/training/status`)

---

## 📝 Notes

- All critical data paths now use `get_base_dir()` which defaults to `.cache-nanochat/` in project root
- Timestamped log files prevent overwrites
- State files use consistent naming
- Self-play traces separated by source (exploration vs training)


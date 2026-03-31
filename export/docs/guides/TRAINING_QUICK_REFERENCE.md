# Training Quick Reference

**One-page cheat sheet for standard training operations**

---

## 🚀 Starting Training

```bash
# Pre-flight check (recommended first)
./scripts/preflight_check.sh

# Start from specific step
./scripts/start_training_standard.sh 33000 2000

# Resume from latest checkpoint (auto-detects)
./scripts/resume_training.sh 2000
```

---

## 📊 Checking Status

```bash
# Quick status check
./scripts/training_status.sh

# Watch training log
tail -f /tmp/base_training.log

# Check training state
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

---

## 🛑 Stopping Training

```bash
# Graceful stop
./scripts/stop_training.sh

# Force stop
./scripts/stop_training.sh force
```

---

## 🔍 Monitoring

```bash
# GPU usage
nvidia-smi
watch -n 2 nvidia-smi

# Training progress
./scripts/monitor_training.sh

# Journal entries
tail -f collaborative_journals/shared/journal_entries.jsonl

# Self-play reflections
tail -f /tmp/self_play_traces.jsonl
```

---

## 📝 After Training

```bash
# Generate summary
./scripts/generate_training_summary.sh START_STEP END_STEP

# Evaluate benchmarks
python -m scripts.base_eval --step END_STEP

# Continue training
./scripts/resume_training.sh 2000
```

---

## 🔧 Exploration Server

```bash
# Start with CPU offloading (recommended)
./scripts/start_exploration.sh 8001 d12 "" true

# Stop
./scripts/stop_exploration.sh

# Check status
pgrep -f exploration_server
```

---

## 📁 Key Files

- **Training Log:** `/tmp/base_training.log`
- **Training State:** `/tmp/nanochat_training_state.json`
- **Self-Play:** `/tmp/self_play_traces.jsonl`
- **Journal:** `collaborative_journals/shared/journal_entries.jsonl`
- **Checkpoints:** `~/.cache/nanochat/base_checkpoints/d12/`

---

## ⚙️ Standard Config

All training uses `scripts/training_config_standard.sh`:
- Understanding Module: ✅ Enabled
- Self-Play: ✅ Enabled
- SAE Integration: ✅ Enabled
- Bias Detection: ✅ Enabled
- GPU/CPU: Optimized

---

## 🆘 Troubleshooting

**Training won't start:**
```bash
./scripts/preflight_check.sh  # Check for issues
./scripts/stop_training.sh force  # Kill any stuck processes
```

**GPU OOM:**
```bash
./scripts/stop_exploration.sh  # Free GPU memory
# Or enable CPU offloading: ./scripts/start_exploration.sh 8001 d12 "" true
```

**Training stopped:**
```bash
./scripts/training_status.sh  # Check status
tail -100 /tmp/base_training.log  # Check for errors
./scripts/resume_training.sh  # Resume from checkpoint
```

---

**Last Updated:** 2025-12-20

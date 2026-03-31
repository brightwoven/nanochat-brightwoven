# Quick Start Guide

## 🚀 Starting & Stopping Everything

### Exploration Server

**Start:**
```bash
cd $NANOCHAT_ROOT
./scripts/start_exploration.sh
```

**Or with custom port/model:**
```bash
./scripts/start_exploration.sh 8001 d12
```

**Stop:**
```bash
./scripts/stop_exploration.sh
```

**Check Status:**
```bash
curl http://localhost:8001/health
```

**View Logs:**
```bash
tail -f /tmp/exploration_server.log
```

### Base Training

**Start:**
```bash
cd $NANOCHAT_ROOT
./scripts/start_training.sh
```

**Or with understanding module:**
```bash
USE_UNDERSTANDING=true UNDERSTANDING_EVERY=100 ./scripts/start_training.sh
```

**Stop (Graceful):**
```bash
./scripts/stop_training.sh graceful
# Or: touch /tmp/nanochat_stop
```

**Stop (Force):**
```bash
./scripts/stop_training.sh force
```

**Monitor:**
```bash
tail -f /tmp/base_training.log
tail -f /tmp/medium_training_restart_*.log
```

**Check State:**
```bash
cat /tmp/nanochat_training_state.json | python3 -m json.tool
```

---

## 📁 Where Everything is Saved

### Model Checkpoints
```
~/.cache/nanochat/checkpoints/base_checkpoints/d12/
  ├── model_001000.pt
  ├── model_002000.pt
  └── model_003000.pt
```

### SAE Models
```
~/.cache/nanochat/sae_models/d12/
  ├── layer_0_sae.pt
  ├── layer_6_sae.pt
  └── layer_11_sae.pt
```

### Training Logs
```
/tmp/medium_training_restart_*.log
/tmp/base_training.log
/tmp/exploration_server.log
```

### Training State
```
/tmp/nanochat_training_state.json
```

### Journal (Browser)
- Saved in browser localStorage
- Persists across sessions
- Key: `exploration_journal`

---

## 🎯 Common Workflows

### Daily Exploration
1. Start server: `./scripts/start_exploration.sh`
2. Open browser: http://localhost:8001
3. Explore features, chat, journal
4. Stop server: `./scripts/stop_exploration.sh`

### Training Session
1. Start training: `./scripts/start_training.sh`
2. Monitor: `tail -f /tmp/base_training.log`
3. Check state: `cat /tmp/nanochat_training_state.json`
4. Stop: `./scripts/stop_training.sh graceful`

### Full Workflow
1. Start training with understanding
2. Start exploration server (separate terminal)
3. Monitor both in real-time
4. Stop when done

---

## 📊 What's Happening

### Exploration Server
- Loads model + SAEs
- Serves UI at http://localhost:8001
- Provides chat API
- Polls training state
- Extracts features on demand

### Base Training
- Trains model on data
- Understanding module observes
- Saves checkpoints
- Writes state to JSON
- Logs everything

### Understanding Module
- Observes activations
- Detects learning patterns
- Checks for bias/security
- Suggests concept freezing
- Provides health assessments

---

## ✅ Quick Checks

**Is server running?**
```bash
curl http://localhost:8001/health
```

**Is training running?**
```bash
ps aux | grep base_train
```

**What's the latest checkpoint?**
```bash
ls -t ~/.cache/nanochat/checkpoints/base_checkpoints/d12/model_*.pt | head -1
```

**What's the current training step?**
```bash
cat /tmp/nanochat_training_state.json | python3 -c "import json, sys; d=json.load(sys.stdin); print(f\"Step: {d.get('step', 0)}, Loss: {d.get('loss', 'N/A')}\")"
```

---

## 🆘 Troubleshooting

**Server won't start:**
- Check if port is in use: `lsof -i :8001`
- Check logs: `tail -20 /tmp/exploration_server.log`
- Try different port: `./scripts/start_exploration.sh 8002`

**Training won't start:**
- Check GPU: `nvidia-smi`
- Check logs: `tail -20 /tmp/base_training.log`
- Check if already running: `ps aux | grep base_train`

**Can't access UI:**
- Check server is running: `curl http://localhost:8001/health`
- Check firewall/network
- Try: `http://127.0.0.1:8001`

---

## 📚 More Info

- **Complete Overview:** `COMPLETE_PROJECT_OVERVIEW.md`
- **Data Storage:** `DATA_PRESERVATION_GUIDE.md`
- **Concept Freezing:** `CONCEPT_FREEZING_GUIDE.md`
- **Journal Feature:** `JOURNAL_FEATURE.md`


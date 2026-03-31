# Project Familiarization Summary

**Date:** December 12, 2025  
**Purpose:** Comprehensive understanding of the entire Brightwoven nanoChat project

---

## 🎯 Project Overview

**Goal:** Build an interactive, exploratory training system for LLMs with mechanistic interpretability, following a positive reinforcement philosophy.

**Core Philosophy:** 
- Positive reinforcement (add good, don't suppress bad)
- Understanding first, action second
- Gentle guidance, not punishment
- Preserve good concepts as they form

---

## 🏗️ Architecture Overview

### 1. Model Architecture (`nanochat/gpt.py`)
- **GPT Transformer** with:
  - Rotary embeddings (no positional embeddings)
  - QK norm
  - Untied weights (token embedding ≠ lm_head)
  - ReLU² activation in MLP
  - Group-Query Attention (GQA) support
  - No bias in linear layers
  - RMSNorm (no learnable params)

### 2. Training Pipeline

#### Phase 1: Tokenizer Training (`scripts/tok_train.py`)
- Trains BPE tokenizer (Rust-based for speed)
- Vocab size: 65,536 (default)
- Creates `tokenizer.pkl` and `token_bytes.pt`
- **Security:** Pickle loading now has timeout protection (30s)

#### Phase 2: Base Training (`scripts/base_train.py`)
- Pretraining on raw text
- Learns next-token prediction
- Uses **Muon optimizer** for matrix params, **AdamW** for embeddings
- Chinchilla scaling: #tokens = 20 × #parameters
- **Features:**
  - Understanding module integration
  - Timeout protection for data loading
  - GPU memory checks
  - State file updates
  - Checkpoint saving/loading

#### Phase 3: Mid-Training (`scripts/mid_train.py`)
- Teaches conversation format
- Introduces special tokens (`<|user_start|>`, `<|assistant_start|>`, etc.)
- Teaches tool use (Python execution)
- Teaches multiple choice format
- Uses `TaskMixture` for diverse data

#### Phase 4: SFT (`scripts/chat_sft.py`)
- Supervised fine-tuning for chat
- Domain adaptation to conversation format
- Final polish before deployment

#### Phase 5: Evaluation (`scripts/chat_eval.py`)
- Tests on benchmarks (ARC, MMLU, GSM8K, HumanEval, etc.)
- Generates report card

---

## 🔍 Key Components

### Understanding Module (`nanochat/understanding.py`)
**Purpose:** Observe and ask questions (don't control)

**Features:**
- Activation monitoring (layers 0, 6, 11 by default)
- Learning pattern analysis (early-focused, late-focused, balanced)
- Health assessment (activation norms, gradients, loss)
- Bias detection (gender, race, religion, etc.)
- Security pattern detection (code injection, etc.)
- Auto-pause on critical issues
- Consent checks (optional)

**Philosophy:** Understand first, act later (if needed)

### SAE System (`nanochat/sae.py`)
**Purpose:** Extract interpretable features from activations

**Architecture:**
- Encoder: Linear(input_dim → hidden_dim) + ReLU
- Decoder: Linear(hidden_dim → input_dim) + Sigmoid
- Sparsity loss: L1 norm
- Trained per layer (0, 6, 11 typically)

**Training:** `scripts/train_sae.py`
- Collects activations from trained model
- Trains SAE per layer
- Saves SAE checkpoints

### Feature Analysis (`nanochat/feature_analysis.py`)
**Purpose:** Find top words/tokens that activate each feature

**Features:**
- Analyzes feature activations
- Maps features to tokens/words
- Provides feature details for exploration

### Exploration Server (`scripts/exploration_server.py`)
**Purpose:** Interactive interface for training + chat

**Features:**
- Real-time training monitoring
- Chat interface (streaming)
- Understanding insights display
- Feature visualization (heatmaps, node maps)
- Feature exploration
- Journal (user + model entries)
- Shimmer layer (visualization)
- Self-play system

**Endpoints:**
- `GET /` - Exploration UI
- `POST /chat/completions` - Chat API
- `GET /exploration/status` - Training status
- `GET /exploration/feature/<id>` - Feature details
- `GET /exploration/node-map` - Node map data

### Engine (`nanochat/engine.py`)
**Purpose:** Efficient inference with KV cache

**Features:**
- KV cache management
- Streaming generation
- Calculator tool (sandboxed eval)
- Timeout protection

### Data Loader (`nanochat/dataloader.py`)
**Purpose:** Tokenizing distributed data loader

**Features:**
- Reads parquet files
- Tokenizes on-the-fly
- Distributed support (DDP)
- Timeout protection (60s parquet, 120s tokenization)
- State resumption support
- Progress logging

**Security:**
- Timeout protection for I/O operations
- Error handling for corrupted files
- Clear error messages

### Checkpoint Manager (`nanochat/checkpoint_manager.py`)
**Purpose:** Save/load model checkpoints

**Security:**
- Uses `torch.load(weights_only=True)` for security
- Saves model state, optimizer state, metadata
- Checkpoint directory permissions (750)

---

## 🛡️ Security & Safety

### Fixed Issues ✅
1. **Pickle loading timeout** - 30s timeout, file validation, type checking
2. **Checkpoint loading** - `weights_only=True` for all `torch.load()`
3. **Data loader timeouts** - Threading-based timeout protection
4. **Checkpoint permissions** - Changed from 775 to 750
5. **Understanding module** - Error handling, dtype fixes

### Remaining Considerations ⚠️
1. **Validation loader timeout** - Partial (underlying has timeouts, iteration not wrapped)
2. **GPU memory check** - Not automated (documented, manual)
3. **Configurator exec()** - Intentional design, documented risk
4. **Engine eval()** - Sandboxed with timeout

---

## 🎮 Self-Play System

**Purpose:** Enable model to explore its own learning

**Features:**
1. **Journal Writing** - Model can write `[journal:observation]`
2. **Shimmer Control** - Model can control `[shimmer:frequency:X]` or `[shimmer:color:Y]`
3. **Feature Exploration** - Model can `[explore:feature_id]` or `[explore:feature_id:layer:X]`
4. **Self-Reflection** - Automatic context injection about training state

**Context Provided:**
- Training status (step, loss, status)
- Learning patterns
- Active features with top words
- Available capabilities

**Limitations:**
- Reasoning depth still developing
- Feature context may not always be available
- Fixed 5-minute reflection interval

---

## 📊 Training State Management

### State File (`/tmp/nanochat_training_state.json`)
**Format:**
```json
{
  "active": true,
  "step": 42,
  "loss": 7.23,
  "status": "training",
  "understanding_latest": {...},
  "understanding_history": [...],
  "features": [...],
  "last_update": 1234567890.123
}
```

**Updates:**
- Every 10 steps during training
- During first batch load (heartbeat)
- When validation starts
- When understanding checks run

---

## 🔄 Data Flow

### Training → Exploration Server
```
Training (base_train.py)
  ↓
  ├─→ Writes: /tmp/base_training.log
  ├─→ Writes: /tmp/nanochat_training_state.json
  └─→ Writes: ~/.cache/nanochat/base_checkpoints/d12/
      
Exploration Server (exploration_server.py)
  ↓
  ├─→ Reads: /tmp/nanochat_training_state.json (polls every 1s)
  ├─→ Reads: ~/.cache/nanochat/base_checkpoints/d12/
  └─→ Serves: Web UI with this data
```

**Key Point:** Training writes, exploration server reads. They're independent!

---

## 📁 Project Structure

```
nanoChat-Brightwoven/
├── nanochat/              # Core modules
│   ├── gpt.py             # Model architecture
│   ├── understanding.py   # Understanding module
│   ├── sae.py             # Sparse Autoencoder
│   ├── engine.py          # Inference engine
│   ├── dataloader.py      # Data loading
│   ├── checkpoint_manager.py  # Checkpoint handling
│   ├── tokenizer.py       # Tokenizer (with timeout protection)
│   ├── feature_analysis.py  # Feature analysis
│   └── exploration_ui.html  # Web UI
│
├── scripts/               # Training & evaluation scripts
│   ├── base_train.py      # Base training (with understanding)
│   ├── mid_train.py       # Mid-training
│   ├── chat_sft.py        # SFT
│   ├── train_sae.py       # SAE training
│   ├── exploration_server.py  # Exploration server
│   └── ...
│
├── tasks/                 # Task definitions
│   ├── arc.py            # ARC tasks
│   ├── mmlu.py           # MMLU
│   ├── gsm8k.py          # Math
│   └── ...
│
└── docs/                  # Documentation
    ├── guides/           # User guides
    ├── features/         # Feature docs
    ├── verification/    # Security audits
    └── ...
```

---

## 🎯 Training Configuration

### Successful Run (Dec 7)
- **Model:** `depth=12`, `max_seq_len=1024`
- **Batch:** `device_batch_size=2`, `total_batch_size=131072`
- **Understanding:** Enabled
- **Result:** 3000 steps, loss 3.608

### Successful Run (Dec 10, 2025)
- **Status:** Confirmed successful
- **Details:** Run completed successfully after DataLoader hang fixes were applied

### Key Settings
- **torch.compile:** Disabled (was causing 11+ hour hangs)
- **Timeout protection:** Enabled (600s first batch, 180s subsequent)
- **Understanding:** Enabled with auto-pause on critical issues
- **Checkpoint saving:** Configurable (`save_every`)

---

## 🚨 Known Issues & Fixes

### Fixed ✅
1. **torch.compile hang** - Disabled
2. **First batch hang** - Added timeout wrapper
3. **DataLoader hangs** - Threading-based timeout
4. **Pickle hang** - 30s timeout, validation
5. **Understanding dtype** - Fixed with autocast
6. **Checkpoint permissions** - Fixed (750)

### Partial ⚠️
1. **Validation timeout** - Underlying has timeouts, iteration not wrapped
2. **GPU memory check** - Documented, not automated
3. **Validation heartbeat** - Starts but no periodic updates

---

## 🔐 Security Posture

### Secure ✅
- Checkpoint loading (`weights_only=True`)
- Understanding error handling
- Data loading timeouts
- State file (JSON, safe)
- Input validation
- Auto-pause on critical issues

### Documented Risks ⚠️
- Configurator `exec()` - Intentional, developer-controlled
- Tokenizer `pickle.load()` - Protected with timeout, trusted source
- Engine `eval()` - Sandboxed with timeout

---

## 📚 Key Documentation

### Philosophy
- `PROJECT_GOALS_AND_APPROACH.md` - Core philosophy
- `docs/philosophy/ETHICAL_USE_OF_FEATURE_MAPPING.md` - Ethics

### Guides
- `docs/guides/BASE_TRAINING_EXPLAINED.md` - Training explained
- `docs/guides/EXPLORATION_SERVER_GUIDE.md` - Exploration UI
- `docs/features/SELF_PLAY_SYSTEM.md` - Self-play system

### Verification
- `docs/verification/PRE_TRAINING_SECURITY_AUDIT.md` - Security audit
- `docs/verification/PAST_TRAINING_RUNS_REVIEW.md` - Training history
- `docs/verification/PICKLE_LOADING_SECURITY_FIX.md` - Pickle fix

---

## 🎓 Understanding the Philosophy

### Positive Reinforcement
- **Add good examples** - Don't remove bad
- **Show correct way** - Don't suppress wrong
- **Preserve good concepts** - Don't let them get overwritten
- **Gentle guidance** - Nudge, don't force

### Understanding First
- **Ask questions** - Why is this happening?
- **Root cause analysis** - Not symptom fixing
- **Evidence-based** - Monitor and learn
- **Investigate** - Before acting

### Preservation Focus
- **Concept freezing** - Preserve good concepts
- **Data-level first** - Gentle approach
- **Escalate if needed** - But start gentle
- **Prevent forgetting** - Catastrophic forgetting prevention

---

## 🚀 Ready for Training

**Status:** ✅ **READY**

**All Systems:**
- ✅ Security fixes applied
- ✅ Timeout protection in place
- ✅ Understanding module integrated
- ✅ Exploration server functional
- ✅ Self-play system implemented
- ✅ Documentation complete

**Recommendations:**
1. Stop exploration server before training (GPU memory)
2. Verify tokenizer integrity
3. Check GPU memory availability
4. Monitor state file during training
5. Watch for timeout errors

---

## 📝 Summary

This is a **comprehensive, philosophy-driven LLM training system** that:

1. **Trains models** with positive reinforcement
2. **Monitors learning** with understanding module
3. **Enables exploration** with interactive UI
4. **Preserves concepts** as they form
5. **Provides interpretability** through SAEs
6. **Supports self-play** for autonomous exploration

**Everything is ready for training!** 🎯

# Next Steps Roadmap

## ✅ Phase 0: Complete!

**What we did:**
- Trained base model (d12, 3000 steps)
- Understanding module working
- Exploration interface built
- All data preserved

**What we have:**
- Trained model checkpoints (steps 1000, 2000, 3000)
- Understanding insights extracted
- Ready for SAE training!

---

## 🎯 Phase 1: Train SAEs (Next Step!)

**Goal:** Train Sparse Autoencoders on your trained model to identify features/concepts.

### What This Enables:

1. **Feature Identification**
   - SAEs will identify what features/concepts the model learned
   - Each feature represents a concept (e.g., "grammar", "emotion", "structure")
   - Features activate when the model processes related content

2. **Concept Visualization**
   - Heatmaps showing active features (the "Shimmer Layer")
   - Node maps showing feature relationships (the "Web")
   - Feature analysis showing what each feature represents

3. **Concept Freezing** (After SAEs are trained)
   - Identify good concepts as they form
   - Preserve them during training
   - Prevent unlearning of good concepts

### Phase 1 Tasks:

1. **Create `nanochat/sae.py`**
   - SparseAutoencoder class adapted for nanoChat
   - Works with your model's dimensions (n_embd)

2. **Create `scripts/train_sae.py`**
   - Load your trained d12 model
   - Collect/observe activations from layers (0, 6, 11)
   - Train SAEs on those activations
   - Adapt your existing SAE training workflow

3. **Create `nanochat/interpretability.py`**
   - Hooks to observe activations
   - Utilities for feature observation
   - Integration with model layers

4. **Train SAEs**
   - Train on layer 0, 6, 11 activations
   - Tune hyperparameters (sparsity_weight, etc.)
   - Save trained SAE models

**Output:** Trained SAE models that can identify features in your model!

---

## 🔒 Phase 2: Concept Freezing (After SAEs)

**Goal:** Use SAEs to identify good concepts and preserve them during training.

### How It Works:

1. **Identify Concepts**
   - SAEs show which features activate for which concepts
   - Monitor feature activations during training
   - Identify "good" concepts (working well, stable)

2. **Freeze Concepts**
   - When a good concept forms, preserve it
   - Prevent unlearning during further training
   - Stabilize good patterns

3. **Methods:**
   - **Feature-level freezing:** Preserve feature activations
   - **Parameter-level freezing:** Freeze specific weights
   - **Data-level reinforcement:** Emphasize data that reinforces good concepts

**This comes AFTER SAEs are trained** - you need SAEs to identify the concepts first!

---

## 🔍 Phase 3: QCFs (Quality Classifier Filters)

**Goal:** Filter training data based on quality during mid-training.

### What QCFs Do:

1. **Data Quality Assessment**
   - Classify training examples by quality
   - Filter out low-quality data
   - Emphasize high-quality data

2. **Integration Point:**
   - Add to `scripts/mid_train.py` (mid-training phase)
   - Filter data before it's used for training
   - Behind `--use_qcf` flag

3. **When to Use:**
   - During mid-training (conversation format learning)
   - During SFT (supervised fine-tuning)
   - Not needed for base training (you're using curated data)

**This comes later** - after SAEs and concept freezing are working.

---

## 📊 Phase 4: Visualization & Analysis

**Goal:** Build tools to visualize and analyze features.

### What This Includes:

1. **Heatmap Visualization** (Shimmer Layer)
   - 64x64 grid of active features
   - Real-time during chat
   - Shows what features are active

2. **Node Map** (The Web)
   - Network graph of feature co-occurrences
   - Shows how features relate
   - Interactive exploration

3. **Feature Analysis**
   - Top active features list
   - Feature deep dive (what each feature represents)
   - Feature names, magnitudes, top words

4. **Integration with Exploration Interface**
   - Features tab will populate
   - Explorer tab will populate
   - Real-time feature visualization during chat

**This comes after SAEs are trained** - you need SAE models to observe features.

---

## 🗺️ The Complete Roadmap

### Immediate Next Steps (Phase 1):

1. ✅ **Phase 0 Complete** - Base model trained
2. 🎯 **Phase 1: Train SAEs** ← **YOU ARE HERE**
   - Create SAE module
   - Create training script
   - Train SAEs on your model
   - Observe features

### After SAEs (Phase 2):

3. **Concept Freezing**
   - Use SAEs to identify concepts
   - Implement freezing mechanism
   - Preserve good concepts during training

### Later (Phase 3-4):

4. **QCFs** - Data quality filtering
5. **Visualization** - Heatmaps, node maps, feature analysis
6. **Integration** - Full exploration interface with features

---

## 🎯 What to Do Next

**Right now, focus on Phase 1:**

1. **Create `nanochat/sae.py`**
   - Adapt your existing SparseAutoencoder class
   - Make it work with nanoChat dimensions

2. **Create `scripts/train_sae.py`**
   - Load your trained d12 model
   - Extract activations
   - Train SAEs

3. **Train SAEs**
   - Start with one layer (e.g., layer 11)
   - Tune hyperparameters
   - Get features working

**Once SAEs are trained, you can:**
- See features in the exploration interface
- Identify concepts
- Implement concept freezing
- Build visualizations

---

## 📝 Summary

**Current Status:**
- ✅ Phase 0: Base training complete
- 🎯 Phase 1: Train SAEs ← **Next!**
- ⏳ Phase 2: Concept freezing (after SAEs)
- ⏳ Phase 3: QCFs (later)
- ⏳ Phase 4: Visualization (after SAEs)

**The order matters:**
1. **SAEs first** - Need them to identify features/concepts
2. **Concept freezing second** - Use SAEs to identify what to freeze
3. **QCFs third** - Data filtering during mid-training
4. **Visualization fourth** - Show SAE features in UI

**You're ready for Phase 1!** 🚀


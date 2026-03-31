# SAE & QCF Adaptation Plan

## Review of Your Reference Implementations

### SAE Implementation (from `sae_tools(1).py`)

**Key Components:**
1. **SparseAutoencoder Class**
   - Input dim: 512 (Pythia-70m)
   - Hidden dim: 4096 (features)
   - Encoder: Linear(input_dim → hidden_dim) + ReLU
   - Decoder: Linear(hidden_dim → input_dim) + Sigmoid
   - Sparsity loss: L1 norm of hidden activations

2. **Training Process**
   - L2 normalization of activations
   - MSE reconstruction loss
   - L1 sparsity loss
   - Adam optimizer (lr=0.001)
   - Hyperparameters: sparsity_target, sparsity_weight

3. **Activation Extraction**
   - Hook on Pythia layer: `gpt_neox.layers.0`
   - Captures activations: `output[0][:, -1, :]` (last token)
   - Shape: [batch_size, 512]

### QCF Implementation (from `brightwoven(1).py`)

**Key Components:**
1. **QualityClassifierFilter Class**
   - Embedding layer
   - FC1: Linear(embedding_dim → hidden_dim) + ReLU
   - FC2: Linear(hidden_dim → output_dim)
   - Output: Binary classification (high-quality vs low-quality)

2. **Training Process**
   - Trained on high-quality vs low-quality examples
   - Activations extracted from ReLU layer
   - Used for SAE training on QCF activations

---

## Adaptations Needed for nanoChat

### 1. Model Dimensions

**Pythia (Your Reference):**
- Input dim: 512
- Hidden dim: 4096 (8x expansion)

**nanoChat d12 (Your Model):**
- n_embd: 768 (embedding dimension)
- n_layer: 12
- n_head: 6
- vocab_size: 50304

**Adaptation:**
- SAE input_dim: 768 (instead of 512)
- SAE hidden_dim: 768 * 8 = 6144 (or 4096, your choice)
- Need to match nanoChat's activation dimensions

### 2. Activation Extraction

**Pythia (Your Reference):**
```python
target_layer_name = "gpt_neox.layers.0"
target_layer = dict(BASE_MODEL.named_modules())[target_layer_name]
target_layer.register_forward_hook(hook_fn)
```

**nanoChat (Needs Adaptation):**
- nanoChat uses `Block` modules
- Layer structure: `model.blocks[0]`, `model.blocks[6]`, `model.blocks[11]`
- Need to hook into the right place (after attention? after MLP?)
- Activation shape: [batch_size, seq_len, n_embd] = [batch_size, seq_len, 768]

**Key Differences:**
- Pythia: HuggingFace model structure
- nanoChat: Custom GPT structure with `Block` modules
- Need to identify correct hook location

### 3. Tokenization

**Pythia (Your Reference):**
- Uses HuggingFace tokenizer: `AutoTokenizer.from_pretrained("EleutherAI/pythia-70m")`

**nanoChat (Needs Adaptation):**
- Uses custom BPE tokenizer: `nanochat.tokenizer.Tokenizer`
- Different API: `tokenizer.encode()`, `tokenizer.decode()`
- Different vocab size: 50304 (vs Pythia's ~50k)

### 4. Model Loading

**Pythia (Your Reference):**
```python
BASE_MODEL = AutoModelForCausalLM.from_pretrained(model_name)
```

**nanoChat (Needs Adaptation):**
```python
from nanochat.checkpoint_manager import load_checkpoint
model, _, _ = load_checkpoint(checkpoint_dir, step, device)
```

---

## Adaptation Strategy

### Phase 1: SAE Module (`nanochat/sae.py`)

**What to Keep:**
- ✅ SparseAutoencoder class structure
- ✅ Training loop logic
- ✅ L2 normalization approach
- ✅ Sparsity loss (L1)
- ✅ Hyperparameter tuning process

**What to Change:**
- 🔄 Input dim: 512 → 768 (nanoChat n_embd)
- 🔄 Hidden dim: 4096 → 6144 (or keep 4096, your choice)
- 🔄 Model loading: HuggingFace → nanoChat checkpoint loading
- 🔄 Activation observation: Pythia hooks → nanoChat hooks

### Phase 2: Training Script (`scripts/train_sae.py`)

**What to Keep:**
- ✅ Training loop structure
- ✅ DataLoader setup
- ✅ Normalization process
- ✅ Hyperparameter tuning

**What to Change:**
- 🔄 Model loading: Load nanoChat d12 model
- 🔄 Hook registration: nanoChat layer structure
- 🔄 Activation shape handling: [batch, seq, 768] vs [batch, 512]
- 🔄 Tokenization: nanoChat tokenizer

### Phase 3: QCF Module (`nanochat/qcf.py`)

**What to Keep:**
- ✅ QualityClassifierFilter class structure
- ✅ Training approach (high-quality vs low-quality)
- ✅ Activation observation from ReLU

**What to Change:**
- 🔄 Vocab size: Match nanoChat's vocab_size (50304)
- 🔄 Tokenization: nanoChat tokenizer
- 🔄 Integration: nanoChat's data pipeline

---

## Key Decisions Needed

### 1. SAE Hidden Dimension

**Options:**
- **Option A:** 768 * 8 = 6144 (8x expansion, matches your pattern)
- **Option B:** 4096 (keep same as Pythia, proven to work)
- **Option C:** 768 * 16 = 12288 (more features, but larger)

**Recommendation:** Start with 4096 (Option B) - proven to work, then experiment.

### 2. Which Layers to Train SAEs On

**Your Reference:** Layer 0 only

**Options for nanoChat:**
- **Option A:** Layer 0 only (early features)
- **Option B:** Layers 0, 6, 11 (early, middle, late)
- **Option C:** All layers (comprehensive but expensive)

**Recommendation:** Start with layers 0, 6, 11 (Option B) - matches your understanding module monitoring.

### 3. Activation Observation Point

**Where to hook in nanoChat Block:**
- After attention?
- After MLP?
- After layer norm?

**Need to investigate nanoChat's Block structure to determine best hook location.**

---

## Next Steps

1. **Investigate nanoChat Block Structure**
   - Understand where activations should be observed/collected
   - Identify hook registration points

2. **Create `nanochat/sae.py`**
   - Adapt SparseAutoencoder for 768-dim input
   - Keep proven training logic

3. **Create `scripts/train_sae.py`**
   - Load nanoChat d12 model
   - Collect/observe activations from layers 0, 6, 11
   - Train SAEs with adapted dimensions

4. **Test with Small Sample**
   - Collect/observe activations from a few batches
   - Verify dimensions match
   - Train small SAE to test pipeline

5. **Full Training**
   - Train SAEs on all training data
   - Tune hyperparameters
   - Save trained SAE models

---

## Questions to Answer

1. **Where exactly in nanoChat Block should we observe/collect activations?**
   - Need to examine `nanochat/gpt.py` Block structure

2. **Should we use last token activations or mean pooling?**
   - Your reference uses last token: `output[0][:, -1, :]`
   - Could also use mean: `output[0].mean(dim=1)`

3. **What sparsity_weight to start with?**
   - Your reference used 0.001 (tuned)
   - Start there and adjust

4. **How much data to collect?**
   - Your reference collected activations from training data
   - For nanoChat: collect from validation set or training set?

---

## My Thoughts

**Your SAE implementation looks solid!** The key adaptations are:
1. Dimension changes (512 → 768)
2. Model loading (HuggingFace → nanoChat)
3. Hook registration (Pythia structure → nanoChat structure)

**The core SAE logic can stay the same** - it's proven to work!

**For QCF**, it's more straightforward - just need to adapt vocab size and tokenization.

**Ready to proceed?** I can:
1. Investigate nanoChat's Block structure
2. Create the adapted SAE module
3. Create the training script
4. Test the pipeline

What would you like to tackle first?


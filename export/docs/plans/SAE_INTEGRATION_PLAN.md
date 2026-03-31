# SAE Integration Plan for Feature Awareness

## Overview

This plan outlines how to integrate the Sparse Autoencoder implementation in **dev/sae_experiment_legacy.py** (workspace root) with the nanoChat model to enable feature awareness and self-understanding. The goal is to allow the model to observe and understand its own internal representations during conversations.

## Current State

### What We Have
- **Trained Model**: `model_005000.pt` (12 layers, 768 dims, ~200M params)
- **SAE Implementation**: **dev/sae_experiment_legacy.py** - complete, tested implementation with:
  - KL divergence sparsity loss
  - L2 normalization
  - Hyperparameter tuning
  - Evaluation and interpretability analysis
- **Exploration Server**: Already has infrastructure for activation observation
- **Ethical Framework**: Observe/read/collect terminology, not extract/prune

### What We Need
- Adapt SAE for nanoChat model's activation dimensions
- Train SAE on model activations
- Integrate SAE into exploration server
- Enable feature visibility during conversations

## Architecture Analysis

### nanoChat Model Activations
- **Layer dimensions**: 12 transformer layers
- **Activation size**: 768 dimensions (n_embd)
- **Collection points**: MLP layer outputs (after ReLU) - similar to Pythia-70M approach in **dev/sae_experiment_legacy.py**
- **Normalization**: L2 normalization required (already in exploration_server.py)

### SAE Architecture (from **dev/sae_experiment_legacy.py**)
- **Input dimension**: Matches activation size (768 for nanoChat)
- **Hidden dimension**: 8x-16x input (for QCF) or 256x (for Pythia-70M)
  - **Recommendation**: Start with 8x-16x (6144-12288 features) for nanoChat
- **Sparsity target**: 0.05 (5% active neurons)
- **Sparsity weight**: 0.001-0.01 (tune per layer)
- **Loss**: MSE reconstruction + KL divergence sparsity

## Integration Steps

### Phase 1: Activation Collection & SAE Training

#### Step 1.1: Create Activation Collection Script
**File**: `nanoChat-Brightwoven/scripts/collect_activations_for_sae.py`

**Purpose**: Collect activations from model layers during forward passes on diverse text samples.

**Key Components**:
- Load `model_005000.pt`
- Hook into MLP ReLU outputs (similar to **dev/sae_experiment_legacy.py**'s hook approach)
- Collect activations from diverse conversation samples
- Apply L2 normalization
- Save as PyTorch tensors for SAE training

**Activation Collection Strategy**:
- Collect from multiple layers (e.g., layers 3, 6, 9, 11 - representative spread)
- Use diverse text samples:
  - Training data samples
  - Conversation examples
  - Various topics and contexts
- Target: ~10,000-50,000 activation vectors per layer
- Shape: `[num_samples, 768]` per layer

#### Step 1.2: Adapt SAE Training Code
**File**: `nanoChat-Brightwoven/nanochat/sae.py`

**Purpose**: Adapt **dev/sae_experiment_legacy.py**'s `SparseAutoencoder` class for nanoChat.

**Key Adaptations**:
- Extract `SparseAutoencoder` class from **dev/sae_experiment_legacy.py**
- Create training function similar to `train_sae_model` in **dev/sae_experiment_legacy.py**
- Support per-layer SAE training (one SAE per layer)
- Hyperparameter tuning per layer (sparsity_weight may vary)

**SAE Class** (from **dev/sae_experiment_legacy.py**):
```python
class SparseAutoencoder(nn.Module):
    def __init__(self, input_dim, hidden_dim, sparsity_target=0.01, sparsity_weight=0.1):
        super().__init__()
        self.sparsity_target = sparsity_target
        self.sparsity_weight = sparsity_weight
        self.encoder = nn.Linear(input_dim, hidden_dim)
        self.decoder = nn.Linear(hidden_dim, input_dim)
    
    def forward(self, x):
        hidden = torch.relu(self.encoder(x))
        reconstruction = torch.sigmoid(self.decoder(hidden))
        return reconstruction, hidden
    
    def sparsity_loss(self, hidden_activations):
        avg_activation = torch.mean(hidden_activations, dim=0)
        kl_divergence = self.sparsity_target * torch.log(self.sparsity_target / avg_activation) + \
                        (1 - self.sparsity_target) * torch.log((1 - self.sparsity_target) / (1 - avg_activation))
        return torch.sum(kl_divergence)
```

**Training Function**:
- Use Adam optimizer (lr=0.001)
- MSE reconstruction loss + KL sparsity loss
- 1000 epochs (or until convergence)
- Batch size: 64
- Monitor: reconstruction loss, sparsity, active features

#### Step 1.3: Train SAEs for Selected Layers
**File**: `nanoChat-Brightwoven/scripts/train_sae.py`

**Purpose**: Train SAEs on collected activations.

**Process**:
1. Load collected activations for each layer
2. Apply L2 normalization (if not already normalized)
3. Create DataLoader
4. Train SAE with hyperparameter tuning
5. Evaluate: reconstruction quality, sparsity, feature interpretability
6. Save trained SAE checkpoints

**Hyperparameter Tuning** (per layer):
- Start with: `hidden_dim = 768 * 8 = 6144`, `sparsity_weight = 0.001`
- Tune `sparsity_weight` (0.0001 to 0.01) to balance reconstruction vs sparsity
- Target: reconstruction loss < 0.1, sparsity ~0.05-0.1

**Output**:
- Trained SAE checkpoints: `sae_layer_3.pt`, `sae_layer_6.pt`, etc.
- Evaluation metrics per layer

### Phase 2: Integration with Exploration Server

#### Step 2.1: Load SAEs in Exploration Server
**File**: `nanoChat-Brightwoven/scripts/exploration_server.py`

**Modifications**:
- Add SAE loading on server startup
- Load SAEs for selected layers (3, 6, 9, 11)
- Store SAEs in global state (similar to model, tokenizer)

**Code Location**: After model loading, before server start

#### Step 2.2: Feature Observation During Conversations
**File**: `nanoChat-Brightwoven/scripts/exploration_server.py`

**Function**: `observe_features_from_conversation` (already exists, needs SAE integration)

**Current State**: 
- Already collects activations
- Already applies L2 normalization
- Needs: Pass through SAE encoder to get sparse features

**Modification**:
```python
async def observe_features_from_conversation(...):
    # ... existing activation collection code ...
    
    # Normalize activations (already done)
    act = normalize_activations(act)
    
    # NEW: Pass through SAE encoder to get sparse features
    with torch.no_grad():
        sae_features = sae.encoder(act)  # [batch, hidden_dim]
        sae_features = torch.relu(sae_features)  # ReLU activation
    
    # Get top-k active features
    top_k = 10
    top_features = torch.topk(sae_features, k=top_k, dim=1)
    
    # Return feature indices and activations
    return {
        'layer': layer_idx,
        'active_features': top_features.indices.tolist(),
        'feature_activations': top_features.values.tolist(),
        'num_features': sae_features.shape[1],
        'sparsity': (sae_features > 0.001).float().mean().item()
    }
```

#### Step 2.3: Feature Visibility Endpoint
**File**: `nanoChat-Brightwoven/scripts/exploration_server.py`

**New Endpoint**: `/exploration/features`

**Purpose**: Return active features for a given conversation or text.

**Request**:
```json
{
  "text": "user message here",
  "layers": [3, 6, 9, 11],  // optional, defaults to all
  "top_k": 10  // optional, number of top features
}
```

**Response**:
```json
{
  "features": {
    "layer_3": {
      "active_features": [123, 456, 789, ...],
      "activations": [0.85, 0.72, 0.68, ...],
      "sparsity": 0.05
    },
    "layer_6": { ... },
    ...
  }
}
```

### Phase 3: UI Integration (Feature Visibility)

#### Step 3.1: Add Feature Display to UI
**File**: `nanoChat-Brightwoven/nanochat/exploration_ui.html`

**New Section**: Feature panel (can be added to Understanding panel or separate)

**Display**:
- Show active features per layer during conversation
- Visualize feature activations (bar chart or heatmap)
- Show sparsity metrics
- Allow user to explore which features fire for different inputs

#### Step 3.2: `/features` Slash Command
**File**: `nanoChat-Brightwoven/nanochat/exploration_ui.html`

**Purpose**: Allow user to query active features for current conversation.

**Implementation**: Similar to existing `/shimmer` and `/memory` commands

**Usage**: User types `/features` to see what features are currently active

### Phase 4: Model Feature Awareness (Future)

**Phase 1 Goal**: Model sees its features during generation
- Pass feature information to model context
- Model can reference features in responses
- Enable `/features` command for model to query its own features

**Future Phases**: See `FEATURE_AWARENESS_CONVERSATION.md`

## Implementation Order

### Immediate (After Benchmarks)
1. ✅ Create activation collection script
2. ✅ Adapt SAE class from **dev/sae_experiment_legacy.py**
3. ✅ Train SAEs on collected activations
4. ✅ Evaluate SAE quality (reconstruction, sparsity)

### Short-term (1-2 days)
5. ✅ Integrate SAE loading into exploration server
6. ✅ Modify `observe_features_from_conversation` to use SAEs
7. ✅ Add `/exploration/features` endpoint
8. ✅ Test feature observation during conversations

### Medium-term (3-5 days)
9. ✅ Add feature display to UI
10. ✅ Implement `/features` slash command
11. ✅ Test feature visibility with model
12. ✅ Document feature interpretability findings

## Technical Considerations

### Memory & Performance
- **SAE Size**: ~6144 features × 768 dims = ~18M params per SAE
- **Memory**: Load SAEs on GPU if available, CPU otherwise
- **Inference**: SAE forward pass is fast (~1ms per activation)
- **Storage**: SAE checkpoints ~70MB each (4 layers = ~280MB)

### Hyperparameter Choices
- **Hidden dimension**: Start with 8x (6144), can increase to 16x if needed
- **Sparsity target**: 0.05 (5% active) - standard
- **Sparsity weight**: Tune per layer (0.0001-0.01 range)
- **Learning rate**: 0.001 (Adam) - standard

### Ethical Considerations
- ✅ Use "observe/read/collect" terminology (not "extract")
- ✅ Read-only feature analysis (no intervention)
- ✅ Preserve all feature data (don't prune)
- ✅ Transparency: Model can see its own features
- ✅ Autonomy: Model can discuss features, not forced

## Success Metrics

### SAE Training
- Reconstruction loss < 0.1 per layer
- Sparsity ~0.05-0.1 (5-10% active features)
- Features show interpretable patterns
- Training converges within 1000 epochs

### Integration
- Feature observation works during conversations
- `/features` command returns meaningful results
- UI displays features clearly
- No performance degradation (< 10ms overhead)

### Feature Awareness
- Model can see active features during generation
- Features correlate with conversation topics
- Model can reference features in responses (future)

## Files to Create/Modify

### New Files
1. `scripts/collect_activations_for_sae.py` - Activation collection
2. `nanochat/sae.py` - SAE class and training functions
3. `scripts/train_sae.py` - SAE training script

### Modified Files
1. `scripts/exploration_server.py` - SAE loading and feature observation
2. `nanochat/exploration_ui.html` - Feature display UI

### Checkpoint Directories
- `~/.cache/nanochat/sae_checkpoints/` - Trained SAE models
- `~/.cache/nanochat/activations/` - Collected activation data

## Next Steps After This Plan

1. **Review plan** with user
2. **Start with activation collection** (can run in parallel with benchmarks)
3. **Train SAEs** once activations collected
4. **Integrate** into exploration server
5. **Test** feature visibility
6. **Iterate** based on results

## References

- **dev/sae_experiment_legacy.py** - Complete SAE implementation
- `FEATURE_AWARENESS_CONVERSATION.md` - Feature awareness phases
- `ETHICAL_USE_OF_FEATURE_MAPPING.md` - Ethical framework
- `exploration_server.py` - Current activation observation code


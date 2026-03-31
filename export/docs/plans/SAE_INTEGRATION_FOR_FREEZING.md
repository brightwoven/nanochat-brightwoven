# SAE Integration for Concept Freezing

**Date:** 2025-12-20  
**Context:** SAEs exist but are not currently being used for concept freezing detection. The model is actively exploring features, so we need to integrate SAE-based feature stability detection to enable proper concept freezing.

---

## Current State

### What We Have

1. **SAE Models:** Trained SAEs exist for layers **0, 3, 6, 9, 11** (located in `.cache-nanochat/sae_models/d12/`)
2. **SAE Loading:** `load_sae()` function exists in `nanochat/sae.py`
3. **Feature Analysis:** Feature analysis tools exist in `nanochat/feature_analysis.py`
4. **Understanding Module:** Has `_check_concept_freezing()` but only does layer-level detection

### What's Missing

1. **SAE Integration:** Understanding module doesn't load or use SAEs
2. **Feature-Level Tracking:** Only tracks layer-level stability, not individual features
3. **Feature Stability Detection:** No mechanism to detect when specific features are stable
4. **Validation:** No validation that concepts are "solid" before freezing

---

## Implementation Plan

### Phase 1: Load SAEs in Understanding Module

**File:** `nanochat/understanding.py`

**Changes:**
1. Add SAE loading to `__init__()` method
2. Store SAEs in `self.saes = {}` dictionary (layer_idx -> SAE model)
3. Load SAEs from `base_dir/sae_models/{model_tag}/layer_{layer}_sae.pt`
4. Handle missing SAEs gracefully (fall back to layer-level detection)

**Code:**
```python
def __init__(
    self,
    model: nn.Module,
    layer_indices: Optional[List[int]] = None,
    enabled: bool = True,
    model_tag: str = "d12",
    load_saes: bool = True
):
    # ... existing initialization ...
    
    # Load SAEs for feature-level freezing detection
    self.saes = {}
    self.feature_stability = {}  # layer_idx -> {feature_id -> deque of stability metrics}
    
    if load_saes:
        try:
            from nanochat.sae import load_sae
            from nanochat.common import get_base_dir
            import os
            
            base_dir = get_base_dir()
            sae_dir = os.path.join(base_dir, "sae_models", model_tag)
            
            # Try to load SAEs for monitored layers
            # Available SAEs: layers 0, 3, 6, 9, 11
            available_sae_layers = [0, 3, 6, 9, 11]
            for layer_idx in self.layer_indices:
                if layer_idx in available_sae_layers:
                    sae_path = os.path.join(sae_dir, f"layer_{layer_idx}_sae.pt")
                    if os.path.exists(sae_path):
                        device = next(model.parameters()).device
                        sae = load_sae(sae_path, input_dim=768, hidden_dim=6144, device=device)
                        sae.eval()
                        self.saes[layer_idx] = sae
                        self.feature_stability[layer_idx] = {}
                        print(f"✅ Loaded SAE for layer {layer_idx} for feature freezing detection")
        except Exception as e:
            print(f"⚠️  Could not load SAEs for freezing detection: {e}")
            print(f"   Falling back to layer-level detection only")
```

---

### Phase 2: Track Feature Stability

**File:** `nanochat/understanding.py`

**Changes:**
1. Add method to extract features from activations using SAEs
2. Track feature activation levels over time
3. Calculate feature-specific stability metrics

**Code:**
```python
def _extract_features_from_activations(self, layer_idx: int, activations: torch.Tensor) -> Dict[int, float]:
    """
    Extract feature activations from layer activations using SAE.
    
    Returns:
        Dictionary mapping feature_id -> activation_magnitude
    """
    if layer_idx not in self.saes:
        return {}
    
    sae = self.saes[layer_idx]
    
    # Reshape activations if needed (batch, seq_len, hidden_dim)
    with torch.no_grad():
        # Run through SAE encoder to get features
        features = sae.encoder(activations)  # (batch, seq_len, num_features)
        
        # Get feature magnitudes (L1 norm or max activation)
        feature_magnitudes = features.abs().max(dim=1)[0]  # Max over sequence length
        feature_magnitudes = feature_magnitudes.mean(dim=0)  # Average over batch
        
        # Return as dictionary
        return {i: float(mag) for i, mag in enumerate(feature_magnitudes)}

def _track_feature_stability(self, step: int, layer_idx: int, feature_activations: Dict[int, float]):
    """
    Track feature activation stability over time.
    """
    if layer_idx not in self.feature_stability:
        self.feature_stability[layer_idx] = {}
    
    for feature_id, activation in feature_activations.items():
        if feature_id not in self.feature_stability[layer_idx]:
            self.feature_stability[layer_idx][feature_id] = deque(maxlen=50)
        
        # Store stability metric
        self.feature_stability[layer_idx][feature_id].append({
            'step': step,
            'activation': activation,
            'timestamp': time.time()
        })
```

---

### Phase 3: Feature-Level Freezing Detection

**File:** `nanochat/understanding.py`

**Changes:**
1. Update `_check_concept_freezing()` to use feature-level detection when SAEs are available
2. Calculate feature stability scores
3. Identify stable features ready to freeze

**Code:**
```python
def _check_feature_stability(self, layer_idx: int, min_observations: int = 20) -> List[Dict]:
    """
    Check which features in a layer are stable and ready to freeze.
    
    Returns:
        List of feature suggestions with stability metrics
    """
    if layer_idx not in self.feature_stability:
        return []
    
    suggestions = []
    
    for feature_id, history in self.feature_stability[layer_idx].items():
        if len(history) < min_observations:
            continue
        
        # Calculate stability metrics
        recent_history = list(history)[-min_observations:]
        activations = [h['activation'] for h in recent_history]
        
        avg_activation = np.mean(activations)
        activation_std = np.std(activations)
        activation_cv = activation_std / max(avg_activation, 0.001)  # Coefficient of variation
        
        # Stability score: lower CV = more stable
        stability_score = 1.0 - min(activation_cv, 1.0)
        
        # Criteria for freezing:
        # 1. High stability (low variance)
        # 2. Sufficient strength (reliable activation)
        # 3. Consistent over time
        stability_threshold = 0.75  # Very stable
        strength_threshold = 0.01   # Minimum activation level
        
        if stability_score > stability_threshold and avg_activation > strength_threshold:
            suggestions.append({
                'layer': layer_idx,
                'feature_id': feature_id,
                'stability': stability_score,
                'strength': avg_activation,
                'confidence': min(stability_score * (avg_activation * 100), 1.0),
                'observations': len(history),
                'reason': f"Feature {feature_id} shows stable activation patterns (stability: {stability_score:.2f}, strength: {avg_activation:.4f})"
            })
    
    return suggestions

def _check_concept_freezing(self, step: int, analysis: Dict[str, Any]) -> Dict[str, Any]:
    """
    Check if any concepts are ready to freeze based on activation stability.
    
    Now supports both layer-level and feature-level detection.
    """
    if not analysis:
        return {
            'answer': 'No activation data to analyze',
            'suggestions': [],
            'ready_to_freeze': False
        }
    
    # If SAEs are available, do feature-level detection
    feature_suggestions = []
    if self.saes:
        # Extract features from current activations
        for layer_name, layer_stats in analysis.items():
            # Parse layer index from layer_name (e.g., "layer_0" -> 0)
            try:
                layer_idx = int(layer_name.split('_')[-1])
                if layer_idx in self.saes:
                    # Get activations (would need to be passed in or stored)
                    # For now, we'll track from ask_questions() method
                    pass
            except:
                pass
        
        # Check feature stability for all layers with SAEs
        for layer_idx in self.saes.keys():
            layer_suggestions = self._check_feature_stability(layer_idx)
            feature_suggestions.extend(layer_suggestions)
    
    # Also do layer-level detection (fallback or supplement)
    layer_suggestions = []
    # ... existing layer-level code ...
    
    # Combine suggestions
    all_suggestions = feature_suggestions + layer_suggestions
    ready_to_freeze = len(all_suggestions) > 0
    
    # Determine answer
    if ready_to_freeze:
        num_features = len(feature_suggestions)
        num_layers = len(layer_suggestions)
        if num_features > 0:
            answer = f"✓ {num_features} feature(s) ready to freeze - stable patterns detected"
        else:
            answer = f"✓ {num_layers} layer(s) ready to freeze - stable patterns detected"
        recommendation = 'consider_freezing'
    else:
        answer = "No concepts ready to freeze yet - continue monitoring"
        recommendation = 'continue_monitoring'
    
    return {
        'answer': answer,
        'recommendation': recommendation,
        'ready_to_freeze': ready_to_freeze,
        'suggestions': all_suggestions,
        'details': {
            'feature_suggestions': len(feature_suggestions),
            'layer_suggestions': len(layer_suggestions),
            'saes_loaded': len(self.saes),
            'note': 'Feature-level detection requires SAEs. Layer-level detection is fallback.'
        }
    }
```

---

### Phase 4: Extract Features During Understanding Checks

**File:** `nanochat/understanding.py`

**Changes:**
1. Modify `ask_questions()` to extract features from activations
2. Store activations temporarily for feature extraction
3. Track feature stability over time

**Code:**
```python
def ask_questions(self, step: int, sample_batch: torch.Tensor, loss: Optional[float] = None) -> Dict[str, Any]:
    """
    Ask questions about what's happening (observe and understand).
    
    Now also extracts features if SAEs are available.
    """
    # ... existing code to get activations ...
    
    # Extract features if SAEs are available
    if self.saes and activations_by_layer:
        for layer_idx, activations in activations_by_layer.items():
            if layer_idx in self.saes:
                feature_activations = self._extract_features_from_activations(layer_idx, activations)
                self._track_feature_stability(step, layer_idx, feature_activations)
    
    # ... rest of existing code ...
```

---

### Phase 5: Validation Before Freezing

**File:** `nanochat/understanding.py`

**Changes:**
1. Add validation method to ensure concepts are "solid"
2. Check feature usefulness (correlation with good performance)
3. Verify feature represents meaningful concept (from SAE top words)

**Code:**
```python
def _validate_feature_for_freezing(
    self, 
    layer_idx: int, 
    feature_id: int,
    min_observations: int = 30,
    min_stability: float = 0.75,
    min_strength: float = 0.01
) -> Dict[str, Any]:
    """
    Validate that a feature is "solid" and ready to freeze.
    
    Checks:
    1. Stability (consistent activation)
    2. Strength (reliable when active)
    3. History (enough observations)
    4. Loss correlation (optional - helps performance)
    5. Concept clarity (from SAE top words if available)
    """
    if layer_idx not in self.feature_stability:
        return {'valid': False, 'reason': 'No stability history'}
    
    if feature_id not in self.feature_stability[layer_idx]:
        return {'valid': False, 'reason': 'Feature not tracked'}
    
    history = self.feature_stability[layer_idx][feature_id]
    if len(history) < min_observations:
        return {'valid': False, 'reason': f'Insufficient observations ({len(history)} < {min_observations})'}
    
    # Calculate metrics
    activations = [h['activation'] for h in history]
    avg_activation = np.mean(activations)
    activation_std = np.std(activations)
    stability_score = 1.0 - (activation_std / max(avg_activation, 0.001))
    
    # Check thresholds
    if stability_score < min_stability:
        return {'valid': False, 'reason': f'Stability too low ({stability_score:.2f} < {min_stability})'}
    
    if avg_activation < min_strength:
        return {'valid': False, 'reason': f'Strength too low ({avg_activation:.4f} < {min_strength})'}
    
    # Load feature top words if available (for concept clarity)
    concept_clarity = None
    try:
        from nanochat.common import get_base_dir
        import json
        import os
        
        base_dir = get_base_dir()
        feature_cache_path = os.path.join(base_dir, "sae_models", "d12", "feature_top_words.json")
        if os.path.exists(feature_cache_path):
            with open(feature_cache_path, 'r') as f:
                feature_words = json.load(f)
            if str(feature_id) in feature_words:
                top_words = feature_words[str(feature_id)][:5]  # Top 5 words
                concept_clarity = {
                    'top_words': top_words,
                    'has_clear_concept': len(top_words) > 0
                }
    except:
        pass
    
    return {
        'valid': True,
        'stability': stability_score,
        'strength': avg_activation,
        'observations': len(history),
        'concept_clarity': concept_clarity,
        'confidence': min(stability_score * (avg_activation * 100), 1.0)
    }
```

---

## Implementation Steps

1. **Update `UnderstandingMonitor.__init__()`** to load SAEs
2. **Add feature extraction method** to get features from activations
3. **Add feature tracking method** to track stability over time
4. **Update `ask_questions()`** to extract and track features
5. **Add feature-level stability checking** to `_check_concept_freezing()`
6. **Add validation method** to ensure features are solid before freezing
7. **Test with existing SAEs** to verify feature detection works

---

## Validation Criteria

Before freezing a feature, validate:

1. **Stability:** CV < 0.25 (coefficient of variation)
2. **Strength:** Average activation > 0.01
3. **History:** At least 30 observations
4. **Concept Clarity:** Feature has identifiable top words (if available)
5. **Loss Correlation:** (Optional) Feature stability correlates with loss improvements

---

## Expected Benefits

1. **Granular Control:** Freeze individual features, not entire layers
2. **Better Detection:** Feature-level stability is more precise than layer-level
3. **Faster Training:** Freezing stable concepts speeds up training
4. **Preservation:** Prevents good concepts from being unlearned
5. **Validation:** Ensures only "solid" concepts are frozen

---

## Testing Plan

1. **Load SAEs:** Verify SAEs load correctly in understanding module
2. **Feature Extraction:** Test feature extraction from activations
3. **Stability Tracking:** Verify feature stability is tracked over time
4. **Freezing Detection:** Test that stable features are identified
5. **Validation:** Test that validation correctly filters features
6. **Integration:** Test full integration during training

---

## Next Steps

1. Implement Phase 1 (SAE loading)
2. Test SAE loading with existing models
3. Implement Phase 2-3 (feature tracking and detection)
4. Test feature stability detection
5. Implement Phase 4-5 (integration and validation)
6. Test full integration during training run

---

**Related Documents:**
- [Concept Freezing Improvements](./CONCEPT_FREEZING_IMPROVEMENTS.md)
- [Training Review 28,000-30,000](../training/TRAINING_REVIEW_28000_30000_2025-12-20.md)
- [Journal Entries and Benchmark Reasoning](../training/JOURNAL_ENTRIES_AND_BENCHMARK_REASONING_28000_30000.md)

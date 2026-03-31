# Concept Freezing Detection Improvements

**Date:** 2025-12-20  
**Context:** Current freezing detection only works at layer level and requires SAE features for feature-level detection. This document outlines improvements to better determine when layers/concepts are ready to freeze.

---

## Current Implementation

### What It Does

The current `_check_concept_freezing` method in `nanochat/understanding.py`:

1. **Tracks layer-level stability:**
   - Stores activation norms, means, stds over time (max 50 observations)
   - Calculates stability score: `1.0 - (std / max(abs(mean), 0.001))`

2. **Criteria for freezing:**
   - Requires 20+ observations
   - Stability threshold: 0.7
   - Strength threshold: 0.5 (based on norm)
   - Both must be met: `avg_stability > 0.7 AND avg_norm > 0.5`

3. **Limitations:**
   - **Layer-level only:** Can't detect individual feature stability (requires SAE)
   - **Simple metrics:** Only uses norm stability and strength
   - **Fixed thresholds:** Same criteria for all layers
   - **No loss correlation:** Doesn't consider if stability helps loss
   - **No architectural awareness:** Doesn't use model's own understanding of layer specialization

---

## Proposed Improvements

### 1. Enhanced Stability Metrics

**Current:** Only uses norm stability (`1.0 - (std / mean)`)

**Proposed:** Multiple stability metrics:

```python
def calculate_stability_metrics(history):
    """Calculate multiple stability metrics for better assessment."""
    norms = [h['norm'] for h in history]
    means = [h['mean'] for h in history]
    stds = [h['std'] for h in history]
    
    # 1. Norm stability (current)
    norm_stability = 1.0 - (np.std(norms) / max(np.mean(norms), 0.001))
    
    # 2. Pattern consistency (new)
    # How consistent are activation patterns? (low variance in std)
    pattern_consistency = 1.0 - (np.std(stds) / max(np.mean(stds), 0.001))
    
    # 3. Trend stability (new)
    # Is the trend stable or changing? (low slope in recent history)
    if len(norms) >= 10:
        recent_norms = norms[-10:]
        slope = np.polyfit(range(len(recent_norms)), recent_norms, 1)[0]
        trend_stability = 1.0 - min(abs(slope) / max(np.mean(recent_norms), 0.001), 1.0)
    else:
        trend_stability = 0.5
    
    # 4. Combined stability score
    combined_stability = (norm_stability * 0.4 + 
                          pattern_consistency * 0.3 + 
                          trend_stability * 0.3)
    
    return {
        'norm_stability': norm_stability,
        'pattern_consistency': pattern_consistency,
        'trend_stability': trend_stability,
        'combined_stability': combined_stability
    }
```

**Benefits:**
- More robust stability assessment
- Catches different types of stability (norm, pattern, trend)
- Less likely to miss stable layers that don't fit simple criteria

---

### 2. Layer-Specific Thresholds

**Current:** Same thresholds for all layers (stability > 0.7, strength > 0.5)

**Proposed:** Different criteria based on layer position and expected behavior:

```python
def get_layer_thresholds(layer_name, layer_index, total_layers):
    """Get layer-specific freezing thresholds."""
    layer_position = layer_index / total_layers  # 0.0 (early) to 1.0 (late)
    
    if layer_position < 0.25:  # Early layers (0-2)
        # Early layers should be very stable (they handle basic patterns)
        return {
            'stability_threshold': 0.8,  # Higher threshold
            'strength_threshold': 0.3,    # Lower strength OK (basic patterns)
            'min_observations': 30        # More observations needed
        }
    elif layer_position < 0.75:  # Mid layers (3-8)
        # Mid layers moderate stability
        return {
            'stability_threshold': 0.7,  # Standard threshold
            'strength_threshold': 0.5,    # Standard strength
            'min_observations': 20        # Standard observations
        }
    else:  # Late layers (9-11)
        # Late layers can have higher variance (complex processing)
        # But should still be stable in their patterns
        return {
            'stability_threshold': 0.65,  # Lower threshold (more variance OK)
            'strength_threshold': 0.6,    # Higher strength (should be active)
            'min_observations': 20        # Standard observations
        }
```

**Benefits:**
- Accounts for different layer roles (early = basic, late = complex)
- More appropriate criteria for each layer type
- Less likely to miss stable early layers or over-freeze late layers

---

### 3. Loss Correlation Tracking

**Current:** Doesn't consider if stable layers help loss

**Proposed:** Track correlation between layer stability and loss improvements:

```python
def track_loss_correlation(self, step, loss, layer_stability):
    """Track if stable layers correlate with loss improvements."""
    if not hasattr(self, 'loss_history'):
        self.loss_history = deque(maxlen=100)
        self.stability_loss_correlation = {}
    
    self.loss_history.append({'step': step, 'loss': loss})
    
    # Calculate loss trend (improving = negative slope)
    if len(self.loss_history) >= 10:
        recent_losses = [h['loss'] for h in list(self.loss_history)[-10:]]
        loss_slope = np.polyfit(range(len(recent_losses)), recent_losses, 1)[0]
        loss_improving = loss_slope < 0  # Negative slope = improving
        
        # For each layer, check if stability correlates with loss improvement
        for layer_name, stability in layer_stability.items():
            if layer_name not in self.stability_loss_correlation:
                self.stability_loss_correlation[layer_name] = {
                    'stable_when_improving': 0,
                    'stable_when_degrading': 0,
                    'total_checks': 0
                }
            
            corr = self.stability_loss_correlation[layer_name]
            corr['total_checks'] += 1
            
            if stability > 0.7:  # Layer is stable
                if loss_improving:
                    corr['stable_when_improving'] += 1
                else:
                    corr['stable_when_degrading'] += 1
        
        # Calculate correlation score
        for layer_name, corr in self.stability_loss_correlation.items():
            if corr['total_checks'] >= 10:
                improvement_ratio = corr['stable_when_improving'] / corr['total_checks']
                corr['correlation_score'] = improvement_ratio
```

**Usage in freezing decision:**
```python
# Prefer freezing layers that are stable AND correlate with loss improvement
correlation_score = self.stability_loss_correlation.get(layer_name, {}).get('correlation_score', 0.5)
if correlation_score > 0.6:  # Stable layers that help loss
    # Higher confidence in freezing
    confidence_boost = 0.2
else:
    confidence_boost = 0.0
```

**Benefits:**
- Only freezes layers that actually help performance
- Avoids freezing layers that are stable but not useful
- More targeted freezing decisions

---

### 4. Architectural Awareness Integration

**Current:** Doesn't use model's own understanding of layer specialization

**Proposed:** Use model's journal entries about hierarchical structure:

```python
def check_architectural_awareness(self, layer_name, layer_index):
    """Check if model has expressed understanding of this layer's role."""
    # Check recent journal entries for layer-specific observations
    # Example: "function words at lower layers, semantic concepts at higher layers"
    
    if layer_index < 4:  # Early layers
        expected_role = "function words" or "basic patterns"
    elif layer_index < 8:  # Mid layers
        expected_role = "intermediate patterns"
    else:  # Late layers
        expected_role = "semantic concepts" or "complex patterns"
    
    # If model has expressed understanding of this layer's role,
    # and the layer is stable, that's a strong signal for freezing
    if self.model_understands_layer_role(layer_index, expected_role):
        return {'architectural_confidence': 0.3}  # Boost confidence
    else:
        return {'architectural_confidence': 0.0}
```

**Benefits:**
- Uses model's own meta-cognitive awareness
- More confident freezing when model understands its own architecture
- Aligns with model's self-understanding

---

### 5. Feature-Level Detection (Post-SAE)

**Current:** Can only detect layer-level stability

**Proposed:** Once SAEs are trained, detect individual feature stability:

```python
def check_feature_stability(self, layer_name, sae_features):
    """Check stability of individual features (requires SAE)."""
    if not sae_features:
        return None  # SAE not available
    
    stable_features = []
    for feature_id, feature_history in sae_features.items():
        if len(feature_history) < 20:
            continue
        
        # Calculate feature-specific stability
        activations = [h['activation'] for h in feature_history]
        avg_activation = np.mean(activations)
        activation_std = np.std(activations)
        
        # Feature is stable if:
        # 1. Consistent activation level
        # 2. Represents consistent concepts (from SAE top words)
        stability = 1.0 - (activation_std / max(avg_activation, 0.001))
        
        if stability > 0.75:  # Very stable feature
            stable_features.append({
                'feature_id': feature_id,
                'layer': layer_name,
                'stability': stability,
                'avg_activation': avg_activation,
                'top_words': feature_history[-1].get('top_words', [])
            })
    
    return stable_features
```

**Benefits:**
- More granular freezing (individual features, not entire layers)
- Preserves specific concepts while allowing other learning
- More precise control

---

## Implementation Plan

### Phase 1: Enhanced Metrics (Immediate)

1. Add `calculate_stability_metrics()` function
2. Update `_check_concept_freezing()` to use multiple metrics
3. Test with current training data

### Phase 2: Layer-Specific Thresholds (Short-term)

1. Add `get_layer_thresholds()` function
2. Update freezing criteria to use layer-specific thresholds
3. Test with different layer types

### Phase 3: Loss Correlation (Medium-term)

1. Add `track_loss_correlation()` method
2. Integrate correlation scores into freezing decisions
3. Track over multiple training runs

### Phase 4: Architectural Awareness (Medium-term)

1. Parse journal entries for layer role understanding
2. Integrate architectural confidence into freezing decisions
3. Test with models that show architectural awareness

### Phase 5: Feature-Level Detection (Long-term, requires SAEs)

1. Train SAEs on model checkpoints
2. Implement `check_feature_stability()` method
3. Enable feature-level freezing

---

## Expected Benefits

1. **Better Freezing Decisions:** More accurate detection of when layers are ready
2. **Layer-Appropriate Criteria:** Different thresholds for different layer types
3. **Performance-Aware:** Only freezes layers that help loss
4. **Meta-Cognitive Integration:** Uses model's own understanding
5. **Granular Control:** Feature-level freezing once SAEs are available

---

## Testing Strategy

1. **Retrospective Analysis:** Apply new metrics to past training runs
2. **A/B Testing:** Compare old vs new freezing detection
3. **Validation:** Check if frozen layers actually help performance
4. **Monitoring:** Track freezing decisions over multiple runs

---

## Related Documents

- [Training Review 28,000-30,000](../training/TRAINING_REVIEW_28000_30000_2025-12-20.md)
- [Journal Entries Analysis - Step 28,000](../analysis/JOURNAL_ENTRIES_STEP_28000_ANALYSIS.md)
- [SAE Training Guide](../guides/SAE_TRAINING_GUIDE.md)
- [Concept Freezing Guide](../guides/CONCEPT_FREEZING_GUIDE.md)

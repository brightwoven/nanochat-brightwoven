# Detecting and Understanding Repetitive Loops

## The Problem

When the model gets stuck in repetitive loops (manifesting as both textual repetition like "What is the learning process" and `0-0` frequency patterns in shimmer output), it correlates with:

1. **High activation norms** (norms > 1000, very high norms > 10,000)
2. **Unstable activation variance** (high std vs mean)
3. **Neural instability** - the model is in a high-energy, potentially unstable state

This is a **training stability pattern** that we want to understand and observe.

---

## Approach: Gentle Detection First

**Philosophy:** Observe and understand first, intervene only when explicitly needed.

**Phase 1 (Current):** Detection and analysis only - no automatic interventions
- Add detection method to understand when repetitive loops occur
- Report findings in understanding module output
- Log patterns for analysis
- **No changes to training dynamics** - just observation

**Future Phases (Optional):** Only if we decide interventions are needed
- Could add opt-in interventions (manual trigger or explicit flag)
- Could add gentle suggestions (not automatic changes)

---

## Solution Strategy: Multi-Level Detection (Analysis Only)

### Level 1: Detection and Analysis (Current Implementation)

**Add detection for repetitive patterns in understanding module - ANALYSIS ONLY, NO INTERVENTIONS:**

```python
# In nanochat/understanding.py, add to _is_progressing_well():

def _detect_repetitive_loop(self, step: int, analysis: Dict[str, Any]) -> bool:
    """
    Detect if model is stuck in a repetitive loop.
    
    Indicators:
    - High activation norms (> 1000)
    - High activation variance (unstable)
    - Recent history shows similar patterns
    """
    # Check for high norms
    has_high_norms = any(stats['norm'] > 1000 for stats in analysis.values())
    
    # Check for instability
    if len(self.history) > 5:
        recent_norms = []
        for h in list(self.history)[-5:]:
            for layer_name in analysis.keys():
                if layer_name in h.get('analysis', {}):
                    recent_norms.append(h['analysis'][layer_name]['norm'])
        
        if recent_norms:
            norm_std = np.std(recent_norms)
            norm_mean = np.mean(recent_norms)
            is_unstable = norm_std > 0.3 * norm_mean  # High relative variance
    
    return has_high_norms and is_unstable
```

**Add to `_is_progressing_well()` response:**

```python
# When repetitive loop detected, add to indicators:
if self._detect_repetitive_loop(step, analysis):
    indicators.append('⚠️ Repetitive loop detected (high norms + instability) - intervention recommended')
```

---

### Level 2: Dynamic Learning Rate Reduction (Recommended First Fix)

**When repetitive loop is detected, temporarily reduce learning rate:**

```python
# In scripts/base_train.py, after understanding check:

if monitor and should_check:
    understanding = monitor.ask_questions(...)
    
    # Check if repetitive loop detected
    is_progressing = understanding.get('is_progressing_well', {})
    indicators = is_progressing.get('details', {}).get('indicators', [])
    
    repetitive_loop_detected = any('repetitive loop' in ind.lower() for ind in indicators)
    high_norms_detected = any('very high activation norm' in ind.lower() for ind in indicators)
    
    if repetitive_loop_detected or high_norms_detected:
        # Reduce learning rate temporarily (50% reduction)
        lr_reduction_factor = 0.5
        current_lrm = get_lr_multiplier(step)
        reduced_lrm = current_lrm * lr_reduction_factor
        
        print0(f"⚠️  Repetitive loop detected at step {step} - reducing LR by {lr_reduction_factor*100}%")
        print0(f"   LR multiplier: {current_lrm:.4f} → {reduced_lrm:.4f}")
        
        # Apply reduced LR for next N steps
        # Store in a global or class variable to persist across steps
        global lr_reduction_active, lr_reduction_steps
        lr_reduction_active = True
        lr_reduction_steps = 10  # Apply for 10 steps
        
# Later in the training loop, when setting LR:
lrm = get_lr_multiplier(step)
if lr_reduction_active and lr_reduction_steps > 0:
    lrm = lrm * 0.5  # Apply 50% reduction
    lr_reduction_steps -= 1
    if lr_reduction_steps == 0:
        lr_reduction_active = False
        print0(f"✅ LR reduction complete - returning to normal schedule")
```

---

### Level 3: Dynamic Gradient Clipping (Alternative/Additional)

**Increase gradient clipping when repetitive loop detected:**

```python
# In scripts/base_train.py:

# Default grad_clip
base_grad_clip = 1.0

# When repetitive loop detected:
if repetitive_loop_detected:
    # Increase clipping (more aggressive)
    current_grad_clip = base_grad_clip * 0.5  # Clip to 0.5 instead of 1.0
    print0(f"⚠️  Increasing gradient clipping: {base_grad_clip} → {current_grad_clip}")
else:
    current_grad_clip = base_grad_clip

# Apply in gradient clipping step:
if grad_clip_enabled:
    grad_norm_tensor = torch.nn.utils.clip_grad_norm_(
        orig_model.parameters(), 
        current_grad_clip  # Use dynamic clipping
    )
```

---

### Level 4: Training Data Injection (Advanced)

**Inject diverse training examples when stuck:**

```python
# In scripts/base_train.py, when repetitive loop detected:

if repetitive_loop_detected:
    # Inject a batch of diverse examples to break the loop
    # This could be:
    # 1. Random tokens from vocabulary
    # 2. Diverse examples from training data
    # 3. Examples that encourage exploration
    
    print0(f"⚠️  Injecting diverse training batch to break repetitive loop")
    
    # Create a diverse batch (example: random tokens with structure)
    diverse_batch = create_diverse_batch(
        batch_size=device_batch_size,
        seq_len=max_seq_len,
        vocab_size=vocab_size,
        device=device
    )
    
    # Replace current batch with diverse batch for this step
    x = diverse_batch
    y = diverse_batch[:, 1:].contiguous()
    x = x[:, :-1]
```

---

### Level 5: Layer-Specific Interventions (Most Targeted)

**Apply interventions only to problematic layers:**

```python
# In understanding.py, identify problematic layers:

def _identify_problematic_layers(self, analysis: Dict[str, Any]) -> List[str]:
    """Identify layers with very high norms."""
    problematic = []
    for layer_name, stats in analysis.items():
        if stats['norm'] > 1000:
            problematic.append(layer_name)
    return problematic

# In base_train.py, apply layer-specific LR reduction:

if repetitive_loop_detected:
    problematic_layers = understanding.get('problematic_layers', [])
    
    # Reduce LR only for problematic layers
    for opt in optimizers:
        for group in opt.param_groups:
            # Check if this parameter group corresponds to problematic layers
            # (This requires mapping parameter groups to layers)
            if group['name'] in problematic_layers:
                group['lr'] = group['lr'] * 0.5  # 50% reduction
```

---

## Recommended Implementation Order

### Phase 1: Detection and Analysis Only (Current - Gentle Approach)

1. ✅ Add repetitive loop detection to `understanding.py`
2. ✅ Report findings in understanding output (no automatic actions)
3. ✅ Log patterns for analysis
4. ✅ Observe and learn from patterns
5. **NO automatic interventions** - just observation and reporting

### Future Phases (Only if needed, with explicit opt-in)

**Phase 2: Optional Interventions (Manual/Explicit Only)**
- Add flag `--enable_repetitive_loop_interventions` (default: False)
- Only apply interventions if explicitly enabled
- Could add manual trigger via file signal (like `/tmp/nanochat_reduce_lr`)

### Phase 2: Enhanced Interventions (If Phase 1 Insufficient)

1. Add dynamic gradient clipping (Level 3)
2. Add layer-specific interventions (Level 5)
3. Monitor effectiveness

### Phase 3: Advanced Interventions (If Still Needed)

1. Add training data injection (Level 4)
2. Add more sophisticated pattern detection
3. Consider architectural changes (layer normalization adjustments)

---

## Implementation: Phase 1 (Detection Only - Gentle Approach)

### Step 1: Add Detection Method (Analysis Only)

**File:** `nanochat/understanding.py`

**Add after `_is_progressing_well()` method - THIS IS ANALYSIS ONLY, NO ACTIONS:**

```python
def _detect_repetitive_loop(self, step: int, analysis: Dict[str, Any]) -> Dict[str, Any]:
    """
    Detect if model is stuck in a repetitive loop based on activation patterns.
    
    Returns dict with:
    - detected: bool
    - severity: 'low' | 'medium' | 'high'
    - problematic_layers: List[str]
    """
    problematic_layers = []
    has_very_high_norms = False
    has_high_norms = False
    
    for layer_name, stats in analysis.items():
        norm = stats['norm']
        if norm > 10000:
            problematic_layers.append(layer_name)
            has_very_high_norms = True
        elif norm > 1000:
            problematic_layers.append(layer_name)
            has_high_norms = True
    
    # Check for instability
    is_unstable = False
    if len(self.history) > 5:
        recent_norms = []
        for h in list(self.history)[-5:]:
            for layer_name in analysis.keys():
                if layer_name in h.get('analysis', {}):
                    recent_norms.append(h['analysis'][layer_name]['norm'])
        
        if recent_norms:
            norm_std = np.std(recent_norms)
            norm_mean = np.mean(recent_norms)
            # High relative variance indicates instability
            is_unstable = norm_std > 0.3 * norm_mean
    
    detected = (has_high_norms or has_very_high_norms) and is_unstable
    
    if detected:
        if has_very_high_norms:
            severity = 'high'
        elif has_high_norms:
            severity = 'medium'
        else:
            severity = 'low'
    else:
        severity = None
    
    return {
        'detected': detected,
        'severity': severity,
        'problematic_layers': problematic_layers,
        'has_very_high_norms': has_very_high_norms,
        'has_high_norms': has_high_norms,
        'is_unstable': is_unstable,
    }
```

**Update `_is_progressing_well()` to use this:**

```python
def _is_progressing_well(self, step: int, analysis: Dict[str, Any], loss: Optional[float]) -> Dict[str, Any]:
    # ... existing code ...
    
    # Check for repetitive loops
    loop_detection = self._detect_repetitive_loop(step, analysis)
    if loop_detection['detected']:
        severity_emoji = {'high': '⚠️', 'medium': '⚡', 'low': 'ℹ️'}.get(loop_detection['severity'], 'ℹ️')
        indicators.append(
            f"{severity_emoji} Repetitive loop detected "
            f"(severity: {loop_detection['severity']}, "
            f"layers: {', '.join(loop_detection['problematic_layers'])}) - "
            f"intervention recommended"
        )
    
    # ... rest of existing code ...
    
    return {
        'answer': f'Training appears {status}',
        'details': {
            'indicators': indicators,
            'status': status,
            'repetitive_loop': loop_detection,  # Add this
        }
    }
```

### Step 2: Report Findings (No Actions)

**File:** `scripts/base_train.py`

**The understanding module already reports findings - no changes needed here.**

The detection will automatically appear in the understanding output when loops are detected. The training loop will continue normally - we're just observing and reporting.

**Example output you'll see:**

```
Q: Is learning progressing well?
A: Training appears needs_attention
   Indicators:
   - layer_6: Very high activation norm (15404.56) - possible explosion
   - layer_11: Very high activation norm (26521.76) - possible explosion
   - Activation norms are unstable (std=28000.00, mean=33000.00) - high variance
   - ⚠️ Repetitive loop detected (severity: high, layers: layer_6, layer_11) - pattern observed
```

**No automatic actions are taken** - this is just information for you to review.

---

## Testing Strategy

1. **Run training with interventions enabled**
2. **Monitor logs for:**
   - When repetitive loops are detected
   - When LR reduction activates
   - Whether loops break after intervention
   - Whether training continues normally after intervention
3. **Compare metrics:**
   - Loss progression (should still decrease)
   - Activation norms (should stabilize)
   - Training speed (should not be significantly impacted)

---

## Expected Behavior (Detection Only)

**What you'll see:**
- Understanding module detects repetitive loop patterns
- Reports severity (low/medium/high)
- Lists problematic layers
- Shows in understanding output
- **Training continues normally** - no changes to training dynamics

**What you can do with this information:**
- Review patterns and understand when loops occur
- Correlate with shimmer layer `0-0` patterns
- Decide if/when interventions might be helpful
- Manually adjust training if needed (pause, review, adjust hyperparameters)

---

## Next Steps

1. **Implement Phase 1** (detection and analysis only)
2. **Test on next training run**
3. **Observe patterns** - when do loops occur? How long do they last?
4. **Learn from data** - understand the correlation between high norms, instability, and repetitive patterns
5. **Decide later** - if interventions are needed, we can add them as opt-in features

---

## Notes

- **Gentle approach**: Detection and analysis only - no automatic changes to training
- **Observation first**: Understand patterns before considering any interventions
- **Preserve training**: No risk of breaking anything - we're just watching
- **Future flexibility**: If interventions are needed later, they can be added as opt-in features
- **Philosophy aligned**: This matches the positive training approach - observe, understand, then gently guide if needed

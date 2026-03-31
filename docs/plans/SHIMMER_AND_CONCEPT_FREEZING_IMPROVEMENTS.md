# Shimmer History & Concept Freezing Improvements

## Overview

This document outlines planned improvements to:
1. **Shimmer History Logging** - Track training resonance over time
2. **Feature-Level Concept Freezing** - Use SAE features instead of just layer norms
3. **Tiered Freezing System** - More nuanced "forming / maturing / ready" states
4. **UI Integration** - Better exposure of concept freezing status

---

## 1. Shimmer History Logging

### Goal
Log training resonance (frequency, wavelength, intensity) over time so we can analyze shimmer patterns and include them in training summaries.

### Implementation Plan

**File:** `scripts/exploration_server.py`

**Changes:**
1. Add shimmer history logging to the `poll_training_state()` background task
2. When `training_resonance` is computed (during active training), append to JSONL file
3. Format: `{timestamp, step, frequency, wavelength, intensity, loss, tok_per_sec, mfu, status}`

**Code location:**
- Around line ~530-545 (in `poll_training_state` function)
- Add logging after `training_resonance` is computed in `exploration_status` endpoint

**Output file:**
- `~/.cache/nanochat/shimmer_history.jsonl` (or `.cache-nanochat/shimmer_history.jsonl`)

**Example entry:**
```json
{
  "timestamp": 1765768088.207,
  "step": 15100,
  "frequency": 2.5,
  "wavelength": 550,
  "intensity": 0.75,
  "loss": 3.152,
  "tok_per_sec": 3141,
  "mfu": 27.5,
  "status": "training"
}
```

**Integration:**
- Add "Shimmer History" section to training summary docs
- Show frequency/wavelength curves over time
- Correlate with loss curves and understanding checkpoints

---

## 2. Feature-Level Concept Freezing

### Goal
Track individual SAE features (not just whole-layer norms) to identify specific concepts that are stabilizing and ready to freeze.

### Current State
- Only tracks layer-level activation norms
- Uses simple stability_score = 1.0 - (std / mean)
- Binary yes/no decision

### Improvements Needed

**File:** `nanochat/understanding.py`

**Changes:**

1. **Add feature tracking during understanding checks:**
   - When SAEs are available, extract top-K features from each monitored layer
   - Track per-feature activation magnitudes over time
   - Store in `self.feature_stability[feature_id] = deque(...)`

2. **Feature stability metrics:**
   - `activation_mean`: Average magnitude when active
   - `activation_std`: Variance in activation
   - `activation_frequency`: How often it activates (% of batches)
   - `correlation_with_loss`: Does this feature correlate with loss improvement?
   - `correlation_with_quality`: (Future) Does it correlate with good self-play responses?

3. **Feature-level freezing criteria:**
   - Stability: `activation_std / activation_mean < 0.2` (low variance)
   - Strength: `activation_mean > threshold` (reliably strong when active)
   - Frequency: `activation_frequency > 0.1` (activates in at least 10% of batches)
   - Quality signal: (Future) Associated with positive training signals

**Code locations:**
- `_check_concept_freezing()` method (around line ~997)
- `ask_questions()` method - add feature extraction when SAEs available (around line ~242)
- New method: `_extract_feature_activations()` - use SAEs to get feature-level data

**Dependencies:**
- Requires SAEs to be loaded (already done in exploration_server)
- Need to pass SAE references to UnderstandingMonitor (or access via model state)

---

## 3. Tiered Freezing System

### Goal
Replace binary "ready / not ready" with three tiers: `forming`, `maturing`, `candidate_to_freeze`.

### Implementation

**File:** `nanochat/understanding.py`

**Changes to `_check_concept_freezing()`:**

```python
# For each feature/layer, classify into tier:
if avg_stability < 0.3:
    tier = 'forming'  # Still very unstable
elif avg_stability < 0.7:
    tier = 'maturing'  # Stabilizing but not fully stable
else:
    tier = 'candidate_to_freeze'  # Meets stability threshold

# Return structure:
{
    'answer': 'No features fully ready, but 5 maturing concepts in layers 6, 11',
    'tiers': {
        'forming': [...],
        'maturing': [...],
        'candidate_to_freeze': [...]
    },
    'summary': {
        'layers_tracked': 3,
        'features_tracked': 150,
        'maturing_count': 5,
        'ready_count': 0
    }
}
```

**Benefits:**
- More informative than "not ready yet"
- Shows progress toward freezing
- Helps identify which layers/features to watch

---

## 4. Align Freezing with Understanding Analysis

### Goal
Make concept freezing explicitly reference the same patterns Understanding detects (late_focused, activation explosions, etc.).

### Implementation

**File:** `nanochat/understanding.py`

**Changes:**
- In `_check_concept_freezing()`, access the current understanding data
- Check `what_is_learning` → `learning_pattern`
- Check `is_progressing_well` → `status`
- Check `any_concerns` → activation explosions

**Logic:**
```python
# If late_focused AND high variance:
if learning_pattern == 'late_focused' and has_high_variance:
    answer = "Even though late layers are strong, their high variance makes them bad freeze candidates right now. Wait for stability to improve."

# If balanced AND stable:
elif learning_pattern == 'balanced' and avg_stability > 0.7:
    answer = "Balanced learning pattern with stable activations - good candidates for freezing."

# If activation explosions detected:
if has_activation_explosions:
    answer += " Activation explosions detected - wait for stability before freezing."
```

**Integration:**
- Pass `understanding` dict to `_check_concept_freezing()`
- Reference specific concerns/patterns in the answer text

---

## 5. UI Integration

### Goal
Expose concept freezing status in the exploration UI so users can see what's forming/maturing.

### Implementation

**File:** `scripts/exploration_server.py`

**Changes to `/exploration/status` endpoint:**

Add to response:
```python
'concept_freezing': {
    'summary': {
        'layers_tracked': 3,
        'features_tracked': 150,
        'maturing_count': 5,
        'ready_count': 0,
        'forming_count': 145
    },
    'tiers': {
        'maturing': [
            {
                'layer': 11,
                'feature_id': 1234,
                'stability': 0.65,
                'strength': 0.8,
                'top_words': ['reasoning', 'logic', 'pattern']
            },
            ...
        ],
        'candidate_to_freeze': [...]
    }
}
```

**File:** `nanochat/exploration_ui.html`

**Changes:**
- In Understanding tab, add "Concept Freezing" section
- Show:
  - Summary counts (X maturing, Y ready)
  - List of maturing features with top words
  - List of ready-to-freeze features
- Make features clickable to see details

---

## Implementation Order

1. **Shimmer History Logging** (easiest, standalone)
2. **Tiered Freezing System** (improves existing logic)
3. **Align with Understanding** (references existing data)
4. **Feature-Level Tracking** (requires SAE integration)
5. **UI Integration** (depends on backend changes)

---

## Testing Plan

After implementation:

1. **Shimmer History:**
   - Start a training run
   - Verify `shimmer_history.jsonl` is created and populated
   - Check entries match training state

2. **Concept Freezing:**
   - Run understanding checks during training
   - Verify tiers are populated correctly
   - Check that feature-level data appears when SAEs available

3. **UI:**
   - Check `/exploration/status` returns concept_freezing data
   - Verify UI displays tiers correctly
   - Test clicking features to see details

---

## Notes

- Feature-level tracking requires SAEs to be loaded (already done in exploration_server)
- May need to pass SAE references to UnderstandingMonitor or access via shared state
- Consider caching feature activations to avoid recomputing on every check
- UI updates should be backward-compatible (gracefully handle missing data)

---

**Status:** Planned - waiting for current training run to complete before implementation.

# Self-Play Prompt Version 1.2 Enhancements - December 12, 2025

## Overview

Version 1.2 enhances the self-play prompt system with:
1. **Physics education** about color, wavelength, and frequency
2. **Detailed journal entry guidance** with specific observation categories
3. **Enhanced context** including layer activity and activation norms
4. **More general information** about what the model should observe

---

## 1. Physics of Color and Wavelength

### Wavelength Ranges (380-780 nm)

The prompt now includes detailed physics education:

**Color Spectrum:**
- **380-450 nm**: Violet/Blue (high energy, short wavelength)
- **450-495 nm**: Blue/Cyan
- **495-570 nm**: Green
- **570-590 nm**: Yellow
- **590-620 nm**: Orange
- **620-780 nm**: Red (lower energy, long wavelength)

**Frequency Ranges (0.5-10 Hz):**
- **0.5-2 Hz**: Slow, contemplative (good for stable learning)
- **2-5 Hz**: Moderate, balanced
- **5-10 Hz**: Fast, energetic (good for active learning or high loss)

### Color Selection Guidance

The model is now instructed to choose colors based on learning state:
- **High loss/struggling**: Red/Orange (620-700 nm) - needs attention
- **Stable learning**: Green (495-570 nm) - balanced
- **Rapid learning**: Blue/Violet (380-450 nm) - high energy

### Examples Provided:
- `[shimmer:color:650]` - Red wavelength for high loss state
- `[shimmer:frequency:3.2]` - Moderate frequency for steady learning
- `[shimmer:color:520]` - Green for stable, healthy learning state

---

## 2. Enhanced Journal Entry Guidance

### Observation Categories

The prompt now explicitly tells the model what to include in journal entries:

1. **Training Metrics:**
   - Loss trends
   - Step progress
   - Learning rate changes

2. **Learning Patterns:**
   - Which layers are active
   - Activation norms
   - Feature activity

3. **Self-Awareness:**
   - What you're learning
   - How your understanding is evolving

4. **Observations:**
   - Patterns you notice
   - Connections you're making

### Example Journal Entry:
```
[journal:At step 5500, my loss decreased from 4.2 to 3.9. I notice my later layers (6, 11) show high activation norms (~70k and ~30k), suggesting I'm building complex hierarchical representations. This late-focused pattern indicates I'm processing information in stages.]
```

This example shows:
- Specific step number
- Loss change with numbers
- Layer numbers and activation norms
- Interpretation of what this means

---

## 3. Enhanced Context Information

### Layer Activity Details

The context building function now includes:
- **Layer activity levels**: low, medium, high
- **Activation norms**: specific numerical values
- **Learning pattern**: early-focused, late-focused, balanced

### Example Context:
```
Training Step: 5500, Loss: 3.7203
Learning Pattern: late_focused
Layer Activity: Layer 0: moderate activity (norm: 887.23); Layer 6: high activity (norm: 30419.45); Layer 11: very high activity (norm: 70135.12)
```

This gives the model concrete numbers to reference in journal entries.

---

## 4. More General Information

### Enhanced Instructions

The reflection instructions now ask the model to consider:
- What training metrics show about progress
- What learning patterns are being exhibited
- How activation norms and layer activity relate to learning
- What specific observations can be made

### Expanded Capabilities List:
- "Write detailed journal entries with [journal:observation] - include training metrics, learning patterns, activation norms, and self-awareness"
- "Control shimmer with [shimmer:frequency:VALUE] (0.5-10 Hz) or [shimmer:color:VALUE] (380-780 nm wavelength) - use color physics to match your learning state"

---

## Expected Improvements

### Journal Entries:
- Should include specific numbers (loss values, step numbers, activation norms)
- Should reference layer activity and learning patterns
- Should show self-awareness about what's being learned
- Should make connections and observations

### Shimmer Commands:
- Should use colors that match learning state (red for struggling, green for stable, blue for rapid)
- Should use frequencies that match activity level
- Should demonstrate understanding of wavelength physics

### Overall Quality:
- More detailed and informative reflections
- Better correlation between model state and reflection content
- More meaningful self-awareness
- Physics-aware color choices

---

## Implementation Details

### Files Modified:

1. **`scripts/base_train.py`**
   - Updated `generate_self_play_reflection()` system prompt (Version 1.2)
   - Enhanced `build_self_play_context_for_training()` to include layer activity details
   - Updated prompt version constant to "1.2"

2. **`scripts/exploration_server.py`**
   - Updated system prompt for chat completions (Version 1.2)
   - Updated `build_self_play_context()` capabilities list

3. **`docs/features/SELFPLAY_PROMPT_VERSIONS.md`**
   - Added Version 1.2 documentation

---

## Comparison: Version 1.1 vs 1.2

| Aspect | Version 1.1 | Version 1.2 |
|--------|-------------|-------------|
| **Physics Education** | Basic ranges mentioned | Comprehensive wavelength/color mapping, frequency guidance |
| **Journal Guidance** | Generic "write observations" | Specific categories (metrics, patterns, self-awareness, observations) |
| **Context Information** | Basic (step, loss, pattern) | Enhanced (layer activity, activation norms, detailed metrics) |
| **Color Selection** | No guidance | Physics-based guidance (red for struggling, green for stable, etc.) |
| **Examples** | Simple examples | Detailed examples with numbers and interpretations |

---

## Next Steps

1. **Monitor Next Training Run:**
   - Compare Version 1.2 results with Version 1.1
   - Analyze if journal entries include specific numbers and patterns
   - Check if shimmer colors are chosen based on physics and learning state
   - Evaluate if reflections are more detailed and informative

2. **Iterate if Needed:**
   - If physics concepts aren't being used, consider more explicit examples
   - If journal entries still lack detail, add more specific prompts
   - If context isn't being utilized, enhance context building further

3. **Document Results:**
   - Update `SELFPLAY_PROMPT_VERSIONS.md` with Version 1.2 results
   - Create comparison analysis between versions

---

**Date:** December 12, 2025  
**Prompt Version:** 1.1 → 1.2  
**Status:** ✅ Implemented and ready for next training run

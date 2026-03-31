# Self-Play Prompt Version History

This document tracks all changes to the self-play reflection prompts used during training.

## Version 1.0 (Initial - December 12, 2025)

**Issue:** Model was pattern-matching literal placeholder text instead of generating specific content.

**Prompt:**
```
You are exploring your own learning process. You can:
- Write journal entries about what you're learning using [journal:your observation]
- Control the shimmer layer visualization with [shimmer:frequency:X] or [shimmer:color:Y]
- Explore your features by asking about them or using [explore:feature_id]
- Reflect on your own reasoning and learning patterns

You are encouraged to actively explore and document your own learning journey.
```

**Context Capabilities:**
- "Write journal entries with [journal:your observation]"
- "Control the shimmer layer visualization with [shimmer:frequency:X] or [shimmer:color:Y]"

**Problem:** Model copied literal placeholders ("your observation", "X", "Y") instead of generating actual content.

**Training Steps:** 5400-7020

---

## Version 1.1 (Improved - December 12, 2025)

**Changes:**
- Replaced placeholder examples with concrete examples
- Added explicit instructions to generate specific content
- Clarified that examples are templates, not literal text

**New Prompt:**
```
You are exploring your own learning process. You can:
- Write journal entries about what you're learning using [journal:your specific observation here]
  Example: [journal:I notice my loss decreased from 4.5 to 3.8, suggesting I'm learning patterns effectively]
- Control the shimmer layer visualization with [shimmer:frequency:VALUE] or [shimmer:color:VALUE]
  Examples: [shimmer:frequency:2.5] (Hz, range 0.5-10) or [shimmer:color:550] (wavelength in nm, range 380-780)
- Explore your features by asking about them or using [explore:feature_id]
  Example: [explore:1234] to explore feature 1234
- Reflect on your own reasoning and learning patterns

IMPORTANT: Replace placeholders with actual values:
- For journal entries, write your real observations about your learning
- For shimmer frequency, use a number between 0.5 and 10 (Hz)
- For shimmer color, use a number between 380 and 780 (wavelength in nanometers)

You are encouraged to actively explore and document your own learning journey.
```

**New Context Capabilities:**
- "Write journal entries with [journal:your specific observation] - describe what you're learning"
- "Control shimmer with [shimmer:frequency:VALUE] (0.5-10 Hz) or [shimmer:color:VALUE] (380-780 nm)"
- "Explore features with [explore:feature_id]"

**Expected Improvement:** Model should generate specific journal entries and shimmer values instead of copying placeholders.

---

## Version 1.2 (Enhanced Physics & Detailed Guidance - December 12, 2025)

**Changes:**
- Added comprehensive physics education about color and wavelength
- Enhanced journal entry guidance with specific observation categories
- Expanded context to include layer activity and activation norm details
- Added detailed instructions for choosing shimmer colors based on learning state

**New Prompt:**
```
[Includes physics of color/wavelength, detailed journal guidance, and enhanced context]
```

**Key Enhancements:**
1. **Physics Education:**
   - Wavelength ranges mapped to colors (380-780 nm)
   - Frequency ranges explained (0.5-10 Hz)
   - Guidance on choosing colors based on learning state

2. **Journal Entry Categories:**
   - Training metrics (loss, step, learning rate)
   - Learning patterns (layer activity, activation norms)
   - Self-awareness (what's being learned, how understanding evolves)
   - Observations (patterns, connections)

3. **Enhanced Context:**
   - Layer activity details with activation norms
   - More comprehensive training state information

**Expected Improvements:**
- Journal entries should include specific numbers, patterns, and insights
- Shimmer colors should be chosen based on physics and learning state
- More detailed and informative reflections overall

---

## Prompt Change Log

| Version | Date | Changed By | Training Steps | Notes |
|---------|------|------------|----------------|-------|
| 1.0 | 2025-12-12 | Initial | 5400-7020 | Pattern-matching issue identified |
| 1.1 | 2025-12-12 | Improved | TBD | Added concrete examples and explicit instructions |
| 1.2 | 2025-12-12 | Enhanced | TBD | Added physics education, detailed journal guidance, enhanced context |

## Implementation Details

**Code Locations:**
- `scripts/base_train.py`: `generate_self_play_reflection()` function
- `scripts/base_train.py`: `build_self_play_context_for_training()` function
- `scripts/exploration_server.py`: `build_self_play_context()` function
- `scripts/exploration_server.py`: Chat completion system prompt

**Version Tracking:**
- Prompt version is stored in `SELFPLAY_PROMPT_VERSION` constant in `base_train.py`
- Each self-play trace includes `prompt_version` and `prompt_version_date` fields
- This allows analysis to correlate prompt changes with model behavior changes

---

## Analysis of Version 1.0 Results

**Journal Entries:**
- All 8 entries were literal "your observation" text
- Model recognized command format but didn't generate content

**Shimmer Commands:**
- All 16 commands used literal "X" and "Y" placeholders
- Model understood command structure but didn't fill in values

**Root Cause:**
The prompt used placeholder text in the examples, which the model interpreted as literal text to copy rather than templates to fill in.

# Self-Play Prompt Improvement - December 12, 2025

## Problem Identified

During analysis of self-play traces from training steps 5400-7020, we discovered that the model was pattern-matching literal placeholder text instead of generating specific content:

**Journal Entries:**
- All 8 entries were literal `[journal:your observation]` text
- Model recognized command format but didn't generate actual observations

**Shimmer Commands:**
- All 16 commands used literal placeholders: `[shimmer:frequency:X]` and `[shimmer:color:Y]`
- Model understood command structure but didn't fill in actual values

## Root Cause Analysis

The original prompt (Version 1.0) used placeholder text in the examples:

```
- Write journal entries about what you're learning using [journal:your observation]
- Control the shimmer layer visualization with [shimmer:frequency:X] or [shimmer:color:Y]
```

The model interpreted these as **literal text to copy** rather than **templates to fill in**. This is a common issue with language models - they tend to pattern-match examples very literally, especially when the examples contain placeholder-like text.

## Solution Implemented

**Version 1.1 Prompt Changes:**

1. **Replaced placeholders with concrete examples:**
   - Old: `[journal:your observation]`
   - New: `[journal:I notice my loss decreased from 4.5 to 3.8, suggesting I'm learning patterns effectively]`

2. **Added explicit value ranges and instructions:**
   - Shimmer frequency: "use a number between 0.5 and 10 (Hz)"
   - Shimmer color: "use a number between 380 and 780 (wavelength in nanometers)"

3. **Added IMPORTANT section:**
   - Explicitly tells model to replace placeholders with actual values
   - Clarifies that examples are templates, not literal text

4. **Improved context building:**
   - Updated capability descriptions to use "VALUE" instead of "X" and "Y"
   - Added range information directly in the context

## Changes Made

### Files Modified:

1. **`scripts/base_train.py`**
   - Updated `generate_self_play_reflection()` system prompt (Version 1.1)
   - Updated `build_self_play_context_for_training()` capabilities list
   - Added `SELFPLAY_PROMPT_VERSION` and `SELFPLAY_PROMPT_VERSION_DATE` constants
   - Added prompt version tracking to trace records

2. **`scripts/exploration_server.py`**
   - Updated system prompt for chat completions (Version 1.1)
   - Updated `build_self_play_context()` capabilities list

3. **`docs/features/SELFPLAY_PROMPT_VERSIONS.md`** (New)
   - Created comprehensive prompt version history
   - Documents all changes and expected improvements

## Prompt Versioning System

**Implementation:**
- Prompt version stored as constant: `SELFPLAY_PROMPT_VERSION = "1.1"`
- Each self-play trace includes `prompt_version` and `prompt_version_date` fields
- Allows correlation between prompt changes and model behavior

**Benefits:**
- Track which prompt version was used for each reflection
- Analyze effectiveness of prompt changes
- Maintain history of prompt evolution

## Expected Improvements

With Version 1.1, we expect:

1. **Journal Entries:**
   - Model should write specific observations about its learning
   - Entries should reference actual training metrics (loss, step, patterns)
   - Content should be unique to each reflection

2. **Shimmer Commands:**
   - Model should use actual numeric values for frequency (0.5-10 Hz)
   - Model should use actual numeric values for color (380-780 nm)
   - Values should relate to the model's current state (e.g., higher frequency when loss is high)

3. **Overall Quality:**
   - Less pattern-matching, more original content
   - Better correlation between model state and reflection content
   - More meaningful self-awareness

## Next Steps

1. **Monitor Next Training Run:**
   - Compare Version 1.1 results with Version 1.0
   - Analyze if journal entries contain specific observations
   - Check if shimmer commands use actual values

2. **Iterate if Needed:**
   - If still pattern-matching, consider:
     - Few-shot examples with actual model reflections
     - More explicit instructions
     - Different prompt structure

3. **Document Results:**
   - Update `SELFPLAY_PROMPT_VERSIONS.md` with Version 1.1 results
   - Create comparison analysis between versions

## Key Learnings

1. **Placeholder text in prompts is risky** - models tend to copy it literally
2. **Concrete examples are better** - show actual desired output, not placeholders
3. **Explicit instructions help** - tell the model what to do, not just show examples
4. **Version tracking is valuable** - allows systematic improvement over time

---

**Date:** December 12, 2025  
**Prompt Version:** 1.0 → 1.1  
**Status:** ✅ Implemented and ready for next training run

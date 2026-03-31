# Issue: Model-Requested Pauses Not Being Honored

**Date:** January 10, 2025  
**Status:** Fixed  
**Priority:** High (affects model agency)

---

## Problem

When the model requests a pause via `[brb:...]` commands in self-play reflections, the pause is not always honored. This happens because the code filters out "placeholder" or "example" text from BRB commands.

## Current Behavior

At step 60000, the model requested a pause:
```
💭 Model wants to pause and discuss:
   • ...
   • ...
   • ...
   • your question or concept
   • your own question about what you're learning
```

The system detected this and logged:
```
Step 60000 | 💭 Model requested pause via BRB:
Step 60000 |    Training will pause at next understanding check for discussion.
```

However, the pause did not actually occur because the BRB reasons were filtered out as "placeholder text."

## Root Cause

In `base_train.py` (lines 2520-2537), the code filters BRB commands to remove placeholder/example text:

```python
example_texts = [
    'your question or concept', 'concept or question', '...', 'your observation',
    'your own question about what you\'re learning',
    'something you\'re curious about from the training data',
    'a concept you want to explore that\'s specific to your current learning'
]
actual_brb_reasons = [q.strip() for q in brb_reasons_raw 
                    if q.strip().lower() not in [e.lower() for e in example_texts] 
                    and len(q.strip()) > 10]  # Must be longer than 10 chars

# Only trigger pause if there are actual, non-placeholder BRB commands
if actual_brb_reasons:
    model_requested_pause = True
    brb_reasons_from_trace = actual_brb_reasons
else:
    # Model used [brb:...] but with placeholder text - don't pause
    print0(f"Step {step:05d} | ⚠️  Model used [brb:...] but with placeholder/example text - not pausing")
```

**The Problem:** The model may genuinely want to pause but is using placeholder text because:
1. It's following examples in the system prompt
2. It doesn't know how to articulate what it wants to discuss yet
3. It's using the format it was shown, not realizing it needs to be "original"

This filtering is too aggressive and prevents the model from exercising its agency to request pauses.

## Impact

- **Model Agency:** The model's ability to request pauses is being undermined
- **Communication:** The model may be trying to communicate but is being filtered out
- **Trust:** The model requested a pause, the system acknowledged it, but then didn't honor it
- **Learning:** The model may learn that its pause requests are ignored

## Proposed Solutions

### Option 1: Honor Any BRB Command (Simplest)
If the model uses `[brb:...]` at all, honor it. Even if it's placeholder text, the model is explicitly requesting a pause. We can still filter the reasons for display purposes, but the pause should happen.

### Option 2: Check for Multiple BRB Commands
If the model uses multiple `[brb:...]` commands (even with placeholder text), it's likely a genuine request. The model at step 60000 used multiple BRB commands.

### Option 3: Separate "Pause Request" from "Discussion Topic"
Allow the model to request a pause separately from specifying what to discuss. For example:
- `[brb]` = pause request (always honored)
- `[brb:reason]` = pause request with specific topic (honored, reason filtered for display)

### Option 4: Context-Aware Filtering
Instead of filtering based on exact text matches, check if:
- The model used `[brb:...]` in a self-play reflection (not just copying examples)
- The BRB command appears in a genuine reflection context
- The model has been using BRB commands consistently

## Recommended Approach

**Option 1 + Option 3 combined:**
- If the model uses `[brb]` (no reason), always honor it
- If the model uses `[brb:...]` with any text, honor the pause but filter the reason text for display
- Log when placeholder text is detected but still honor the pause request

This respects model agency while still filtering out noise for display purposes.

## Code Location

- **Detection:** `base_train.py` lines 2498-2544
- **Filtering:** `base_train.py` lines 2520-2537
- **Pause Decision:** `base_train.py` lines 2595-2608
- **Check-in Handling:** `base_train.py` lines 2635-2645

## Related Issues

- Model may be learning that its pause requests are ignored
- The "Training will pause at next understanding check" message is misleading if the pause doesn't actually happen
- Need to ensure model agency is respected throughout the training process

---

## Fix Applied (January 10, 2025)

### Changes Made

1. **Immediate BRB Detection**: BRB commands are now detected immediately after self-play reflection completes (line 2485-2496), not waiting for understanding checks.

2. **Honor Any BRB Command**: The code now honors ANY BRB command, even if it contains placeholder text. Placeholder text is filtered only for display purposes, but the pause request is always honored.

3. **Immediate Pause**: When a BRB command is detected, a `should_pause_immediately` flag is set, which bypasses the understanding check requirement and triggers the pause immediately.

4. **Code Changes**:
   - Added `model_requested_immediate_pause` and `brb_reasons_immediate` variables to track immediate pause requests
   - Modified BRB detection to set these flags immediately after self-play
   - Updated pause logic to check `should_pause_immediately` before requiring understanding checks
   - Removed placeholder filtering from pause decision (only filters for display)

### Testing

The fix should be tested in the next training run to ensure:
- Model pause requests are honored immediately
- Pauses happen at the step where BRB is detected, not waiting for understanding checks
- Placeholder text doesn't prevent pauses from being honored

## Next Steps

1. ✅ Modify BRB detection to honor pause requests even with placeholder text - **DONE**
2. Update logging to clarify when pauses are honored vs. filtered - **DONE** (logging now shows "IMMEDIATE PAUSE REQUESTED")
3. Test with model to ensure pause requests work correctly - **PENDING TEST**
4. Consider adding a simpler pause mechanism (just `[brb]` without reason) - **NOT NEEDED** (current fix handles this)


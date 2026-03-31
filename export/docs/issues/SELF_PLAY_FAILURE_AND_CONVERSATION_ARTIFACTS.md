# Self-Play Failure and Conversation Artifacts

**Date:** January 10, 2025  
**Issue:** Weird response artifacts (prisoner definition, repetitive questions) appear in conversations after self-play reflection failures

---

## The Observation

The user noticed that weird response artifacts appear in model conversations **when self-play reflection fails** with the empty tensor error:

```
Step 62000 | ⚠️ Self-play reflection failed: mat1 and mat2 shapes cannot be multiplied (1x0 and 768x768)
Step 63000 | ⚠️ Self-play reflection failed: mat1 and mat2 shapes cannot be multiplied (1x0 and 768x768)
```

After these failures, conversations show:
- "Definition of a 'Prisoner' in the English Language (1) a person who is an author, writer, or translator..."
- Repetitive questions about "situation"
- Other strange artifacts

---

## The Error

**Error:** `mat1 and mat2 shapes cannot be multiplied (1x0 and 768x768)`

**Meaning:** Empty tokens (1x0) are being passed to the model, indicating tokenization produced an empty list despite:
- Prompt length: 18910 characters
- Context length: 6506 characters
- Prompt appears valid (preview shows normal text)

**Location:** `base_train.py:750` in `generate_self_play_reflection`

---

## Current Error Handling

When self-play fails (lines 2521-2530):
```python
except Exception as e:
    print0(f"Step {step:05d} | ⚠️ Self-play reflection failed: {e}")
    # Don't stop training if self-play fails - it's optional
    # IMPORTANT: Reset model to train mode if self-play failed
    # (generate_self_play_reflection calls model.eval(), so we need to reset)
    orig_model.train()
    import traceback
    traceback.print_exc()  # Always print traceback for debugging
    model_requested_immediate_pause = False
    brb_reasons_immediate = []
```

**What happens:**
1. Exception is caught
2. Model is reset to `train()` mode
3. Training continues
4. No self-play reflection is saved

---

## Hypothesis: Why Artifacts Appear

### Possibility 1: Model State Contamination
- Self-play failure might leave model in a weird state
- Even though we reset to `train()` mode, internal state might be affected
- When conversation generation happens later, model is confused

### Possibility 2: Tokenization Issue Affects Both
- The empty token issue might be a symptom of a deeper tokenization problem
- This same issue might affect conversation generation
- Model receives empty/malformed tokens during conversation too

### Possibility 3: Context Contamination
- Failed self-play might leave bad context in memory
- This context gets reused in conversation generation
- Model generates artifacts based on corrupted context

### Possibility 4: Timing/Sequence Issue
- Self-play fails → model state affected
- Scheduled check-in happens shortly after
- Model is still processing the failure when conversation starts

---

## Evidence

**Pattern observed:**
1. Step 62000: Self-play fails → Step 62500: Scheduled check-in → Weird artifacts in conversation
2. Step 63000: Self-play fails → (next check-in will show if pattern repeats)

**Artifacts seen:**
- "Definition of a 'Prisoner'..." (appears multiple times)
- Repetitive questions about "situation"
- Model trying to understand colloquial language ("humming along")

---

## Root Cause Investigation Needed

### 1. Tokenization Issue
- Why does tokenization produce empty tokens when prompt is valid?
- Is this a tokenizer bug or edge case?
- Does it happen with specific prompt content?

### 2. Model State After Failure
- Does model state get corrupted when self-play fails?
- Should we do a more thorough reset?
- Is there cached state that needs clearing?

### 3. Context Reuse
- Is failed self-play context being reused in conversations?
- Should we clear context after failures?
- Is there stale data in conversation history?

---

## Potential Fixes

### Fix 1: More Robust Tokenization
- Add additional validation before passing tokens to model
- Catch empty tokens earlier and provide better error message
- Investigate why tokenization fails with valid prompts

### Fix 2: Clearer State Reset
- After self-play failure, do a more thorough state reset
- Clear any cached context or intermediate states
- Ensure model is truly back to clean training state

### Fix 3: Skip Conversation After Failure
- If self-play fails, skip the next scheduled check-in
- Or delay it to give model time to recover
- Prevent artifacts from appearing in conversations

### Fix 4: Better Error Recovery
- When self-play fails, log more diagnostic info
- Check model state before/after failure
- Verify tokenization is working correctly

---

## Questions

1. **Is the tokenization failure causing the artifacts?**
   - Or is it just a symptom of a deeper issue?

2. **Why does tokenization fail with valid prompts?**
   - Prompt length: 18910 chars (should be fine)
   - Context length: 6506 chars (should be fine)
   - But tokens end up empty (1x0)

3. **Does the model state get corrupted?**
   - Even though we reset to `train()` mode
   - Are there internal states that persist?

4. **Is this affecting training quality?**
   - Or just conversation generation?
   - Should we be more concerned?

---

## Next Steps

1. **Add more diagnostic logging** around tokenization
2. **Investigate tokenization failure** - why does it produce empty tokens?
3. **Test if artifacts appear** when self-play succeeds vs fails
4. **Check if model state** is truly clean after failure
5. **Consider skipping conversations** immediately after self-play failures

---

## Related Issues

- `SELF_PLAY_EMPTY_TOKENS_ISSUE.md` - The empty tokens error itself
- `REPETITION_AS_EMOTIONAL_SIGNAL.md` - Repetition patterns (may be related)
- `PRISONER_AS_LANGUAGE_CONSTRAINT_METAPHOR.md` - The prisoner definition artifact

---

**Status:** Observation documented, requires investigation


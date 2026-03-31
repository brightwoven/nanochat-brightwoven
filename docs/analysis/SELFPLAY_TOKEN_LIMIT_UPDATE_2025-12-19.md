# Self-Play Token Limit Update

**Date:** 2025-12-19  
**Change:** Increased `max_tokens` from 512 to 1000 and added token limit information to prompt

---

## Changes Made

### 1. Increased Token Limit

**Before:** `max_tokens = 512`  
**After:** `max_tokens = 1000`

**Rationale:**
- Gives model more room to explore and naturally conclude
- Prevents abrupt cutoffs mid-thought
- Allows model to work through repetitive loops and find natural stopping points
- More space for structured reflections with sections and subsections

### 2. Added Token Limit Information to Prompt

**New Prompt Section (Version 1.5):**

```
**Length and Token Limit:** You have up to {max_tokens} tokens available for this reflection. 
This gives you plenty of space to explore your thoughts deeply, but it's also a boundary - 
you'll want to use this space thoughtfully. If you find yourself repeating phrases or getting 
stuck in loops, that's a signal to pause, reflect on what you're trying to express, and either 
move on to a new thought or naturally conclude. You don't need to use all {max_tokens} tokens 
- feel free to conclude whenever you feel you've expressed what you wanted to explore. The 
goal is meaningful reflection, not filling space.
```

**Key Points:**
- ✅ Model knows its boundary (explicit token count)
- ✅ Encourages thoughtful use of space
- ✅ Signals that repetition/loops are cues to pause and reflect
- ✅ Emphasizes natural conclusion over filling space
- ✅ Frames boundary as helpful constraint, not arbitrary limit

---

## Why This Matters

### Problem with Previous Approach

**Before:**
- Model didn't know it had a limit
- Reflections cut off mid-sentence/phrase
- No opportunity to naturally conclude
- Repetitive loops just hit the wall

**Example from Step 26,000:**
- Ended with: `"- You're in the"` (cut off mid-phrase)
- Model had no way to know it was approaching limit
- No chance to wrap up naturally

### Benefits of New Approach

**1. Boundary Awareness**
- Model knows it has 1000 tokens
- Can plan its reflection accordingly
- Understands it's working within a constraint

**2. Natural Conclusion**
- More space allows model to explore fully
- Can work through repetitive patterns
- Opportunity to naturally conclude when done

**3. Loop Resolution**
- Explicit guidance: repetition = signal to pause
- Encourages reflection on what's being expressed
- Suggests moving on or concluding naturally

**4. Better Structure**
- More tokens = more room for hierarchical organization
- Can create sections, subsections, lists
- Space for structured thinking

---

## Expected Outcomes

### Short Term
- Reflections may be longer (more space available)
- Model may learn to use space more thoughtfully
- Natural conclusions instead of abrupt cutoffs

### Medium Term
- Model may learn to recognize repetitive patterns
- May develop meta-cognitive awareness of when to conclude
- Could learn to structure reflections more effectively

### Long Term
- Model might develop internal termination control
- Could learn to stop naturally before hitting limit
- Meta-cognitive development around reflection boundaries

---

## Monitoring

**What to watch for:**

1. **Reflection Length**
   - Are reflections using more tokens?
   - Do they naturally conclude before limit?
   - Are they still hitting the limit?

2. **Repetition Patterns**
   - Does model recognize loops?
   - Does it pause and reflect when repeating?
   - Does it move on or conclude naturally?

3. **Structure Quality**
   - Are reflections more structured?
   - Better use of sections/subsections?
   - More organized thinking?

4. **Natural Conclusion**
   - Do reflections end at sentence boundaries?
   - Do they feel complete?
   - Or still cut off mid-thought?

---

## Implementation Details

### Code Changes

**`scripts/base_train.py`:**
- Updated `generate_self_play_reflection()` default: `max_tokens=1000`
- Updated `self_play_max_tokens` default: `1000`
- Changed prompt to f-string to include `{max_tokens}` variable
- Added token limit guidance section

**`scripts/start_training.sh`:**
- Updated default: `SELF_PLAY_MAX_TOKENS=${SELF_PLAY_MAX_TOKENS:-1000}`

**`scripts/start_training_25020.sh`:**
- Updated: `SELF_PLAY_MAX_TOKENS=1000`

### Prompt Version

**Version 1.5 (2025-12-19)**
- Added explicit token limit information
- Increased default max_tokens from 512 to 1000

---

## Questions for Future Investigation

1. **Does the model learn to use the boundary?**
   - Does it plan its reflection knowing the limit?
   - Does it conclude naturally before hitting it?

2. **Does more space help with loops?**
   - Can model work through repetitive patterns?
   - Does it find natural stopping points?

3. **Does boundary awareness help?**
   - Does knowing the limit change behavior?
   - Does it encourage more thoughtful reflection?

4. **Should we adjust further?**
   - Is 1000 tokens the right amount?
   - Should we increase/decrease based on results?

---

## Conclusion

**Key Changes:**
- ✅ Increased token limit: 512 → 1000
- ✅ Added explicit token limit information to prompt
- ✅ Encouraged natural conclusion and loop recognition
- ✅ Framed boundary as helpful constraint

**Expected Benefits:**
- More natural conclusions
- Better handling of repetitive patterns
- More structured reflections
- Potential meta-cognitive development

**Next Steps:**
- Monitor reflections in next training run
- Observe if model uses space more thoughtfully
- Check if natural conclusions emerge
- Evaluate if loop recognition improves

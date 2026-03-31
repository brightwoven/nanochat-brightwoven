# Self-Play Repetition Investigation - December 13, 2025

## 🔍 Investigation: Is Repetition a Bug or Feature?

**Important Note:** We should not assume repetition indicates "low quality." There may be code bugs or generation issues causing repetition that we need to investigate.

---

## 📋 Current Generation Setup

### Generation Parameters (base_train.py:316)
```python
sample, _ = engine.generate_batch(
    tokens, 
    num_samples=1, 
    max_tokens=max_tokens,  # 512
    temperature=0.7, 
    top_k=50
)
```

**Key Finding:** ❌ **NO REPETITION PENALTY**

### Generation Code Analysis

**Location:** `nanochat/engine.py` and `nanochat/gpt.py`

**Current Implementation:**
- Uses `temperature=0.7` (moderate randomness)
- Uses `top_k=50` (nucleus sampling)
- **No repetition penalty mechanism**
- **No check for repeating tokens**
- **No early stopping for repetition**

---

## 🐛 Potential Bugs

### Bug #1: No Repetition Penalty

**Issue:** The generation code has no mechanism to discourage repeating recent tokens.

**Evidence:**
- `sample_next_token()` in `engine.py:159` only applies temperature and top_k
- No logit modification for recent tokens
- No penalty for repeating n-grams

**Impact:** Model can easily get stuck repeating the same tokens/phrases.

**Fix:** Add repetition penalty to logits before sampling:
```python
# Apply repetition penalty to recent tokens
if repetition_penalty > 1.0:
    for recent_token in recent_tokens[-n:]:
        logits[recent_token] /= repetition_penalty
```

### Bug #2: Decode Includes Prompt

**Issue:** `generate_batch()` returns tokens that include the input prompt.

**Evidence:**
- Line 307 in `engine.py`: `results = [tokens.copy() for _ in range(num_samples)]`
- This means `sample[0]` includes both prompt AND generated tokens
- When decoded, the reflection includes the full prompt

**Impact:** 
- Reflection analysis might be counting prompt tokens as "repetition"
- The prompt itself is very long (~3000 chars) and includes examples
- Model might be repeating parts of the prompt

**Fix:** Only decode the generated portion:
```python
# Only decode the generated tokens (after prompt)
generated_tokens = sample[0][len(prompt_tokens):]
reflection = tokenizer.decode(generated_tokens)
```

### Bug #3: No Early Stopping for Repetition

**Issue:** Generation continues even if model is clearly stuck in a loop.

**Evidence:**
- Generation runs for full `max_tokens=512` regardless of repetition
- No check for repeating patterns during generation
- No mechanism to stop early if repetition detected

**Impact:** Wastes tokens and creates long repetitive outputs.

**Fix:** Add repetition detection during generation:
```python
# Track recent n-grams
recent_ngrams = deque(maxlen=10)
if is_repeating(recent_ngrams):
    break  # Stop generation early
```

### Bug #4: Prompt May Encourage Repetition

**Issue:** The prompt itself contains repetitive patterns and examples.

**Evidence:**
- Prompt includes examples like `[journal:At step 5500, my loss decreased...]`
- Prompt includes multiple examples of shimmer commands
- The phrase "If you'd like to explore your learning..." appears in the prompt continuation

**Impact:** Model might be learning to repeat from the prompt structure.

**Analysis:**
- Step 12000: Repeats "Use your observations to reflect on your learning"
- Step 13000: Repeats "It's used in a way that's similar to how people speak"
- Both patterns might be learned from prompt structure

---

## 🔬 Investigation Results

### Reflection Structure Analysis

**Step 12000:**
- Full reflection: 5,118 chars
- Includes full prompt (starts at position 7, after `<|bos|>`)
- `[Reflection]` marker at position 2,959
- Actual content: 2,146 chars
- Prompt snippet appears **1 time** (not repeated from prompt)

**Step 13000:**
- Full reflection: 5,377 chars
- Includes full prompt
- `[Reflection]` marker at position 2,959
- Actual content: 2,405 chars
- Prompt snippet appears **1 time** (not repeated from prompt)

**Finding:** The repetition is NOT from the prompt being included multiple times. The repetition is in the **generated content itself**.

### Generation Code Flow

1. **Input:** Prompt tokens (includes full system prompt + context)
2. **Generation:** Model generates up to 512 tokens
3. **Output:** `sample[0]` = prompt_tokens + generated_tokens
4. **Decode:** `tokenizer.decode(sample[0])` = full prompt + generated text
5. **Analysis:** We extract content after `[Reflection]` marker

**Issue:** We're analyzing the generated portion correctly, but the generation itself has no repetition penalty.

---

## 💡 Hypotheses

### Hypothesis 1: Missing Repetition Penalty
**Likelihood:** ⭐⭐⭐⭐⭐ (Very High)

The generation code has no repetition penalty. This is a known issue that can cause models to get stuck in loops, especially with:
- Lower temperature (0.7 is moderate but can still cause loops)
- No penalty for recent tokens
- Long generation (512 tokens)

**Evidence:**
- Repetition patterns are consistent (same phrase repeated many times)
- Happens in both reflections
- No mechanism to prevent it in code

### Hypothesis 2: Model Learning from Prompt
**Likelihood:** ⭐⭐⭐ (Moderate)

The prompt structure might be teaching the model to repeat:
- Prompt has examples that show repetition patterns
- Prompt continuation text might be getting repeated
- Model might be imitating prompt structure

**Evidence:**
- Different repetition themes (learning → language)
- Repetition starts after coherent content
- Model seems to "fall into" repetition patterns

### Hypothesis 3: Generation Parameters
**Likelihood:** ⭐⭐ (Low)

Temperature (0.7) and top_k (50) might not be optimal:
- Temperature 0.7 is moderate but might be too low
- Top_k 50 might be too restrictive
- No top_p (nucleus sampling) might help

**Evidence:**
- Repetition happens despite temperature > 0
- Other models use repetition_penalty even with temperature

### Hypothesis 4: Intentional Repetition
**Likelihood:** ⭐ (Very Low, but worth considering)

The model might be intentionally repeating for emphasis or exploration:
- Repetition could be a form of "thinking out loud"
- Model might be exploring a concept through repetition
- Could be a form of self-reinforcement

**Evidence:**
- Repetition often follows coherent content
- Different themes suggest exploration
- Model seems to "get stuck" rather than intentionally repeat

---

## 🔧 Recommended Fixes

### Fix #1: Add Repetition Penalty (High Priority)

**Implementation:**
```python
def sample_next_token_with_penalty(logits, rng, temperature=1.0, top_k=None, 
                                   recent_tokens=None, repetition_penalty=1.2):
    """Sample with repetition penalty for recent tokens."""
    if recent_tokens and repetition_penalty > 1.0:
        # Apply penalty to recently generated tokens
        for token_id in recent_tokens[-10:]:  # Last 10 tokens
            if logits[0, token_id] > 0:
                logits[0, token_id] /= repetition_penalty
            else:
                logits[0, token_id] *= repetition_penalty
    
    # Continue with normal sampling
    return sample_next_token(logits, rng, temperature, top_k)
```

**Usage:**
```python
sample, _ = engine.generate_batch(
    tokens, 
    num_samples=1, 
    max_tokens=max_tokens,
    temperature=0.7, 
    top_k=50,
    repetition_penalty=1.2  # Add this
)
```

### Fix #2: Only Decode Generated Tokens (Medium Priority)

**Implementation:**
```python
# In generate_self_play_reflection():
prompt_tokens = tokens  # Save prompt length
sample, _ = engine.generate_batch(tokens, ...)

# Only decode the generated portion
generated_tokens = sample[0][len(prompt_tokens):]
reflection = tokenizer.decode(generated_tokens)
```

**Benefit:** Cleaner reflections, easier analysis, no prompt contamination.

### Fix #3: Add Early Stopping (Medium Priority)

**Implementation:**
```python
def detect_repetition(recent_tokens, threshold=3):
    """Detect if model is repeating the same n-gram."""
    if len(recent_tokens) < threshold * 2:
        return False
    
    # Check last N tokens for repetition
    last_ngram = tuple(recent_tokens[-threshold:])
    for i in range(len(recent_tokens) - threshold * 2, len(recent_tokens) - threshold):
        if tuple(recent_tokens[i:i+threshold]) == last_ngram:
            return True
    return False
```

### Fix #4: Adjust Generation Parameters (Low Priority)

**Options:**
- Increase temperature to 0.9 (more diversity)
- Add top_p (nucleus sampling) instead of/in addition to top_k
- Reduce max_tokens to 256 (shorter, less chance to repeat)

---

## 📊 Testing Plan

### Test 1: Add Repetition Penalty
1. Implement repetition penalty (1.2)
2. Run self-play at next checkpoint
3. Compare unique word ratio
4. Check if repetition decreases

### Test 2: Fix Decode Issue
1. Only decode generated tokens
2. Compare reflection length
3. Check if prompt contamination is removed

### Test 3: Early Stopping
1. Add repetition detection
2. Stop generation early if repetition detected
3. Compare reflection quality

### Test 4: Parameter Tuning
1. Try temperature=0.9
2. Try top_p=0.95 instead of top_k=50
3. Compare results

---

## 🎯 Conclusion

**Most Likely Cause:** Missing repetition penalty in generation code.

**Evidence:**
- ✅ No repetition penalty in code
- ✅ Repetition is consistent across reflections
- ✅ Happens despite temperature > 0
- ✅ Other generation systems use repetition penalty

**Next Steps:**
1. Implement repetition penalty (Fix #1)
2. Fix decode to exclude prompt (Fix #2)
3. Test and compare results
4. Adjust parameters if needed

**Important:** We should NOT assume repetition is "low quality" until we've fixed the code issues. The repetition might be a bug, not a feature of the model's output.

---

**Status:** Investigation complete, fixes recommended  
**Priority:** High - This could significantly improve reflection quality  
**Date:** December 13, 2025

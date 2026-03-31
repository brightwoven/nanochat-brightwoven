# Layer 0 SAE Fix for Next Training Run

**Date:** 2025-12-20  
**Issue:** Layer 0 SAE is not being loaded/used for concept freezing, but it's foundational  
**Priority:** High - Layer 0 processes raw embeddings first, so early concepts form there

---

## The Problem

### Current State

1. **Understanding Module:**
   - Monitors layers: `[0, 5, 10]` (from `nanochat/understanding.py` line 14)
   - Available SAE layers: `[0, 3, 6, 9, 11]`
   - **Should load layer 0 SAE** (it's in both lists)
   - But training review shows: "SAEs Loaded: 4 (layers 3, 6, 9, 11)" - **Layer 0 missing!**

2. **Exploration Server:**
   - Explicitly loads: `[3, 6, 9, 11]` (line 287)
   - **Does NOT include layer 0**

3. **Why This Matters:**
   - Layer 0 is the **first transformer layer** - processes raw embeddings
   - **Foundational concepts** form here early (basic patterns, word relationships)
   - If we can't freeze concepts at layer 0, we miss the most fundamental learning
   - Feature 903 (common word/grammar feature) likely activates at layer 0

---

## Root Cause Analysis

### Why Layer 0 SAE Might Not Be Loading

1. **SAE File Missing:**
   - Layer 0 SAE might not exist at expected path
   - Path: `~/.cache/nanochat/sae_models/d12/layer_0_sae.pt`
   - Need to verify file exists

2. **Architecture Mismatch:**
   - Training review mentions "1 failed due to architecture mismatch"
   - Could be layer 0 that failed
   - Need to check dimensions match

3. **Exploration Server Hardcoded:**
   - Line 287: `sae_layers = [3, 6, 9, 11]` - **hardcoded, excludes layer 0**
   - This is intentional but wrong for concept freezing

4. **Understanding Module Configuration:**
   - Tries to load layer 0 (it's in `layer_indices=[0, 5, 10]`)
   - But might fail silently or file doesn't exist

---

## Solution: Fix for Next Training Run

### Step 1: Verify Layer 0 SAE Exists

**✅ File exists!** Found at:
```
$NANOCHAT_ROOT/.cache-nanochat/sae_models/d12/layer_0_sae.pt
```
Size: 25MB (trained Dec 16)

**The code should find it automatically** since `get_base_dir()` looks in `.cache-nanochat` in the project root.

**If it still can't find it during training, check:**
- The warning message will show the expected path
- Verify the path matches the file location
- Check file permissions

**If missing (shouldn't be needed, but just in case), train it:**
```bash
python -m scripts.train_sae \
    --source base \
    --model-tag d12 \
    --step 3000 \
    --layers 0 \
    --hidden-dim 6144 \
    --num-samples 100000 \
    --num-epochs 1000
```

### Step 2: Fix Exploration Server

**File:** `scripts/exploration_server.py`  
**Line:** 287

**Current:**
```python
sae_layers = [3, 6, 9, 11]  # trained SAEs for step 5000
```

**Fix:**
```python
sae_layers = [0, 3, 6, 9, 11]  # Include layer 0 for foundational concepts
```

**Why:** Layer 0 is foundational - we need it for concept freezing.

### Step 3: Ensure Understanding Module Loads Layer 0

**File:** `nanochat/understanding.py`  
**Current:** Already configured to load layer 0 (it's in `layer_indices=[0, 5, 10]`)

**Verify:**
- Check that layer 0 SAE file exists
- Check that dimensions match (input_dim=768, hidden_dim=6144 or 4096)
- Add better error logging if layer 0 fails to load

**Add explicit check:**
```python
# In _load_saes() method, after loading all SAEs:
if 0 in self.layer_indices and 0 not in self.saes:
    print("⚠️  WARNING: Layer 0 SAE failed to load - foundational concepts may not be detected!")
    print(f"   Expected path: {sae_dir}/layer_0_sae.pt")
```

### Step 4: Update Training Scripts

**Ensure layer 0 is included in monitoring:**

**File:** `scripts/base_train.py`  
**Line:** 666-672

**Current:**
```python
if understanding_layers is None:
    num_layers = len(orig_model.transformer.h)
    if num_layers >= 3:
        understanding_layers = [0, num_layers//2, num_layers-1]
```

**This is correct** - layer 0 is already included. But verify it's working.

---

## Verification Checklist

Before next training run, verify:

- [ ] Layer 0 SAE file exists: `~/.cache/nanochat/sae_models/d12/layer_0_sae.pt`
- [ ] Layer 0 SAE dimensions match model (input_dim=768, hidden_dim=6144 or 4096)
- [ ] Exploration server includes layer 0 in `sae_layers` list
- [ ] Understanding module logs show "✅ Loaded SAE for layer 0"
- [ ] Feature freezing detection works for layer 0 features
- [ ] Feature 903 can be analyzed at layer 0

---

## Why Layer 0 is Critical

### 1. Foundational Processing

**Layer 0 processes:**
- Raw token embeddings
- First transformation of input
- Basic pattern recognition
- Foundation for all later layers

**If concepts form here:**
- They're the most fundamental
- They influence everything downstream
- They should be frozen first (if stable)

### 2. Early Concept Formation

**What forms at layer 0:**
- Basic word relationships
- Common word patterns (like Feature 903)
- Grammatical structure
- Simple semantic associations

**These are foundational:**
- Everything else builds on these
- If we lose them, we lose the foundation
- Freezing them early protects the foundation

### 3. Feature 903 Example

**Feature 903 (common word/grammar feature):**
- Likely activates strongly at layer 0
- Represents foundational grammatical structure
- If we can't analyze/freeze it at layer 0, we miss understanding the foundation

---

## Implementation Steps

### Immediate (Before Next Training)

1. **Check if layer 0 SAE exists:**
   ```bash
   ls -la ~/.cache/nanochat/sae_models/d12/layer_0_sae.pt
   ```

2. **If missing, train it:**
   ```bash
   python -m scripts.train_sae \
       --source base \
       --model-tag d12 \
       --step 3000 \
       --layers 0 \
       --hidden-dim 6144 \
       --num-samples 100000 \
       --num-epochs 1000
   ```

3. **Fix exploration server:**
   - Add layer 0 to `sae_layers` list
   - Test that it loads correctly

4. **Add verification logging:**
   - Check that layer 0 SAE loads in understanding module
   - Warn if it fails

### During Next Training Run

1. **Monitor startup logs:**
   - Look for "✅ Loaded SAE for layer 0"
   - If missing, check why

2. **Test feature freezing:**
   - Verify layer 0 features are tracked
   - Check if any layer 0 features become stable

3. **Analyze Feature 903:**
   - Use exploration server to analyze Feature 903 at layer 0
   - See if it's a "basin anchor" at layer 0

---

## Expected Outcomes

After fixes:

1. **Layer 0 SAE loads successfully:**
   - Understanding module: "✅ Loaded SAE for layer 0"
   - Exploration server: Layer 0 available for analysis

2. **Feature freezing works for layer 0:**
   - Layer 0 features tracked for stability
   - Foundational concepts can be frozen early

3. **Feature 903 analysis:**
   - Can analyze Feature 903 at layer 0
   - Understand if it's foundational (layer 0) or later (other layers)

4. **Better concept freezing:**
   - Can freeze foundational concepts early
   - Protects the foundation while learning continues

---

## Related Documents

- [Feature 903 Watching Loop Analysis](../analysis/FEATURE_903_WATCHING_LOOP_ANALYSIS_2025-12-20.md)
- [Concept Freezing Improvements](./CONCEPT_FREEZING_IMPROVEMENTS.md)
- [SAE Integration for Freezing](./SAE_INTEGRATION_FOR_FREEZING.md)
- [Training Review 30,000-31,000](../training/TRAINING_REVIEW_30000_31000_SAE_INTEGRATION_2025-12-20.md)

---

## Conclusion

**Layer 0 is foundational** - it processes raw embeddings first, so early concepts form there. We **must** ensure layer 0 SAE is working for concept freezing to be effective.

**Key actions:**
1. Verify layer 0 SAE exists (train if needed)
2. Fix exploration server to include layer 0
3. Add verification logging
4. Test during next training run

This is critical for understanding and freezing foundational concepts early in training.

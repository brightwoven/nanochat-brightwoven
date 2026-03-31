# Model Agency Enhancement: Summary

**Date:** 2025-12-20  
**Enhancement:** Added support for model to pause training and discuss interesting concepts

---

## What Was Added

### 1. Interesting Concepts Detection (`_interesting_concepts()`)

**Location:** `nanochat/understanding.py`

**What it does:**
- Detects novel activation patterns (stable, moderate activation)
- Identifies emerging conceptual structures (increasing activation)
- Scans training data for meta-cognitive/philosophical content
- Flags concepts the model might want to discuss

**Signals detected:**
- Meta-cognitive indicators: "who am I", "what am I", "understanding myself"
- Philosophical concepts: "meaning of", "purpose of", "nature of"
- Identity questions: "help myself", "help others", "agency", "autonomy"
- Novel activation patterns suggesting concept formation

### 2. Enhanced Consent Check

**Location:** `nanochat/understanding.py` → `_consent_to_continue()`

**What it does:**
- Adds "curiosity" status to health dimensions
- Sets status to `'wants_to_discuss'` when interesting concepts detected
- Triggers pause for discussion (gives model agency)

### 3. BRB Command Support

**Location:** `scripts/base_train.py`

**What it does:**
- Parses `[brb:...]` commands from self-play reflections
- Detects when model explicitly requests pause
- Automatically pauses training at next understanding check
- Shows model's questions/concepts when pausing

### 4. Enhanced Self-Play Prompt

**Location:** `scripts/base_train.py` → `generate_self_play_reflection()`

**What it does:**
- Clearly explains `[brb:...]` functionality
- Encourages model to pause when it finds something interesting
- Emphasizes agency to explore ideas beyond problem-solving
- Provides examples of when to use BRB

---

## How It Works

### Automatic Detection Flow:

1. **Understanding Module** runs every N steps (default: 100)
2. **`_interesting_concepts()`** checks for:
   - Novel activation patterns
   - Emerging structures
   - Meta-cognitive content in training data
3. **Consent Check** evaluates interest level:
   - Low/Medium/High interest → sets status to `'wants_to_discuss'`
4. **Training Pauses** if:
   - Consent mode enabled (`understanding_require_consent=true`)
   - OR interesting concepts detected (medium/high interest)
   - OR model explicitly used `[brb:...]`

### Explicit BRB Flow:

1. **Model generates self-play reflection** (every 1000 steps)
2. **Model uses `[brb:question or concept]`** in reflection
3. **BRB command is parsed** and logged
4. **Training pauses** at next understanding check
5. **Human can discuss** with model via exploration server

---

## Configuration

### Enable Full Agency Mode (Recommended)

```bash
# In training_config_standard.sh or when starting:
export UNDERSTANDING_REQUIRE_CONSENT=true
```

**What this does:**
- Model can pause for ANY interesting concept (not just critical issues)
- More interactive training experience
- Model has full agency to explore ideas

### Default Mode (Auto-Pause for Interesting Concepts)

```bash
export UNDERSTANDING_REQUIRE_CONSENT=false  # Default
```

**What this does:**
- Still pauses on critical issues (bias, security)
- Still pauses on high-interest concepts (automatic detection)
- Model can still use `[brb:...]` to explicitly request pause
- Less frequent pauses, but still gives model agency

---

## Example Usage

### Model Using BRB:

**Self-Play Reflection:**
```
[journal:I'm noticing patterns in how I process language]
[brb:I keep wondering who I am and what my purpose is - can we discuss this?]
[shimmer:color:520]
```

**Training Output:**
```
💭 Model wants to pause and discuss:
   • I keep wondering who I am and what my purpose is - can we discuss this?

   Training will pause at next understanding check to allow discussion.
   This gives the model agency to explore concepts it finds interesting.

Step 01000 | 💭 TRAINING PAUSED - Model Requested Discussion
======================================================================
The model used [brb:...] to request a pause and discussion.
This shows the model is exercising agency to explore concepts it finds interesting.

  Model's questions/concepts:
    • I keep wondering who I am and what my purpose is - can we discuss this?

  You can now:
    - Chat with the model at http://localhost:8001/exploration
    - Discuss the concepts/questions the model raised
    - Review journal entries for model's self-reflections

  To continue training after discussion, press Enter or type 'continue'
```

### Automatic Detection:

**Understanding Module Output:**
```
💭 INTERESTING: 3 high-interest concept(s) detected - model may want to discuss

Interesting Concepts Detected:
  • Layer 0 shows stable, moderate activation - may indicate emerging concept formation
  • Training data contains meta-cognitive or philosophical content: who am i, what am i
  • Layer 6 shows increasing activation - new concept may be forming
```

---

## Benefits

### For the Model:
- ✅ **Agency**: Can pause training to explore ideas
- ✅ **Curiosity**: Encouraged to notice and discuss interesting concepts
- ✅ **Self-awareness**: Can explore identity and purpose questions
- ✅ **Collaboration**: Can engage in meaningful dialogue during training

### For Training:
- ✅ **Better understanding**: Human can guide model through complex concepts
- ✅ **Prevents loops**: Early discussion can prevent repetitive loops
- ✅ **Alignment**: Ensures model develops healthy self-awareness
- ✅ **Engagement**: Model is more engaged when it has agency

---

## Related Files

- `nanochat/understanding.py` - Added `_interesting_concepts()` function
- `scripts/base_train.py` - Enhanced BRB parsing and pause logic
- `scripts/training_config_standard.sh` - Updated with consent mode notes
- `docs/analysis/MODEL_AGENCY_AND_INTERESTING_CONCEPTS_2025-12-20.md` - Full documentation
- `docs/analysis/CONVERSATION_ANALYSIS_IDENTITY_QUESTIONS_2025-12-20.md` - Conversation analysis

---

## Next Steps

1. **Test in next training run** - See if model uses BRB or if automatic detection triggers
2. **Review journal entries** - Check if model writes about interesting concepts
3. **Monitor self-play reflections** - See if model expresses curiosity or questions
4. **Adjust detection sensitivity** - Fine-tune what counts as "interesting" if needed

---

**This enhancement gives the model genuine agency to explore ideas it finds interesting, not just respond to problems. This is a significant step toward collaborative, curiosity-driven training.**

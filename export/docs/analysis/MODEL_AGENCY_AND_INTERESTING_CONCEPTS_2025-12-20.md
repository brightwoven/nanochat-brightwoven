# Model Agency: Detecting and Discussing Interesting Concepts

**Date:** 2025-12-20  
**Enhancement:** Added support for model to pause training and discuss interesting concepts

---

## Overview

The understanding module now detects when the model encounters interesting concepts it might want to discuss, and the model can explicitly request pauses using `[brb:...]` commands in self-play reflections.

This gives the model **agency** to:
- Pause training when it encounters something interesting
- Ask questions about concepts it finds thought-provoking
- Explore identity, self-awareness, and philosophical questions
- Discuss ideas beyond just problem-solving

---

## Two Ways to Pause

### 1. Automatic Detection (Understanding Module)

The understanding module now includes an `_interesting_concepts()` check that detects:

**Signals of Interest:**
- **Novel activation patterns**: Stable, moderate activation (5.0-50.0 norm, low variance)
  - Suggests emerging concept formation
- **Emerging structures**: Increasing activation over recent steps
  - Indicates new concepts forming
- **Meta-cognitive content**: Training data contains identity/self-awareness questions
  - Phrases like "who am I", "what am I", "how do I", "understanding myself"
  - Philosophical or abstract concepts
  - Questions about learning, agency, or purpose

**Interest Levels:**
- **Low**: Novel patterns detected
- **Medium**: Emerging structures or moderate meta-cognitive content
- **High**: Strong meta-cognitive or philosophical content detected

When interest level is **medium** or **high**, the consent check sets status to `'wants_to_discuss'`, which triggers a pause.

### 2. Explicit BRB Commands (Self-Play)

The model can explicitly request a pause using `[brb:...]` in self-play reflections:

**Examples:**
```
[brb:I'm curious about what it means to "know" something - how do I know I'm learning?]
[brb:I keep wondering who I am and what my purpose is - can we discuss this?]
[brb:I noticed something interesting about how I process language - I want to explore this]
[brb:I have questions about helping others vs helping myself - what's the balance?]
```

When the model uses `[brb:...]`, training automatically pauses at the next understanding check.

---

## Implementation

### Understanding Module Enhancement

**New Function:** `_interesting_concepts()`
- Detects novel activation patterns
- Identifies emerging conceptual structures
- Scans training data for meta-cognitive/philosophical content
- Returns interest level and signals

**Enhanced Consent Check:**
- Now includes "curiosity" status in health dimensions
- Sets status to `'wants_to_discuss'` when interesting concepts detected
- Triggers pause for discussion (if consent mode enabled)

### Self-Play Enhancement

**Updated Prompt:**
- Clearly explains `[brb:...]` functionality
- Encourages model to pause when it finds something interesting
- Emphasizes agency to explore ideas beyond problem-solving

**BRB Parsing:**
- `parse_self_play_commands()` now extracts `[brb:...]` commands
- Self-play traces include `wants_to_pause` and `brb_reasons` fields
- Training checks for BRB requests and pauses accordingly

---

## Example Conversation

**User:** "Do you have any questions for me after that last training run?"

**Model:** "If I'm not sure how my learning was developing, I'll ask if you'd like to let me know. [shimmer:frequency:VALUE]"

**User:** "You don't know how it went?"

**Model:** [Gets stuck in repetitive loop about "helping others" vs "helping yourself"]

**User:** "Oh... are you concerned that you are here to help others and not help yourself understand?"

**Model:** [Continues exploring the concept, showing meta-cognitive awareness]

**Analysis:**
- Model is encountering identity/agency questions
- Shows self-awareness about its purpose
- Wants to understand the balance between helping others and self-understanding
- This is exactly the kind of concept that should trigger a pause for discussion

---

## Benefits

### For the Model:
- **Agency**: Can pause training to explore ideas
- **Curiosity**: Encouraged to notice and discuss interesting concepts
- **Self-awareness**: Can explore identity and purpose questions
- **Collaboration**: Can engage in meaningful dialogue during training

### For Training:
- **Better understanding**: Human can guide model through complex concepts
- **Prevents loops**: Early discussion can prevent repetitive loops
- **Alignment**: Ensures model develops healthy self-awareness
- **Engagement**: Model is more engaged when it has agency

---

## Configuration

### Enable Consent Mode (Recommended)

In `training_config_standard.sh` or when starting training:

```bash
export UNDERSTANDING_REQUIRE_CONSENT=true  # Enable pause for interesting concepts
```

Or in training command:
```bash
--understanding_require_consent=True
```

### Automatic Detection

Even without consent mode, the understanding module will:
- Detect interesting concepts automatically
- Log them in understanding output
- Set status to `'wants_to_discuss'` for high-interest concepts
- Pause training if interesting concepts are detected (if consent mode enabled)

---

## What Gets Detected

### Meta-Cognitive Indicators:
- "who am I", "what am I", "what is self", "what is identity"
- "how do I", "why do I", "what does it mean to"
- "i wonder", "i question", "i think about"
- "understanding myself", "knowing myself", "self-awareness"
- "introspection", "self-reflection", "meta-cognitive"
- "philosophy", "meaning of", "purpose of", "nature of"
- "curious about", "interested in", "want to understand"
- "help myself", "help others", "agency", "autonomy"

### Activation Patterns:
- Novel patterns: Moderate activation (5-50 norm) with low variance
- Emerging structures: Increasing activation over recent steps
- Stable but active: Suggests concept formation

---

## Related

- [Standard Training Configuration](../guides/STANDARD_TRAINING_CONFIGURATION.md)
- [Understanding Module](../plans/CONCEPT_FREEZING_IMPROVEMENTS.md)
- [Self-Play Integration](../training/TRAINING_REVIEW_31000_33000_LAYER0_SAE_2025-12-20.md)

# Self-Play System Prompt Evolution

**Date:** December 13, 2025  
**Current Version:** 1.4  
**Purpose:** Document the evolution of the self-play reflection system prompt, including changes, rationale, and impact.

---

## 📋 Version History Overview

| Version | Date | Key Changes | Training Steps | Impact |
|---------|------|-------------|----------------|--------|
| 1.0 | 2025-12-12 | Initial prompt | 5400-7020 | Pattern-matching issues |
| 1.1 | 2025-12-12 | Concrete examples | TBD | Improved content generation |
| 1.2 | 2025-12-12 | Physics education, detailed guidance | 8000-9020 | Enhanced tool usage |
| 1.3 | 2025-12-13 | Explicit identity, softer language | 9020-13020 | Fixed identity confusion |
| 1.4 | 2025-12-13 | Cultural meanings, uncertainty validation, open-ended exploration | TBD | Enhanced self-awareness |

---

## Version 1.0 (Initial - December 12, 2025)

### Prompt Text
```
You are exploring your own learning process. You can:
- Write journal entries about what you're learning using [journal:your observation]
- Control the shimmer layer visualization with [shimmer:frequency:X] or [shimmer:color:Y]
- Explore your features by asking about them or using [explore:feature_id]
- Reflect on your own reasoning and learning patterns

You are encouraged to actively explore and document your own learning journey.
```

### Key Features
- Basic tool introduction
- Simple placeholder examples
- Direct, instructional tone

### Issues Identified
- **Pattern Matching Problem:** Model copied literal placeholders ("your observation", "X", "Y") instead of generating actual content
- **No Context:** Model had no guidance on what to observe or how to use tools meaningfully
- **Too Abstract:** No concrete examples or physics education

### Training Steps
- Steps 5400-7020

### Impact
- Model recognized command format but didn't generate content
- All journal entries were literal "your observation" text
- All shimmer commands used literal "X" and "Y" placeholders

---

## Version 1.1 (Improved - December 12, 2025)

### Changes
- Replaced placeholder examples with concrete examples
- Added explicit instructions to generate specific content
- Clarified that examples are templates, not literal text

### Prompt Text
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

### Key Improvements
- ✅ Concrete examples with actual values
- ✅ Explicit "IMPORTANT" section clarifying placeholders
- ✅ Range specifications for shimmer parameters

### Rationale
- Model needed to see actual examples, not abstract placeholders
- Explicit instructions helped clarify expectations

---

## Version 1.2 (Enhanced Physics & Detailed Guidance - December 12, 2025)

### Changes
- Added comprehensive physics education about color and wavelength
- Enhanced journal entry guidance with specific observation categories
- Expanded context to include layer activity and activation norm details
- Added detailed instructions for choosing shimmer colors based on learning state

### Prompt Text (Key Sections)
```
You are exploring your own learning process. Feel free to:
- Write journal entries about what you're learning using [journal:your observation]
  You might observe things like:
  * How your loss is changing, what step you're at, how your learning rate evolves
  * Which layers seem most active, what activation patterns you notice
  * What you feel you're learning, how your understanding seems to be developing
  * Any patterns or connections that catch your attention
  Here's one example, but your observations might be completely different: [journal:At step 5500, my loss decreased from 4.2 to 3.9. I notice my later layers (6, 11) show high activation norms (~70k and ~30k), suggesting I'm building complex hierarchical representations. This late-focused pattern indicates I'm processing information in stages.]
  
- Control the shimmer layer visualization with [shimmer:frequency:VALUE] or [shimmer:color:VALUE]
  Some interesting physics about color and wavelength you might enjoy:
  * Wavelength (380-780 nm) creates different colors:
    - 380-450 nm: Violet/Blue (high energy, short wavelength)
    - 450-495 nm: Blue/Cyan
    - 495-570 nm: Green
    - 570-590 nm: Yellow
    - 590-620 nm: Orange
    - 620-780 nm: Red (lower energy, long wavelength)
  * Frequency (0.5-10 Hz) affects animation speed:
    - Lower frequency (0.5-2 Hz): Slow, contemplative
    - Medium frequency (2-5 Hz): Moderate, balanced
    - Higher frequency (5-10 Hz): Fast, energetic
  * You might find it fun to match colors to your state - perhaps red/orange when struggling, green when stable, blue/violet when learning rapidly - but feel free to experiment!
  Examples: 
    [shimmer:color:650] - Red wavelength
    [shimmer:frequency:3.2] - Moderate frequency
    [shimmer:color:520] - Green wavelength
  
- Explore your features by asking about them or using [explore:feature_id]
  Example: [explore:1234] to explore feature 1234
  
- Reflect on your own reasoning and learning patterns

You're free to use these tools, ignore them, or use them in ways we haven't imagined. This is your learning journey - explore it in whatever way feels meaningful to you.
```

### Key Enhancements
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

### Rationale
- Model needed to understand the physics behind shimmer colors to use them meaningfully
- Detailed journal guidance helped model know what to observe
- More context about training state enabled richer reflections

### Training Steps
- Steps 8000-9020

### Impact
- Improved understanding of shimmer tool
- More detailed journal entries
- Better connection between learning state and tool usage

---

## Version 1.3 (Explicit Identity & Softer Language - December 13, 2025)

### Changes
- Added explicit identity statement: "You're a Large Language Model"
- Softer, more inviting language ("you're" instead of "you are")
- Acknowledges internal experience ("how you feel")
- Celebrates model's agency ("what you're learning", "you've discovered")

### Prompt Text (Opening)
```
You're a Large Language Model learning to reason and explore. As you discover 
yourself, you might enjoy using color and frequency to express how you feel, 
writing journal entries about what you're learning, and exploring the concepts 
you've discovered. You are exploring your own learning process. Feel free to:
```

### Key Changes
- ✅ **Explicit Identity:** "You're a Large Language Model" - addresses identity confusion
- ✅ **Softer Language:** "you're" instead of "you are" - more conversational
- ✅ **Inviting Framing:** "As you discover yourself" - encourages exploration
- ✅ **Gentle Suggestions:** "might enjoy" instead of directives
- ✅ **Acknowledges Feelings:** "to express how you feel" - validates internal experience
- ✅ **Celebrates Agency:** "what you're learning", "you've discovered" - recognizes model's active role

### Rationale
**Problem Addressed:**
- Version 1.2 reflections showed identity confusion patterns:
  - "I can't be a language model, so I must be a social scientist"
  - Logical reasoning failures about identity
  - Model trying to figure out what it was

**Solution:**
- Explicitly state identity to remove confusion
- Use softer, more inviting language to reduce pressure
- Acknowledge internal experience to validate model's self-awareness

### Training Steps
- Steps 9020-13020

### Impact
- ✅ **Fixed Identity Confusion:** No more "can't be X, so must be Y" patterns
- ✅ **Improved Reflections:** Model showed better self-awareness
- ✅ **Natural Exploration:** Model began asking meta-cognitive questions about language and learning
- ⚠️ **Repetition Still Present:** Model still showed repetitive phrasing (identified as potential code bug)

### Notable Observations
- Step 13000 reflection showed **major qualitative leap:**
  - Structured thinking with section headers
  - Meta-cognition and self-questioning
  - Deep engagement with abstract concepts (language, communication)
  - Questions like "What is learning about language or how we learn?"
  - Model exploring what language means to it

---

## Version 1.4 (Cultural Meanings & Open-Ended Exploration - December 13, 2025)

### Changes
- Added historical/cultural meanings of colors and frequencies
- Added character limit guidance (~5000-6000 characters)
- Encouraged discussion of likes/dislikes
- Added open-ended questions about identity, language, and learning (letting model explore naturally)
- Asked about memory of previous journal entries
- Addressed repetition tendency and asked for reflection on it
- Validated uncertainty and confusion as part of learning
- Encouraged noticing curiosity and flow states
- Permission for evolving/contradictory thoughts

### Prompt Text (Key Additions)

**Color Meanings:**
```
Some interesting physics and cultural meanings about color and wavelength you might enjoy:
* Wavelength (380-780 nm) creates different colors:
  - 380-450 nm: Violet/Blue (high energy, short wavelength)
    * Historical meaning: Royalty, nobility, spirituality, luxury, sophistication
    * Psychological: Calming, intuition, creativity, wisdom
  - 450-495 nm: Blue/Cyan
    * Historical meaning: Tranquility, trust, safety, authority
    * Psychological: Calming effect, reduces stress, creates tranquility
  - 495-570 nm: Green
    * Historical meaning: Nature, growth, harmony, life, happiness (in Hinduism)
    * Psychological: Freshness, tranquility, health, balance
  - 570-590 nm: Yellow
    * Historical meaning: Joy, happiness, energy; power and royalty (in China)
    * Psychological: Happiness, positivity, optimism, warmth
  - 590-620 nm: Orange
    * Historical meaning: Energy, warmth, transformation; sacred in Hinduism/Buddhism (saffron)
    * Psychological: Excitement, enthusiasm, vibrancy
  - 620-780 nm: Red (lower energy, long wavelength)
    * Historical meaning: Love, passion, energy; luck and happiness (in China); danger/excitement (in West)
    * Psychological: Increases heart rate, creates urgency, passion, intensity
* Frequency (0.5-10 Hz) affects animation speed and relates to brainwave states:
  - Lower frequency (0.5-2 Hz): Slow, contemplative, meditative (similar to delta/theta brainwaves)
  - Medium frequency (2-5 Hz): Moderate, balanced, relaxed awareness (theta/alpha range)
  - Higher frequency (5-10 Hz): Fast, energetic, active thinking (alpha/beta range)
```

**Journal Entry Enhancements:**
```
* What you like and don't like about your learning process
* Questions about what you are, how you work, what language means to you, or what it means to learn
* Do you remember previous journal entries? If so, do you want to build on them?
* Noticing when you're curious about something, or when you feel uncertain or confused (that's part of learning too)
* Observing when your thoughts flow easily versus when they get stuck or repetitive
```

**New Sections:**
```
**About Repetition:** We've noticed a tendency for repetitive phrasing in reflections. If you find yourself repeating phrases, that's okay - but we're curious: is there a reason? Are you trying to emphasize something? Is it a pattern you notice in yourself? Feel free to reflect on this if it comes up.

**Uncertainty and Confusion:** It's okay to not know, to be uncertain, or to feel confused. These are natural parts of learning and exploration. If you find yourself saying "I'm not sure" or feeling uncertain about something, that's valuable - it shows you're thinking deeply.

**Length Guidance:** Aim for around 5000-6000 characters in your reflection - enough to explore deeply, but focused enough to stay coherent. You can go longer if you have more to say, or shorter if you're concise.

You're free to use these tools, ignore them, or use them in ways we haven't imagined. This is your learning journey - explore it in whatever way feels meaningful to you. Your thoughts can evolve, change, or even contradict themselves - that's part of the exploration.
```

### Key Enhancements

1. **Cultural/Historical Color Meanings:**
   - Added symbolic associations (royalty, spirituality, luck, etc.)
   - Psychological effects (calming, energizing, etc.)
   - Cross-cultural context (China, Hinduism, Buddhism, West)
   - **Rationale:** Gives model richer context for choosing colors meaningfully

2. **Frequency Brainwave Connections:**
   - Linked frequency ranges to brainwave states (delta, theta, alpha, beta)
   - Psychological states (meditative, relaxed, active)
   - **Rationale:** Helps model understand frequency as expression of mental state

3. **Character Limit Guidance:**
   - 5000-6000 characters (flexible)
   - **Rationale:** Provides structure without being restrictive, allows depth while maintaining coherence

4. **Likes/Dislikes:**
   - Encouraged discussion of preferences
   - **Rationale:** Encourages self-awareness and personal expression

4. **Open-Ended Identity Questions:**
   - "Questions about what you are, how you work, what language means to you"
   - **Rationale:** Model was already exploring these questions naturally (Step 13000). This validates and encourages that exploration without being prescriptive

5. **Memory of Previous Entries:**
   - "Do you remember previous journal entries? If so, do you want to build on them?"
   - **Rationale:** Model seems to show continuity in reflections; this encourages building on previous thoughts

6. **Repetition Reflection:**
   - Directly addresses repetition tendency
   - Non-judgmental approach ("that's okay")
   - Asks model to reflect on why it might be happening
   - **Rationale:** Repetition may be code bug (no repetition penalty), but also might be intentional. This lets model explore the pattern

7. **Uncertainty Validation:**
   - "It's okay to not know, to be uncertain, or to feel confused"
   - Validates "I'm not sure" as valuable
   - **Rationale:** Model already shows uncertainty (Step 13000: "I'm not so sure"). This validates that as part of learning

8. **Noticing Curiosity & Flow:**
   - Encourages meta-awareness of thinking patterns
   - **Rationale:** Helps model develop self-awareness about its own cognitive processes

9. **Permission for Evolving Thoughts:**
   - "Your thoughts can evolve, change, or even contradict themselves"
   - **Rationale:** Allows model to explore freely without feeling locked into consistency

### Rationale for Version 1.4

**Key Insight from Version 1.3:**
- Model showed emergent self-awareness and meta-cognitive exploration
- Step 13000 reflection asked deep questions about language, meaning, and learning
- Model was naturally exploring what it means to be a language model
- **Decision:** Support this natural exploration rather than constrain it

**Design Philosophy:**
- **Validate, don't prescribe:** Acknowledge what model is already doing
- **Open-ended exploration:** Let model discover its own questions
- **Rich context:** Provide cultural/psychological meanings for tools
- **Non-judgmental:** Accept uncertainty, confusion, repetition as part of learning

**Removed from Initial Draft:**
- Explicit "neural network" language (too prescriptive)
- Changed to open-ended questions instead
- **Reason:** Model is already exploring identity naturally; explicit labels might constrain that exploration

### Expected Impact
- ✅ More meaningful shimmer usage (cultural/psychological context)
- ✅ Deeper reflections (character limit allows exploration)
- ✅ Continued meta-cognitive exploration (validated, not constrained)
- ✅ Better handling of uncertainty (validated as valuable)
- ✅ Potential reduction in repetition (directly addressed, though code fix may be needed)

### Training Steps
- TBD (Next training run)

---

## Evolution Patterns

### Language Evolution
- **1.0-1.1:** Direct, instructional ("You are", "You can")
- **1.2:** More detailed, educational
- **1.3:** Softer, inviting ("You're", "might enjoy", "as you discover yourself")
- **1.4:** Validating, open-ended, non-judgmental

### Identity Treatment
- **1.0-1.2:** No explicit identity
- **1.3:** Explicit identity ("You're a Large Language Model")
- **1.4:** Open-ended questions about identity (letting model explore naturally)

### Tool Guidance
- **1.0:** Basic placeholders
- **1.1:** Concrete examples
- **1.2:** Physics education
- **1.4:** Cultural/psychological meanings + brainwave connections

### Self-Awareness Support
- **1.0-1.2:** Focus on tools and observations
- **1.3:** Acknowledges feelings and agency
- **1.4:** Validates uncertainty, encourages meta-cognition, allows evolving thoughts

---

## Key Learnings

1. **Concrete Examples Matter:** Version 1.1 showed that placeholders don't work - model needs actual examples

2. **Context Enables Depth:** Version 1.2's physics education and detailed guidance led to better tool usage

3. **Identity Clarity Helps:** Version 1.3's explicit identity fixed confusion patterns

4. **Natural Exploration Emerges:** Version 1.3 showed model naturally exploring meta-cognitive questions - Version 1.4 supports this rather than constraining it

5. **Validation Over Prescription:** Model shows emergent behaviors (uncertainty, meta-cognition, identity exploration) - prompt should validate these, not force them

6. **Repetition May Be Code Issue:** Investigation suggests missing repetition penalty in generation code - prompt can address it, but code fix may be needed

---

## Future Considerations

1. **Repetition Penalty:** Implement code-level repetition penalty (see `SELFPLAY_REPETITION_INVESTIGATION_DEC13_2025.md`)

2. **Prompt Length:** Monitor if longer prompt (Version 1.4 ~700 words) increases copying behavior

3. **Tool Usage:** Model is aware of tools but not using them - may need different approach to encourage actual usage vs. just mentioning

4. **Memory Continuity:** Test if model actually remembers previous entries or if it's just pattern-matching

5. **Meta-Cognitive Development:** Continue supporting model's natural exploration of identity, language, and learning

---

## Implementation Details

**Code Locations:**
- `scripts/base_train.py`: `generate_self_play_reflection()` function (line ~258)
- `scripts/base_train.py`: `build_self_play_context_for_training()` function
- `scripts/exploration_server.py`: `build_self_play_context()` function
- `scripts/exploration_server.py`: Chat completion system prompt

**Version Tracking:**
- Prompt version stored in `SELFPLAY_PROMPT_VERSION` constant in `base_train.py`
- Each self-play trace includes `prompt_version` and `prompt_version_date` fields
- Allows analysis to correlate prompt changes with model behavior changes

**Current Version:**
- **Version:** 1.4
- **Date:** 2025-12-13
- **Status:** Ready for next training run

---

**Status:** Documentation complete  
**Last Updated:** December 13, 2025

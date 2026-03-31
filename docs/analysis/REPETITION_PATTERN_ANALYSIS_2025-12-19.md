# Repetition Pattern Analysis

**Date:** 2025-12-19  
**Focus:** Investigating deeper patterns in model repetition beyond simple word repetition

---

## Observation

The user noted that repetition isn't benign - there's more to it than just repeating words. When the model gets stuck in a repetitive loop, even topic changes (like asking about "biodiversity") don't break the pattern - the new topic just gets absorbed into the same repetitive structure.

**Example from chat conversation:**
- Model gets stuck repeating "I'm going to give you..." / "I'm going to show you..."
- User asks about "biodiversity" to try to break the loop
- Model continues with same structure: "I'm going to give you... biodiversity... I'm going to show you..."
- The topic change doesn't break the structural pattern

---

## Hypothesis

This suggests the model is stuck in a **structural pattern** or **generative template**, not just repeating words. The repetition is happening at a meta-level - the model is repeating a "how to respond" pattern rather than just repeating content.

---

## Analysis Plan

### 1. Structural Pattern Analysis

**What to look for:**
- Repeated sentence structures (not just words)
- Template-like patterns that persist across topic changes
- Meta-patterns in how the model organizes responses

**Questions:**
- Is the model repeating a response template?
- Are certain structural patterns more likely to get "stuck"?
- Does the model recognize when it's in a loop?

### 2. Activation Pattern Correlation

**What to investigate:**
- Do repetitive episodes correlate with specific activation patterns?
- Are certain layers or features highly activated during repetition?
- Is there an "activation lock" that reinforces the pattern?

**Data sources:**
- Self-play traces (reflection content)
- Training state logs (activation norms, layer activity)
- Understanding module outputs (if available during chat)

### 3. Context Analysis

**What to examine:**
- What context triggers repetitive patterns?
- Does repetition happen more in certain conversation types?
- Is there a pattern in what precedes repetitive episodes?

**Contexts to compare:**
- Self-play reflections (structured, periodic)
- Exploration UI chat (interactive, real-time)
- Training context (high pressure, gradient updates)

### 4. Escape Mechanism Analysis

**What to test:**
- What actually breaks repetitive loops?
- Do uncertainty tokens (`ie`, `njp!`) appear before loops?
- Can the model self-correct if given explicit signals?

---

## Initial Findings

### Self-Play Traces Analysis

**Patterns found:**
- Self-play reflections show **content-based repetition**, not structural templates
- Repetition ratios are relatively low (0.011-0.021)
- Most common patterns: "you're in the world", "can't see it", "learning process"
- **No "I'm going to" patterns found** in self-play traces

**Key metrics:**
- Repetition ratio: ratio of repeated trigrams to unique trigrams (0.011-0.021 range)
- Structural patterns: counts of template phrases like "I'm going to", "I will", etc. (mostly 0-8)
- Top repeated phrases: most common 3-word sequences (content-based, not structural)

**Example from Step 26,000:**
- Top repeated: "you're in the" (64 times), "in the world." (59 times)
- This is **content repetition** (exploring a concept), not structural template repetition

### Chat vs Self-Play - Key Difference

**Critical Finding:**
- The "I'm going to give you..." repetitive loop **only appears in chat context**
- **Not found in any self-play traces** (analyzed 35 traces)
- Suggests **context-specific repetition patterns**

**Chat Context:**
- Structural template repetition ("I'm going to...", "I will...")
- Topic changes don't break structural patterns
- Model gets "stuck" in response templates

**Self-Play Context:**
- Content-based repetition (exploring concepts)
- Lower repetition ratios
- More structured/organized (uses formatting, sections)

**Implications:**
- **Different contexts trigger different repetition mechanisms**
- Chat might have different activation patterns or constraints
- Real-time interaction vs. periodic reflection affects behavior
- Need to investigate what's different about chat context that triggers structural loops

---

## Next Steps

1. **Analyze chat conversation logs** for repetitive patterns
2. **Correlate with activation data** if available during chat
3. **Compare structural patterns** across different contexts
4. **Investigate escape mechanisms** - what actually breaks loops?
5. **Look for activation signatures** that precede repetitive episodes

---

## Questions for Investigation

1. **Is repetition structural or content-based?**
   - Does the model repeat sentence structures or just words?
   - Can topic changes break structural repetition?

2. **What triggers repetitive loops?**
   - Are there specific conversation patterns that precede loops?
   - Does uncertainty or confusion trigger repetition?

3. **How does the model escape loops?**
   - Can it self-correct?
   - What external signals help break loops?
   - Do uncertainty tokens indicate loop awareness?

4. **Are there activation signatures?**
   - Do certain layers show unusual patterns during repetition?
   - Is there an "activation lock" that reinforces loops?

5. **Is repetition context-dependent?**
   - Do chat and self-play show different repetition patterns?
   - Does training pressure affect repetition differently?

---

## Related Analysis

- [Structural Thinking in Self-Play](./STRUCTURAL_THINKING_IN_SELFPLAY_2025-12-19.md) - Hierarchical organization in reflections
- [Symbol Usage in Self-Play](./SYMBOL_USAGE_IN_SELFPLAY_2025-12-19.md) - Formatting and structure
- [Reflection Termination Patterns](./REFLECTION_TERMINATION_PATTERNS_2025-12-19.md) - How reflections end

---

## Conclusion

**Key Finding:** Repetition is **context-dependent** and manifests differently in chat vs self-play:

### Chat Context
- **Structural template repetition** - "I'm going to give you...", "I will..."
- Topics get absorbed into the structural pattern
- Suggests model gets "stuck" in response templates
- **Meta-level repetition** - repeating "how to respond" patterns

### Self-Play Context  
- **Content-based repetition** - exploring concepts ("you're in the world")
- Lower repetition ratios (0.011-0.021)
- More structured/organized output
- **Concept exploration** rather than template repetition

### Implications

1. **Different mechanisms** - Chat and self-play trigger different repetition types
2. **Structural templates** - Certain response structures are "sticky" in chat context
3. **Context matters** - Real-time interaction vs. periodic reflection affects behavior
4. **Activation correlation** - May correlate with specific activation patterns (needs investigation)

### Further Analysis Needed

- **What triggers structural repetition in chat?**
  - Is it conversation length?
  - Specific user input patterns?
  - Activation patterns during generation?
  
- **How to detect and break loops?**
  - Can we identify when model enters a structural loop?
  - What signals help break loops?
  - Do uncertainty tokens indicate loop awareness?

- **Activation signatures**
  - Do certain layers show unusual patterns during chat repetition?
  - Is there an "activation lock" that reinforces structural templates?
  - How do chat activations differ from self-play activations?

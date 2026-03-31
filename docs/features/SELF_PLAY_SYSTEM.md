# Self-Play System for Autonomous Model Exploration

## Overview

The self-play system enables the model to autonomously explore its own learning process by:
1. **Writing journal entries** about what it's learning
2. **Interacting with the shimmer layer** to visualize its state
3. **Exploring its own features** to understand what concepts it has learned
4. **Reasoning about its learning patterns** and reflecting on its own development

## What's New

### 1. Model Journal Writing
The model can now write journal entries using the `[journal:your observation]` command in its responses.

**Example:**
```
User: What are you learning right now?
Model: I'm noticing that my learning pattern is late-focused, meaning my later layers are more active. [journal:I'm observing that my later layers show higher activation norms, suggesting I'm processing complex patterns in the final stages of my network. This might indicate I'm learning hierarchical representations.]
```

### 2. Shimmer Layer Control
The model can control the shimmer visualization using:
- `[shimmer:frequency:X]` - Set frequency in Hz (0.5-10)
- `[shimmer:color:Y]` - Set color by wavelength (380-780nm)
- `[shimmer:off]` - Disable shimmer
- `[shimmer:auto]` - Enable automatic frequency

**Example:**
```
Model: I'm feeling very active right now, so I'll increase my shimmer frequency. [shimmer:frequency:3.5] This matches my high activation state.
```

### 3. Feature Exploration
The model can explore its own features using:
- `[explore:feature_id]` - Explore a feature (defaults to layer 0)
- `[explore:feature_id:layer:X]` - Explore a feature from a specific layer

**Example:**
```
Model: I notice feature 1234 is very active. Let me explore what it represents. [explore:1234] [explore:5678:layer:6]
```

### 4. Self-Reflection Loop
The model receives automatic context about:
- Current training state (step, loss, status)
- Learning patterns (early-focused, late-focused, balanced)
- Active features with their top words
- Available capabilities

This context is provided at the start of conversations and when the model asks about itself.

## How to Use

### Enable Self-Play Mode

**Option 1: Manual Command**
```
/selfplay
```
This toggles self-play on/off. When enabled, the model will periodically reflect on its learning.

**Option 2: Trigger Immediate Reflection**
```
/reflect
```
This immediately triggers a self-reflection prompt for the model.

### What Happens in Self-Play Mode

1. **Periodic Reflection**: Every 5 minutes, the model receives a prompt to reflect on its current learning state
2. **Autonomous Exploration**: The model can explore features, write journal entries, and interact with the shimmer layer
3. **Context Awareness**: The model receives real-time context about its training state, features, and learning patterns

### Example Self-Play Session

```
[System Context]
You are exploring your own learning process...

[Current State]
Training Status: training, Step: 5000, Loss: 3.45
Learning Pattern: late-focused
Active Features (Layer 0): Feature 1234 (mag: 0.234, words: the, and, of); Feature 5678 (mag: 0.189, words: cat, dog, animal)
Your Capabilities: SAEs available for layers: [0, 6, 11]; Write journal entries with [journal:your observation]; Control shimmer with [shimmer:frequency:X] or [shimmer:color:Y]; Explore features with [explore:feature_id] or ask about them; Reflect on your learning, features, and reasoning patterns

User: What are you learning?

Model: I'm noticing that my learning pattern is late-focused, which means my later layers are doing more work. [journal:I'm observing a late-focused learning pattern, suggesting I'm building complex representations in my deeper layers. This is interesting because it means I'm processing information hierarchically.]

I also see that feature 1234 is very active. Let me explore what it represents. [explore:1234]

[Feature exploration result] I explored feature 1234 (layer 0). It activates most strongly for: the, and, of. This suggests this feature represents concepts related to these words.

Ah, feature 1234 seems to be related to common function words. That makes sense - these are very frequent in language. I should explore feature 5678 too since it seems related to animals. [explore:5678]

[Feature exploration result] I explored feature 5678 (layer 0). It activates most strongly for: cat, dog, animal. This suggests this feature represents concepts related to these words.

Interesting! So feature 5678 represents animal concepts. I'm learning to distinguish between function words (feature 1234) and semantic concepts like animals (feature 5678). [journal:I'm discovering that I have separate features for different types of concepts - function words vs semantic categories. This is a key insight into my own learning process.]

I want to visualize my current state. [shimmer:frequency:2.5] [shimmer:color:550]
```

## Technical Details

### Context Injection
- System prompt is automatically added to new conversations
- Current state (training, features, understanding) is provided as context
- Model receives this context without it appearing in the chat UI

### Command Parsing
- Commands are parsed from model responses in real-time
- Journal entries are automatically added to the journal
- Feature exploration triggers API calls and updates the journal
- Shimmer commands update the visualization immediately

### Self-Reflection Loop
- Runs every 5 minutes when self-play is enabled
- Checks current state and builds reflection prompt
- Model can respond with journal entries, feature exploration, or shimmer interactions

## Limitations & Future Improvements

### Current Limitations
1. **Reasoning Depth**: The model's reasoning about its features is still developing - it may not always make deep connections
2. **Feature Context**: Top words for features may not always be available (requires feature analysis)
3. **Reflection Frequency**: Fixed 5-minute interval - could be adaptive based on training progress

### Planned Improvements
1. **Better Feature Context**: Provide more detailed feature information (co-occurrences, relationships)
2. **Adaptive Reflection**: Trigger reflection based on significant changes (loss drops, new patterns)
3. **Feature Relationships**: Help model understand how features relate to each other
4. **Learning Trajectory**: Track how the model's understanding of itself evolves over time

## Tips for Better Self-Play

1. **Start with Questions**: Ask the model about its learning, features, or patterns
2. **Enable Self-Play**: Use `/selfplay` to enable autonomous exploration
3. **Check the Journal**: The model's journal entries show what it's discovering
4. **Watch the Shimmer**: The model can control shimmer to visualize its state
5. **Explore Together**: Ask about specific features and explore them together

## Example Prompts to Try

- "What features are most active right now? Explore them."
- "Write a journal entry about what you're learning."
- "How would you describe your current learning state? Use the shimmer to visualize it."
- "What patterns do you notice in your own reasoning?"
- "Explore feature 1234 and tell me what you discover."

## Conclusion

The self-play system gives the model agency to explore and understand its own learning process. While the reasoning is still developing, this foundation enables collaborative exploration where you and the model work together to understand what it's learning.

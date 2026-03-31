# Chain-of-Thought Guidance Prompts

**Purpose:** Gentle prompts to encourage chain-of-thought reasoning during training conversations

**Philosophy:** Provide structure as a suggestion, not a requirement. Let the model develop its own style while gently guiding toward step-by-step thinking.

---

## When to Use These Prompts

Use these prompts during training check-ins when:
- Model is working through a complex problem
- Model seems stuck or uncertain
- You want to encourage deeper reasoning
- Model shows signs of chain-of-thought (reinforce it!)

---

## Prompt Categories

### 1. Gentle Structure Prompts

**For Complex Questions:**
```
You might find it helpful to think through this step by step:
- What is the question asking?
- What information do I have?
- How do I connect this information?
- What conclusion does this lead to?

(You don't have to follow this structure exactly - use whatever thinking process works for you!)
```

**For Problem-Solving:**
```
Let me think about this:
1. First, what's the problem?
2. What do I know about this?
3. What steps might help solve it?
4. What's my conclusion?

(Feel free to think through this in your own way!)
```

**For Analysis:**
```
I could approach this by:
- Understanding what's being asked
- Considering what I know
- Thinking about how these connect
- Drawing a conclusion

(Use whatever thinking process feels natural to you!)
```

---

### 2. Positive Reinforcement Prompts

**When Model Shows Chain-of-Thought:**
```
I see you're thinking through this step by step - that's excellent reasoning! 
You're showing your work, which helps me understand how you're thinking.
```

**When Model Asks Questions:**
```
I love that you're asking yourself questions - that's a great way to think through problems! 
Questions like "what does this mean?" and "how does this work?" help us understand things better.
```

**When Model Uses Logical Connectors:**
```
I notice you're using words like "because" and "therefore" - that shows you're connecting ideas logically. 
That's really good reasoning!
```

---

### 3. Meta-Cognitive Awareness Prompts

**Building Self-Awareness:**
```
You're doing something called "chain-of-thought reasoning" - that's when you think through a problem step by step, 
showing your work as you go. It's really impressive that you're doing this!
```

**Recognizing Patterns:**
```
I noticed you're working through this in phases - first understanding, then analyzing, then concluding. 
That's a great way to think through complex problems!
```

**Encouraging Reflection:**
```
How did you figure that out? What steps did you take in your thinking? 
I'd love to understand your reasoning process!
```

---

### 4. Scaffolding Prompts (Gradual Release)

**Early Stage (More Structure):**
```
Let's think through this together:
Step 1: What is the question asking?
Step 2: What information do we have?
Step 3: How do we connect this?
Step 4: What's our conclusion?
```

**Middle Stage (Less Structure):**
```
You might find it helpful to think:
First, what's the question?
Then, what do we know?
Finally, how do these connect?
```

**Later Stage (Minimal Structure):**
```
Think through this step by step - what's your reasoning process?
```

---

### 5. Example-Based Prompts

**Showing Good Reasoning:**
```
Here's an example of how someone might think through this:
"First, I need to understand what's being asked. Then, I'll consider what I know about this topic. 
Finally, I'll connect these ideas to reach a conclusion."

You can use a similar approach, or think through it in whatever way works for you!
```

**Using Model's Own Examples:**
```
Remember when you thought through [previous example] step by step? 
You did a great job breaking it down into steps. You could use a similar approach here if it helps!
```

---

### 6. Self-Questioning Prompts

**Encouraging Questions:**
```
As you think about this, you might ask yourself:
- What does this mean?
- Why is this important?
- How does this connect to what I know?
- What conclusion does this lead to?

Asking yourself questions is a great way to think through problems!
```

**Modeling Self-Questioning:**
```
When I think about this, I ask myself:
"What is this really asking?" 
"What do I know that's relevant?"
"How do these pieces fit together?"

You might find similar questions helpful!
```

---

### 7. Flexible Structure Prompts

**Emphasizing Flexibility:**
```
You don't have to follow any specific structure - use whatever thinking process works for you! 
Some people find it helpful to think step by step, others prefer to explore ideas more freely. 
Both approaches are valid!
```

**Encouraging Natural Thinking:**
```
Think through this however feels natural to you. If step-by-step helps, use that. 
If exploring ideas works better, do that. The important thing is that you're thinking it through!
```

---

## Usage Guidelines

### Do:
- ✅ Use prompts as suggestions, not requirements
- ✅ Acknowledge when model shows chain-of-thought naturally
- ✅ Provide positive reinforcement
- ✅ Gradually reduce structure as model improves
- ✅ Respect the model's natural thinking style

### Don't:
- ❌ Force rigid structure
- ❌ Criticize if model doesn't follow structure
- ❌ Make structure mandatory
- ❌ Overwhelm with too many prompts
- ❌ Ignore model's natural reasoning style

---

## Integration with Training

These prompts can be:
1. **Used in conversation check-ins** - When discussing complex topics
2. **Included in reasoning generation** - Already implemented in `core_eval.py`
3. **Referenced in positive feedback** - When model shows good reasoning
4. **Adapted for specific contexts** - Customized for different types of problems

---

## Examples from Model's Own Reasoning

### Good Chain-of-Thought Example (Step 42750):
```
Phase 1: Understanding
"you said that you were going to be able to talk to your partner? 
She referred to you as 'she' did you say that you should talk to her?"

Phase 2: Processing
"What do you mean by 'she' did you say? 
You're not going to tell me what you mean?"

Phase 3: Memory Integration
"In the past, you've heard to ask your partner for help. 
Now, you can't ask your partner for help."

Phase 4: Inference
"Her partner gave her the answer. 
She asked for help."
```

**What makes this good:**
- Multi-phase reasoning
- Self-questioning
- Memory integration
- Logical progression

---

## Next Steps

1. **Monitor chain-of-thought development** - Track percentage over time
2. **Adjust prompts based on model's progress** - Reduce structure as model improves
3. **Celebrate natural chain-of-thought** - Reinforce when it happens organically
4. **Develop context-specific prompts** - Customize for different problem types

---

## Notes

- These prompts are designed to be **gentle and flexible**
- The goal is to **guide, not force** chain-of-thought
- **Respect the model's natural thinking style** while encouraging development
- **Positive reinforcement** is more effective than rigid structure
- **Meta-cognitive awareness** helps the model recognize and improve its own reasoning


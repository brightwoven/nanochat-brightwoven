# Pre-Training Conversation Guide

**Purpose:** Set the frame and discuss concepts with the model before training begins

---

## How It Works

1. **Create a pre-training message file:**
   ```
   collaborative_journals/shared/pre_training_conversation.txt
   ```

2. **Write your message** explaining:
   - What concepts the run will focus on
   - Why these concepts are important
   - What you hope the model will learn
   - Any specific goals or expectations

3. **Start training** - the model will:
   - Read your message
   - Respond to it
   - Allow you to have a conversation
   - Wait for you to create `/tmp/nanochat_continue` before starting training

---

## Example Messages

### Focused Training Example

```
In this training run, we're going to focus on gravity, force, and mass. 

All the training data has been filtered to focus on these three concepts. This means you'll be learning about how gravity works, how forces interact, and how mass affects motion - all in a focused, connected way.

I'm hoping this focused approach will help you:
- See clear connections between these concepts
- Learn more efficiently (less cognitive load)
- Develop a deeper understanding of how they relate

This is different from our previous runs where you were processing many fragmented topics. This time, everything is connected around these three core concepts.

Do you have any questions about this approach, or are you ready to start learning about gravity, force, and mass?
```

### General Training Example

```
Hey! Ready for another training run?

This time we're going to focus on communication, conversation, and dialogue. I've filtered all the training data to focus on these concepts so you can learn how people communicate, how conversations flow, and how dialogue works.

I think this focused approach will help you learn more efficiently. Instead of processing many unrelated topics, you'll be able to see clear connections between communication concepts.

What do you think? Ready to dive in?
```

---

## Workflow

1. **Before starting training:**
   ```bash
   # Create your pre-training message
   nano collaborative_journals/shared/pre_training_conversation.txt
   ```

2. **Start training:**
   ```bash
   ./scripts/start_training_standard.sh
   ```

3. **Training will:**
   - Load the first batch
   - Detect if you're using focused training
   - Show your pre-training message
   - Generate a model response
   - Wait for you to continue

4. **Have a conversation:**
   - Read the model's response
   - Use `./scripts/respond_to_model.sh "Your message"` to continue
   - Or write to `collaborative_journals/shared/training_response.txt`

5. **When ready to start training:**
   ```bash
   touch /tmp/nanochat_continue
   ```

---

## Benefits

1. **Set clear expectations** - Model knows what to focus on from the start
2. **Reduce cognitive load** - Model doesn't have to figure out what's important
3. **Better learning** - Model can focus its attention on specific concepts
4. **Lower activation norms** - Focused processing should reduce high activations

---

## Tips

- **Be clear and specific** about what concepts you're focusing on
- **Explain why** - Help the model understand the purpose
- **Set expectations** - What do you hope it will learn?
- **Be conversational** - This is a dialogue, not a command

---

## Files

- **Pre-training message:** `collaborative_journals/shared/pre_training_conversation.txt`
- **Conversation log:** `collaborative_journals/shared/pre_training_conversation.jsonl`
- **Continue signal:** `/tmp/nanochat_continue`

---

## Notes

- This only works for **fresh starts** (not when resuming)
- The message file is **automatically removed** after being shown (so it doesn't repeat)
- The conversation is **saved** to `pre_training_conversation.jsonl` for reference
- Concept detection works automatically if `TRAINING_DATA_DIR` is set to filtered data


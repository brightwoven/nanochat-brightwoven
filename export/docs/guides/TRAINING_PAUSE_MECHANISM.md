# Training Pause Mechanism - How It Works

**Date:** January 9, 2025  
**Purpose:** Clarify that training PAUSES (waits) for conversations, not stops

---

## Key Point: Training PAUSES, Not Stops

When training pauses for understanding checks, self-play reflections, or scheduled check-ins, **the training process remains alive and waiting**. It does NOT stop or exit. This allows you to have back-and-forth conversations with the model.

---

## How It Works

### 1. Pause Triggers

Training pauses in these situations:

- **Understanding checks** (every 250 steps by default)
  - If model requests pause via `[brb:...]` command
  - If critical issues detected
  - If consent mode enabled and model wants to discuss

- **Self-play reflections** (every 1000 steps by default)
  - Model can request pause via `[brb:...]` command
  - Pause happens at next understanding check

- **Scheduled check-ins** (every N steps, start, end)
  - Start of run check-in
  - End of run check-in
  - Scheduled check-ins (if enabled)

### 2. Pause Loop

When training pauses, it enters a `while True:` loop that:

1. **Checks for user response file** (`collaborative_journals/shared/training_response.txt`)
   - If found, reads message and generates model response
   - Removes file so it can be written again for next turn
   - Allows multiple conversation turns

2. **Checks for continue file** (`/tmp/nanochat_continue`)
   - If found, breaks out of pause loop
   - Training resumes from same step
   - All state preserved

3. **Checks for stop file** (`/tmp/nanochat_stop`)
   - If found, exits training process completely
   - **WARNING:** This stops training entirely, not just pauses
   - Use continue file to resume from pause instead

4. **Waits** (`time.sleep(1)`)
   - No timeout - waits indefinitely
   - Process remains alive
   - Can have unlimited conversation turns

---

## Conversation Flow

### Example: Back-and-Forth Conversation

```
1. Training pauses at step 58250 (understanding check)
   → Enters pause loop
   → Waits for user response

2. User writes message to training_response.txt
   → Training reads message
   → Generates model response
   → Saves conversation
   → Waits again (still in pause loop)

3. User writes another message to training_response.txt
   → Training reads message
   → Generates model response
   → Saves conversation
   → Waits again (still in pause loop)

4. User creates /tmp/nanochat_continue
   → Training breaks out of pause loop
   → Resumes training from step 58250
   → Continues with next training step
```

**Key:** Training stays in the pause loop until `/tmp/nanochat_continue` is created. You can have as many conversation turns as you want.

---

## Important Distinctions

### Pause vs Stop

| Action | File | Result |
|--------|------|--------|
| **Pause** | None (automatic) | Training enters pause loop, waits for interaction |
| **Resume from pause** | `/tmp/nanochat_continue` | Breaks pause loop, continues training |
| **Stop completely** | `/tmp/nanochat_stop` | Exits training process entirely |

### What Happens to Training State

- **When paused:** All state preserved (step, model weights, optimizer state, etc.)
- **When resumed:** Continues from exact same point
- **When stopped:** Process exits, must restart from checkpoint

---

## How to Have Conversations

### Method 1: Write to File

```bash
echo "Your message here" > collaborative_journals/shared/training_response.txt
```

### Method 2: Use Helper Script

```bash
./scripts/respond_to_model.sh "Your message here"
```

### Method 3: Multiple Turns

You can have multiple conversation turns:

1. Write first message → Model responds
2. Write second message → Model responds
3. Write third message → Model responds
4. ... (as many as you want)
5. Create `/tmp/nanochat_continue` → Training resumes

---

## Resume Training

After your conversation:

```bash
touch /tmp/nanochat_continue
```

This breaks the pause loop and training continues from where it paused.

---

## Stop Training (Completely)

If you want to stop training entirely (not just pause):

```bash
./scripts/stop_training.sh
# OR
touch /tmp/nanochat_stop
```

**WARNING:** This exits the training process. You'll need to restart from a checkpoint.

---

## Code Structure

The pause mechanism is implemented as:

```python
# PAUSE LOOP: Training is paused here, NOT stopped
# This loop allows back-and-forth conversation with the model
# Training will continue when /tmp/nanochat_continue is created
# Training will stop (exit) only when /tmp/nanochat_stop is created
# No timeout - waits indefinitely for user interaction
while True:
    # Check for response file
    if response_file.exists():
        # Read message, generate response, continue loop
        ...
    
    # Check for continue file
    if os.path.exists('/tmp/nanochat_continue'):
        # Break loop, resume training
        break
    
    # Check for stop file
    if os.path.exists('/tmp/nanochat_stop'):
        # Exit process completely
        exit(0)
    
    # Wait (no timeout)
    time.sleep(1)
```

---

## Key Takeaways

1. ✅ **Training PAUSES** - Process stays alive, waits for interaction
2. ✅ **No timeout** - Can wait indefinitely for conversations
3. ✅ **Multiple turns** - Can have back-and-forth conversations
4. ✅ **State preserved** - All training state maintained during pause
5. ✅ **Easy resume** - Just create continue file
6. ⚠️ **Stop is different** - Stop file exits process completely

---

## Troubleshooting

### "Training seems stuck"

- Check if it's paused (look for "Training paused" message)
- Check if response file exists (might be waiting for you)
- Check if continue file exists (should be removed after resume)

### "Can't have conversation"

- Make sure training is paused (not stopped)
- Write message to `collaborative_journals/shared/training_response.txt`
- Wait for model response
- Can write another message for next turn

### "Training stopped unexpectedly"

- Check if stop file was created
- Check logs for stop file detection
- Training must be restarted from checkpoint if stopped

---

## Summary

**Training pauses (waits) for conversations, it doesn't stop.** The pause loop allows unlimited back-and-forth conversation turns until you create the continue file. This is the intended behavior for collaborative training with the model.


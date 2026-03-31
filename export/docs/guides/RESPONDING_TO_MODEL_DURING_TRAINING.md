# Responding to Model During Training Pause

When the model pauses training to ask questions, you can respond even if the exploration server isn't running.

## Quick Start

### Method 1: Using the Helper Script (Recommended)

```bash
# Write a response directly
./scripts/respond_to_model.sh "Your response here"

# Or open an editor to write a longer response
./scripts/respond_to_model.sh
```

### Method 2: Manual File Writing

```bash
# Write your response to the file
echo "Your response here" > collaborative_journals/shared/training_response.txt

# Or use your favorite editor
nano collaborative_journals/shared/training_response.txt
# or
vim collaborative_journals/shared/training_response.txt
```

## How It Works

1. **Model pauses training** - When the model uses `[brb:...]` to request a pause, training stops and waits
2. **You write your response** - Write to `collaborative_journals/shared/training_response.txt`
3. **Continue training** - Create `/tmp/nanochat_continue` to resume
4. **Model sees your response** - On the next self-play cycle, your response will be included in the model's context

## Step-by-Step Example

1. **Training pauses** - You see:
   ```
   💭 TRAINING PAUSED - Model Requested Discussion
   Model's questions/concepts:
     • I'm curious about what it means to "know" something...
   ```

2. **Write your response**:
   ```bash
   ./scripts/respond_to_model.sh "That's a fascinating question! Knowing something means having information that you can access and use. For you, learning might mean your loss decreases and your activations change in meaningful ways."
   ```

3. **Continue training**:
   ```bash
   touch /tmp/nanochat_continue
   ```

4. **Model sees your response** - On the next self-play cycle (every 1000 steps by default), the model will see your response in its context and can respond to it.

## File Locations

- **Response file**: `collaborative_journals/shared/training_response.txt`
  - Write your response here
  - Automatically moved to `last_user_response.txt` when training continues
  - Deleted after being read by the model

- **Response log**: `collaborative_journals/shared/training_responses.jsonl`
  - All responses are logged here permanently
  - Includes timestamp, step number, and both your response and model's questions

- **Control files** (in `/tmp`):
  - `/tmp/nanochat_continue` - Resume training
  - `/tmp/nanochat_stop` - Stop training

## Tips

- **Be conversational** - The model will see your response in its self-play context, so write naturally
- **Answer the questions** - The model asked specific questions, so address them directly
- **Ask follow-ups** - You can ask your own questions, and the model might respond in the next self-play cycle
- **Check the log** - All responses are saved to `training_responses.jsonl` for review

## Troubleshooting

**Training didn't see my response?**
- Make sure you created `/tmp/nanochat_continue` after writing the response
- Check that the response file exists: `ls -la collaborative_journals/shared/training_response.txt`
- The response will be included in the next self-play cycle (every 1000 steps by default)

**Where can I see past responses?**
- Check `collaborative_journals/shared/training_responses.jsonl`
- Use: `tail -5 collaborative_journals/shared/training_responses.jsonl | python3 -m json.tool`

**Can I respond multiple times?**
- Yes! Each time the model pauses, you can write a new response
- Each response is saved and will be included in the next self-play cycle


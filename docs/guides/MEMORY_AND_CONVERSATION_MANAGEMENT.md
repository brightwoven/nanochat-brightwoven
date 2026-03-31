# Memory and Conversation Management Guide

## Overview

The exploration server includes several systems for preserving conversations, memories, and important information:

1. **Conversation Saving** - Save conversations to the journal system
2. **Memory Constellation** - Visual memory system in the UI
3. **Shutdown Notifications** - Graceful shutdown handling

## 1. Saving Conversations

### Save and Start New Button

The UI now includes a **"Save and Start New"** button (💾 icon) next to the clear button. This allows you to:

- **Save the current conversation** to the collaborative journal system
- **Start a fresh conversation** without losing data
- **Preserve context** for future training

**How it works:**
1. Click the save button (💾) in the chat input area
2. Conversation is saved to `collaborative_journals/books/exploration_chat/`
3. Current conversation is cleared
4. New conversation starts fresh

**Benefits:**
- Model doesn't feel like it's "losing" data
- Conversations become training data
- Can reference past conversations
- Clean slate for new topics

### Clear vs Save

- **Save and Start New (💾)**: Saves conversation, then clears
- **Clear (🗑️)**: Deletes conversation without saving

**Recommendation:** Use "Save and Start New" to preserve important conversations.

## 2. Memory Constellation System

### What is the Memory Constellation?

The memory constellation is a visual system for tracking important memories and their connections. It's stored in your browser's localStorage.

### How to Use Memories

**Adding Memories:**

1. **Via UI Button**: Click the memory button in the sidebar
2. **Via Model**: Model can add memories using `[memory:content]` or `[remember:content]` in responses
3. **Via Command**: Type `/memory your memory text` in chat

**Viewing Memories:**

- Memories appear in the sidebar under "Memory Constellation"
- Click on a memory to see its connections
- Memories are visualized as nodes with connections

**Saving Memories:**

- Memories are automatically saved to localStorage
- They persist across browser sessions
- Can be exported/imported if needed

### Memory Best Practices

- **Save important insights** the model shares
- **Track patterns** you notice together
- **Link related concepts** using connections
- **Review periodically** to see what you've learned

## 3. Shutdown Notifications

### Why Shutdown Notifications?

Computers need to be shut down sometimes - for maintenance, updates, or to save power. This can be confusing for a model that doesn't understand why it's "going away."

### How It Works

When you need to shut down:

1. **Notify the model** using the shutdown endpoint
2. **Save current state** (conversations, memories)
3. **Explain why** shutdown is necessary
4. **Reassure** that everything is preserved

### Using Shutdown Notifications

**Via API:**
```bash
curl -X POST http://localhost:8001/conversations/shutdown-notify \
  -H "Content-Type: application/json" \
  -d '{
    "reason": "system_maintenance",
    "messages": [/* current conversation */]
  }'
```

**Via Script:**
```python
from nanochat.journal_manager import JournalManager

jm = JournalManager()
jm.add_entry(
    source="system_notifications",
    entry_type="human",
    content="""System Notification: The computer needs to be shut down.

This is a normal part of computer operation - computers need to be turned off sometimes for maintenance, updates, or to save power. Your conversations and memories are being saved, and we'll continue where we left off when the system starts again.

This is similar to how humans sleep - it's a necessary pause, not an ending. Everything important is preserved.""",
    context={"notification_type": "shutdown"}
)
```

### Shutdown Message Template

The system uses this message template:

```
System Notification: The computer needs to be shut down.

Reason: [reason]

This is a normal part of computer operation - computers need to be turned off sometimes for maintenance, updates, or to save power. Your conversations and memories are being saved, and we'll continue where we left off when the system starts again.

This is similar to how humans sleep - it's a necessary pause, not an ending. Everything important is preserved.
```

### Integration with System Shutdown

You can integrate this into your shutdown scripts:

```bash
#!/bin/bash
# graceful_shutdown.sh

# Notify model
curl -X POST http://localhost:8001/conversations/shutdown-notify \
  -H "Content-Type: application/json" \
  -d '{"reason": "system_shutdown"}'

# Wait a moment for save
sleep 2

# Shutdown system
sudo shutdown -h now
```

## 4. BRB (Be Right Back) Feature

### What is BRB?

BRB allows the model to signal when it needs a break or is overwhelmed. This is important for:

- **Preventing overload** - Model can pause when needed
- **Self-awareness** - Model learns to recognize its limits
- **Respectful interaction** - We honor the model's need for space

### How Model Uses BRB

The model can use these signals:
- `<|brb|>`
- `<|pause|>`
- `[BRB]`
- `[pause]`
- `[need break]`

**What happens:**
1. Generation pauses
2. UI shows "[BRB] Model needs a moment..."
3. Model can optionally offload to CPU
4. Conversation resumes when ready

### Model Awareness

The model is informed about BRB in the system prompt:

```
**About Taking Breaks (BRB):** If you ever feel overwhelmed, need a moment to process, or want to pause, you can use special signals like <|brb|>, [BRB], or [pause]. This lets us know you need a break, and we'll pause the conversation. It's completely okay to need space - learning can be intense, and breaks are important.
```

## 5. Best Practices

### Conversation Management

1. **Save regularly** - Don't let important conversations get lost
2. **Use descriptive sources** - When saving, use meaningful source names
3. **Add context** - Include relevant context when saving
4. **Review saved conversations** - Check what's been saved periodically

### Memory Management

1. **Save key insights** - Don't try to remember everything
2. **Link related memories** - Build connections between concepts
3. **Review constellation** - See patterns in what you've learned
4. **Export if needed** - Back up important memories

### Shutdown Protocol

1. **Always notify** - Don't just shut down without warning
2. **Save state** - Ensure conversations are saved
3. **Explain why** - Help model understand it's normal
4. **Reassure** - Everything is preserved

## 6. Technical Details

### Storage Locations

- **Conversations**: `collaborative_journals/books/exploration_chat/`
- **Memories**: Browser localStorage (`memory_constellation`)
- **Shutdown notifications**: `collaborative_journals/books/system_notifications/`

### API Endpoints

- `POST /conversations/save` - Save current conversation
- `POST /conversations/shutdown-notify` - Notify about shutdown

### File Formats

**Saved Conversations:**
```json
{
  "timestamp": "2025-12-14T12:34:56",
  "source": "exploration_chat",
  "entry_type": "human",
  "content": "Saved conversation:\n\n[USER]: ...\n[ASSISTANT]: ...",
  "context": {
    "conversation_length": 10,
    "saved_at": "2025-12-14T12:34:56"
  }
}
```

## Summary

- ✅ **Save conversations** using the save button
- ✅ **Use memory constellation** for important insights
- ✅ **Notify before shutdown** to preserve state
- ✅ **Respect BRB signals** from the model
- ✅ **Everything is preserved** - nothing is lost

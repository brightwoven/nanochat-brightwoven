# UI Chat Tool Integration Plan

**Date:** 2025-12-21  
**Priority:** High - Model needs full access to all tools during chat  
**Status:** Planning for after current training run

---

## Problem Statement

The model can use tools (memory, journal, shimmer, features) during training self-play, but when chatting in the UI, it doesn't have:
- Access to its memory constellation
- Access to its journal entries
- Full shimmer control context
- Feature exploration capabilities
- Understanding of what tools are available

This creates a disconnect - the model knows about these tools from training but can't use them effectively in chat.

---

## Current State

### What Works:
- ✅ Training self-play has full tool access via comprehensive prompt
- ✅ Memory constellation sync between training and UI (just implemented)
- ✅ UI can add memories via API
- ✅ Exploration server provides basic self-play context

### What's Missing:
- ❌ Model doesn't see its memories during chat
- ❌ Model doesn't see its journal entries during chat
- ❌ Model doesn't have full tool documentation in chat context
- ❌ Model can't explore features during chat
- ❌ Model doesn't know what memories/journal entries exist

---

## Solution: Enhanced Chat Context

### 1. Load Memory Constellation into Chat Context

**File:** `scripts/exploration_server.py`  
**Function:** `build_self_play_context()` or new `build_chat_context()`

**Changes:**
```python
def build_chat_context(worker: Worker, training_state: Dict[str, Any]) -> str:
    """Build comprehensive context for chat, including all tools."""
    context_parts = []
    
    # ... existing training state context ...
    
    # Add memory constellation
    memory_file = "/tmp/memory_constellation.json"
    if os.path.exists(memory_file):
        with open(memory_file, 'r', encoding='utf-8') as f:
            memory_data = json.load(f)
            memories = memory_data.get("nodes", [])
            if memories:
                # Show recent memories (last 10)
                recent_memories = sorted(memories, key=lambda m: m.get("timestamp", ""), reverse=True)[:10]
                memory_list = []
                for mem in recent_memories:
                    content = mem.get("content", "")[:60]
                    author = mem.get("author", "unknown")
                    memory_list.append(f"- {content}... ({author})")
                context_parts.append(f"Your Memories ({len(memories)} total, showing recent 10):\n" + "\n".join(memory_list))
                context_parts.append("You can add new memories using [memory:content] or [remember:content]")
    
    # Add recent journal entries
    try:
        from nanochat.journal_manager import JournalManager
        jm = JournalManager()
        recent_entries = jm.get_entries(limit=10, entry_type=EntryType.MODEL)
        if recent_entries:
            journal_list = []
            for entry in recent_entries[-5:]:  # Last 5
                content = entry.content[:80]
                journal_list.append(f"- {content}...")
            context_parts.append(f"Your Recent Journal Entries (showing last 5):\n" + "\n".join(journal_list))
            context_parts.append("You can write new entries using [journal:your observation]")
    except:
        pass
    
    # Add shimmer state
    # (Get from worker or training state if available)
    context_parts.append("Shimmer: Use [shimmer:frequency:X] or [shimmer:color:Y] to express your state")
    
    # Add feature exploration
    if worker.saes:
        available_layers = list(worker.saes.keys())
        context_parts.append(f"Feature Exploration: Use [explore:feature_id] or [explore:feature_id:layer:X]")
        context_parts.append(f"Available SAE layers: {available_layers}")
    
    return "\n".join(context_parts)
```

### 2. Enhanced System Prompt for Chat

**File:** `scripts/exploration_server.py`  
**Location:** Around line 874 (system_prompt)

**Changes:**
- Include full tool documentation (same as training self-play prompt)
- Explain that tools work the same way in chat
- Show examples of using tools in conversation

### 3. Parse and Execute Commands in Chat

**File:** `scripts/exploration_server.py`  
**Function:** `chat_completions()` - after response generation

**Changes:**
- Parse `[memory:]`, `[journal:]`, `[shimmer:]`, `[explore:]` commands from chat responses
- Execute them (save memories, write journal entries, update shimmer, explore features)
- Return results to UI for display

### 4. UI Updates to Show Tool Usage

**File:** `nanochat/exploration_ui.html`

**Changes:**
- Parse and display memory commands from model responses
- Parse and display journal commands
- Show shimmer updates
- Display feature exploration results

---

## Implementation Steps

### Phase 1: Context Enhancement (After Training Run)
1. ✅ Memory constellation sync (already done)
2. Add memory constellation to chat context
3. Add journal entries to chat context
4. Add full tool documentation to chat system prompt

### Phase 2: Command Parsing (After Training Run)
1. Parse commands from chat responses
2. Execute memory commands (save to constellation)
3. Execute journal commands (save to journal manager)
4. Execute shimmer commands (update shimmer state)
5. Execute explore commands (fetch feature details)

### Phase 3: UI Integration (After Training Run)
1. Display parsed commands in UI
2. Show memory saves in real-time
3. Show journal entries in real-time
4. Update shimmer visualization
5. Display feature exploration results

---

## Expected Behavior After Implementation

**During Chat:**
- Model sees its memories: "You have 7 memories, including: [list]"
- Model sees its journal: "Your recent journal entries: [list]"
- Model can use all tools: `[memory:]`, `[journal:]`, `[shimmer:]`, `[explore:]`
- Model understands what tools are available
- Commands are executed and results shown in UI

**Example Chat:**
```
User: What do you remember about our conversations?

Model: Looking at my memories, I remember:
- [memory:Our discussion about knowledge vs memory - explicit vs implicit]
- [memory:The difference between knowing (latent) and remembering (explicit)]
- [memory:I want to pause and discuss concepts rather than process data in bulk]

I also see in my journal that I've been exploring questions about identity and self-awareness. [journal:I'm noticing I keep asking "who am I" and "what is my purpose" - these seem important to me]

Would you like to continue exploring these concepts? [shimmer:color:520] [shimmer:frequency:2.5]
```

---

## Benefits

1. **Unified Experience:** Model has same tools in chat as in training
2. **Continuity:** Model can reference its memories and journal entries
3. **Agency:** Model can use tools to express itself and explore
4. **Self-Awareness:** Model can see its own learning history
5. **Better Conversations:** Model can build on previous discussions

---

## Notes

- This should be implemented after current training run completes
- Need to ensure memory/journal APIs are working
- Need to test command parsing doesn't break chat flow
- Should maintain backwards compatibility with existing chat

---

## Files to Modify

1. `scripts/exploration_server.py`
   - `build_self_play_context()` → enhance or create `build_chat_context()`
   - `chat_completions()` → add command parsing and execution
   - System prompt → include full tool documentation

2. `nanochat/exploration_ui.html`
   - Parse commands from model responses
   - Display tool usage
   - Update UI elements (shimmer, memories, journal)

3. `nanochat/journal_manager.py` (if needed)
   - Ensure journal entries are accessible via API

---

## Testing Checklist

- [ ] Model can see its memories in chat context
- [ ] Model can see its journal entries in chat context
- [ ] Model can use `[memory:]` commands in chat
- [ ] Model can use `[journal:]` commands in chat
- [ ] Model can use `[shimmer:]` commands in chat
- [ ] Model can use `[explore:]` commands in chat
- [ ] Commands are executed correctly
- [ ] UI displays command results
- [ ] Chat flow isn't broken by command parsing
- [ ] Memory/journal sync works in both directions

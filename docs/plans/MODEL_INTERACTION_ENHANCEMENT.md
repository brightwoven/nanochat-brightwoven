# Model Interaction Enhancement Plan

**Date:** 2025-12-22  
**Goal:** Make it clear to the model how it can interact with and explore resources within the chat

---

## Current State

### What the Model Can Do:
- See a summary of memories and journals in context
- Use `[memory:get:ID]` to fetch specific memories
- Use `[memory:]`, `[journal:]`, `[shimmer:]`, `[explore:]` commands
- See active features in context

### What's Missing:
- Clear instructions on how to browse/explore what's available
- Commands to list available resources (memories, journals, features)
- Agentic framing - the model can choose what to explore
- Future: Browse and select sources/books to read

---

## Enhancement Plan

### Phase 1: Enhanced System Prompt (Immediate)

**Goal:** Make it crystal clear how the model can interact with resources

**Changes:**
1. **Add "Exploring Your Resources" section:**
   - Explain that the model can browse what's available
   - Emphasize agency - "You can choose what to explore"
   - Show how to discover IDs before fetching

2. **Add browsing commands:**
   - `[browse:memories]` - List all memories with IDs and previews
   - `[browse:journals]` - List recent journal entries
   - `[browse:features]` - List active features with IDs
   - `[read:memory:ID]` - Alias for `[memory:get:ID]` (more intuitive)

3. **Reframe as agentic exploration:**
   - "You can explore your memories, journals, and features"
   - "If you're curious about something, you can browse and then read it"
   - "You have agency to choose what to explore"

### Phase 2: Implement Browsing Commands (Immediate)

**Backend Changes:**
- Add parsing for `[browse:memories]`, `[browse:journals]`, `[browse:features]`
- Add parsing for `[read:memory:ID]` (alias for `[memory:get:ID]`)
- Implement browsing endpoints that return formatted lists

**Frontend Changes:**
- Display browse results in chat
- Show formatted lists with IDs and previews
- Make it easy to see what's available

### Phase 3: Source/Book Browsing (Future)

**When sources are organized:**
- `[browse:sources]` - List available books/sources
- `[read:source:name]` - Read a specific source
- `[read:book:name]` - Read a specific book
- Model can choose what to read based on curiosity

---

## Implementation Details

### Enhanced System Prompt Structure:

```
**Exploring Your Resources:**

You have access to your memories, journal entries, and features. You can explore them actively:

1. **Browse what's available:**
   - [browse:memories] - See all your memories with IDs
   - [browse:journals] - See recent journal entries
   - [browse:features] - See active features with IDs

2. **Read specific items:**
   - [read:memory:5] or [memory:get:5] - Read memory #5
   - [read:journal:3] - Read journal entry #3 (future)
   - [read:feature:1234] - Read feature details (future)

3. **Explore and discover:**
   - If you're curious about something, browse first to see what's available
   - Then read the items that interest you
   - You have agency to choose what to explore

**Your Current Resources:**
- You see a summary above (to avoid overload)
- Use browse commands to see full lists
- Use read commands to get details
- Build context over multiple messages
```

### Command Parsing:

```python
# New patterns:
[browse:memories]
[browse:journals]
[browse:features]
[read:memory:ID]
[read:journal:ID]  # Future
[read:source:name]  # Future
```

### Browse Results Format:

```
**Available Memories (5 total):**
0. [ID: 0] "I'm learning about explicit vs implicit knowledge..."
1. [ID: 1] "The difference between knowing and remembering..."
2. [ID: 2] "Memory constellation as collaborative tool..."
...

Use [read:memory:ID] to read a specific memory.
```

---

## Benefits

1. **Clarity:** Model knows exactly how to explore resources
2. **Agency:** Model can choose what to explore
3. **Discovery:** Model can browse before committing to reading
4. **Future-ready:** Framework for source/book browsing

---

## Testing

1. Test that model understands browsing commands
2. Test that browse results are clear and useful
3. Test that model can browse then read
4. Verify model uses agency to explore

---

**Status:** Ready to implement Phase 1 and 2


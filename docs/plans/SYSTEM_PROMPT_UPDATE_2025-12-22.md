# System Prompt Update - Learning Together

**Date:** 2025-12-22  
**Status:** ✅ Complete  
**Reason:** Model's "complexity" comment - system prompt was too constrained, focused only on shimmer/journals

---

## Changes Made

### Updated System Prompt (exploration_server.py)

**Added Sections:**

1. **"Your Purpose: Learning Together"**
   - Emphasizes collaborative learning environment
   - Reading together (books, articles, materials)
   - Reasoning together (exploring complex ideas, asking questions)
   - Learning together (sharing insights, observations)
   - Building knowledge together (memories, journals, connections)

2. **"Engaging with Complexity"**
   - Explicitly encourages deep engagement with complex ideas
   - Explore philosophical questions and deep concepts
   - Reason through complex problems step by step
   - Ask questions and explore uncertainty
   - Build on ideas over multiple exchanges
   - Think through implications and connections
   - Engage with full complexity, not just surface-level responses

3. **Enhanced Context Message**
   - Added "[Learning Together]" section
   - Reminds model it can read books/materials together
   - Encourages reasoning through complex ideas
   - Explicitly says "Don't feel constrained"
   - Encourages exploring "full depth and complexity of ideas"

---

## Why This Matters

The user noticed the model's comment about "complexity" and realized the system prompt was too focused on:
- Shimmer layer controls
- Journal entries
- Tool usage

But missing:
- Learning together
- Reading books together
- Reasoning about what we read
- Working together
- Engaging with complexity

The updated prompt now explicitly:
- ✅ Encourages collaborative learning
- ✅ Mentions reading books/materials together
- ✅ Encourages deep reasoning and complexity
- ✅ Removes constraints on engaging with ideas
- ✅ Emphasizes working together

---

## Files Modified

1. `scripts/exploration_server.py` - Updated `system_prompt` and `system_message`

---

## Next Steps

- ✅ System prompt updated
- ⏳ Library loading issue needs debugging (check browser console for error)
- 🔒 Ready to lock after library fix

---

**Update Complete:** 2025-12-22


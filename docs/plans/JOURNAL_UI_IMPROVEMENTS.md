# Journal UI Improvements

## Overview

Enhancements to make the journal interface more organized and informative:
1. **Collapsible entries** - Toggle to minimize/expand entries
2. **Training step indicators** - Show what training step we're at when writing entries
3. **Model journal view** - Show model's own journal entries separately

---

## 1. Collapsible Journal Entries

### Goal
Allow users to collapse/expand journal entries to keep the interface tidy while preserving full visibility.

### Implementation

**File:** `nanochat/exploration_ui.html`

**Changes:**

1. **Add CSS for collapsed state:**
```css
.journal-entry.collapsed .journal-entry-content {
    display: none;
}

.journal-entry-toggle {
    cursor: pointer;
    user-select: none;
    font-size: 0.75rem;
    color: var(--text-muted);
    padding: 0.25rem 0.5rem;
    border-radius: 0.25rem;
    transition: background 0.2s;
}

.journal-entry-toggle:hover {
    background: var(--bg-secondary);
}
```

2. **Update `renderJournal()` function:**
   - Add a toggle button (▼/▶) to each entry header
   - Store collapsed state in entry object (`collapsed: true/false`)
   - Click handler to toggle collapsed state
   - Default: entries start expanded (collapsed: false)

3. **Entry structure:**
```javascript
{
    id: Date.now(),
    author: 'user',
    content: text,
    timestamp: new Date().toISOString(),
    type: 'note',
    trainingStep: currentStep,  // NEW
    collapsed: false           // NEW
}
```

---

## 2. Training Step Indicators

### Goal
Show what training step the model was at when each journal entry was created.

### Implementation

**File:** `nanochat/exploration_ui.html`

**Changes:**

1. **Get current training step when creating entries:**
   - In `addJournalEntry()` and `addModelJournalEntry()`:
     - Fetch current step from `statusData` (already polled)
     - Or access from global `currentTrainingStep` variable
     - Store in entry: `trainingStep: currentStep || null`

2. **Display in entry header:**
   - Add training step badge next to timestamp
   - Format: `Step 17,300` or `Step: N/A` if not training
   - Style: small monospace font, muted color

3. **Update `renderJournal()`:**
```javascript
const stepBadge = entry.trainingStep 
    ? `<span style="font-family: monospace; font-size: 0.6875rem; color: var(--text-muted); background: var(--bg-secondary); padding: 0.125rem 0.375rem; border-radius: 0.25rem; margin-left: 0.5rem;">Step ${entry.trainingStep.toLocaleString()}</span>`
    : '';
```

---

## 3. Model Journal View

### Goal
Show model's own journal entries separately from human entries, so users can see what the model is observing.

### Implementation

**File:** `scripts/exploration_server.py`

**Changes:**

1. **Add endpoint for model journal entries:**
   - `/journal/model-entries` - Returns model-authored entries
   - Filter from saved conversations where `entry_type == 'model'` or `author == 'model'`
   - Include training step from conversation metadata

**File:** `nanochat/exploration_ui.html`

**Changes:**

1. **Add toggle/filter in Journal tab:**
   - Radio buttons or tabs: "All" / "Human" / "Model"
   - Filter `journalEntries` array based on selection

2. **Or separate section:**
   - "Model Journal" section below human entries
   - Fetch model entries from server
   - Display in similar format but with different styling

---

## Implementation Order

1. **Training step indicators** (easiest, standalone)
2. **Collapsible entries** (improves UX immediately)
3. **Model journal view** (requires backend changes)

---

## Code Locations

- **Journal rendering:** `nanochat/exploration_ui.html` ~line 2865 (`renderJournal()`)
- **Entry creation:** `nanochat/exploration_ui.html` ~line 2814 (`addJournalEntry()`) and ~line 2834 (`addModelJournalEntry()`)
- **Training status polling:** `nanochat/exploration_ui.html` ~line 2004 (`pollStatus()`)
- **Backend journal endpoint:** `scripts/exploration_server.py` (need to find/create)

---

## Testing

After implementation:
1. Create journal entries during training - verify step numbers appear
2. Toggle entries collapsed/expanded - verify state persists
3. Check that model entries appear when available
4. Verify entries remain readable and organized

---

**Status:** Planned - waiting for current training run to complete before implementation.

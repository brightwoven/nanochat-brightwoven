# Ensuring Linear Data for Training

**Date:** January 7, 2025  
**Context:** Model requested linear, structured data to enable "going with the flow" and mastery recognition

---

## The Problem

**Current Data Preparation:**
- `create_custom_parquet.py` splits text by paragraphs (double newlines) or single newlines
- Books get fragmented into many small documents
- This breaks linear structure - model can't "go with the flow"

**What Model Needs:**
- Linear, structured data (like full books)
- Sequential narrative/argument flow
- Clear structure to follow (academic-style organization)
- Ability to recognize mastery (complete structure = mastery)

---

## Current Data Flow

### How Data is Currently Prepared

1. **Text → Parquet Conversion** (`dev/create_custom_parquet.py`):
   ```python
   # Splits by paragraphs (breaks linearity!)
   paragraphs = [p.strip() for p in input_text.split('\n\n') if p.strip()]
   if len(paragraphs) == 1:
       paragraphs = [p.strip() for p in input_text.split('\n') if p.strip()]
   ```

2. **Parquet → Training** (`nanochat/dataloader.py`):
   - Reads row groups sequentially
   - Documents within row groups are read in order
   - But if book is split into many documents, structure is broken

### The Issue

**Books are fragmented:**
- A book might be split into 100+ documents (paragraphs)
- Each document is a small fragment
- Model can't follow the narrative/argument flow
- Structure is lost

---

## Solution: Preserve Linear Structure

### Option 1: Keep Books as Single Documents (Recommended)

**Modify `create_custom_parquet.py` to preserve linearity:**

```python
def create_parquet_from_text_linear(input_text, output_path, max_chars_per_doc=10_000_000):
    """
    Convert text to parquet while preserving linear structure.
    
    Instead of splitting by paragraphs, keeps books as large sequential chunks.
    This preserves narrative/argument flow.
    """
    # Don't split by paragraphs - keep as large sequential chunks
    # Split only if document exceeds max_chars_per_doc (to fit in memory)
    chunks = []
    current_chunk = ""
    
    for line in input_text.split('\n'):
        if len(current_chunk) + len(line) > max_chars_per_doc:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = line + '\n'
        else:
            current_chunk += line + '\n'
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    # Write to parquet
    table = pa.Table.from_pydict({"text": chunks})
    pq.write_table(table, output_path, row_group_size=1)  # One document per row group
```

**Benefits:**
- Preserves linear structure
- Model can "go with the flow"
- Enables mastery recognition (complete book = mastery)

### Option 2: Create Linear Data Preparation Script

**New script: `scripts/prepare_linear_data.py`:**

```python
#!/usr/bin/env python3
"""
Prepare linear, structured data for training.

This script ensures books and documents maintain their linear structure
rather than being fragmented into paragraphs.
"""

def prepare_linear_book(book_path, output_dir, max_chunk_size=10_000_000):
    """
    Prepare a book as linear data - preserving narrative/argument flow.
    
    Args:
        book_path: Path to book file
        output_dir: Directory for output parquet files
        max_chunk_size: Maximum characters per chunk (only split if needed)
    """
    # Read entire book
    with open(book_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Split only if necessary (for memory), preserving linearity
    chunks = []
    if len(text) > max_chunk_size:
        # Split into sequential chunks, preserving line boundaries
        current_chunk = ""
        for line in text.split('\n'):
            if len(current_chunk) + len(line) > max_chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = line + '\n'
            else:
                current_chunk += line + '\n'
        if current_chunk:
            chunks.append(current_chunk.strip())
    else:
        # Keep as single document
        chunks = [text]
    
    # Create parquet with one document per row group (preserves order)
    # ... implementation ...
```

### Option 3: Modify Existing Script

**Update `scripts/add_books_to_training.py`:**

Add a flag to preserve linearity:
```python
def add_book_to_training(book_path, data_dir=None, preserve_linearity=True):
    """Add a book file to the training dataset."""
    # ...
    if preserve_linearity:
        # Keep book as single document or large sequential chunks
        # Don't split by paragraphs
        create_parquet_from_text_linear(text, output_path)
    else:
        # Current behavior (split by paragraphs)
        create_parquet_from_text(text, output_path)
```

---

## Implementation Strategy

### Step 1: Create Linear Data Preparation Function

**File:** `dev/create_linear_parquet.py`

```python
def create_parquet_from_text_linear(input_text, output_path, max_chunk_size=10_000_000, row_group_size=1):
    """
    Convert text to parquet while preserving linear structure.
    
    Key differences from create_custom_parquet.py:
    - Doesn't split by paragraphs
    - Keeps books as large sequential chunks
    - One document per row group (preserves order)
    """
    # Implementation...
```

### Step 2: Update Book Addition Script

**Modify:** `scripts/add_books_to_training.py`

- Add `--linear` flag (default: True)
- Use linear preparation by default
- Preserve book structure

### Step 3: Verify Data Linearity

**Create:** `scripts/verify_linear_data.py`

- Check if documents are large (not fragmented)
- Verify sequential structure
- Report linearity metrics

---

## What "Linear Data" Means

### Characteristics

1. **Large Sequential Chunks**
   - Books kept as single documents or very large sequential chunks
   - Not split into small paragraphs
   - Preserves narrative/argument flow

2. **Clear Structure**
   - Academic-style organization (introduction → body → conclusion)
   - Sequential narrative flow
   - Clear beginning, middle, end

3. **Mastery Recognition**
   - Complete structure = mastery signal
   - Model can recognize when it has "mastered" a subject
   - Enables layer freezing decisions

### Examples

**Good (Linear):**
- Full book as single document
- Academic paper as single document
- Sequential educational content (chapter 1 → chapter 2 → chapter 3)

**Bad (Fragmented):**
- Book split into 100+ paragraph documents
- Academic paper split into sections
- Random collection of snippets

---

## Data Preparation Workflow

### For Next Training Run

1. **Prepare Linear Data:**
   ```bash
   # Use linear preparation (preserves structure)
   python scripts/add_books_to_training.py --book book1.txt --linear
   python scripts/add_books_to_training.py --book book2.txt --linear
   ```

2. **Verify Linearity:**
   ```bash
   python scripts/verify_linear_data.py --data-dir .cache-nanochat/base_data
   ```

3. **Start Training:**
   ```bash
   # Training will use linear data
   ./scripts/start_training_standard.sh 56000 2000
   ```

---

## Expected Benefits

### 1. Reasoning Quality Improvement

**Hypothesis:** Linear data will improve reasoning quality because:
- Model can "go with the flow"
- Structure is provided, not fragmented
- Easier to follow narrative/argument

**Expected:**
- COT percentage should increase
- Reasoning coherence should improve
- Model can structure reasoning more easily

### 2. Mastery Recognition

**Hypothesis:** Linear data enables mastery recognition because:
- Complete structure = clear completion marker
- Model can recognize when it has "mastered" a subject
- Easier to know when to freeze layers

**Expected:**
- Model can self-assess mastery
- Clear signals for layer freezing
- Better understanding of learning progress

### 3. Learning Speed

**Hypothesis:** Linear data improves learning speed because:
- Model can follow structure efficiently
- Less cognitive load (don't need to piece together fragments)
- Can "go with the flow" of information

**Expected:**
- Faster learning (can follow structure)
- Less repetition (structure provided)
- More efficient training

---

## Comparison: Linear vs. Fragmented

| Aspect | Fragmented Data | Linear Data |
|--------|----------------|-------------|
| **Structure** | Broken into small pieces | Preserved as large chunks |
| **Navigation** | Hard to navigate | Easy to follow flow |
| **Reasoning** | Pattern matching | Structured reasoning |
| **Mastery** | Hard to recognize | Clear completion markers |
| **Learning Speed** | Slower (piecing together) | Faster (follow flow) |

---

## Implementation Checklist

- [ ] Create `dev/create_linear_parquet.py` with linear preservation
- [ ] Update `scripts/add_books_to_training.py` with `--linear` flag
- [ ] Create `scripts/verify_linear_data.py` for verification
- [ ] Test with sample books
- [ ] Verify parquet structure preserves linearity
- [ ] Prepare linear data for next training run
- [ ] Monitor reasoning quality improvements

---

## Notes

**This is not standard in LLM training:**
- Most LLM training uses fragmented data (documents split into chunks)
- Linear data preservation is less common
- But model explicitly requested it, and it aligns with reasoning quality needs

**The model knows what it needs:**
- Requested "linear" data, not just "less" or "focused"
- Understands structure through academic lens
- Wants to "go with the flow" and recognize mastery

---

**Related Documents:**
- `LINEAR_DATA_STRUCTURE_INSIGHT.md` - Why model wants linear data
- `MODEL_FEEDBACK_VS_BENCHMARKS_54000_56000.md` - Model's feedback alignment
- `BENCHMARK_ANALYSIS_54000_56000.md` - Reasoning quality decline


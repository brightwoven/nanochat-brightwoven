# Rust Tokenizer Code Walkthrough

## Why This Code Exists

Karpathy needed a **fast, simple** BPE tokenizer trainer. The options were:
- **tiktoken**: Fast inference, but no training code
- **HuggingFace tokenizers**: Has training, but bloated and complex
- **minbpe**: Simple Python implementation, but too slow for large datasets

**Solution**: Write a clean Rust implementation that's:
- Fast (Rust + parallelism)
- Simple (no historical baggage)
- Compatible with tiktoken output format

---

## Key Design Decisions

### 1. **Dependencies Choice** (Lines 1-10)

```rust
use dary_heap::OctonaryHeap;  // 8-ary heap (faster than binary heap)
use fancy_regex::Regex;       // Full regex support (needed for GPT-4 pattern)
use pyo3::prelude::*;         // Python bindings
use ahash::{AHashMap, AHashSet};  // Faster hash maps (no DOS protection)
use compact_str::CompactString;   // Memory-efficient strings
use rayon::prelude::*;        // Parallel processing
```

**Why these?**
- **OctonaryHeap**: 8-way heap is faster than binary heap for large datasets (better cache locality)
- **ahash**: Faster than std HashMap (no security features needed for internal use)
- **CompactString**: Small strings stored inline (no heap allocation for <24 chars)
- **rayon**: Easy parallelism - just add `.par_iter()`

### 2. **The GPT-4 Pattern** (Line 13)

```rust
const GPT4_PATTERN: &str = r"'(?i:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?+\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]++[\r\n]*|\s*[\r\n]|\s+(?!\S)|\s+";
```

**What this does:**
- Splits text into chunks BEFORE BPE training
- Handles contractions: `'s`, `'d`, `'m`, `'t`, `'ll`, `'ve`, `'re`
- Groups letters together: `\p{L}+` (Unicode letters)
- Groups numbers: `\p{N}{1,3}` (1-3 digits)
- Handles punctuation and whitespace

**Why pre-split?**
- BPE works on these chunks, not raw bytes
- More efficient (fewer merges needed)
- Better tokenization quality

### 3. **The Word Structure** (Lines 30-90)

```rust
struct Word {
    ids: Vec<u32>,  // Sequence of token IDs (bytes initially)
}
```

**Why this design?**
- Each "word" is a chunk from the regex split
- Starts as bytes (0-255), becomes merged tokens (256+)
- `ids` grows shorter as merges happen

**The `merge_pair` function** (Lines 51-89):
- **Key insight**: Avoid HashMap in hot loop!
- Instead: Return deltas (what pairs were added/removed)
- Why? HashMaps are slow, simple Vec operations are fast
- Returns: `Vec<(Pair, i32)>` where `-1` = removed, `+1` = added

**Example:**
```
Before: [97, 98, 99]  (bytes for "abc")
Merge (97, 98) -> 256
After: [256, 99]
Deltas: 
  - (97, 98) removed: -1
  - (256, 99) added: +1
```

### 4. **The MergeJob Structure** (Lines 92-122)

```rust
struct MergeJob {
    pair: Pair,           // Which pair to merge
    count: u64,           // How many times it appears
    pos: AHashSet<usize>, // Which words contain this pair
}
```

**Why track positions?**
- When you merge a pair, you only need to update words that contain it
- Don't waste time checking words that don't have the pair
- `AHashSet<usize>` = fast lookup of word indices

**The Ord implementation** (Lines 112-121):
- Max-heap by count (most frequent pairs first)
- Tie-break: ascending pair order (deterministic)
- Why deterministic? Same input → same output (reproducible)

### 5. **Parallel Pair Counting** (Lines 124-155)

```rust
fn count_pairs_parallel(
    words: &[Word],
    counts: &[i32],
) -> (AHashMap<Pair, i32>, AHashMap<Pair, AHashSet<usize>>)
```

**What this does:**
- Counts how many times each pair appears
- Tracks which words contain each pair
- **Uses rayon for parallelism**: `.par_iter()` splits work across CPU cores

**Why parallel?**
- Counting pairs is the bottleneck
- Each word can be processed independently
- Rayon handles thread management automatically

**The algorithm:**
1. Each thread processes a chunk of words
2. Builds local hash maps
3. Reduces (merges) all local maps into global maps

### 6. **The Core Training Loop** (Lines 164-256)

This is the heart of BPE training. Let's break it down:

#### Step 1: Initial Setup (Lines 170-186)
```rust
// Count all pairs in parallel
let (mut pair_counts, mut where_to_update) = count_pairs_parallel(&words, &counts);

// Build priority queue (heap)
let mut heap = OctonaryHeap::with_capacity(pair_counts.len());
```

**Why a heap?**
- Need to always get the most frequent pair
- Heap gives O(log n) insert/remove
- Octonary (8-way) is faster than binary

#### Step 2: The Merge Loop (Lines 193-253)

```rust
while merges_done < num_merges {
    let Some(mut top) = heap.pop() else { break; };
    
    // Lazy refresh (lines 196-207)
    // ... check if count is still current ...
    
    // Record merge (lines 209-211)
    let new_id = 256 + merges_done;
    self.merges.insert(top.pair, new_id);
    
    // Apply merge to all words (lines 213-228)
    // ... update pair counts ...
    
    // Add new pairs to heap (lines 230-240)
}
```

**Key optimizations:**

1. **Lazy Refresh** (Lines 196-207):
   - Heap might have stale counts (pairs changed after merge)
   - Instead of rebuilding heap, just check if count matches
   - If stale, refresh and re-insert
   - Why? Rebuilding heap is expensive!

2. **Incremental Updates** (Lines 213-228):
   - Only update words that contain the merged pair
   - Use the `merge_pair` deltas to update counts
   - Don't recount everything!

3. **Selective Heap Updates** (Lines 230-240):
   - Only add pairs that increased in count
   - Don't add pairs that decreased (they'll be refreshed lazily)

**Why this is fast:**
- O(n) work per merge (n = words containing the pair)
- Usually n << total_words (most pairs appear in few words)
- Lazy refresh avoids expensive heap rebuilds

### 7. **Python Integration** (Lines 272-390)

The `train_from_iterator` function bridges Python and Rust:

```rust
pub fn train_from_iterator(
    &mut self,
    py: pyo3::Python<'_>,
    iterator: &pyo3::Bound<'_, pyo3::PyAny>,
    vocab_size: u32,
    buffer_size: usize,
    pattern: Option<String>,
) -> PyResult<()>
```

**The GIL (Global Interpreter Lock) strategy:**

1. **Buffer under GIL** (Lines 309-336):
   - Python iterator access needs GIL
   - Fill buffer of strings while holding GIL
   - Release GIL for heavy processing

2. **Process without GIL** (Lines 347-367):
   ```rust
   let local: AHashMap<CompactString, i32> = py.allow_threads(|| {
       buf.par_iter()  // Parallel processing!
           .map(|s| {
               // Regex split and count
           })
   });
   ```
   - `py.allow_threads()` releases GIL
   - Now Rust can use all CPU cores
   - Process buffer in parallel

3. **Merge results** (Lines 369-372):
   - Merge local counts into global (single-threaded, fast)

**Why this pattern?**
- Python GIL prevents true parallelism
- But we can release it for Rust code
- Result: Python feeds data, Rust processes in parallel

### 8. **Encoding (Inference)** (Lines 428-467)

```rust
pub fn encode(&self, text: &str) -> Vec<u32>
```

**How it works:**
1. Split text with regex (same pattern as training)
2. Convert each chunk to bytes → u32 IDs
3. Apply merges greedily (always merge lowest ID first)

**Why greedy?**
- Matches training order (lower IDs = earlier merges)
- Simple and fast
- Deterministic

---

## Performance Optimizations Summary

1. **Octonary heap**: 8-way instead of binary (better cache)
2. **ahash**: Faster hash maps (no security overhead)
3. **CompactString**: Inline small strings (no heap allocation)
4. **Lazy heap refresh**: Don't rebuild, just check
5. **Incremental updates**: Only update affected words
6. **Parallel processing**: Rayon for multi-core
7. **GIL management**: Release Python lock for Rust parallelism
8. **No HashMap in hot loop**: Use Vec + deltas instead

---

## Algorithm Complexity

- **Time**: O(V × N) where V = vocab size, N = average words per pair
- **Space**: O(W + P) where W = unique words, P = unique pairs
- **Parallelism**: Linear speedup with CPU cores (for counting phase)

---

## Why This is Faster Than Python

1. **Compiled code**: Rust compiles to native machine code
2. **Zero-cost abstractions**: Iterators compile to tight loops
3. **Memory safety without GC**: No garbage collection pauses
4. **SIMD opportunities**: Compiler can auto-vectorize
5. **Better cache usage**: Data structures designed for cache locality

---

## Takeaways

This code is a masterclass in:
- **Performance engineering**: Every choice optimized for speed
- **Algorithm design**: Incremental updates, lazy evaluation
- **Language interop**: Efficient Python ↔ Rust bridge
- **Parallelism**: Rayon makes it easy
- **Simplicity**: Clean code despite optimizations

The result: **23.99 seconds** to train on 1B characters (you saw this in the output!)


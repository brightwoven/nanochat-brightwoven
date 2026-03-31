# Exploration Server Audit

**Date:** January 2026  
**Scope:** Full review of `scripts/exploration_server.py` and `nanochat/exploration_ui.html`

---

## Summary

The exploration server is generally well-structured. The main fix (feature streaming) was already applied. Below are additional findings from the audit.

---

## Issues Found

### 1. **Benchmark endpoint uses wrong cache path** (Medium) — FIXED

**Location:** `exploration_server.py` line ~3441

The benchmark previously used `Path.home() / ".cache" / "nanochat"` and `model_{step:05d}.pt` (5 digits). The project uses `get_base_dir()` and 6-digit step format (`model_084000.pt`).

**Fix applied:** Now uses `Path(get_base_dir())` and `model_{step:06d}.pt`.

---

### 2. **SSE chunk parsing may drop partial data** (Low)

**Location:** `exploration_ui.html` ~4510

```javascript
const chunk = decoder.decode(value);
const lines = chunk.split('\n');
```

If the server sends `data: {"token": "Hello"}\n\ndata: {"token": " world"}\n\n` and the fetch delivers it in two reads (e.g. `data: {"token": "Hel` and `lo"}\n\ndata: ...`), the first line would fail `JSON.parse` and the token could be lost.

**Fix:** Buffer incomplete lines and only parse when a full `data: {...}` line is available.

---

### 3. **WorkerPool.initialize returns None on load failure** (Low)

**Location:** `exploration_server.py` line 641

When the model fails to load, `initialize` returns `None` from inside the loop. The caller does not check the return value. The server still starts with `workers=[]`, which is reasonable, but the message says "first checkpoint at step 1000" even when training might be at a different step.

**Recommendation:** Consider surfacing the actual training step from training_state when available.

---

### 4. **Redundant Engine creation** (Cosmetic)

**Location:** `exploration_server.py` lines 642, 702–703

`Engine` is created twice: once at 642 and again at 702/703. The second creation overwrites the first. Not a bug, but wasteful.

---

### 5. **featuresPanelLayerSelect "all" early return** (By design)

**Location:** `exploration_ui.html` fetchFeatures()

When the features panel has "All Layers" selected, `fetchFeatures()` returns early. Features are still received via the stream (one chunk per layer), so behavior is correct. Documented here for clarity.

---

### 6. **format_features_for_ui key mismatch** (Verified OK)

`format_features_for_ui` uses `top_words` (snake_case) while extracted features use `topWords` (camelCase). It is only used for training-state features, not conversation features, so no bug. Conversation features use `topWords` directly.

---

## Architecture Notes

### Worker access pattern

- **Chat:** Uses `acquire_worker()` → processes → `release_worker()`.
- **Status/Features:** Uses `worker_pool.workers[0]` without acquire.

For a single worker, `workers[0]` is always the same worker. Status/features may be read while that worker is busy with chat; in that case, `conversation_features_by_layer` can be from the previous turn or momentarily empty. Acceptable.

### Feature flow (after fix)

1. User sends message → chat streams response.
2. After stream: server extracts features, stores in `worker.conversation_features_by_layer`.
3. Server yields feature chunks for each layer.
4. Client parses chunks, calls `trackFeatureActivation()`, updates UI.

---

## Recommendations

1. **Implement:** Fix benchmark checkpoint path and step formatting (issue #1).
2. **Consider:** Add SSE buffering for robustness (issue #2).
3. **Optional:** Remove redundant Engine creation (issue #4).

---

## Files Reviewed

- `scripts/exploration_server.py` (~4800 lines)
- `nanochat/exploration_ui.html` (~10000+ lines)
- `nanochat/common.py` (get_base_dir)
- Feature extraction flow (extract_features_from_conversation, stream_and_release)

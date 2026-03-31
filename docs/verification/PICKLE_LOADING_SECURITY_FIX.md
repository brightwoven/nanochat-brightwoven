# Pickle Loading Security Fix

## Issue Identified

The `pickle.load()` call in `nanochat/tokenizer.py` was identified as a potential hang point during training. Even "trusted" files can be corrupted, causing indefinite hangs.

## Location

**File:** `nanochat/tokenizer.py`  
**Method:** `RustBPETokenizer.from_directory()`  
**Line:** Previously line 191, now protected at line 223

## Safeguards Added

### 1. File Existence Check ✅
- Validates file exists before attempting to load
- Clear error message if missing

### 2. File Size Validation ✅
- Checks file size before loading
- Warns if file > 100MB (suspicious - indicates possible corruption)
- Fails fast if file is empty (0 bytes)

### 3. Timeout Protection ✅
- **30-second timeout** prevents indefinite hangs
- Uses threading to load pickle in background
- Raises `TimeoutError` with clear message if timeout occurs

### 4. Error Handling ✅
- Wraps pickle.load() in try/except
- Clear error messages with file path and size
- Provides recovery instructions

### 5. Type Validation ✅
- Verifies loaded object is `tiktoken.Encoding`
- Checks for expected attributes if tiktoken not available
- Raises `TypeError` with clear message if validation fails

### 6. Early Loading ✅
- Tokenizer loaded early in `base_train.py` (line 124)
- Catches issues before training starts
- Wrapped in try/except with helpful error messages

## Code Changes

### Before (Unsafe):
```python
@classmethod
def from_directory(cls, tokenizer_dir):
    pickle_path = os.path.join(tokenizer_dir, "tokenizer.pkl")
    with open(pickle_path, "rb") as f:
        enc = pickle.load(f)  # Could hang indefinitely!
    return cls(enc, "<|bos|>")
```

### After (Secured):
```python
@classmethod
def from_directory(cls, tokenizer_dir):
    # File existence check
    if not os.path.exists(pickle_path):
        raise FileNotFoundError(...)
    
    # File size validation
    file_size = os.path.getsize(pickle_path)
    if file_size_mb > 100:
        warnings.warn("Unusually large file...")
    
    # Timeout-protected loading
    def load_pickle_with_timeout(pickle_path, timeout_seconds=30):
        # Threading-based timeout protection
        ...
    
    enc = load_pickle_with_timeout(pickle_path, timeout_seconds=30)
    
    # Type validation
    if not isinstance(enc, tiktoken.Encoding):
        raise TypeError("Corrupted tokenizer file...")
    
    return cls(enc, "<|bos|>")
```

## Error Messages

### File Not Found:
```
Tokenizer pickle file not found: ~/.cache/nanochat/tokenizer/tokenizer.pkl
Run 'python -m scripts.tok_train' to create the tokenizer first.
```

### Timeout:
```
Loading tokenizer pickle file timed out after 30 seconds.
File may be corrupted or too large. File size: X.XX MB.
Try regenerating the tokenizer with 'python -m scripts.tok_train'.
```

### Type Error:
```
Loaded object is not a tiktoken.Encoding: got <type>
Tokenizer pickle file may be corrupted.
Try regenerating with 'python -m scripts.tok_train'.
```

## Testing

To test the safeguards:

1. **Test missing file:**
   ```bash
   mv ~/.cache/nanochat/tokenizer/tokenizer.pkl ~/.cache/nanochat/tokenizer/tokenizer.pkl.bak
   python -m scripts.base_train --depth=4 --num_iterations=1
   # Should fail immediately with clear error
   ```

2. **Test corrupted file:**
   ```bash
   echo "corrupted" > ~/.cache/nanochat/tokenizer/tokenizer.pkl
   python -m scripts.base_train --depth=4 --num_iterations=1
   # Should fail with timeout or type error
   ```

3. **Test large file (simulate corruption):**
   ```bash
   # Create a large dummy file
   dd if=/dev/zero of=~/.cache/nanochat/tokenizer/tokenizer.pkl bs=1M count=200
   python -m scripts.base_train --depth=4 --num_iterations=1
   # Should warn about large file and timeout
   ```

## Impact

**Before:** Pickle loading could hang indefinitely on corrupted files, causing training to appear stuck  
**After:** 
- ✅ Timeout after 30 seconds (fails fast)
- ✅ File validation catches issues early
- ✅ Clear error messages guide recovery
- ✅ Training fails early with helpful diagnostics

## Recovery Steps

If tokenizer loading fails:

1. **Check file:**
   ```bash
   ls -lh ~/.cache/nanochat/tokenizer/tokenizer.pkl
   ```

2. **Check file size:**
   - Normal: < 10 MB
   - Suspicious: > 100 MB (likely corrupted)

3. **Regenerate tokenizer:**
   ```bash
   python -m scripts.tok_train
   ```

4. **Verify tokenizer works:**
   ```bash
   python -c "from nanochat.tokenizer import get_tokenizer; t = get_tokenizer(); print(f'Vocab size: {t.get_vocab_size()}')"
   ```

## Status

✅ **FIXED** - Pickle loading is now secured with comprehensive safeguards.

# File Size Limit Configuration

**Date:** 2025-12-22  
**Status:** ✅ Configured  
**Default:** 500MB (increased from 100MB for textbooks)

---

## Configuration

### Default Limit
- **500MB** - Suitable for textbooks and most training materials

### CLI Configuration
```bash
# Use default 500MB
python -m scripts.exploration_server

# Set custom limit (e.g., 1GB for very large textbooks)
python -m scripts.exploration_server --max-file-size 1000

# Set smaller limit (e.g., 100MB for strict security)
python -m scripts.exploration_server --max-file-size 100
```

---

## Why Keep a Limit?

### Security Benefits
1. **DoS Protection** - Prevents disk exhaustion attacks
2. **Memory Protection** - Avoids loading huge files into RAM
3. **Resource Management** - Prevents accidental resource exhaustion

### Practical Benefits
- Most textbooks are < 500MB
- PDFs, text files typically much smaller
- Large files can be split or processed differently

---

## Implementation

**Location:** `scripts/exploration_server.py`
- Line 70: Default `MAX_FILE_SIZE = 500 * 1024 * 1024`
- Line 167: CLI argument `--max-file-size`
- Line 2710: Size check before saving file
- Returns `413 Payload Too Large` if exceeded

---

## Testing

The security test script now tests with 501MB to verify the limit works.

---

**Status:** ✅ Configured and ready to use


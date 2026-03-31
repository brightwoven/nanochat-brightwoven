# Exploration Server Security Audit

**Date:** 2025-12-22  
**Status:** 🔴 CRITICAL ISSUES FOUND  
**Auditor:** AI Assistant  
**Scope:** Complete code review of `scripts/exploration_server.py`

---

## Executive Summary

**Total Issues Found:** 8  
- 🔴 **Critical:** 3
- 🟡 **High:** 2  
- 🟢 **Medium:** 3

**Overall Security Status:** ⚠️ **NEEDS IMMEDIATE ATTENTION**

---

## 🔴 CRITICAL ISSUES

### 1. Path Traversal Vulnerability in File Upload (Line 2608-2610)

**Location:** `upload_file()` endpoint  
**Severity:** 🔴 CRITICAL  
**Risk:** Arbitrary file write/overwrite

**Issue:**
```python
safe_filename = f"{timestamp}_{file.filename}" if file.filename else f"{timestamp}{file_ext}"
file_path = date_dir / safe_filename
```

**Problem:**
- `file.filename` is user-controlled and not sanitized
- Contains `../` or absolute paths → path traversal
- Can write files outside intended directory
- Example: `filename="../../../etc/passwd"` → writes to system files

**Fix Required:**
```python
# Sanitize filename
import os
from pathlib import Path

def sanitize_filename(filename: str) -> str:
    """Remove path components and dangerous characters."""
    # Remove directory separators
    filename = os.path.basename(filename)
    # Remove any remaining path components
    filename = Path(filename).name
    # Remove dangerous characters
    filename = "".join(c for c in filename if c.isalnum() or c in "._-")
    # Limit length
    return filename[:255]

safe_filename = f"{timestamp}_{sanitize_filename(file.filename)}" if file.filename else f"{timestamp}{file_ext}"
```

---

### 2. Path Traversal in File Serving (Line 2798-2808)

**Location:** `get_uploaded_file()` endpoint  
**Severity:** 🔴 CRITICAL  
**Risk:** Arbitrary file read

**Issue:**
```python
@app.get("/uploads/{date}/{filename}")
async def get_uploaded_file(date: str, filename: str):
    uploads_dir = Path(get_base_dir()) / "uploads" / date
    file_path = uploads_dir / filename
```

**Problem:**
- `date` and `filename` are user-controlled URL parameters
- No validation prevents `../` traversal
- Can read any file on system
- Example: `/uploads/../../etc/passwd/passwd` → reads system files

**Fix Required:**
```python
@app.get("/uploads/{date}/{filename}")
async def get_uploaded_file(date: str, filename: str):
    # Validate date format (YYYY-MM-DD)
    import re
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', date):
        raise HTTPException(status_code=400, detail="Invalid date format")
    
    # Sanitize filename
    filename = sanitize_filename(filename)
    
    uploads_dir = Path(get_base_dir()) / "uploads" / date
    file_path = uploads_dir / filename
    
    # Ensure file is within uploads directory (prevent traversal)
    try:
        file_path.resolve().relative_to(uploads_dir.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Invalid file path")
```

---

### 3. Path Traversal in File Deletion (Line 2847-2857)

**Location:** `delete_uploaded_file()` endpoint  
**Severity:** 🔴 CRITICAL  
**Risk:** Arbitrary file deletion

**Issue:**
```python
@app.delete("/api/files/{date}/{filename}")
async def delete_uploaded_file(date: str, filename: str):
    uploads_dir = Path(get_base_dir()) / "uploads" / date
    file_path = uploads_dir / filename
    file_path.unlink()
```

**Problem:**
- Same path traversal issue as file serving
- Can delete any file on system
- No authentication required

**Fix Required:**
- Same validation as file serving
- Consider adding authentication for deletion

---

## 🟡 HIGH SEVERITY ISSUES

### 4. Command Injection Risk in Subprocess Calls (Multiple Locations)

**Location:** Lines 2001, 2040, 2052, 2100, 2131, 2143, 2952, 2960, 3076, 3725  
**Severity:** 🟡 HIGH  
**Risk:** Remote code execution

**Issue:**
Multiple `subprocess.run()` and `subprocess.Popen()` calls use hardcoded commands, but some use user input indirectly.

**Examples:**
- Line 2040: `subprocess.Popen(["bash", start_script, ...])` - Script path from `os.path.join()` (safe)
- Line 2131: `subprocess.Popen(["bash", stop_script, mode])` - `mode` is from Query param (validated to "force" or "graceful")
- Line 2952: `subprocess.Popen(["python", "-m", "scripts.chat_eval", ...])` - Uses `tasks` from Query

**Line 2952 Issue:**
```python
tasks: str = Query("ARC-Easy|ARC-Challenge|...", description="Tasks to run (pipe-separated)")
# Later:
process = subprocess.Popen(
    ["python", "-m", "scripts.chat_eval", ...],
    ...
)
```

**Problem:**
- `tasks` parameter is user-controlled
- If passed to command line without validation, could inject commands
- Need to verify how `tasks` is used in `chat_eval.py`

**Fix Required:**
- Validate all user input before passing to subprocess
- Use `shlex.quote()` for shell arguments
- Prefer `subprocess.run()` with list arguments (already done, good)
- Validate `tasks` parameter format

---

### 5. Missing Authentication on File Operations

**Location:** File upload, list, delete endpoints  
**Severity:** 🟡 HIGH  
**Risk:** Unauthorized file access/modification

**Issue:**
- `/api/files/upload` - No authentication
- `/api/files/list` - No authentication  
- `/api/files/{date}/{filename}` - No authentication
- `/api/files/{date}/{filename}` DELETE - No authentication

**Problem:**
- Anyone can upload files (DoS via disk space)
- Anyone can list all uploaded files
- Anyone can read/delete files

**Fix Required:**
- Add authentication middleware
- Or restrict to localhost only (if intended for local use)
- Consider rate limiting for uploads

---

## 🟢 MEDIUM SEVERITY ISSUES

### 6. Large File Upload DoS (Line 2595-2660)

**Location:** `upload_file()` endpoint  
**Severity:** 🟢 MEDIUM  
**Risk:** Denial of service via disk exhaustion

**Issue:**
```python
content = await file.read()
f.write(content)
```

**Problem:**
- No file size limit
- Can upload arbitrarily large files
- Can exhaust disk space
- Can cause memory issues

**Fix Required:**
```python
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

content = await file.read()
if len(content) > MAX_FILE_SIZE:
    raise HTTPException(status_code=413, detail=f"File too large. Maximum {MAX_FILE_SIZE} bytes")
```

---

### 7. Error Information Disclosure

**Location:** Multiple endpoints  
**Severity:** 🟢 MEDIUM  
**Risk:** Information leakage

**Issue:**
Many endpoints return full exception messages:
```python
except Exception as e:
    raise HTTPException(status_code=500, detail=f"Failed to ...: {str(e)}")
```

**Problem:**
- Stack traces or internal paths may leak
- Helps attackers understand system structure
- May reveal sensitive information

**Fix Required:**
```python
except Exception as e:
    logger.error(f"Error: {e}", exc_info=True)  # Log full details
    raise HTTPException(status_code=500, detail="Internal server error")  # Generic message
```

---

### 8. Missing Input Validation on Library Material File Paths

**Location:** Line 3408-3437  
**Severity:** 🟢 MEDIUM  
**Risk:** Path traversal in library material file reading

**Issue:**
```python
file_path = material.get("file_path")
file_path_obj = Path(file_path)
with open(file_path_obj, 'r', encoding='utf-8') as f:
    text = f.read()
```

**Problem:**
- `file_path` from library material (user-controlled data)
- No validation prevents reading arbitrary files
- Could read sensitive files

**Fix Required:**
```python
# Validate file_path is within allowed directories
base_dir = get_base_dir()
allowed_dirs = [
    base_dir / "collaborative_journals",
    base_dir / "base_data",
    # Add other allowed directories
]

file_path_obj = Path(file_path).resolve()
if not any(str(file_path_obj).startswith(str(allowed)) for allowed in allowed_dirs):
    raise HTTPException(status_code=403, detail="File path not allowed")
```

---

## ✅ GOOD SECURITY PRACTICES FOUND

1. **Training Queue Authentication** - Properly secured with shared secret
2. **Input Validation on Chat Requests** - Length limits, role validation
3. **Subprocess with List Arguments** - Prevents shell injection (mostly)
4. **CORS Configuration** - Present (though permissive)
5. **Error Logging** - Exceptions logged with `exc_info=True`

---

## Recommendations

### Immediate Actions (Critical)
1. ✅ Fix path traversal in file upload (Issue #1)
2. ✅ Fix path traversal in file serving (Issue #2)
3. ✅ Fix path traversal in file deletion (Issue #3)

### Short-term (High Priority)
4. ✅ Add file size limits for uploads
5. ✅ Add authentication to file operations
6. ✅ Validate library material file paths

### Long-term (Medium Priority)
7. ✅ Improve error messages (less disclosure)
8. ✅ Add rate limiting
9. ✅ Consider binding to localhost only for production

---

## Testing Checklist

- [ ] Test path traversal in file upload
- [ ] Test path traversal in file serving
- [ ] Test path traversal in file deletion
- [ ] Test file size limits
- [ ] Test authentication on file endpoints
- [ ] Test library material file path validation
- [ ] Test subprocess command injection
- [ ] Test error message disclosure

---

**Status:** 🔴 **REQUIRES IMMEDIATE FIXES BEFORE PRODUCTION USE**


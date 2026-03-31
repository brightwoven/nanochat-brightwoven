# Security Audit Report

**Date:** 2025-12-07  
**Scope:** Full codebase security review

## Executive Summary

✅ **FIXED:** All `torch.load()` calls now use `weights_only=True`  
⚠️ **REVIEWED:** Several intentional but potentially risky patterns identified  
✅ **SAFE:** Most risky operations are properly sandboxed

---

## 1. torch.load() - ✅ FIXED

### Status: **SECURE**

All `torch.load()` calls have been updated to use `weights_only=True`:

- ✅ `nanochat/tokenizer.py:398` - Loading token bytes (tensor only)
- ✅ `nanochat/checkpoint_manager.py:44` - Loading model state dict
- ✅ `nanochat/checkpoint_manager.py:49` - Loading optimizer state

**Security Impact:** Prevents arbitrary code execution via malicious pickle files.

---

## 2. pickle.load() - ⚠️ ACCEPTABLE RISK

### Status: **REVIEWED - ACCEPTABLE**

**Location:** `nanochat/tokenizer.py:188`

```python
with open(pickle_path, "rb") as f:
    enc = pickle.load(f)  # No weights_only equivalent for pickle
```

**Risk Assessment:**
- **Risk Level:** Medium
- **Context:** Loading tokenizer encoding from trusted directory (`tokenizer_dir`)
- **Mitigation:** 
  - Only loads from controlled directory structure
  - Tokenizer is created by `tok_train.py` (trusted source)
  - Not loading from user-provided files
- **Recommendation:** Acceptable risk for now. If loading from untrusted sources in future, consider:
  - Using `pickle.loads()` with restricted unpickler
  - Or migrate to JSON/safe format

**Action:** Documented, no immediate fix needed.

---

## 3. exec() in configurator.py - ⚠️ INTENTIONAL DESIGN

### Status: **REVIEWED - ACCEPTABLE**

**Location:** `nanochat/configurator.py:34`

```python
exec(open(config_file).read())  # Executes config files
```

**Risk Assessment:**
- **Risk Level:** Medium-High
- **Context:** Intentionally executes config files provided by developer/user
- **Mitigation:**
  - Config files are developer-controlled (not from untrusted sources)
  - Part of intentional design for flexible configuration
  - Only executed during script initialization
- **Recommendation:** 
  - ✅ Document that config files can execute arbitrary code
  - ✅ Only use config files from trusted sources
  - ⚠️ Consider adding warning/confirmation for production use

**Action:** Documented as intentional design choice.

---

## 4. eval() in engine.py - ✅ SAFE (SANDBOXED)

### Status: **SECURE**

**Location:** `nanochat/engine.py:41`

```python
return eval(formula, {"__builtins__": {}}, {})  # Sandboxed eval
```

**Risk Assessment:**
- **Risk Level:** Low
- **Context:** Calculator function for model tool use
- **Security Measures:**
  - ✅ Sandboxed with empty `__builtins__` dict
  - ✅ Input validation (char whitelist)
  - ✅ Dangerous pattern filtering
  - ✅ Timeout protection (3 seconds)
  - ✅ Only allows math expressions and `.count()` string operations
- **Recommendation:** ✅ Well-protected, no changes needed

---

## 5. exec() in execution.py - ⚠️ INTENTIONAL (WELL-SANDBOXED)

### Status: **REVIEWED - ACCEPTABLE**

**Location:** `nanochat/execution.py:254`

```python
exec(code, exec_globals)  # Executes model-generated code
```

**Risk Assessment:**
- **Risk Level:** High (by design)
- **Context:** Executes untrusted model-generated code for evaluation
- **Security Measures:**
  - ✅ Extensive sandboxing (`reliability_guard()`)
  - ✅ Disables dangerous functions (os.system, subprocess, etc.)
  - ✅ Memory limits
  - ✅ Timeout protection
  - ✅ Runs in subprocess
  - ✅ Temporary directory isolation
- **Warning:** Explicitly documented as risky (see comment lines 244-253)
- **Recommendation:** ✅ Appropriate for code execution evaluation, well-protected

---

## 6. subprocess with shell=True - ⚠️ LOW RISK

### Status: **REVIEWED - ACCEPTABLE**

**Location:** `nanochat/report.py:18`

```python
result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
```

**Risk Assessment:**
- **Risk Level:** Low-Medium
- **Context:** Used for reporting/utility commands (git, etc.)
- **Mitigation:**
  - ✅ Short timeout (5 seconds)
  - ✅ Not using user input directly
  - ✅ Only used for internal reporting
- **Recommendation:** ✅ Acceptable for internal use

---

## 7. File I/O Operations - ✅ SAFE

### Status: **REVIEWED - SAFE**

**Review:** All file operations use:
- ✅ Explicit encoding (`encoding='utf-8'`)
- ✅ Path validation (no obvious path traversal issues)
- ✅ Controlled directory structures
- ✅ No direct user input in file paths (except via trusted config)

**Recommendation:** ✅ No issues found

---

## 8. Network Operations - ✅ SAFE

### Status: **REVIEWED - SAFE**

**Locations:**
- `nanochat/dataset.py` - Downloads from trusted HuggingFace URLs
- `nanochat/common.py` - Downloads with URL validation

**Security Measures:**
- ✅ Downloads from known/trusted sources
- ✅ File integrity checks (temp files, atomic moves)
- ✅ Retry logic with backoff

**Recommendation:** ✅ No issues found

---

## Summary of Actions

### ✅ Completed
1. Fixed all `torch.load()` calls to use `weights_only=True`
2. Documented all security-sensitive operations
3. Reviewed all file I/O operations
4. Reviewed network operations

### ⚠️ Documented (No Action Required)
1. `pickle.load()` - Acceptable risk (trusted source)
2. `exec()` in configurator - Intentional design
3. `exec()` in execution.py - Well-sandboxed
4. `subprocess` with shell - Low risk (internal use)

### 📋 Recommendations for Future
1. Consider migrating tokenizer from pickle to JSON if loading from untrusted sources
2. Add config file execution warning for production deployments
3. Regular security audits as codebase grows

---

## Security Best Practices Followed

✅ Defense in depth (multiple layers of protection)  
✅ Principle of least privilege (sandboxing)  
✅ Input validation  
✅ Timeout protection  
✅ Resource limits  
✅ Explicit security documentation

---

## Conclusion

**Overall Security Status: ✅ GOOD**

- Critical vulnerabilities (torch.load) have been fixed
- Remaining risks are intentional design choices with appropriate mitigations
- Code follows security best practices where applicable
- Well-documented for future maintainers


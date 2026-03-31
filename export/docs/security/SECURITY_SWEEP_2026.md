# Security Sweep - Full Audit

**Date:** 2026-01-26  
**Scope:** nanoChat-Brightwoven project (exploration server, UI, training, dependencies)  
**Status:** 📋 Audit Complete

---

## Executive Summary

| Category | Status | Count |
|----------|--------|-------|
| 🔴 Critical | Open | 2 |
| 🟡 High | Open | 3 |
| 🟢 Medium | Open | 4 |
| ✅ Previously Fixed | - | 8 |

**Overall:** Several issues remain. Below are findings from this sweep; prior fixes from 2025-12-22 are documented in `SECURITY_FIXES_FINAL.md`.

---

## 🔴 Critical Issues (FIXED)

### 1. Arbitrary File Read via Server Log Path ✅

**Location:** `scripts/exploration_server.py` lines 2442-2462  
**Endpoint:** `/exploration/server/logs` WebSocket

**Issue:** `EXPLORATION_SERVER_LOG_PATH` is read from `os.environ.get("EXPLORATION_SERVER_LOG", "/tmp/exploration_server.log")` with no validation. If an attacker can set environment variables (e.g. via process injection or misconfigured deployment), they could set it to `/etc/passwd` or other sensitive paths.

**Risk:** Arbitrary file read, information disclosure.

**Fix Applied:** Added `_get_safe_server_log_path()` that validates the resolved path is under `/tmp` or project `.cache-nanochat`.

---

### 2. Path Traversal in Benchmark Results ✅

**Location:** `scripts/exploration_server.py` lines 3561-3577  
**Endpoint:** `GET /benchmarks/results/{benchmark_id}`

**Issue:** `benchmark_id` is used directly in path construction:
```python
results_dir = project_dir / "benchmark_results" / benchmark_id
```
No validation. `benchmark_id="../../../etc/passwd"` could allow reading arbitrary files when `output.log` is constructed.

**Risk:** Arbitrary file read.

**Recommendation:** Validate `benchmark_id` with a whitelist (alphanumeric, hyphens, underscores only); ensure resolved path stays under `benchmark_results/`.

---

## 🟡 High Issues

### 3. CORS Allow-All Origins

**Location:** `scripts/exploration_server.py` lines 1059-1062

**Issue:** `allow_origins=["*"]` permits any origin to make credentialed requests.

**Risk:** If the server is exposed (e.g. on a network), any website can call the API from the user's browser, potentially exfiltrating data or triggering actions.

**Fix Applied:** Added `--cors-origins` CLI arg (default `*`). Use `--cors-origins "http://localhost:8001,http://127.0.0.1:8001"` for restricted.

---

### 4. XSS via Unescaped Error Messages in UI ✅

**Location:** `nanochat/exploration_ui.html` multiple locations

**Examples:**
- Line 4062: `hardwareContent.innerHTML = \`...${error.message}\`;`
- Line 4178-4180: `systemPromptContent.innerHTML = \`...${error.message}\`;`
- Line 4226: `lossContent.innerHTML = \`...${error.message}\`;`
- Line 4753: `assistantContent.innerHTML = \`<div class="error-message">Error: ${error.message}</div>\`;`
- Line 2947: `addMessage('console', \`...${error.message}\`...` - addMessage uses textContent, but error comes from API

**Issue:** When API error responses include user-controlled or reflected content (e.g. in validation messages), `error.message` can contain HTML/script. Inserting it into `innerHTML` without escaping enables XSS.

**Risk:** Stored/reflected XSS if an attacker can influence error messages (e.g. via malicious filename, malformed request).

**Recommendation:** Use `escapeHtml(error.message)` before inserting into innerHTML. One location already does this correctly (line 10013).

---

### 5. No Rate Limiting

**Location:** All endpoints in `exploration_server.py`

**Issue:** No rate limiting on chat, file upload, or other endpoints.

**Risk:** DoS via request flooding; resource exhaustion; abuse of compute (e.g. spinning up benchmarks).

**Fix Applied:** Added `RateLimitMiddleware` (120 req/min per IP). Disable with `--no-rate-limit`. Exempts `/`, `/health`, `/logo.svg`.

---

## 🟢 Medium Issues (FIXED)

### 6. File Endpoints Without Authentication

**Location:** `/api/files/*`, `/uploads/*`, file listing, delete

**Issue:** File upload, list, serve, and delete have no authentication. Documented as "localhost use only" but server binds to `0.0.0.0` by default.

**Risk:** On a shared network, anyone can upload, read, or delete files.

**Recommendation:** Add optional auth or restrict to localhost when not explicitly needed for remote access.

---

### 7. WebSocket Endpoints Without Authentication

**Location:** `/exploration/server/logs`, `/exploration/training/logs`

**Issue:** WebSocket streams are unauthenticated. Server logs can contain sensitive info (paths, errors, training state).

**Risk:** Information disclosure if server is reachable from untrusted clients.

**Recommendation:** Consider requiring training secret or session auth for sensitive streams.

---

### 8. Error Information Disclosure ✅

**Location:** Multiple endpoints

**Issue:** Some endpoints return full exception details: `detail=f"Failed to ...: {str(e)}"`. Stack traces or paths may leak in development.

**Risk:** Helps attackers understand the system; may reveal internal paths or logic.

**Fix Applied:** Replaced all `detail=f"...{str(e)}"` with generic messages. Full details logged server-side with `logger.error(..., exc_info=True)`.

---

### 9. Server Binds to 0.0.0.0 by Default

**Location:** `--host` default is `0.0.0.0`

**Issue:** Server is reachable from all interfaces by default.

**Risk:** Accidental exposure on multi-user or shared networks.

**Recommendation:** Document clearly. Provide `--host 127.0.0.1` for localhost-only use.

---

## ✅ Previously Fixed (2025-12-22)

1. **Path traversal in file upload** – `sanitize_filename()`  
2. **Path traversal in file serving** – date validation, sanitization, `relative_to` check  
3. **Path traversal in file deletion** – same protections  
4. **File size limit** – configurable (default 500MB)  
5. **Library material path validation** – allowed directories check  
6. **Benchmark task name validation** – alphanumeric, hyphens, underscores  
7. **Mode parameter validation** – stop_training  
8. **Chat request validation** – length, roles, temperature, top_k, max_tokens  

---

## ✅ Good Security Practices

- **Training auth** – Shared secret with constant-time comparison  
- **Chat content** – Uses `textContent` for user/assistant messages (no XSS)  
- **Subprocess** – Uses list args (no shell) for benchmarks, training  
- **Filename sanitization** – `sanitize_filename()` for uploads  
- **Path resolution** – `relative_to()` for uploads  
- **Calculator** – Restricted eval in engine; dangerous patterns blocked  

---

## Recommendations Summary

### Immediate (Critical)
1. Validate `EXPLORATION_SERVER_LOG` path or restrict to allowed dirs  
2. Validate `benchmark_id` and ensure path stays under `benchmark_results/`  

### Short-term (High)
3. Restrict CORS origins for production  
4. Escape all `error.message` (and similar) before innerHTML  
5. Add rate limiting for chat and heavy endpoints  

### Longer-term (Medium)
6. Add authentication for file operations when used beyond localhost  
7. Authenticate WebSocket streams for sensitive data  
8. Differentiate error handling for development vs production  
9. Document host binding and network exposure  

---

## Abuse Detection Logging

Security-relevant events are logged with searchable prefixes for monitoring and incident response:

| Prefix | When | Example |
|--------|------|---------|
| `SECURITY_ACCESS` | Every request | `SECURITY_ACCESS ip=X method=Y path=Z origin=W status=N` |
| `SECURITY_RATE_LIMIT` | Rate limit hit (429) | `SECURITY_RATE_LIMIT ip=X path=Y - too many requests (429)` |
| `SECURITY_SERVER_LOG_ACCESS` | Server log WebSocket used | `SECURITY_SERVER_LOG_ACCESS ip=X path=Y` |
| `SECURITY_VALIDATION` | Invalid date, invalid benchmark ID | `SECURITY_VALIDATION ...` |
| `SECURITY_PATH_TRAVERSAL` | Path escape / traversal attempt | `SECURITY_PATH_TRAVERSAL ip=X path=Y` or `material_id=X file_path=Y reason=outside_allowed_dirs` |

**Log search examples:**
```bash
grep SECURITY_ACCESS /tmp/exploration_server.log      # All requests
grep SECURITY_RATE_LIMIT /tmp/exploration_server.log  # Rate limit hits
grep SECURITY_PATH_TRAVERSAL /tmp/exploration_server.log  # Path traversal attempts
grep SECURITY_SERVER_LOG_ACCESS /tmp/exploration_server.log  # Server log stream access
```

**Exploration UI (Server Logs tab):**  
A toggle beside the server logs lets you switch between **Full** (all log output) and **Security** (only `SECURITY_*` lines). Use **Save** to download the current view as a `.log` file for audit or sharing.

---

## Testing Checklist

- [ ] Test server log path with malicious env var  
- [ ] Test benchmark_id path traversal  
- [ ] Test XSS via error message reflection  
- [ ] Verify CORS behavior from different origins  
- [ ] Test rate limit bypass  
- [ ] Verify file endpoints with path traversal  
- [ ] Run `scripts/test_security_fixes.py`  

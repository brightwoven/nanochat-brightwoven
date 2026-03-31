# Log Streaming Security Considerations

**Date:** 2025-12-19  
**Question:** Is it secure to stream training logs through the exploration server?

---

## Security Concerns

### 1. File Access

**Current State:**
- Training logs written to `/tmp/base_training.log`
- File permissions: Usually `644` (readable by owner/group)
- Location: `/tmp` (temporary directory)

**Risks:**
- ✅ **Low risk** - File is local, not network-accessible
- ✅ **Low risk** - Only readable by user/group (not world-readable by default)
- ⚠️ **Medium risk** - If file permissions are too open, other users could read

**Mitigations:**
- Set file permissions explicitly: `chmod 600 /tmp/base_training.log`
- Or: Use user-specific temp directory: `/tmp/nanochat_${USER}_training.log`
- Or: Use project-specific directory: `~/.cache/nanochat/logs/`

---

### 2. WebSocket/SSE Connection

**Current State:**
- Exploration server runs on `localhost:8001` by default
- No authentication required
- CORS enabled (allows cross-origin requests)

**Risks:**
- ⚠️ **Medium risk** - Anyone on localhost can connect
- ⚠️ **High risk** - If exposed to network, anyone can access
- ⚠️ **Medium risk** - No rate limiting on WebSocket connections

**Mitigations:**

**Option A: Localhost Only (Recommended for Development)**
```python
# Only allow localhost connections
@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket):
    # Check if connection is from localhost
    if websocket.client.host not in ['127.0.0.1', 'localhost', '::1']:
        await websocket.close(code=1008, reason="Only localhost allowed")
        return
    # ... rest of code
```

**Option B: Simple Token Authentication**
```python
# Require token in query string
@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket, token: str = None):
    expected_token = os.environ.get('EXPLORATION_TOKEN', 'dev-token-123')
    if token != expected_token:
        await websocket.close(code=1008, reason="Invalid token")
        return
    # ... rest of code
```

**Option C: HTTP Basic Auth**
```python
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()

@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket, credentials: HTTPBasicCredentials = None):
    # Verify credentials
    if not verify_credentials(credentials):
        await websocket.close(code=1008, reason="Authentication required")
        return
    # ... rest of code
```

---

### 3. Information Leakage

**What's in training logs:**
- Training step numbers
- Loss values
- Learning rates
- Model configuration
- Understanding insights
- Potentially: Training data snippets (if verbose logging)
- Potentially: Model weights info

**Risks:**
- ⚠️ **Low-Medium risk** - Most info is not sensitive
- ⚠️ **Medium risk** - Configuration details could be useful to attackers
- ⚠️ **High risk** - If training data snippets leak (unlikely but possible)

**Mitigations:**
- Filter sensitive information before streaming
- Don't log training data samples
- Sanitize logs (remove paths, tokens, etc.)
- Option to disable streaming for sensitive training runs

---

### 4. Process Control Security

**Starting/Stopping Training:**
- ⚠️ **High risk** - Anyone who can access endpoint can start/stop training
- ⚠️ **High risk** - Could start resource-intensive training
- ⚠️ **High risk** - Could stop important training runs

**Mitigations:**
- **Require authentication** for control endpoints
- **Rate limiting** - Prevent rapid start/stop
- **Confirmation dialogs** - Require explicit confirmation
- **Read-only mode** - Separate endpoints for viewing vs controlling

---

## Recommended Security Model

### For Development (Current Use Case)

**Security Level: Basic**

**Recommendations:**
1. ✅ **Localhost only** - Don't expose to network
2. ✅ **File permissions** - Set log file to `600` (owner read/write only)
3. ✅ **Read-only streaming** - Allow log viewing, but require explicit action to start/stop training
4. ✅ **Simple token** - Optional token for WebSocket (environment variable)

**Implementation:**
```python
# Check localhost only
if websocket.client.host not in ['127.0.0.1', 'localhost', '::1']:
    await websocket.close(code=1008, reason="Localhost only")
    return

# Optional token check
token = websocket.query_params.get('token')
expected_token = os.environ.get('EXPLORATION_TOKEN')
if expected_token and token != expected_token:
    await websocket.close(code=1008, reason="Invalid token")
    return
```

### For Production (Future)

**Security Level: Enhanced**

**Recommendations:**
1. ✅ **Authentication required** - HTTP Basic Auth or token-based
2. ✅ **HTTPS/WSS** - Encrypted connections
3. ✅ **Rate limiting** - Prevent abuse
4. ✅ **Access logging** - Log who accessed what
5. ✅ **Read-only by default** - Separate permissions for viewing vs controlling

---

## Current Exploration Server Security

**What exists now:**
- ✅ CORS enabled (allows cross-origin)
- ✅ Runs on localhost by default
- ✅ No authentication (assumes localhost = trusted)
- ⚠️ No rate limiting
- ⚠️ No access control

**Is this secure?**
- ✅ **For localhost use:** Yes, acceptable
- ⚠️ **For network access:** No, needs authentication
- ⚠️ **For production:** Needs enhancement

---

## Log Streaming Security Assessment

### Risk Level: **LOW-MEDIUM** (for localhost use)

**Why it's relatively safe:**
1. ✅ Logs are local files (not network-accessible)
2. ✅ Server runs on localhost (not exposed to network)
3. ✅ Only you can access (assuming single-user system)
4. ✅ Logs don't contain highly sensitive data

**Why there's some risk:**
1. ⚠️ If server is exposed to network, anyone can connect
2. ⚠️ If file permissions are wrong, other users could read
3. ⚠️ No authentication means anyone on localhost can access
4. ⚠️ Process control endpoints are dangerous without auth

---

## Recommendations

### Immediate (For Your Use Case)

**Security Level: Basic + Localhost Check**

1. ✅ **Add localhost check** to WebSocket endpoint
2. ✅ **Set log file permissions** explicitly (`chmod 600`)
3. ✅ **Read-only streaming** - Don't add start/stop endpoints yet
4. ✅ **Optional token** - Can add simple token check if desired

**Code:**
```python
@app.websocket("/training/logs")
async def training_logs_stream(websocket: WebSocket):
    await websocket.accept()
    
    # Security: Only allow localhost
    if websocket.client.host not in ['127.0.0.1', 'localhost', '::1']:
        await websocket.close(code=1008, reason="Only localhost allowed")
        return
    
    # Optional: Token check
    token = websocket.query_params.get('token')
    expected_token = os.environ.get('EXPLORATION_TOKEN')
    if expected_token and token != expected_token:
        await websocket.close(code=1008, reason="Invalid token")
        return
    
    # ... rest of streaming code
```

### Future (If Exposing to Network)

**Security Level: Enhanced**

1. ✅ **Require authentication** (HTTP Basic Auth or token)
2. ✅ **Use HTTPS/WSS** (encrypted connections)
3. ✅ **Rate limiting** (prevent abuse)
4. ✅ **Access logging** (audit trail)
5. ✅ **Separate read/write permissions**

---

## File Permissions Best Practice

**Set log file permissions explicitly:**

```python
# In base_train.py, when creating log file
log_path = '/tmp/base_training.log'
# Create file with restricted permissions
os.open(log_path, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600)
```

**Or use user-specific directory:**
```python
import getpass
user = getpass.getuser()
log_dir = Path(f'/tmp/nanochat_{user}')
log_dir.mkdir(exist_ok=True, mode=0o700)  # User-only directory
log_path = log_dir / 'training.log'
```

---

## Conclusion

**For your use case (localhost, single-user):**

✅ **Log streaming is relatively secure** if:
- Server only listens on localhost (default)
- Log file has proper permissions (`600`)
- No network exposure

⚠️ **Add these safeguards:**
- Localhost check in WebSocket handler
- Explicit file permissions
- Read-only streaming (no process control yet)

**Risk level:** **LOW-MEDIUM** - Acceptable for development/local use

**If exposing to network later:**
- Add authentication
- Use HTTPS/WSS
- Add rate limiting
- Implement access control

---

## Next Steps

1. ✅ **Start with basic security** (localhost check + file permissions)
2. ✅ **Implement read-only log streaming** (no process control)
3. ✅ **Test thoroughly** (verify security works)
4. ✅ **Add process control later** (with authentication)

**Recommendation:** Start with read-only log streaming + localhost check. This gives you the functionality with minimal security risk.

Want me to implement it with these security measures?

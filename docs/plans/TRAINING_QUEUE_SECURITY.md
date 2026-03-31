# Training Queue Security

**Date:** 2025-12-22  
**Status:** ✅ Implemented  
**Goal:** Secure training queue endpoints with authentication

---

## Security Implementation

### Authentication Method

**Shared Secret Authentication:**
- Secret stored in: `{base_dir}/collaborative_journals/shared/.training_secret`
- File permissions: `600` (owner read/write only)
- Auto-generated on first use (43-character URL-safe token)
- Both server and training script read same secret

### Protected Endpoints

All training queue endpoints require authentication:

1. **`GET /exploration/training/queue/status`** - Queue status
2. **`GET /exploration/training/queue/get-next`** - Get next conversation
3. **`GET /exploration/training/queue/get`** - Queue info
4. **`POST /exploration/training/queue/mark-processed`** - Mark processed

### Authentication Methods

Clients can authenticate using either:

1. **Bearer Token** (HTTP Authorization header):
   ```
   Authorization: Bearer <secret>
   ```

2. **Custom Header**:
   ```
   X-Training-Secret: <secret>
   ```

### Security Features

✅ **Constant-time comparison** - Prevents timing attacks  
✅ **Secure file permissions** - Secret file is `600` (owner only)  
✅ **Auto-generated secrets** - Cryptographically secure random tokens  
✅ **401 Unauthorized** - Clear error messages for failed auth  

---

## Usage

### Training Script Authentication

```python
from nanochat.training_auth import get_or_create_training_secret
import requests

# Get secret (reads from same file as server)
secret = get_or_create_training_secret()

# Use in requests
headers = {
    "X-Training-Secret": secret
    # OR: "Authorization": f"Bearer {secret}"
}

response = requests.get(
    "http://localhost:8001/exploration/training/queue/get-next",
    headers=headers
)
```

### Manual Testing

```bash
# Get secret
SECRET=$(cat ~/.nanochat/collaborative_journals/shared/.training_secret)

# Test endpoint
curl -H "X-Training-Secret: $SECRET" \
  http://localhost:8001/exploration/training/queue/status

# Without secret (should fail)
curl http://localhost:8001/exploration/training/queue/status
# Returns: 401 Unauthorized
```

---

## Security Considerations

### ✅ What's Protected

- **Training queue access** - Only authenticated clients can read
- **Conversation data** - Sensitive training data protected
- **Queue manipulation** - Only authorized training script can mark processed

### ⚠️ Current Limitations

1. **Localhost-only recommended** - Server should bind to `127.0.0.1` for production
2. **HTTP (not HTTPS)** - For localhost use only
3. **No rate limiting** - Could add if needed
4. **No IP whitelist** - Relies on secret authentication

### 🔒 Best Practices

1. **Bind to localhost** - Use `--host 127.0.0.1` for local-only access
2. **Protect secret file** - Already set to `600` permissions
3. **Don't commit secret** - File is in `.gitignore` (should be)
4. **Rotate if compromised** - Delete secret file to regenerate

---

## Implementation Details

### Files

1. **`nanochat/training_auth.py`** - Authentication utilities
   - `get_or_create_training_secret()` - Get/create secret
   - `verify_training_secret()` - Verify provided secret

2. **`scripts/exploration_server.py`** - Server endpoints
   - `verify_training_auth()` - FastAPI dependency for auth
   - All training endpoints use `Depends(verify_training_auth)`

### Secret Storage

- **Location:** `{base_dir}/collaborative_journals/shared/.training_secret`
- **Format:** 43-character URL-safe base64 string
- **Permissions:** `600` (rw-------)
- **Generation:** `secrets.token_urlsafe(32)`

---

## Testing

### Test Authentication

```python
# Test secret generation
from nanochat.training_auth import get_or_create_training_secret, verify_training_secret

secret = get_or_create_training_secret()
assert verify_training_secret(secret) == True
assert verify_training_secret("wrong") == False
assert verify_training_secret(None) == False
```

### Test Endpoints

1. **Without auth** - Should return 401
2. **With wrong secret** - Should return 401
3. **With correct secret** - Should return data

---

**Status:** ✅ Security implemented and ready for testing


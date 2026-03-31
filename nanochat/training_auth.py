"""
Training authentication utilities.

Provides shared secret authentication for training queue endpoints.
Both the exploration server and training script use the same secret.
"""

import os
import secrets
from pathlib import Path
from typing import Optional
from nanochat.common import get_base_dir


def get_training_secret_path() -> Path:
    """Get path to training secret file."""
    base_dir = Path(get_base_dir())
    shared_dir = base_dir / "collaborative_journals" / "shared"
    shared_dir.mkdir(parents=True, exist_ok=True)
    return shared_dir / ".training_secret"


def generate_training_secret() -> str:
    """Generate a new training secret."""
    return secrets.token_urlsafe(32)  # 32 bytes = 43 chars base64


def get_or_create_training_secret() -> str:
    """
    Get existing training secret or create a new one.
    
    Returns:
        The training secret (43-character URL-safe string)
    """
    secret_path = get_training_secret_path()
    
    # If secret exists, read it
    if secret_path.exists():
        try:
            secret = secret_path.read_text().strip()
            if len(secret) >= 32:  # Validate it's reasonable
                return secret
        except Exception:
            pass  # If read fails, generate new one
    
    # Generate new secret
    secret = generate_training_secret()
    try:
        # Write with restricted permissions (owner read/write only)
        secret_path.write_text(secret)
        secret_path.chmod(0o600)  # rw------- (owner only)
    except Exception as e:
        raise RuntimeError(f"Failed to create training secret file: {e}")
    
    return secret


def verify_training_secret(provided_secret: Optional[str]) -> bool:
    """
    Verify that the provided secret matches the stored secret.
    
    Args:
        provided_secret: Secret provided by client
        
    Returns:
        True if secret is valid, False otherwise
    """
    if not provided_secret:
        return False
    
    try:
        expected_secret = get_or_create_training_secret()
        # Use constant-time comparison to prevent timing attacks
        return secrets.compare_digest(provided_secret, expected_secret)
    except Exception:
        return False


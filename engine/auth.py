"""
Authentication module for HxH Coding Trials.
Handles user registration, login, session management with bcrypt + JWT.
"""
import hashlib
import json
import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import bcrypt
import jwt

from .db import delete, fetchall_dict, fetchone_dict, get_connection, insert, update


# JWT Configuration
# In production, HXH_JWT_SECRET MUST be set. In dev, generate and persist a random secret.
def _get_jwt_secret() -> str:
    """Get JWT secret, generating and persisting one for dev if not set."""
    env_secret = os.environ.get("HXH_JWT_SECRET")
    if env_secret:
        if len(env_secret) < 32:
            import warnings
            warnings.warn(
                f"HXH_JWT_SECRET is {len(env_secret)} bytes; minimum 32 bytes recommended for HS256 (RFC 7518)",
                RuntimeWarning
            )
        return env_secret

    # Dev mode: generate and persist a random secret
    secret_file = Path.home() / ".hxh_coding_trials" / "jwt_secret"
    if secret_file.exists():
        return secret_file.read_text().strip()

    # Generate new secure secret
    secret = secrets.token_urlsafe(32)  # 32 bytes = 256 bits
    secret_file.parent.mkdir(parents=True, exist_ok=True)
    secret_file.write_text(secret)
    import warnings
    warnings.warn(
        f"Generated dev JWT secret at {secret_file}. Set HXH_JWT_SECRET in production!",
        RuntimeWarning
    )
    return secret

JWT_SECRET = _get_jwt_secret()
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_DAYS = 30
SESSION_DIR = Path.home() / ".hxh_coding_trials"
SESSION_FILE = SESSION_DIR / "session.json"

# Ensure session dir exists
SESSION_DIR.mkdir(parents=True, exist_ok=True)


def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_session_token(user_id: int) -> str:
    """Create JWT session token."""
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user_id,
        "iat": now,
        "exp": now + timedelta(days=JWT_EXPIRY_DAYS),
        "jti": secrets.token_urlsafe(16),  # unique token ID for revocation
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def decode_session_token(token: str) -> dict | None:
    """Decode and validate JWT session token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def hash_token(token: str) -> str:
    """Hash token for storage (don't store raw tokens)."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def save_session_token(user_id: int, token: str) -> None:
    """Save hashed session token to database."""
    token_hash = hash_token(token)
    expires_at = datetime.now(timezone.utc) + timedelta(days=JWT_EXPIRY_DAYS)

    insert(
        "INSERT INTO sessions (user_id, token_hash, expires_at) VALUES (?, ?, ?)",
        (user_id, token_hash, expires_at.isoformat())
    )


def validate_session_token(token: str) -> int | None:
    """Validate session token and return user_id if valid."""
    payload = decode_session_token(token)
    if not payload:
        return None

    user_id = payload.get("user_id")
    if not user_id:
        return None

    token_hash = hash_token(token)
    row = fetchone_dict(
        "SELECT user_id FROM sessions WHERE token_hash = ? AND expires_at > ?",
        (token_hash, datetime.now(timezone.utc).isoformat())
    )
    if row:
        user_id_val: int = row["user_id"]
        return user_id_val
    return None


def revoke_session_token(token: str) -> bool:
    """Revoke a session token."""
    token_hash = hash_token(token)
    return delete("DELETE FROM sessions WHERE token_hash = ?", (token_hash,)) > 0


def revoke_all_user_sessions(user_id: int) -> int:
    """Revoke all sessions for a user."""
    return delete("DELETE FROM sessions WHERE user_id = ?", (user_id,))


def load_cli_session() -> str | None:
    """Load session token from CLI session file."""
    if SESSION_FILE.exists():
        try:
            data: dict[str, Any] = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
            return data.get("token")
        except (json.JSONDecodeError, OSError):
            return None
    return None


def save_cli_session(token: str) -> None:
    """Save session token to CLI session file."""
    SESSION_FILE.write_text(json.dumps({"token": token}), encoding="utf-8")


def clear_cli_session() -> None:
    """Clear CLI session file."""
    if SESSION_FILE.exists():
        SESSION_FILE.unlink()


def get_current_user_id() -> int | None:
    """Get current user ID from CLI session."""
    token = load_cli_session()
    if token:
        return validate_session_token(token)
    return None


def register_user(username: str, password: str) -> dict:
    """Register a new user."""
    # Validate username
    if not username or len(username) < 3:
        return {"ok": False, "error": "Username must be at least 3 characters"}
    if len(username) > 50:
        return {"ok": False, "error": "Username too long (max 50 characters)"}
    if not username.replace("_", "").replace("-", "").isalnum():
        return {"ok": False, "error": "Username can only contain letters, numbers, _, -"}

    # Validate password
    if not password or len(password) < 6:
        return {"ok": False, "error": "Password must be at least 6 characters"}

    # Check if user exists
    existing = fetchone_dict("SELECT id FROM users WHERE username = ?", (username,))
    if existing:
        return {"ok": False, "error": "Username already exists"}

    # Create user
    password_hash = hash_password(password)
    user_id = insert(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    )

    # Create session
    token = create_session_token(user_id)
    save_session_token(user_id, token)
    save_cli_session(token)

    return {
        "ok": True,
        "user_id": user_id,
        "username": username,
        "token": token,
        "message": f"Welcome, {username}! You are now registered and logged in."
    }


def login_user(username: str, password: str) -> dict:
    """Login a user."""
    user = fetchone_dict("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
    if not user:
        return {"ok": False, "error": "Invalid username or password"}

    if not verify_password(password, user["password_hash"]):
        return {"ok": False, "error": "Invalid username or password"}

    # Create new session
    token = create_session_token(user["id"])
    save_session_token(user["id"], token)
    save_cli_session(token)

    return {
        "ok": True,
        "user_id": user["id"],
        "username": user["username"],
        "token": token,
        "message": f"Welcome back, {username}!"
    }


def logout_user() -> dict:
    """Logout current user."""
    token = load_cli_session()
    if token:
        revoke_session_token(token)
    clear_cli_session()
    return {"ok": True, "message": "Logged out successfully"}


def get_user_profile(user_id: int) -> dict | None:
    """Get user profile info."""
    user = fetchone_dict(
        "SELECT id, username, xp, rank, daily_streak, last_active_date, created_at FROM users WHERE id = ?",
        (user_id,)
    )
    return user


def update_user_xp(user_id: int, xp_delta: int) -> int:
    """Update user XP and return new total."""
    conn = get_connection()
    conn.execute("UPDATE users SET xp = xp + ? WHERE id = ?", (xp_delta, user_id))
    conn.commit()
    row = fetchone_dict("SELECT xp FROM users WHERE id = ?", (user_id,))
    return row["xp"] if row else 0


def update_user_rank(user_id: int, rank: str) -> bool:
    """Update user rank."""
    return update("UPDATE users SET rank = ? WHERE id = ?", (rank, user_id)) > 0


def update_user_streak(user_id: int, streak: int, last_active: str) -> bool:
    """Update user streak."""
    return update(
        "UPDATE users SET daily_streak = ?, last_active_date = ? WHERE id = ?",
        (streak, last_active, user_id)
    ) > 0


def list_users() -> list[dict]:
    """List all users (admin)."""
    return fetchall_dict("SELECT id, username, xp, rank, created_at FROM users ORDER BY xp DESC")
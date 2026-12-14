import hashlib
import hmac
import os
import secrets
import threading
import time

import jwt

from .errors import ApiError

JWT_ALGO = "HS256"
TOKEN_TTL_SECONDS = 8 * 3600

_DEV_SECRET = "dev-only-secret-ganti-lewat-env-JWT_SECRET"


def jwt_secret() -> str:
    return os.environ.get("JWT_SECRET", _DEV_SECRET)


# ---------- password ----------
_N, _R, _P = 2 ** 14, 8, 1


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P, dklen=32)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, n, r, p, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex),
                                n=int(n), r=int(r), p=int(p), dklen=32)
        return hmac.compare_digest(digest, bytes.fromhex(digest_hex))
    except (ValueError, TypeError):
        return False


# Hash palsu: dipakai agar login email tidak dikenal memakan waktu sama dengan
# email dikenal (mengurangi user enumeration lewat timing).
DUMMY_HASH = hash_password("dummy-password-untuk-timing")


# ---------- token ----------
def create_token(user_id: int, role: str) -> str:
    payload = {"sub": str(user_id), "role": role, "exp": int(time.time()) + TOKEN_TTL_SECONDS}
    return jwt.encode(payload, jwt_secret(), algorithm=JWT_ALGO)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, jwt_secret(), algorithms=[JWT_ALGO])
    except jwt.PyJWTError:
        raise ApiError(401, "INVALID_TOKEN", "Token tidak valid atau kedaluwarsa")


# ---------- pembatasan percobaan login ----------
MAX_FAILS = 5
WINDOW_SECONDS = 300
_fails: dict[str, list[float]] = {}
_lock = threading.Lock()


def check_login_allowed(email: str) -> None:
    now = time.time()
    with _lock:
        recent = [t for t in _fails.get(email, []) if now - t < WINDOW_SECONDS]
        _fails[email] = recent
        if len(recent) >= MAX_FAILS:
            raise ApiError(429, "TOO_MANY_ATTEMPTS",
                           "Terlalu banyak percobaan login, coba lagi beberapa menit lagi")


def record_login_failure(email: str) -> None:
    with _lock:
        _fails.setdefault(email, []).append(time.time())


def clear_login_failures(email: str) -> None:
    with _lock:
        _fails.pop(email, None)

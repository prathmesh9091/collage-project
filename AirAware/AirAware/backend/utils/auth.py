"""Authentication, HS256 JWT helpers, decorators, and input validators."""

import base64
import hashlib
import hmac
import json
import re
import time
from functools import wraps
from typing import Any, Callable, Optional, Tuple

from flask import current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db
from models import User

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def create_jwt_token(user: User, expires_hours: Optional[int] = None) -> str:
    """Create a standard RFC 7519 HS256 JWT token."""
    ttl_hours = expires_hours or current_app.config.get("JWT_EXPIRES_HOURS", 24)
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "iat": now,
        "exp": now + int(ttl_hours) * 3600,
    }
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    secret = current_app.config["JWT_SECRET_KEY"].encode("utf-8")
    signature = hmac.new(secret, signing_input, hashlib.sha256).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(signature)}"


def decode_jwt_token(token: str) -> dict[str, Any]:
    """Verify signature and expiration of an HS256 JWT token."""
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Malformed token")
    header_b64, payload_b64, signature_b64 = parts
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    secret = current_app.config["JWT_SECRET_KEY"].encode("utf-8")
    expected_sig = hmac.new(secret, signing_input, hashlib.sha256).digest()
    actual_sig = _b64url_decode(signature_b64)
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise ValueError("Invalid token signature")

    payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    exp = payload.get("exp")
    if exp is not None and int(time.time()) > int(exp):
        raise ValueError("Token has expired")
    return payload


def _extract_bearer_token() -> Optional[str]:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    token = auth_header[7:].strip()
    return token or None


def _resolve_user_from_request() -> Tuple[Optional[User], Optional[str]]:
    token = _extract_bearer_token()
    if not token:
        return None, "Missing Bearer authorization token."
    try:
        payload = decode_jwt_token(token)
        user_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError) as exc:
        return None, f"Invalid or expired token: {exc}"

    user = db.session.get(User, user_id)
    if not user:
        return None, "User account no longer exists."
    if not user.is_active:
        return None, "User account is deactivated."
    return user, None


def token_required(fn: Callable) -> Callable:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user, error = _resolve_user_from_request()
        if error:
            return jsonify({"error": error}), 401
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def optional_auth(fn: Callable) -> Callable:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_bearer_token()
        g.current_user = None
        if token:
            user, _ = _resolve_user_from_request()
            g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def admin_required(fn: Callable) -> Callable:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user, error = _resolve_user_from_request()
        if error:
            return jsonify({"error": error}), 401
        if user.role != "admin":
            return jsonify({"error": "Administrator privileges required."}), 403
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def validate_email(email: str) -> bool:
    return bool(email and isinstance(email, str) and EMAIL_REGEX.match(email.strip()))


def validate_password(password: str) -> Optional[str]:
    if not password or not isinstance(password, str):
        return "Password is required."
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not any(ch.isalpha() for ch in password) or not any(ch.isdigit() for ch in password):
        return "Password must contain at least one letter and one number."
    return None


def validate_coordinates(lat_raw: Any, lon_raw: Any) -> Tuple[Optional[float], Optional[float], Optional[str]]:
    try:
        lat = float(lat_raw)
        lon = float(lon_raw)
    except (TypeError, ValueError):
        return None, None, "Latitude and longitude must be valid numeric values."
    if not (-90.0 <= lat <= 90.0):
        return None, None, "Latitude must be between -90 and 90."
    if not (-180.0 <= lon <= 180.0):
        return None, None, "Longitude must be between -180 and 180."
    return round(lat, 6), round(lon, 6), None

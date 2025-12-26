"""
Rate limiting middleware using SlowAPI.
Supports both IP-based and user-based rate limiting.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette.requests import Request
from backend.config import get_settings


def get_user_identifier(request: Request) -> str:
    """
    Get user identifier for rate limiting.

    Priority:
    1. X-User-Id header (from Open WebUI)
    2. Authorization header hash (for authenticated users)
    3. IP address (fallback)

    Args:
        request: Starlette request object

    Returns:
        Unique identifier string for rate limiting
    """
    # Check for Open WebUI user ID header
    user_id = request.headers.get("X-User-Id")
    if user_id:
        return f"user:{user_id}"

    # Check for authorization header
    auth_header = request.headers.get("Authorization")
    if auth_header:
        # Use hash of auth header as identifier
        import hashlib
        auth_hash = hashlib.sha256(auth_header.encode()).hexdigest()[:16]
        return f"auth:{auth_hash}"

    # Fall back to IP address
    return f"ip:{get_remote_address(request)}"


# Create limiter instance with custom key function
settings = get_settings()
limiter = Limiter(
    key_func=get_user_identifier,
    default_limits=[f"{settings.rate_limit_per_minute}/minute"]
)

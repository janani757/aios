from functools import wraps
from flask import request, jsonify, g

from services.auth_service import decode_token

PUBLIC_EXACT = {
    "/",
    "/health",
}

PUBLIC_PREFIXES = (
    "/api/auth/register",
    "/api/auth/login",
)

ROLE_RULES = {
    "/api/actions/execute": {"admin", "security"},
    "/api/governance/approvals": {"admin", "executive"},
    "/api/governance/approvals/": {"admin", "executive"},
    "/api/map/secure": {"admin", "executive", "security", "analyst"},
}


def _token_from_request():
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        return header.split(" ", 1)[1].strip()
    return None


def authenticate_request():
    if request.method == "OPTIONS":
        return None

    path = request.path
    if path in PUBLIC_EXACT or any(path.startswith(p) for p in PUBLIC_PREFIXES):
        return None
    if not path.startswith("/api/"):
        return None

    token = _token_from_request()
    if not token:
        return jsonify({"success": False, "error": "Authentication required"}), 401

    try:
        claims = decode_token(token)
    except Exception:
        return jsonify({"success": False, "error": "Session expired. Please sign in again."}), 401

    g.current_user = claims

    if request.method in {"POST", "PUT", "PATCH", "DELETE"} and not path.startswith("/api/auth/"):
        csrf = request.headers.get("X-CSRF-Token")
        if not csrf or csrf != claims.get("csrf"):
            return jsonify({"success": False, "error": "Security verification required"}), 403

    for prefix, roles in ROLE_RULES.items():
        if path == prefix or path.startswith(prefix):
            if claims.get("role") not in roles:
                return jsonify({"success": False, "error": "Access restricted for your role"}), 403

    return None


def require_roles(*roles):
    allowed = set(roles)

    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user = getattr(g, "current_user", None)
            if not user:
                return jsonify({"success": False, "error": "Authentication required"}), 401
            if user.get("role") not in allowed:
                return jsonify({"success": False, "error": "Access restricted for your role"}), 403
            return fn(*args, **kwargs)
        return wrapped
    return decorator

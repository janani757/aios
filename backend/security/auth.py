from functools import wraps

from flask import (
    request,
    jsonify,
    g,
)

from services.auth_service import (
    decode_token,
    get_user_by_id,
    issue_token,
)


# ============================================================
# GET BEARER TOKEN
# ============================================================

def get_bearer_token():

    authorization = request.headers.get(
        "Authorization",
        "",
    )

    if not authorization:
        return None

    parts = authorization.strip().split(
        " ",
        1,
    )

    if len(parts) != 2:
        return None

    scheme, token = parts

    if scheme.lower() != "bearer":
        return None

    token = token.strip()

    if not token:
        return None

    return token


# ============================================================
# AUTHENTICATE REQUEST
# ============================================================

def authenticate_request():

    token = get_bearer_token()

    if not token:

        return (
            None,
            jsonify({
                "success": False,
                "error": "Authentication required.",
                "code": "AUTH_REQUIRED",
            }),
            401,
        )

    try:

        payload = decode_token(
            token
        )

    except Exception:

        return (
            None,
            jsonify({
                "success": False,
                "error": "Invalid or expired authentication token.",
                "code": "INVALID_TOKEN",
            }),
            401,
        )


    user_id = payload.get(
        "sub"
    )


    if user_id is None:

        return (
            None,
            jsonify({
                "success": False,
                "error": "Invalid token subject.",
                "code": "INVALID_TOKEN",
            }),
            401,
        )


    try:

        user_id = int(
            user_id
        )

    except (
        TypeError,
        ValueError,
    ):

        return (
            None,
            jsonify({
                "success": False,
                "error": "Invalid user ID.",
                "code": "INVALID_TOKEN",
            }),
            401,
        )


    user = get_user_by_id(
        user_id
    )


    if not user:

        return (
            None,
            jsonify({
                "success": False,
                "error": "User account not found.",
                "code": "USER_NOT_FOUND",
            }),
            401,
        )


    if not bool(
        user.get(
            "is_active",
            True,
        )
    ):

        return (
            None,
            jsonify({
                "success": False,
                "error": "User account is disabled.",
                "code": "ACCOUNT_DISABLED",
            }),
            403,
        )


    g.aios_user = user
    g.aios_token = payload


    return (
        user,
        None,
        None,
    )


# ============================================================
# LOGIN REQUIRED
# ============================================================

def login_required(function):

    @wraps(function)
    def wrapper(
        *args,
        **kwargs,
    ):

        (
            user,
            error_response,
            status_code,
        ) = authenticate_request()


        if error_response:

            return (
                error_response,
                status_code,
            )


        return function(
            *args,
            **kwargs,
        )


    return wrapper


# ============================================================
# ROLE CHECK
# ============================================================

def roles_required(
    *allowed_roles,
):

    normalized_roles = {
        str(role).strip().lower()
        for role in allowed_roles
    }


    def decorator(function):

        @wraps(function)
        def wrapper(
            *args,
            **kwargs,
        ):

            (
                user,
                error_response,
                status_code,
            ) = authenticate_request()


            if error_response:

                return (
                    error_response,
                    status_code,
                )


            user_role = str(
                user.get(
                    "role",
                    "",
                )
            ).strip().lower()


            if user_role not in normalized_roles:

                return jsonify({
                    "success": False,
                    "error": "Access denied.",
                    "code": "FORBIDDEN",
                    "your_role": user_role,
                    "required_roles":
                        sorted(
                            normalized_roles
                        ),
                }), 403


            return function(
                *args,
                **kwargs,
            )


        return wrapper


    return decorator


# ============================================================
# COMPATIBILITY NAME
# routes/incidents.py currently expects require_roles
# ============================================================

def require_roles(
    *allowed_roles,
):

    return roles_required(
        *allowed_roles
    )


# ============================================================
# CSRF PROTECTION
# ============================================================

def csrf_protected(function):

    @wraps(function)
    def wrapper(
        *args,
        **kwargs,
    ):

        if request.method in {
            "GET",
            "HEAD",
            "OPTIONS",
        }:

            return function(
                *args,
                **kwargs,
            )


        token = get_bearer_token()


        if not token:

            return jsonify({
                "success": False,
                "error": "Authentication required.",
            }), 401


        try:

            payload = decode_token(
                token
            )

        except Exception:

            return jsonify({
                "success": False,
                "error": "Invalid authentication token.",
            }), 403


        expected_csrf = payload.get(
            "csrf"
        )


        supplied_csrf = request.headers.get(
            "X-CSRF-Token"
        )


        if not expected_csrf:

            return jsonify({
                "success": False,
                "error": "CSRF token missing.",
            }), 403


        if not supplied_csrf:

            return jsonify({
                "success": False,
                "error": "X-CSRF-Token header required.",
            }), 403


        if supplied_csrf != expected_csrf:

            return jsonify({
                "success": False,
                "error": "Invalid CSRF token.",
            }), 403


        return function(
            *args,
            **kwargs,
        )


    return wrapper


# ============================================================
# TOKEN COMPATIBILITY HELPER
# ============================================================

def create_access_token(
    user,
):

    return issue_token(
        user
    )
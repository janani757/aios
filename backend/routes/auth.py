
from flask import Blueprint, jsonify, request, g

from services.auth_service import (
    authenticate,
    create_user,
    issue_token,
    public_user,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/api/auth/register")
def register():
    data = request.get_json(silent=True) or {}

    try:
        user = create_user(
            data.get("name", ""),
            data.get("email", ""),
            data.get("password", ""),
        )

        token, csrf = issue_token(user)

        return jsonify({
            "success": True,
            "token": token,
            "csrf": csrf,
            "user": public_user(user),
        }), 201

    except ValueError as exc:
        if str(exc) == "ACCOUNT_EXISTS":
            return jsonify({
                "success": False,
                "error": "An account already exists for this email."
            }), 409

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 400


@auth_bp.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}

    user = authenticate(
        data.get("email", ""),
        data.get("password", ""),
    )

    if not user:
        return jsonify({
            "success": False,
            "error": "Please check your details and try again.",
        }), 401

    token, csrf = issue_token(user)

    return jsonify({
        "success": True,
        "token": token,
        "csrf": csrf,
        "user": public_user(user),
    })


@auth_bp.get("/api/auth/me")
def me():
    user = getattr(g, "aios_user", None)

    if not user:
        return jsonify({
            "success": False,
            "error": "Authentication required."
        }), 401

    return jsonify({
        "success": True,
        "user": public_user(user),
    })


@auth_bp.post("/api/auth/logout")
def logout():
    return jsonify({
        "success": True
    })

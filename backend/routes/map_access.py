import os

from flask import (
    Blueprint,
    jsonify,
    request,
    session,
)

from services.fraud_service import FraudService


map_access_bp = Blueprint(
    "map_access",
    __name__,
)


# ============================================================
# CONFIG
# ============================================================

MAP_ACCESS_PASSWORD = os.getenv(
    "MAP_ACCESS_PASSWORD",
    "AIOS-MAP-DEMO",
)


# ============================================================
# STATUS
# ============================================================

@map_access_bp.route(
    "/api/map-access/status",
    methods=["GET"],
)
def access_status():

    authenticated = bool(
        session.get(
            "map_authenticated",
            False,
        )
    )

    return jsonify(
        {
            "success": True,
            "authenticated": authenticated,
            "role": session.get(
                "map_role"
            ),
        }
    )


# ============================================================
# LOGIN
# ============================================================

@map_access_bp.route(
    "/api/map-access/login",
    methods=["POST"],
)
def login():

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    password = str(
        data.get(
            "password",
            "",
        )
    )

    if not password:

        return jsonify(
            {
                "success": False,
                "error":
                    "Password is required.",
            }
        ), 400


    if password != MAP_ACCESS_PASSWORD:

        return jsonify(
            {
                "success": False,
                "error":
                    "Invalid Map Access password.",
            }
        ), 401


    session["map_authenticated"] = True
    session["map_role"] = "risk_analyst"
    session.permanent = True


    return jsonify(
        {
            "success": True,
            "authenticated": True,
            "role": "risk_analyst",
            "message":
                "AIOS Geo Intelligence access granted.",
        }
    )


# ============================================================
# LOGOUT
# ============================================================

@map_access_bp.route(
    "/api/map-access/logout",
    methods=["POST"],
)
def logout():

    session.pop(
        "map_authenticated",
        None,
    )

    session.pop(
        "map_role",
        None,
    )

    return jsonify(
        {
            "success": True,
            "message":
                "Map session closed.",
        }
    )


# ============================================================
# AUTH HELPER
# ============================================================

def map_access_required():

    return bool(
        session.get(
            "map_authenticated",
            False,
        )
    )


# ============================================================
# PROTECTED MAP DATA
# ============================================================

@map_access_bp.route(
    "/api/map/secure",
    methods=["GET"],
)
def secure_map_data():

    if not map_access_required():

        return jsonify(
            {
                "success": False,
                "authenticated": False,
                "error":
                    "Authentication required for Geo AI Intelligence.",
            }
        ), 401


    try:

        district_data = (
            FraudService.district_data()
        )


        return jsonify(
            {
                "success": True,
                "authenticated": True,
                "role": session.get(
                    "map_role",
                    "risk_analyst",
                ),
                "data": district_data,
            }
        )


    except Exception as exc:

        return jsonify(
            {
                "success": False,
                "error": str(exc),
                "data": [],
            }
        ), 500
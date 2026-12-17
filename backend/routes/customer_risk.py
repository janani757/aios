"""
customer_risk.py

Customer / transaction risk profiling APIs.
"""

from flask import (
    Blueprint,
    jsonify,
    request
)

from services.customer_risk_service import (
    CustomerRiskService
)


customer_risk_bp = Blueprint(
    "customer_risk",
    __name__
)


# ============================================================
# ALL PROFILES
# ============================================================

@customer_risk_bp.route(
    "/api/customer-risk",
    methods=["GET"]
)
def customer_risk():

    try:

        limit = request.args.get(
            "limit",
            50
        )

        result = (
            CustomerRiskService
            .get_profiles(
                limit
            )
        )

        return jsonify({
            "success": True,
            "data": result
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# TOP RISKS
# ============================================================

@customer_risk_bp.route(
    "/api/customer-risk/top",
    methods=["GET"]
)
def top_risks():

    try:

        limit = request.args.get(
            "limit",
            10
        )

        result = (
            CustomerRiskService
            .top_risks(
                limit
            )
        )

        return jsonify({
            "success": True,
            "data": result
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# SUMMARY
# ============================================================

@customer_risk_bp.route(
    "/api/customer-risk/summary",
    methods=["GET"]
)
def risk_summary():

    try:

        result = (
            CustomerRiskService
            .summary()
        )

        return jsonify({
            "success": True,
            "data": result
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
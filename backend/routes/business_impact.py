"""
business_impact.py

Business Impact and Executive Intelligence API.
"""

from flask import Blueprint, jsonify

from services.business_impact_service import (
    BusinessImpactService
)


business_impact_bp = Blueprint(
    "business_impact",
    __name__
)


# ============================================================
# BUSINESS IMPACT
# ============================================================

@business_impact_bp.route(
    "/api/business-impact",
    methods=["GET"]
)
def business_impact():

    try:

        return jsonify({
            "success": True,
            "data": (
                BusinessImpactService
                .get_business_impact()
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# EXECUTIVE SUMMARY
# ============================================================

@business_impact_bp.route(
    "/api/executive-intelligence",
    methods=["GET"]
)
def executive_intelligence():

    try:

        return jsonify({
            "success": True,
            "data": (
                BusinessImpactService
                .executive_summary()
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
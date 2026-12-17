"""
fraud_intelligence.py

API endpoints for trend prediction and anomaly detection.
"""

from flask import Blueprint, jsonify

from services.fraud_intelligence_service import (
    FraudIntelligenceService
)


fraud_intelligence_bp = Blueprint(
    "fraud_intelligence",
    __name__
)


# ============================================================
# FRAUD TREND
# ============================================================

@fraud_intelligence_bp.route(
    "/api/fraud-intelligence/trend",
    methods=["GET"]
)
def fraud_trend():

    try:

        return jsonify({
            "success": True,
            "data": (
                FraudIntelligenceService
                .predict_fraud_trend()
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# ANOMALIES
# ============================================================

@fraud_intelligence_bp.route(
    "/api/fraud-intelligence/anomalies",
    methods=["GET"]
)
def anomalies():

    try:

        return jsonify({
            "success": True,
            "data": (
                FraudIntelligenceService
                .detect_anomalies()
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# COMBINED
# ============================================================

@fraud_intelligence_bp.route(
    "/api/fraud-intelligence",
    methods=["GET"]
)
def intelligence():

    try:

        return jsonify({
            "success": True,
            "data": (
                FraudIntelligenceService
                .get_intelligence()
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
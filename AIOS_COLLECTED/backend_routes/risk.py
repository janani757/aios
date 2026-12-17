"""
risk.py

AIOS Risk Governance API.
"""

from flask import Blueprint, jsonify

from services.risk_governance import (
    RiskGovernanceEngine
)

from services.realtime_service import (
    RealtimeService
)


risk_bp = Blueprint(
    "risk",
    __name__
)


# ============================================================
# CURRENT ENTERPRISE RISK
# ============================================================

@risk_bp.route(
    "/api/risk/current",
    methods=["GET"]
)
def current_risk():

    try:

        context = (
            RealtimeService
            .get_aios_context()
        )

        transactions = (
            context.get(
                "latest_transactions",
                []
            )
        )

        summary = (
            RiskGovernanceEngine
            .executive_summary(
                transactions
            )
        )

        return jsonify({
            "success": True,
            "data": summary
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
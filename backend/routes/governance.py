"""
governance.py

AI Governance and Audit API.
"""

from flask import Blueprint, jsonify, request

from services.governance_service import (
    GovernanceService
)


governance_bp = Blueprint(
    "governance",
    __name__
)


# ============================================================
# AUDIT TRAIL
# ============================================================

@governance_bp.route(
    "/api/governance/audit",
    methods=["GET"]
)
def audit_trail():

    try:

        limit = request.args.get(
            "limit",
            100
        )

        return jsonify({
            "success": True,
            "data": GovernanceService.get_events(
                limit
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# GOVERNANCE SUMMARY
# ============================================================

@governance_bp.route(
    "/api/governance/summary",
    methods=["GET"]
)
def governance_summary():

    try:

        return jsonify({
            "success": True,
            "data": GovernanceService.summary()
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# APPROVALS
# ============================================================

@governance_bp.route(
    "/api/governance/approvals",
    methods=["GET"]
)
def approvals():

    try:

        status = request.args.get(
            "status"
        )

        return jsonify({
            "success": True,
            "data": GovernanceService.get_approvals(
                status
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# APPROVE
# ============================================================

@governance_bp.route(
    "/api/governance/approvals/<approval_id>/approve",
    methods=["POST"]
)
def approve(approval_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = GovernanceService.approve(
        approval_id=approval_id,
        approved_by=data.get(
            "approved_by",
            "Admin"
        ),
        reason=data.get(
            "reason",
            ""
        )
    )

    if not result.get("success"):

        return jsonify(result), 404

    return jsonify(result)


# ============================================================
# REJECT
# ============================================================

@governance_bp.route(
    "/api/governance/approvals/<approval_id>/reject",
    methods=["POST"]
)
def reject(approval_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = GovernanceService.reject(
        approval_id=approval_id,
        rejected_by=data.get(
            "rejected_by",
            "Admin"
        ),
        reason=data.get(
            "reason",
            ""
        )
    )

    if not result.get("success"):

        return jsonify(result), 404

    return jsonify(result)
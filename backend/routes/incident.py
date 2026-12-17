"""
incident.py

Enterprise AIOS incident workflow API.
"""

from flask import (
    Blueprint,
    jsonify,
    request
)

from services.incident_service import (
    IncidentService
)


incident_bp = Blueprint(
    "incident",
    __name__
)


# ============================================================
# LIST INCIDENTS
# ============================================================

@incident_bp.route(
    "/api/incidents",
    methods=["GET"]
)
def list_incidents():

    try:

        status = request.args.get(
            "status"
        )

        return jsonify({
            "success": True,
            "data": IncidentService.get_incidents(
                status
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# GET INCIDENT
# ============================================================

@incident_bp.route(
    "/api/incidents/<incident_id>",
    methods=["GET"]
)
def get_incident(incident_id):

    incident = IncidentService.get_incident(
        incident_id
    )

    if not incident:

        return jsonify({
            "success": False,
            "error": "Incident not found."
        }), 404

    return jsonify({
        "success": True,
        "data": incident
    })


# ============================================================
# SECURITY INVESTIGATION
# ============================================================

@incident_bp.route(
    "/api/incidents/<incident_id>/security",
    methods=["POST"]
)
def security_investigation(incident_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = IncidentService.security_investigation(
        incident_id,
        suspicious_ip=data.get(
            "suspicious_ip"
        ),
        suspicious_login=data.get(
            "suspicious_login",
            False
        ),
        device_risk=data.get(
            "device_risk"
        ),
        notes=data.get(
            "notes",
            ""
        )
    )

    status = (
        200
        if result.get("success")
        else 404
    )

    return jsonify(result), status


# ============================================================
# FINANCE
# ============================================================

@incident_bp.route(
    "/api/incidents/<incident_id>/finance",
    methods=["POST"]
)
def finance(incident_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = IncidentService.finance_analysis(
        incident_id,
        transaction_amount=data.get(
            "transaction_amount",
            0
        ),
        prevented_amount=data.get(
            "prevented_amount",
            0
        ),
        recovery_amount=data.get(
            "recovery_amount",
            0
        )
    )

    status = (
        200
        if result.get("success")
        else 404
    )

    return jsonify(result), status


# ============================================================
# OPERATIONS
# ============================================================

@incident_bp.route(
    "/api/incidents/<incident_id>/operations",
    methods=["POST"]
)
def operations(incident_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = IncidentService.operations_check(
        incident_id,
        settlement_status=data.get(
            "settlement_status",
            "UNKNOWN"
        ),
        settlement_released=data.get(
            "settlement_released",
            False
        ),
        notes=data.get(
            "notes",
            ""
        )
    )

    status = (
        200
        if result.get("success")
        else 404
    )

    return jsonify(result), status


# ============================================================
# MITIGATION
# ============================================================

@incident_bp.route(
    "/api/incidents/<incident_id>/mitigate",
    methods=["POST"]
)
def mitigate(incident_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = IncidentService.mitigate(
        incident_id,
        action=data.get(
            "action",
            "Flag transaction for review"
        ),
        approved_by=data.get(
            "approved_by",
            "AIOS"
        ),
        dry_run=data.get(
            "dry_run",
            True
        )
    )

    status = (
        200
        if result.get("success")
        else 400
    )

    return jsonify(result), status


# ============================================================
# VERIFICATION
# ============================================================

@incident_bp.route(
    "/api/incidents/<incident_id>/verify",
    methods=["POST"]
)
def verify(incident_id):

    data = request.get_json(
        silent=True
    ) or {}

    result = IncidentService.verify(
        incident_id,
        successful=data.get(
            "successful",
            False
        ),
        notes=data.get(
            "notes",
            ""
        )
    )

    status = (
        200
        if result.get("success")
        else 404
    )

    return jsonify(result), status
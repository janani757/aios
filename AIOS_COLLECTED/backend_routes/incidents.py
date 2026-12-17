from flask import Blueprint, jsonify, request

from services.incident_store import create, get, list_all, update
from security.auth import require_roles


incidents_bp = Blueprint("incidents", __name__)


@incidents_bp.get("/api/incidents")
def incidents():
    return jsonify({
        "success": True,
        "data": list_all(),
    })


@incidents_bp.post("/api/incidents")
@require_roles("admin", "security", "executive")
def create_incident():
    data = request.get_json(silent=True) or {}
    return jsonify({
        "success": True,
        "data": create(data),
    }), 201


@incidents_bp.get("/api/incidents/<incident_id>")
def incident(incident_id):
    data = get(incident_id)
    if not data:
        return jsonify({"success": False, "error": "Incident not found"}), 404
    return jsonify({"success": True, "data": data})


@incidents_bp.post("/api/incidents/<incident_id>/investigate")
@require_roles("admin", "security", "executive")
def investigate(incident_id):
    data = request.get_json(silent=True) or {}
    result = update(
        incident_id,
        status="INVESTIGATING",
        last_action="investigate",
        last_action_by=data.get("analyst", "AIOS"),
    )
    if not result:
        return jsonify({"success": False, "error": "Incident not found"}), 404
    return jsonify({"success": True, "data": result})


@incidents_bp.post("/api/incidents/<incident_id>/finance")
@require_roles("admin", "executive")
def finance(incident_id):
    data = request.get_json(silent=True) or {}
    result = update(
        incident_id,
        finance_status="ANALYZED",
        last_action="finance",
        finance_actor=data.get("analyst", "AIOS Finance"),
    )
    if not result:
        return jsonify({"success": False, "error": "Incident not found"}), 404
    return jsonify({"success": True, "data": result})


@incidents_bp.post("/api/incidents/<incident_id>/operations")
@require_roles("admin", "security", "executive")
def operations(incident_id):
    data = request.get_json(silent=True) or {}
    result = update(
        incident_id,
        operations_status="CHECKED",
        last_action="operations",
        operations_actor=data.get("analyst", "AIOS Operations"),
    )
    if not result:
        return jsonify({"success": False, "error": "Incident not found"}), 404
    return jsonify({"success": True, "data": result})


@incidents_bp.post("/api/incidents/<incident_id>/mitigate")
@require_roles("admin", "security")
def mitigate(incident_id):
    data = request.get_json(silent=True) or {}
    result = update(
        incident_id,
        status="MITIGATION",
        mitigation_status="STARTED",
        last_action="mitigate",
        mitigation_actor=data.get("actor", "AIOS Executor"),
    )
    if not result:
        return jsonify({"success": False, "error": "Incident not found"}), 404
    return jsonify({"success": True, "data": result})


@incidents_bp.post("/api/incidents/<incident_id>/verify")
@require_roles("admin", "security", "executive")
def verify(incident_id):
    data = request.get_json(silent=True) or {}
    result = update(
        incident_id,
        status="VERIFIED",
        verification="PASSED",
        last_action="verify",
        verified_by=data.get("actor", "AIOS Verification Agent"),
    )
    if not result:
        return jsonify({"success": False, "error": "Incident not found"}), 404
    return jsonify({"success": True, "data": result})

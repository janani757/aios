import json
import math
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from services.incident_store import create, get, list_all, update
from security.auth import require_roles


incidents_bp = Blueprint("incidents", __name__)


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def decode_incident(item):
    if not item:
        return item

    result = dict(item)
    payload = result.get("payload")

    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except (TypeError, ValueError):
            payload = {}

    if not isinstance(payload, dict):
        payload = {}

    result["payload"] = payload

    # Expose workflow fields at the top level for dashboard compatibility.
    for key, value in payload.items():
        result.setdefault(key, value)

    return result


def get_payload(incident_id):
    item = get(incident_id)
    if not item:
        return None, None

    item = decode_incident(item)
    return item, dict(item.get("payload") or {})


def persist_workflow(incident_id, status, section, values):
    item, payload = get_payload(incident_id)

    if not item:
        return None

    payload[section] = {
        **(payload.get(section) or {}),
        **values,
        "updated_at": now_utc()
    }

    payload["last_action"] = section
    payload["workflow_updated_at"] = now_utc()

    result = update(
        incident_id,
        status=status,
        payload=payload
    )

    return decode_incident(result) if result else None


def number_or_zero(value):
    try:
        number = float(value or 0)
        if not math.isfinite(number):
            return 0.0
        return max(number, 0.0)
    except (TypeError, ValueError):
        return 0.0


@incidents_bp.get("/api/incidents")
def incidents():
    try:
        rows = list_all()
        records = [decode_incident(item) for item in rows]

        status = request.args.get("status", "").strip().upper()
        if status:
            records = [
                item for item in records
                if str(item.get("status", "")).upper() == status
            ]

        return jsonify({
            "success": True,
            "total": len(records),
            "incidents": records,
            "data": records
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@incidents_bp.post("/api/incidents")
@require_roles("admin", "security")
def create_incident():
    try:
        data = request.get_json(silent=True) or {}

        incident_type = str(
            data.get("incident_type") or "MANUAL_INCIDENT"
        ).strip()

        if not incident_type:
            return jsonify({
                "success": False,
                "error": "incident_type is required."
            }), 400

        risk_score = number_or_zero(data.get("risk_score"))
        risk_score = min(risk_score, 100.0)

        payload = data.get("payload")
        if not isinstance(payload, dict):
            payload = {}

        payload.update({
            "source": data.get("source", "manual"),
            "description": data.get("description", ""),
            "created_by": data.get("created_by", "AIOS"),
            "last_action": "created"
        })

        transaction_id = data.get("transaction_id")
        try:
            transaction_id = (
                int(transaction_id)
                if transaction_id not in (None, "")
                else None
            )
        except (ValueError, TypeError):
            transaction_id = None

        result = create(
            incident_type=incident_type,
            transaction_id=transaction_id,
            risk_score=risk_score,
            risk_level=str(data.get("risk_level") or "MEDIUM").upper(),
            status=str(data.get("status") or "OPEN").upper(),
            payload=payload,
            incident_id=data.get("incident_id")
        )

        return jsonify({
            "success": True,
            "data": decode_incident(result)
        }), 201

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@incidents_bp.get("/api/incidents/<incident_id>")
def incident(incident_id):
    try:
        item = get(incident_id)

        if not item:
            return jsonify({
                "success": False,
                "error": "Incident not found."
            }), 404

        return jsonify({
            "success": True,
            "data": decode_incident(item)
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@incidents_bp.post("/api/incidents/<incident_id>/investigate")
@require_roles("admin", "security")
def investigate(incident_id):
    data = request.get_json(silent=True) or {}

    findings = data.get("findings", [])
    if not isinstance(findings, list):
        findings = [str(findings)]

    values = {
        "findings": findings,
        "suspicious_ip": data.get("suspicious_ip"),
        "suspicious_login": bool(data.get("suspicious_login", False)),
        "device_risk": data.get("device_risk"),
        "notes": data.get("notes", ""),
        "actor": data.get("actor", "AIOS Security")
    }

    result = persist_workflow(
        incident_id, "SECURITY_INVESTIGATION", "investigation", values
    )

    if not result:
        return jsonify({
            "success": False,
            "error": "Incident not found."
        }), 404

    return jsonify({"success": True, "data": result}), 200


@incidents_bp.post("/api/incidents/<incident_id>/finance")
@require_roles("admin", "finance")
def finance(incident_id):
    data = request.get_json(silent=True) or {}

    transaction_amount = number_or_zero(
        data.get("transaction_amount", data.get("amount", 0))
    )
    prevented_amount = number_or_zero(data.get("prevented_amount", 0))
    recovery_amount = number_or_zero(data.get("recovery_amount", 0))

    values = {
        "transaction_amount": round(transaction_amount, 2),
        "prevented_amount": round(prevented_amount, 2),
        "recovery_amount": round(recovery_amount, 2),
        "potential_exposure": round(
            max(transaction_amount - prevented_amount - recovery_amount, 0),
            2
        ),
        "actor": data.get("actor", "AIOS Finance")
    }

    result = persist_workflow(
        incident_id, "FINANCE_ANALYSIS", "finance", values
    )

    if not result:
        return jsonify({
            "success": False,
            "error": "Incident not found."
        }), 404

    return jsonify({"success": True, "data": result}), 200


@incidents_bp.post("/api/incidents/<incident_id>/operations")
@require_roles("admin", "operations")
def operations(incident_id):
    data = request.get_json(silent=True) or {}

    values = {
        "settlement_status": data.get("settlement_status", "UNKNOWN"),
        "settlement_released": bool(data.get("settlement_released", False)),
        "notes": data.get("notes", ""),
        "actor": data.get("analyst", data.get("actor", "AIOS Operations"))
    }

    result = persist_workflow(
        incident_id, "OPERATIONS_CHECK", "operations", values
    )

    if not result:
        return jsonify({
            "success": False,
            "error": "Incident not found."
        }), 404

    return jsonify({"success": True, "data": result}), 200


@incidents_bp.post("/api/incidents/<incident_id>/mitigate")
@require_roles("admin", "security")
def mitigate(incident_id):
    data = request.get_json(silent=True) or {}

    item, payload = get_payload(incident_id)
    if not item:
        return jsonify({
            "success": False,
            "error": "Incident not found."
        }), 404

    approval = payload.get("approval") or {}
    if str(approval.get("status", "")).lower() == "pending":
        return jsonify({
            "success": False,
            "error": "Mitigation blocked because human approval is pending."
        }), 409

    values = {
        "action": data.get("action", "Flag transaction for review"),
        "approved_by": data.get("approved_by", data.get("actor", "AIOS")),
        "dry_run": bool(data.get("dry_run", True)),
        "execution_status": (
            "SIMULATED" if data.get("dry_run", True) else "EXECUTED"
        )
    }

    result = persist_workflow(
        incident_id, "MITIGATION", "mitigation", values
    )

    return jsonify({"success": True, "data": result}), 200


@incidents_bp.post("/api/incidents/<incident_id>/verify")
@require_roles("admin", "security", "executive")
def verify(incident_id):
    data = request.get_json(silent=True) or {}

    successful = bool(data.get("successful", True))

    values = {
        "verification": "PASSED" if successful else "FAILED",
        "successful": successful,
        "notes": data.get("notes", ""),
        "verified_by": data.get("actor", "AIOS Verification Agent")
    }

    final_status = "CLOSED" if successful else "VERIFICATION_FAILED"

    result = persist_workflow(
        incident_id, final_status, "verification", values
    )

    if not result:
        return jsonify({
            "success": False,
            "error": "Incident not found."
        }), 404

    return jsonify({"success": True, "data": result}), 200


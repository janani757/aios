from datetime import datetime, timezone
from uuid import uuid4

INCIDENT_STATUSES = {"OPEN", "INVESTIGATING", "RESOLVED", "CLOSED"}

class IncidentError(ValueError):
    pass

def now():
    return datetime.now(timezone.utc).isoformat()

def create_incident(prediction, existing_incidents=()):
    prediction_id = prediction.get("prediction_id")
    if not prediction_id:
        raise IncidentError("Prediction ID is required")
    if str(prediction.get("prediction", "")).upper() != "FRAUD":
        raise IncidentError("Only fraud predictions can create incidents")
    if str(prediction.get("review_status", "")).upper() != "APPROVED":
        raise IncidentError("Incident creation requires human approval")

    for incident in existing_incidents:
        if incident.get("prediction_id") == prediction_id:
            return dict(incident), False

    incident = {
        "incident_id": str(uuid4()),
        "prediction_id": prediction_id,
        "status": "OPEN",
        "created_at": now(),
        "updated_at": now(),
        "assigned_to": None,
        "reason": prediction.get("review_reason"),
        "history": [{
            "action": "INCIDENT_CREATED",
            "timestamp": now(),
            "actor": prediction.get("reviewer_id")
        }]
    }
    return incident, True

def update_incident(incident, action, actor_id, reason=None, assignee=None):
    if not isinstance(incident, dict):
        raise IncidentError("Incident record is required")
    result = dict(incident)
    action = str(action or "").upper()
    transitions = {
        "START_INVESTIGATION": ("OPEN", "INVESTIGATING"),
        "RESOLVE": ("INVESTIGATING", "RESOLVED"),
        "CLOSE": ("RESOLVED", "CLOSED")
    }
    if action == "ASSIGN":
        if not assignee:
            raise IncidentError("Assignee is required")
        result["assigned_to"] = assignee
    elif action in transitions:
        expected, target = transitions[action]
        if result.get("status") != expected:
            raise IncidentError("Invalid incident status transition")
        if action in {"RESOLVE", "CLOSE"} and not str(reason or "").strip():
            raise IncidentError("A reason is required")
        result["status"] = target
    else:
        raise IncidentError("Unsupported incident action")

    result["updated_at"] = now()
    history = list(result.get("history") or [])
    history.append({
        "action": action, "actor": actor_id,
        "reason": reason, "assignee": assignee, "timestamp": now()
    })
    result["history"] = history
    return result

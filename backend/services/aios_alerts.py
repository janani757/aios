from datetime import datetime, timezone
from uuid import uuid4

PRIORITY_LEVELS = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}

def now():
    return datetime.now(timezone.utc).isoformat()

def create_alert(alert_type, message, prediction_id=None,
                 priority="MEDIUM", existing_alerts=(), metadata=None):
    priority = str(priority).upper()
    if priority not in PRIORITY_LEVELS:
        raise ValueError("Invalid alert priority")
    if not str(message or "").strip():
        raise ValueError("Alert message is required")

    dedupe_key = f"{alert_type}:{prediction_id or message.strip()}"
    for alert in existing_alerts:
        if alert.get("dedupe_key") == dedupe_key and alert.get("status") != "RESOLVED":
            return dict(alert), False

    return {
        "alert_id": str(uuid4()),
        "dedupe_key": dedupe_key,
        "alert_type": alert_type,
        "prediction_id": prediction_id,
        "message": str(message).strip(),
        "priority": priority,
        "status": "UNREAD",
        "created_at": now(),
        "acknowledged_by": None,
        "acknowledged_at": None,
        "resolved_by": None,
        "resolved_at": None,
        "metadata": metadata or {}
    }, True

def acknowledge_alert(alert, actor_id):
    result = dict(alert)
    if result.get("status") == "RESOLVED":
        raise ValueError("Resolved alert cannot be acknowledged")
    result.update({
        "status": "ACKNOWLEDGED",
        "acknowledged_by": actor_id,
        "acknowledged_at": now()
    })
    return result

def resolve_alert(alert, actor_id, reason):
    if not str(reason or "").strip():
        raise ValueError("Resolution reason is required")
    result = dict(alert)
    result.update({
        "status": "RESOLVED",
        "resolved_by": actor_id,
        "resolved_at": now(),
        "resolution_reason": str(reason).strip()
    })
    return result

def summarize_alerts(alerts):
    return {
        "total": len(alerts),
        "unread": sum(a.get("status") == "UNREAD" for a in alerts),
        "acknowledged": sum(a.get("status") == "ACKNOWLEDGED" for a in alerts),
        "resolved": sum(a.get("status") == "RESOLVED" for a in alerts),
        "critical": sum(a.get("priority") == "CRITICAL" for a in alerts),
        "high": sum(a.get("priority") == "HIGH" for a in alerts)
    }

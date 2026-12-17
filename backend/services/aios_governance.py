from datetime import datetime, timezone

REVIEW_STATUSES = {"PENDING_REVIEW", "APPROVED", "REJECTED", "ESCALATED"}
DECISION_ROLES = {"admin", "fraud_analyst", "fraud_manager", "reviewer"}
ASSIGNMENT_ROLES = {"admin", "fraud_manager"}

class GovernanceError(ValueError):
    pass

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def validate_review_record(record):
    if not isinstance(record, dict):
        raise GovernanceError("Review record must be a dictionary")
    if not record.get("prediction_id"):
        raise GovernanceError("Prediction ID is required")
    if str(record.get("prediction", "")).upper() != "FRAUD":
        raise GovernanceError("Only FRAUD predictions can enter manual review")
    return True

def create_audit_event(actor, action, prediction_id, reason=None, details=None):
    return {
        "actor": actor,
        "action": action,
        "prediction_id": prediction_id,
        "reason": reason,
        "details": details or {},
        "timestamp": utc_now()
    }

def assign_reviewer(record, reviewer_id, actor_role, actor_id):
    validate_review_record(record)
    if str(actor_role).lower() not in ASSIGNMENT_ROLES:
        raise GovernanceError("Not authorized to assign reviewers")
    if not reviewer_id:
        raise GovernanceError("Reviewer ID is required")
    result = dict(record)
    result["assigned_reviewer_id"] = reviewer_id
    result["updated_at"] = utc_now()
    event = create_audit_event(
        actor_id, "ASSIGN_REVIEWER", result["prediction_id"],
        details={"reviewer_id": reviewer_id}
    )
    return result, event

def decide_review(record, decision, reason, actor_id, actor_role):
    validate_review_record(record)
    role = str(actor_role or "").lower()
    if role not in DECISION_ROLES:
        raise GovernanceError("Not authorized to make review decisions")
    decision = str(decision or "").upper()
    if decision not in {"APPROVED", "REJECTED", "ESCALATED"}:
        raise GovernanceError("Invalid review decision")
    if not str(reason or "").strip():
        raise GovernanceError("A decision reason is required")
    current = str(record.get("review_status", "PENDING_REVIEW")).upper()
    if current in {"APPROVED", "REJECTED"}:
        raise GovernanceError("Review is already completed")
    result = dict(record)
    result.update({
        "review_status": decision,
        "reviewer_id": actor_id,
        "review_reason": str(reason).strip(),
        "reviewed_at": utc_now()
    })
    event = create_audit_event(
        actor_id, decision, result["prediction_id"], str(reason).strip()
    )
    return result, event

def build_incident_eligibility(record):
    validate_review_record(record)
    status = str(record.get("review_status", "PENDING_REVIEW")).upper()
    return {
        "eligible": status == "APPROVED",
        "reason": "Human review approved" if status == "APPROVED"
                  else "Human approval required before incident confirmation"
    }

def build_review_summary(records):
    counts = {status: 0 for status in REVIEW_STATUSES}
    for record in records:
        status = str(record.get("review_status", "PENDING_REVIEW")).upper()
        if status in counts:
            counts[status] += 1
    return counts

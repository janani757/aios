
from pathlib import Path
import sqlite3
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
PREDICTION_DB = ROOT / "backend" / "data" / "predictions.db"
INCIDENT_DB = ROOT / "backend" / "data" / "incidents.db"

def record_review_event(prediction_id, status):
    status = str(status).upper()
    now = datetime.now(timezone.utc).isoformat()

    incident_id = "INC-" + str(prediction_id).replace("PRED-", "")
    linked_incident = None

    if INCIDENT_DB.exists():
        with sqlite3.connect(INCIDENT_DB) as conn:
            found = conn.execute(
                "SELECT incident_id FROM incidents WHERE incident_id = ?",
                (incident_id,)
            ).fetchone()
            if found:
                linked_incident = found[0]

    with sqlite3.connect(PREDICTION_DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prediction_workflow_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                prediction_id TEXT NOT NULL,
                incident_id TEXT,
                action TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            INSERT INTO prediction_workflow_events
            (prediction_id, incident_id, action, created_at)
            VALUES (?, ?, ?, ?)
        """, (prediction_id, linked_incident, status, now))

    governance_status = "not_available"
    try:
        from services.governance_service import GovernanceService
        GovernanceService.log_event(
            event_type="PREDICTION_REVIEW_" + status,
            agent="human-review-workflow",
            action="review_saved_prediction",
            reason="A saved prediction received a human review decision.",
            data_used={
                "prediction_id": prediction_id,
                "incident_id": linked_incident,
                "review_status": status
            },
            model="FraudPredictor",
            request_id=prediction_id,
            metadata={"incident_linked": linked_incident is not None}
        )
        governance_status = "audit_event_recorded"
    except Exception as exc:
        governance_status = "error: " + str(exc)

    return {
        "prediction_id": prediction_id,
        "review_status": status,
        "incident_id": linked_incident,
        "governance": governance_status
    }


def get_review_history(prediction_id):
    if not PREDICTION_DB.exists():
        return []

    with sqlite3.connect(PREDICTION_DB) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT prediction_id, incident_id, action, created_at
            FROM prediction_workflow_events
            WHERE prediction_id = ?
            ORDER BY created_at DESC
        """, (prediction_id,)).fetchall()

    return [dict(row) for row in rows]

"""
Shared integration service for saved AIOS predictions.
Uses the existing persistent incidents SQLite database.
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[2]
INCIDENT_DB = ROOT / "backend" / "data" / "incidents.db"


def _now():
    return datetime.now(timezone.utc).isoformat()


def process_prediction(payload):
    """
    Called after a prediction has been saved.
    Audit failures must not undo the original prediction.
    """

    result = {
        "governance": False,
        "incident": None,
        "approval": None,
        "integration_errors": []
    }

    prediction_id = str(payload.get("prediction_id", ""))
    transaction_id = payload.get("transaction_id")
    probability = float(payload.get("fraud_probability") or 0)

    label = str(payload.get("prediction", "")).upper()
    normalized_label = label.strip().replace(" ", "_").replace("-", "_")
    is_fraud = (
        "FRAUD" in normalized_label
        and "NOT_FRAUD" not in normalized_label
        and "SAFE" not in normalized_label
    )

    risk_score = max(0.0, min(100.0, probability * 100))

    try:
        from services.governance_service import GovernanceService

        GovernanceService.log_event(
            event_type="PREDICTION_CREATED",
            agent="fraud-prediction-engine",
            action="classify_transaction",
            reason="Saved prediction entered the enterprise integration workflow.",
            data_used={
                "transaction_id": transaction_id,
                "prediction_id": prediction_id,
                "fraud_probability": probability
            },
            model="FraudPredictor",
            confidence=payload.get("confidence"),
            request_id=prediction_id,
            metadata={
                "district": payload.get("district"),
                "is_fraud": is_fraud
            }
        )

        result["governance"] = True

        if is_fraud:
            approval = GovernanceService.request_approval(
                request_id=prediction_id,
                risk_score=risk_score,
                requested_action="REVIEW_FRAUD_PREDICTION",
                requested_by="fraud-prediction-engine"
            )
            result["approval"] = approval

            # Persist prediction context for the later human approval decision.
            try:
                import json
                import sqlite3

                context_db = ROOT / "backend" / "data" / "predictions.db"
                with sqlite3.connect(context_db) as context_conn:
                    context_conn.execute("""
                        CREATE TABLE IF NOT EXISTS governance_approval_context (
                            approval_id TEXT PRIMARY KEY,
                            request_id TEXT NOT NULL UNIQUE,
                            payload_json TEXT NOT NULL,
                            created_at TEXT DEFAULT CURRENT_TIMESTAMP
                        )
                    """)
                    context_conn.execute("""
                        INSERT INTO governance_approval_context
                            (approval_id, request_id, payload_json)
                        VALUES (?, ?, ?)
                        ON CONFLICT(approval_id) DO UPDATE SET
                            request_id = excluded.request_id,
                            payload_json = excluded.payload_json
                    """, (
                        approval.get("approval_id"),
                        prediction_id,
                        json.dumps(payload, default=str)
                    ))
            except Exception as context_exc:
                result["integration_errors"].append(
                    "Approval context: " + str(context_exc)
                )


            # One persistent notification per prediction; SAFE predictions never enter here.
            try:
                import sqlite3
                from pathlib import Path

                notification_db = (
                    (ROOT / "backend")
                    / "data" / "predictions.db"
                )
                with sqlite3.connect(notification_db) as notification_conn:
                    notification_conn.execute("""
                        INSERT INTO prediction_notifications (
                            prediction_id, transaction_id, district,
                            notification_type, message, risk_probability
                        )
                        VALUES (?, ?, ?, 'PENDING_REVIEW', ?, ?)
                        ON CONFLICT(prediction_id) DO UPDATE SET
                            transaction_id = excluded.transaction_id,
                            district = excluded.district,
                            notification_type = 'PENDING_REVIEW',
                            message = excluded.message,
                            risk_probability = excluded.risk_probability
                    """, (
                        prediction_id,
                        str(transaction_id) if transaction_id is not None else None,
                        payload.get("district"),
                        f"Fraud prediction requires human review: {prediction_id}",
                        probability
                    ))
            except Exception as notification_exc:
                result["integration_errors"].append(
                    "Notification: " + str(notification_exc)
                )


            GovernanceService.log_event(
                event_type="FRAUD_REVIEW_REQUESTED",
                agent="governance",
                action="request_human_review",
                reason="Fraud prediction requires review.",
                request_id=prediction_id,
                approval_required=approval.get("status") == "pending",
                approval_status=approval.get("status", "unknown"),
                metadata={
                    "approval_id": approval.get("approval_id"),
                    "risk_score": risk_score
                }
            )

    except Exception as exc:
        result["integration_errors"].append(
            "Governance: " + str(exc)
        )


    return result


def prediction_statistics():
    """Statistics from saved model predictions, not original dataset."""
    db = ROOT / "backend" / "data" / "predictions.db"

    if not db.exists():
        return {
            "total_predictions": 0,
            "predicted_fraud": 0,
            "predicted_safe": 0,
            "pending_review": 0
        }

    try:
        with sqlite3.connect(db) as conn:
            row = conn.execute("""
                SELECT
                    COUNT(*),
                    SUM(CASE WHEN (UPPER(REPLACE(REPLACE(TRIM(COALESCE(prediction, '')), ' ', '_'), '-', '_')) LIKE '%FRAUD%' AND UPPER(REPLACE(REPLACE(TRIM(COALESCE(prediction, '')), ' ', '_'), '-', '_')) NOT LIKE '%NOT_FRAUD%' AND UPPER(REPLACE(REPLACE(TRIM(COALESCE(prediction, '')), ' ', '_'), '-', '_')) NOT LIKE '%SAFE%') THEN 1 ELSE 0 END),
                    SUM(CASE WHEN NOT (UPPER(REPLACE(REPLACE(TRIM(COALESCE(prediction, '')), ' ', '_'), '-', '_')) LIKE '%FRAUD%' AND UPPER(REPLACE(REPLACE(TRIM(COALESCE(prediction, '')), ' ', '_'), '-', '_')) NOT LIKE '%NOT_FRAUD%' AND UPPER(REPLACE(REPLACE(TRIM(COALESCE(prediction, '')), ' ', '_'), '-', '_')) NOT LIKE '%SAFE%') THEN 1 ELSE 0 END),
                    SUM(CASE WHEN review_status = 'PENDING_REVIEW' THEN 1 ELSE 0 END)
                FROM predictions
            """).fetchone()

        return {
            "total_predictions": row[0] or 0,
            "predicted_fraud": row[1] or 0,
            "predicted_safe": row[2] or 0,
            "pending_review": row[3] or 0
        }

    except sqlite3.Error as exc:
        return {
            "total_predictions": 0,
            "predicted_fraud": 0,
            "predicted_safe": 0,
            "pending_review": 0,
            "error": str(exc)
        }


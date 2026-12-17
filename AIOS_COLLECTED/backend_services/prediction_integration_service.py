"""
Shared integration service for saved AIOS predictions.
Uses the existing persistent incidents SQLite database.
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[2]
INCIDENT_DB = ROOT / "data" / "incidents.db"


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
    is_fraud = (
        "FRAUD" in label
        or probability >= 0.5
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

    if is_fraud:
        try:
            INCIDENT_DB.parent.mkdir(parents=True, exist_ok=True)

            incident_id = "INC-" + prediction_id.replace("PRED-", "")

            payload_json = json.dumps({
                "prediction_id": prediction_id,
                "district": payload.get("district"),
                "amount": payload.get("amount"),
                "hour": payload.get("hour"),
                "device_score": payload.get("device_score"),
                "fraud_probability": probability,
                "confidence": payload.get("confidence"),
                "source": "prediction_engine"
            }, default=str)

            with sqlite3.connect(INCIDENT_DB) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS incidents (
                        incident_id TEXT PRIMARY KEY,
                        incident_type TEXT,
                        transaction_id TEXT,
                        risk_score REAL,
                        risk_level TEXT,
                        status TEXT,
                        payload TEXT,
                        created_at TEXT,
                        updated_at TEXT
                    )
                """)

                existing = conn.execute(
                    "SELECT incident_id FROM incidents WHERE incident_id = ?",
                    (incident_id,)
                ).fetchone()

                if not existing:
                    risk_level = (
                        "CRITICAL" if risk_score > 95 else
                        "HIGH" if risk_score >= 85 else
                        "MEDIUM" if risk_score >= 60 else "LOW"
                    )

                    conn.execute("""
                        INSERT INTO incidents (
                            incident_id, incident_type, transaction_id,
                            risk_score, risk_level, status, payload,
                            created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        incident_id,
                        "PREDICTED_FRAUD",
                        str(transaction_id or ""),
                        risk_score,
                        risk_level,
                        "OPEN",
                        payload_json,
                        _now(),
                        _now()
                    ))

            result["incident"] = incident_id

        except Exception as exc:
            result["integration_errors"].append(
                "Incident: " + str(exc)
            )

    return result


def prediction_statistics():
    """Statistics from saved model predictions, not original dataset."""
    db = ROOT / "data" / "predictions.db"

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
                    SUM(CASE WHEN UPPER(prediction) LIKE '%FRAUD%' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN UPPER(prediction) NOT LIKE '%FRAUD%' THEN 1 ELSE 0 END),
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

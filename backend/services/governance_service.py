"""
Central AI Governance, Risk and Audit service.
Persistent SQLite storage for audit events and approvals.
"""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional


class GovernanceService:

    DB_PATH = Path(__file__).resolve().parents[1] / "data" / "predictions.db"
    _lock = Lock()
    MAX_EVENTS = 5000

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def _connect(cls):
        cls.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(cls.DB_PATH), timeout=30)
        conn.row_factory = sqlite3.Row
        return conn

    @classmethod
    def initialize_database(cls):
        with cls._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS governance_audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT UNIQUE,
                    timestamp TEXT NOT NULL,
                    event_type TEXT,
                    request_id TEXT,
                    agent TEXT,
                    action TEXT,
                    reason TEXT,
                    data_used TEXT,
                    model TEXT,
                    confidence REAL,
                    policy TEXT,
                    approval_required INTEGER,
                    approval_status TEXT,
                    final_action TEXT,
                    metadata TEXT
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_governance_events_request
                ON governance_audit_events(request_id)
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS governance_approvals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    approval_id TEXT UNIQUE,
                    request_id TEXT,
                    risk_score REAL,
                    risk_level TEXT,
                    policy TEXT,
                    requested_action TEXT,
                    requested_by TEXT,
                    status TEXT,
                    requested_at TEXT,
                    approved_by TEXT,
                    approved_at TEXT,
                    reason TEXT
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_governance_approvals_status
                ON governance_approvals(status)
            """)

    @staticmethod
    def _json_dump(value):
        return json.dumps(value, default=str)

    @staticmethod
    def _decode_event(row):
        item = dict(row)
        item["data_used"] = json.loads(item["data_used"]) if item["data_used"] else None
        item["metadata"] = json.loads(item["metadata"]) if item["metadata"] else {}
        item["approval_required"] = bool(item["approval_required"])
        return item

    @classmethod
    def _decode_approval(cls, row):
        return dict(row)

    # =========================================================
    # AUDIT LOG
    # =========================================================

    @classmethod
    def log_event(
        cls,
        *,
        event_type: str,
        agent: str,
        action: str,
        reason: str = "",
        data_used: Optional[Any] = None,
        model: str = "",
        confidence: Optional[float] = None,
        policy: str = "",
        approval_required: bool = False,
        approval_status: str = "not_required",
        final_action: str = "",
        request_id: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:

        timestamp = cls._timestamp()

        with cls._lock:
            with cls._connect() as conn:
                cursor = conn.execute("""
                    INSERT INTO governance_audit_events (
                        timestamp, event_type, request_id, agent, action,
                        reason, data_used, model, confidence, policy,
                        approval_required, approval_status, final_action, metadata
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    timestamp, event_type, request_id, agent, action,
                    reason, cls._json_dump(data_used) if data_used is not None else None,
                    model, confidence, policy, int(approval_required),
                    approval_status, final_action,
                    cls._json_dump(metadata or {})
                ))

                event_id = f"AIOS-AUDIT-{cursor.lastrowid:06d}"
                conn.execute("""
                    UPDATE governance_audit_events
                    SET event_id = ?
                    WHERE id = ?
                """, (event_id, cursor.lastrowid))

                conn.execute("""
                    DELETE FROM governance_audit_events
                    WHERE id NOT IN (
                        SELECT id FROM governance_audit_events
                        ORDER BY id DESC LIMIT ?
                    )
                """, (cls.MAX_EVENTS,))

                row = conn.execute("""
                    SELECT * FROM governance_audit_events WHERE id = ?
                """, (cursor.lastrowid,)).fetchone()

        return cls._decode_event(row)

    # =========================================================
    # GET EVENTS
    # =========================================================

    @classmethod
    def get_events(cls, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 100

        if limit <= 0:
            return []

        with cls._lock:
            with cls._connect() as conn:
                rows = conn.execute("""
                    SELECT * FROM governance_audit_events
                    ORDER BY id DESC LIMIT ?
                """, (limit,)).fetchall()

        return [cls._decode_event(row) for row in reversed(rows)]

    # =========================================================
    # REQUEST EVENTS
    # =========================================================

    @classmethod
    def get_request_events(cls, request_id: str) -> List[Dict[str, Any]]:
        if not request_id:
            return []

        with cls._lock:
            with cls._connect() as conn:
                rows = conn.execute("""
                    SELECT * FROM governance_audit_events
                    WHERE request_id = ?
                    ORDER BY id ASC
                """, (request_id,)).fetchall()

        return [cls._decode_event(row) for row in rows]

    # =========================================================
    # CLEAR AUDIT EVENTS
    # =========================================================

    @classmethod
    def clear_events(cls):
        with cls._lock:
            with cls._connect() as conn:
                conn.execute("DELETE FROM governance_audit_events")

        return {
            "success": True,
            "message": "AIOS audit trail cleared."
        }

    # =========================================================
    # RISK POLICY
    # =========================================================

    @staticmethod
    def risk_policy(risk_score: float) -> Dict[str, Any]:
        try:
            risk_score = float(risk_score)
        except (ValueError, TypeError):
            risk_score = 0.0

        risk_score = max(0.0, min(100.0, risk_score))

        if risk_score < 60:
            return {
                "risk_score": risk_score,
                "risk_level": "LOW",
                "decision": "AUTO",
                "approval_required": False,
                "policy": "LOW_RISK_AUTO_ACTION"
            }

        if risk_score < 85:
            return {
                "risk_score": risk_score,
                "risk_level": "MEDIUM",
                "decision": "RECOMMEND",
                "approval_required": False,
                "policy": "MEDIUM_RISK_RECOMMENDATION"
            }

        if risk_score <= 95:
            return {
                "risk_score": risk_score,
                "risk_level": "HIGH",
                "decision": "APPROVAL_REQUIRED",
                "approval_required": True,
                "policy": "HIGH_RISK_MANAGER_APPROVAL"
            }

        return {
            "risk_score": risk_score,
            "risk_level": "CRITICAL",
            "decision": "ESCALATE",
            "approval_required": True,
            "policy": "CRITICAL_RISK_CEO_ESCALATION"
        }

    # =========================================================
    # REQUEST APPROVAL
    # =========================================================

    @classmethod
    def request_approval(
        cls,
        *,
        request_id: str,
        risk_score: float,
        requested_action: str,
        requested_by: str = "AIOS"
    ) -> Dict[str, Any]:

        policy = cls.risk_policy(risk_score)

        status = "pending" if policy["approval_required"] else "not_required"
        requested_at = cls._timestamp()

        with cls._lock:
            with cls._connect() as conn:
                cursor = conn.execute("""
                    INSERT INTO governance_approvals (
                        request_id, risk_score, risk_level, policy,
                        requested_action, requested_by, status, requested_at,
                        approved_by, approved_at, reason
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, NULL)
                """, (
                    request_id, policy["risk_score"], policy["risk_level"],
                    policy["policy"], requested_action, requested_by,
                    status, requested_at
                ))

                approval_id = f"AIOS-APPROVAL-{cursor.lastrowid:06d}"
                conn.execute("""
                    UPDATE governance_approvals
                    SET approval_id = ?
                    WHERE id = ?
                """, (approval_id, cursor.lastrowid))

                row = conn.execute("""
                    SELECT * FROM governance_approvals WHERE id = ?
                """, (cursor.lastrowid,)).fetchone()

        return cls._decode_approval(row)

    # =========================================================
    # APPROVE
    # =========================================================

    @classmethod
    def approve(cls, approval_id: str, approved_by: str, reason: str = ""):
        with cls._lock:
            with cls._connect() as conn:
                row = conn.execute(
                    "SELECT * FROM governance_approvals WHERE approval_id = ?",
                    (approval_id,)
                ).fetchone()

                if row is None:
                    return {"success": False, "error": "Approval request not found."}

                current = dict(row)
                if current["status"] == "rejected":
                    return {"success": False, "error": "A rejected request cannot be approved."}

                if current["status"] == "pending":
                    conn.execute("""
                        UPDATE governance_approvals
                        SET status = 'approved', approved_by = ?,
                            approved_at = ?, reason = ?
                        WHERE approval_id = ? AND status = 'pending'
                    """, (approved_by, cls._timestamp(), reason, approval_id))

                approval_row = conn.execute(
                    "SELECT * FROM governance_approvals WHERE approval_id = ?",
                    (approval_id,)
                ).fetchone()
                approval = cls._decode_approval(approval_row)

        request_id = str(approval.get("request_id") or "")
        prediction_data = None

        # Synchronize the human decision to the saved prediction records.
        with cls._connect() as conn:
            try:
                row = conn.execute(
                    "SELECT * FROM predictions WHERE id = ?", (request_id,)
                ).fetchone()
                if row is not None:
                    prediction_data = dict(row)
                    conn.execute(
                        "UPDATE predictions SET review_status = 'APPROVED' WHERE id = ?",
                        (request_id,)
                    )
            except sqlite3.OperationalError:
                pass

            try:
                row = conn.execute(
                    "SELECT * FROM prediction_records WHERE prediction_id = ?",
                    (request_id,)
                ).fetchone()
                if row is not None:
                    if prediction_data is None:
                        prediction_data = dict(row)
                    conn.execute(
                        "UPDATE prediction_records SET review_status = 'APPROVED' WHERE prediction_id = ?",
                        (request_id,)
                    )
            except sqlite3.OperationalError:
                pass

        # Fallback to the immutable prediction context saved at approval request time.
        if prediction_data is None:
            try:
                import json
                with cls._connect() as conn:
                    context_row = conn.execute("""
                        SELECT payload_json
                        FROM governance_approval_context
                        WHERE approval_id = ? OR request_id = ?
                        LIMIT 1
                    """, (approval_id, request_id)).fetchone()

                if context_row:
                    raw_context = context_row["payload_json"]
                    prediction_data = (
                        json.loads(raw_context)
                        if isinstance(raw_context, str)
                        else dict(raw_context)
                    )
            except (sqlite3.Error, ValueError, TypeError, KeyError):
                prediction_data = None

        incident = None
        label = str((prediction_data or {}).get("prediction") or "").upper()
        is_fraud = (
            "FRAUD" in label
            and "NOT_FRAUD" not in label
            and "NOT FRAUD" not in label
            and "SAFE" not in label
        )

        if is_fraud and request_id:
            try:
                from services.incident_store import create as create_incident
                from services.incident_store import get as get_incident
            except ImportError:
                from backend.services.incident_store import create as create_incident
                from backend.services.incident_store import get as get_incident

            # Same deterministic ID used by the prediction integration history.
            incident_id = "INC-" + request_id.replace("PRED-", "")
            incident = get_incident(incident_id)

            if incident is None:
                risk_score = float(approval.get("risk_score") or 0)
                raw_transaction_id = (prediction_data or {}).get("transaction_id")
                try:
                    transaction_id = int(raw_transaction_id) if raw_transaction_id is not None else None
                except (ValueError, TypeError):
                    transaction_id = None

                incident = create_incident(
                    incident_type="APPROVED_FRAUD_PREDICTION",
                    transaction_id=transaction_id,
                    risk_score=risk_score,
                    risk_level=str(approval.get("risk_level") or "HIGH"),
                    status="OPEN",
                    incident_id=incident_id,
                    payload={
                        "source": "governance_approval",
                        "prediction_id": request_id,
                        "prediction": label,
                        "review_status": "APPROVED",
                        "district": (prediction_data or {}).get("district"),
                        "amount": (prediction_data or {}).get("amount"),
                        "fraud_probability": (prediction_data or {}).get("fraud_probability"),
                        "approved_by": approved_by,
                        "approval_id": approval_id
                    }
                )

        # Update the existing prediction notification after approval.
        try:
            with cls._connect() as conn:
                conn.execute("""
                    UPDATE prediction_notifications
                    SET notification_type = 'FRAUD_APPROVED',
                        message = ?
                    WHERE prediction_id = ?
                """, (
                    f"Fraud prediction approved by {approved_by}: {request_id}",
                    request_id
                ))
        except sqlite3.OperationalError:
            pass

        cls.log_event(
            event_type="FRAUD_APPROVED",
            agent="governance",
            action="approve_fraud_prediction",
            reason=reason or "Human approval granted.",
            request_id=request_id,
            approval_status="approved",
            final_action="INCIDENT_CREATED" if incident else "APPROVED_NO_INCIDENT",
            metadata={
                "approval_id": approval_id,
                "approved_by": approved_by,
                "incident_id": incident.get("incident_id") if incident else None
            }
        )

        return {
            "success": True,
            "approval": approval,
            "incident": incident,
            "incident_created": incident is not None
        }

    # =========================================================
    # REJECT
    # =========================================================

    @classmethod
    def reject(cls, approval_id: str, rejected_by: str, reason: str = ""):
        with cls._lock:
            with cls._connect() as conn:
                row = conn.execute(
                    "SELECT * FROM governance_approvals WHERE approval_id = ?",
                    (approval_id,)
                ).fetchone()

                if row is None:
                    return {"success": False, "error": "Approval request not found."}

                if row["status"] == "approved":
                    return {"success": False, "error": "An approved request cannot be rejected."}

                if row["status"] == "pending":
                    conn.execute("""
                        UPDATE governance_approvals
                        SET status = 'rejected', approved_by = ?,
                            approved_at = ?, reason = ?
                        WHERE approval_id = ? AND status = 'pending'
                    """, (rejected_by, cls._timestamp(), reason, approval_id))

                approval_row = conn.execute(
                    "SELECT * FROM governance_approvals WHERE approval_id = ?",
                    (approval_id,)
                ).fetchone()
                approval = cls._decode_approval(approval_row)

        request_id = str(approval.get("request_id") or "")
        with cls._connect() as conn:
            try:
                conn.execute(
                    "UPDATE predictions SET review_status = 'REJECTED' WHERE id = ?",
                    (request_id,)
                )
            except sqlite3.OperationalError:
                pass
            try:
                conn.execute(
                    "UPDATE prediction_records SET review_status = 'REJECTED' WHERE prediction_id = ?",
                    (request_id,)
                )
            except sqlite3.OperationalError:
                pass

        # Update the existing prediction notification after rejection.
        try:
            with cls._connect() as conn:
                conn.execute("""
                    UPDATE prediction_notifications
                    SET notification_type = 'FRAUD_REJECTED',
                        message = ?
                    WHERE prediction_id = ?
                """, (
                    f"Fraud prediction rejected by {rejected_by}: {request_id}",
                    request_id
                ))
        except sqlite3.OperationalError:
            pass

        cls.log_event(
            event_type="FRAUD_REJECTED",
            agent="governance",
            action="reject_fraud_prediction",
            reason=reason or "Human reviewer rejected the prediction.",
            request_id=request_id,
            approval_status="rejected",
            final_action="REJECTED_NO_INCIDENT",
            metadata={"approval_id": approval_id, "rejected_by": rejected_by}
        )

        return {"success": True, "approval": approval, "incident_created": False}

    # =========================================================
    # GET APPROVALS
    # =========================================================

    @classmethod
    def get_approvals(cls, status: Optional[str] = None):
        with cls._lock:
            with cls._connect() as conn:
                if status:
                    rows = conn.execute("""
                        SELECT * FROM governance_approvals
                        WHERE status = ?
                        ORDER BY id ASC
                    """, (status,)).fetchall()
                else:
                    rows = conn.execute("""
                        SELECT * FROM governance_approvals
                        ORDER BY id ASC
                    """).fetchall()

        return [cls._decode_approval(row) for row in rows]

    # =========================================================
    # GOVERNANCE SUMMARY
    # =========================================================

    @classmethod
    def summary(cls):
        events = cls.get_events()
        pending = len(cls.get_approvals("pending"))
        approved = len(cls.get_approvals("approved"))
        rejected = len(cls.get_approvals("rejected"))

        agents = sorted({
            event.get("agent")
            for event in events
            if event.get("agent")
        })

        return {
            "audit_events": len(events),
            "agents_observed": agents,
            "pending_approvals": pending,
            "approved_actions": approved,
            "rejected_actions": rejected
        }

    # =========================================================
    # RISK DECISION AUDIT EVENT
    # =========================================================

    @classmethod
    def log_risk_decision(
        cls,
        *,
        request_id: str,
        risk_result: dict,
        agent: str = "risk-governance"
    ):
        return cls.log_event(
            event_type="RISK_DECISION",
            agent=agent,
            action=risk_result.get("decision", "UNKNOWN"),
            reason="AIOS risk governance evaluated the transaction.",
            data_used=risk_result.get("components", {}),
            model="AIOS-Risk-Governance",
            confidence=None,
            policy=risk_result.get("policy", ""),
            approval_required=risk_result.get("approval_required", False),
            approval_status=(
                "pending" if risk_result.get("approval_required")
                else "not_required"
            ),
            final_action=risk_result.get("decision", ""),
            request_id=request_id,
            metadata={
                "risk_score": risk_result.get("risk_score"),
                "risk_level": risk_result.get("risk_level"),
                "reasons": risk_result.get("reasons", []),
                "transaction_id": risk_result.get("transaction_id")
            }
        )


# Create governance tables without modifying existing prediction data.
GovernanceService.initialize_database()

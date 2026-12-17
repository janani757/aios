"""
governance_service.py

Central AI Governance, Risk and Audit service for Enterprise AIOS.

Responsibilities:
- Record AIOS audit events
- Track agent/model/reason/data/policy/approval/action
- Calculate governance decisions from risk scores
- Manage human-in-the-loop approval state
- Produce executive-friendly audit summaries
"""

from datetime import datetime, timezone
from threading import Lock
from typing import Any, Dict, List, Optional


class GovernanceService:

    _events: List[Dict[str, Any]] = []
    _approvals: Dict[str, Dict[str, Any]] = {}
    _lock = Lock()

    MAX_EVENTS = 5000

    # =========================================================
    # TIMESTAMP
    # =========================================================

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(
            timezone.utc
        ).isoformat()

    # =========================================================
    # EVENT ID
    # =========================================================

    @staticmethod
    def _event_id() -> str:

        with GovernanceService._lock:

            number = len(
                GovernanceService._events
            ) + 1

        return f"AIOS-AUDIT-{number:06d}"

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

        event = {
            "event_id": cls._event_id(),
            "timestamp": cls._timestamp(),

            "event_type": event_type,

            "request_id": request_id,

            "agent": agent,
            "action": action,

            "reason": reason,

            "data_used": data_used,

            "model": model,

            "confidence": confidence,

            "policy": policy,

            "approval_required": approval_required,
            "approval_status": approval_status,

            "final_action": final_action,

            "metadata": metadata or {}
        }

        with cls._lock:

            cls._events.append(
                event
            )

            if len(cls._events) > cls.MAX_EVENTS:

                del cls._events[
                    :-cls.MAX_EVENTS
                ]

        return event

    # =========================================================
    # GET EVENTS
    # =========================================================

    @classmethod
    def get_events(
        cls,
        limit: int = 100
    ) -> List[Dict[str, Any]]:

        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 100

        if limit <= 0:
            return []

        with cls._lock:

            return list(
                cls._events[-limit:]
            )

    # =========================================================
    # REQUEST EVENTS
    # =========================================================

    @classmethod
    def get_request_events(
        cls,
        request_id: str
    ) -> List[Dict[str, Any]]:

        if not request_id:
            return []

        with cls._lock:

            return [
                event
                for event in cls._events
                if event.get(
                    "request_id"
                ) == request_id
            ]

    # =========================================================
    # CLEAR
    # =========================================================

    @classmethod
    def clear_events(cls):

        with cls._lock:

            cls._events.clear()

        return {
            "success": True,
            "message": "AIOS audit trail cleared."
        }

    # =========================================================
    # RISK POLICY
    # =========================================================

    @staticmethod
    def risk_policy(
        risk_score: float
    ) -> Dict[str, Any]:

        try:
            risk_score = float(
                risk_score
            )
        except (ValueError, TypeError):

            risk_score = 0.0

        risk_score = max(
            0.0,
            min(
                100.0,
                risk_score
            )
        )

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
    # APPROVAL REQUEST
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

        policy = cls.risk_policy(
            risk_score
        )

        approval_id = (
            f"AIOS-APPROVAL-"
            f"{len(cls._approvals) + 1:06d}"
        )

        approval = {
            "approval_id": approval_id,
            "request_id": request_id,
            "risk_score": policy["risk_score"],
            "risk_level": policy["risk_level"],
            "policy": policy["policy"],
            "requested_action": requested_action,
            "requested_by": requested_by,
            "status": (
                "pending"
                if policy["approval_required"]
                else "not_required"
            ),
            "requested_at": cls._timestamp(),
            "approved_by": None,
            "approved_at": None,
            "reason": None
        }

        with cls._lock:

            cls._approvals[
                approval_id
            ] = approval

        return approval

    # =========================================================
    # APPROVE
    # =========================================================

    @classmethod
    def approve(
        cls,
        approval_id: str,
        approved_by: str,
        reason: str = ""
    ) -> Dict[str, Any]:

        with cls._lock:

            approval = cls._approvals.get(
                approval_id
            )

            if not approval:

                return {
                    "success": False,
                    "error": "Approval request not found."
                }

            approval["status"] = "approved"
            approval["approved_by"] = approved_by
            approval["approved_at"] = cls._timestamp()
            approval["reason"] = reason

            return {
                "success": True,
                "approval": dict(approval)
            }

    # =========================================================
    # REJECT
    # =========================================================

    @classmethod
    def reject(
        cls,
        approval_id: str,
        rejected_by: str,
        reason: str = ""
    ) -> Dict[str, Any]:

        with cls._lock:

            approval = cls._approvals.get(
                approval_id
            )

            if not approval:

                return {
                    "success": False,
                    "error": "Approval request not found."
                }

            approval["status"] = "rejected"
            approval["approved_by"] = rejected_by
            approval["approved_at"] = cls._timestamp()
            approval["reason"] = reason

            return {
                "success": True,
                "approval": dict(approval)
            }

    # =========================================================
    # APPROVALS
    # =========================================================

    @classmethod
    def get_approvals(
        cls,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:

        with cls._lock:

            approvals = list(
                cls._approvals.values()
            )

        if status:

            approvals = [
                item
                for item in approvals
                if item.get(
                    "status"
                ) == status
            ]

        return approvals

    # =========================================================
    # GOVERNANCE SUMMARY
    # =========================================================

    @classmethod
    def summary(cls) -> Dict[str, Any]:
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

    # ========================================================
    # CREATE RISK DECISION AUDIT EVENT
    # ========================================================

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
            action=risk_result.get(
                "decision",
                "UNKNOWN"
            ),
            reason="AIOS risk governance evaluated the transaction.",
            data_used=risk_result.get(
                "components",
                {}
            ),
            model="AIOS-Risk-Governance",
            confidence=None,
            policy=risk_result.get(
                "policy",
                ""
            ),
            approval_required=risk_result.get(
                "approval_required",
                False
            ),
            approval_status=(
                "pending"
                if risk_result.get(
                    "approval_required"
                )
                else "not_required"
            ),
            final_action=risk_result.get(
                "decision",
                ""
            ),
            request_id=request_id,
            metadata={
                "risk_score": risk_result.get(
                    "risk_score"
                ),
                "risk_level": risk_result.get(
                    "risk_level"
                ),
                "reasons": risk_result.get(
                    "reasons",
                    []
                ),
                "transaction_id": risk_result.get(
                    "transaction_id"
                )
            }
        )

        return {
            "audit_events": len(events),
            "agents_observed": agents,
            "pending_approvals": pending,
            "approved_actions": approved,
            "rejected_actions": rejected
        }
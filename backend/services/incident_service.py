"""
incident_service.py

Enterprise incident and workflow service for Autonomous Enterprise AIOS.

Workflow:

DETECTED
    ↓
CREATED
    ↓
SECURITY_INVESTIGATION
    ↓
FINANCE_ANALYSIS
    ↓
OPERATIONS_CHECK
    ↓
RISK_DECISION
    ↓
APPROVAL_PENDING / MITIGATION
    ↓
VERIFICATION
    ↓
CLOSED
"""

from datetime import datetime, timezone
from threading import Lock
from typing import Any, Dict, List, Optional

from services.governance_service import GovernanceService


class IncidentService:

    _incidents: Dict[str, Dict[str, Any]] = {}
    _lock = Lock()

    # ========================================================
    # TIMESTAMP
    # ========================================================

    @staticmethod
    def _now() -> str:

        return datetime.now(
            timezone.utc
        ).isoformat()

    # ========================================================
    # INCIDENT ID
    # ========================================================

    @classmethod
    def _generate_id(cls) -> str:

        return (
            f"INC-"
            f"{len(cls._incidents) + 1:06d}"
        )

    # ========================================================
    # CREATE INCIDENT
    # ========================================================

    @classmethod
    def create_incident(
        cls,
        *,
        request_id: str,
        transaction: Dict[str, Any],
        risk_result: Dict[str, Any]
    ) -> Dict[str, Any]:

        with cls._lock:

            incident_id = cls._generate_id()

            transaction_id = transaction.get(
                "TransactionID"
            )

            incident = {
                "incident_id": incident_id,
                "request_id": request_id,
                "status": "CREATED",
                "created_at": cls._now(),

                "transaction": transaction,

                "risk": risk_result,

                "workflow": [],

                "security": {},
                "finance": {},
                "operations": {},

                "approval": None,

                "mitigation": None,

                "verification": None,

                "closed_at": None
            }

            cls._incidents[
                incident_id
            ] = incident

        cls._add_workflow_event(
            incident,
            "INCIDENT_CREATED",
            "Incident created from AIOS risk evaluation."
        )

        GovernanceService.log_event(
            event_type="INCIDENT_CREATED",
            agent="incident-manager",
            action="create_incident",
            reason=(
                "AIOS created an enterprise incident "
                "from a transaction risk evaluation."
            ),
            data_used={
                "transaction_id": transaction_id
            },
            policy=risk_result.get(
                "policy",
                ""
            ),
            approval_required=risk_result.get(
                "approval_required",
                False
            ),
            request_id=request_id,
            metadata={
                "incident_id": incident_id,
                "risk_score": risk_result.get(
                    "risk_score"
                )
            }
        )

        return incident

    # ========================================================
    # WORKFLOW EVENT
    # ========================================================

    @classmethod
    def _add_workflow_event(
        cls,
        incident: Dict[str, Any],
        event: str,
        description: str
    ):

        incident["workflow"].append({
            "timestamp": cls._now(),
            "event": event,
            "description": description
        })

    # ========================================================
    # SECURITY INVESTIGATION
    # ========================================================

    @classmethod
    def security_investigation(
        cls,
        incident_id: str,
        *,
        suspicious_ip: Optional[str] = None,
        suspicious_login: bool = False,
        device_risk: Optional[float] = None,
        notes: str = ""
    ) -> Dict[str, Any]:

        incident = cls.get_incident(
            incident_id
        )

        if not incident:

            return {
                "success": False,
                "error": "Incident not found."
            }

        findings = []

        if suspicious_ip:

            findings.append(
                f"Suspicious IP observed: {suspicious_ip}"
            )

        if suspicious_login:

            findings.append(
                "Suspicious login activity detected."
            )

        if device_risk is not None:

            try:

                device_value = float(
                    device_risk
                )

                if device_value <= 25:

                    findings.append(
                        "High device risk detected."
                    )

            except (ValueError, TypeError):
                pass

        if not findings:

            findings.append(
                "No additional security indicators supplied."
            )

        incident["status"] = (
            "SECURITY_INVESTIGATION"
        )

        incident["security"] = {
            "findings": findings,
            "notes": notes,
            "checked_at": cls._now()
        }

        cls._add_workflow_event(
            incident,
            "SECURITY_INVESTIGATION",
            "Security team investigated the incident."
        )

        GovernanceService.log_event(
            event_type="SECURITY_INVESTIGATION",
            agent="security",
            action="investigate",
            reason=(
                "Security investigation performed "
                "for an enterprise fraud incident."
            ),
            data_used={
                "findings": findings,
                "suspicious_ip": suspicious_ip,
                "suspicious_login": suspicious_login,
                "device_risk": device_risk
            },
            request_id=incident[
                "request_id"
            ],
            metadata={
                "incident_id": incident_id
            }
        )

        return {
            "success": True,
            "security": incident["security"]
        }

    # ========================================================
    # FINANCE EXPOSURE
    # ========================================================

    @classmethod
    def finance_analysis(
        cls,
        incident_id: str,
        *,
        transaction_amount: Any,
        prevented_amount: Any = 0,
        recovery_amount: Any = 0
    ) -> Dict[str, Any]:

        incident = cls.get_incident(
            incident_id
        )

        if not incident:

            return {
                "success": False,
                "error": "Incident not found."
            }

        try:
            transaction_amount = float(
                transaction_amount or 0
            )
        except (ValueError, TypeError):
            transaction_amount = 0.0

        try:
            prevented_amount = float(
                prevented_amount or 0
            )
        except (ValueError, TypeError):
            prevented_amount = 0.0

        try:
            recovery_amount = float(
                recovery_amount or 0
            )
        except (ValueError, TypeError):
            recovery_amount = 0.0

        potential_exposure = max(
            transaction_amount
            - prevented_amount
            - recovery_amount,
            0
        )

        incident["finance"] = {
            "transaction_amount": round(
                transaction_amount,
                2
            ),
            "prevented_amount": round(
                prevented_amount,
                2
            ),
            "recovery_amount": round(
                recovery_amount,
                2
            ),
            "potential_exposure": round(
                potential_exposure,
                2
            ),
            "analyzed_at": cls._now()
        }

        incident["status"] = (
            "FINANCE_ANALYSIS"
        )

        cls._add_workflow_event(
            incident,
            "FINANCE_ANALYSIS",
            "Finance calculated financial exposure."
        )

        GovernanceService.log_event(
            event_type="FINANCE_ANALYSIS",
            agent="finance",
            action="calculate_exposure",
            reason=(
                "Financial impact calculated for incident."
            ),
            data_used=incident["finance"],
            request_id=incident[
                "request_id"
            ],
            metadata={
                "incident_id": incident_id
            }
        )

        return {
            "success": True,
            "finance": incident["finance"]
        }

    # ========================================================
    # OPERATIONS CHECK
    # ========================================================

    @classmethod
    def operations_check(
        cls,
        incident_id: str,
        *,
        settlement_status: str = "UNKNOWN",
        settlement_released: bool = False,
        notes: str = ""
    ) -> Dict[str, Any]:

        incident = cls.get_incident(
            incident_id
        )

        if not incident:

            return {
                "success": False,
                "error": "Incident not found."
            }

        incident["operations"] = {
            "settlement_status": settlement_status,
            "settlement_released": (
                bool(settlement_released)
            ),
            "notes": notes,
            "checked_at": cls._now()
        }

        incident["status"] = (
            "OPERATIONS_CHECK"
        )

        cls._add_workflow_event(
            incident,
            "OPERATIONS_CHECK",
            "Operations checked settlement status."
        )

        GovernanceService.log_event(
            event_type="OPERATIONS_CHECK",
            agent="operations",
            action="check_settlement",
            reason=(
                "Operations validated incident settlement state."
            ),
            data_used=incident["operations"],
            request_id=incident[
                "request_id"
            ],
            metadata={
                "incident_id": incident_id
            }
        )

        return {
            "success": True,
            "operations": incident["operations"]
        }

    # ========================================================
    # ATTACH APPROVAL
    # ========================================================

    @classmethod
    def attach_approval(
        cls,
        incident_id: str,
        approval: Dict[str, Any]
    ) -> Dict[str, Any]:

        incident = cls.get_incident(
            incident_id
        )

        if not incident:

            return {
                "success": False,
                "error": "Incident not found."
            }

        incident["approval"] = approval

        if approval.get(
            "status"
        ) == "pending":

            incident["status"] = (
                "APPROVAL_PENDING"
            )

            cls._add_workflow_event(
                incident,
                "APPROVAL_PENDING",
                "Human approval is required."
            )

        else:

            incident["status"] = (
                "MITIGATION"
            )

        return {
            "success": True,
            "approval": approval
        }

    # ========================================================
    # MITIGATION
    # ========================================================

    @classmethod
    def mitigate(
        cls,
        incident_id: str,
        *,
        action: str,
        approved_by: str = "AIOS",
        dry_run: bool = True
    ) -> Dict[str, Any]:

        incident = cls.get_incident(
            incident_id
        )

        if not incident:

            return {
                "success": False,
                "error": "Incident not found."
            }

        approval = incident.get(
            "approval"
        )

        if (
            approval
            and approval.get(
                "status"
            ) == "pending"
        ):

            return {
                "success": False,
                "error": (
                    "Mitigation blocked because "
                    "human approval is still pending."
                )
            }

        incident["status"] = "MITIGATION"

        incident["mitigation"] = {
            "action": action,
            "approved_by": approved_by,
            "dry_run": bool(dry_run),
            "status": (
                "simulated"
                if dry_run
                else "executed"
            ),
            "executed_at": cls._now()
        }

        cls._add_workflow_event(
            incident,
            "MITIGATION",
            (
                "Mitigation recorded in "
                "simulation mode."
                if dry_run
                else
                "Mitigation executed."
            )
        )

        GovernanceService.log_event(
            event_type="MITIGATION",
            agent="executor",
            action=action,
            reason=(
                "AIOS performed or simulated "
                "an approved mitigation."
            ),
            data_used={
                "dry_run": dry_run,
                "action": action
            },
            approval_status=(
                approval.get("status")
                if approval
                else "not_required"
            ),
            final_action=action,
            request_id=incident[
                "request_id"
            ],
            metadata={
                "incident_id": incident_id
            }
        )

        return {
            "success": True,
            "mitigation": incident["mitigation"]
        }

    # ========================================================
    # VERIFICATION
    # ========================================================

    @classmethod
    def verify(
        cls,
        incident_id: str,
        *,
        successful: bool,
        notes: str = ""
    ) -> Dict[str, Any]:

        incident = cls.get_incident(
            incident_id
        )

        if not incident:

            return {
                "success": False,
                "error": "Incident not found."
            }

        incident["verification"] = {
            "successful": bool(successful),
            "notes": notes,
            "verified_at": cls._now()
        }

        incident["status"] = (
            "VERIFIED"
            if successful
            else "VERIFICATION_FAILED"
        )

        cls._add_workflow_event(
            incident,
            "VERIFICATION",
            (
                "Mitigation verified successfully."
                if successful
                else
                "Mitigation verification failed."
            )
        )

        GovernanceService.log_event(
            event_type="VERIFICATION",
            agent="verification",
            action="verify",
            reason=(
                "AIOS verified the incident mitigation result."
            ),
            data_used=incident["verification"],
            request_id=incident[
                "request_id"
            ],
            metadata={
                "incident_id": incident_id
            }
        )

        if successful:
            incident["status"] = "CLOSED"
            incident["closed_at"] = cls._now()

            cls._add_workflow_event(
                incident,
                "INCIDENT_CLOSED",
                "Incident successfully closed after verification."
            )

            GovernanceService.log_event(
                event_type="INCIDENT_CLOSED",
                agent="incident-manager",
                action="close",
                reason=(
                    "Incident closed after successful verification."
                ),
                request_id=incident[
                    "request_id"
                ],
                metadata={
                    "incident_id": incident_id
                }
            )

        return {
            "success": True,
            "incident": incident
        }

    # ========================================================
    # GET INCIDENT
    # ========================================================

    @classmethod
    def get_incident(
        cls,
        incident_id: str
    ) -> Optional[Dict[str, Any]]:

        with cls._lock:

            incident = cls._incidents.get(
                incident_id
            )

            if not incident:
                return None

            return incident

    # ========================================================
    # GET ALL
    # ========================================================

    @classmethod
    def get_incidents(
        cls,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:

        with cls._lock:

            incidents = list(
                cls._incidents.values()
            )

        if status:

            incidents = [
                item
                for item in incidents
                if item.get(
                    "status"
                ) == status
            ]

        return incidents
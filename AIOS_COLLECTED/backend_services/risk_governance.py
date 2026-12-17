"""
risk_governance.py

Enterprise AIOS Risk Governance Engine.

Uses available transaction signals to calculate a
normalized risk score and applies the governance policy:

< 60      -> AUTO
60 - 85   -> RECOMMEND
85 - 95   -> APPROVAL_REQUIRED
> 95      -> CRITICAL_ESCALATION
"""

from typing import Any, Dict, Optional

from services.governance_service import GovernanceService


class RiskGovernanceEngine:

    # ========================================================
    # SCORE HELPERS
    # ========================================================

    @staticmethod
    def _amount_score(
        amount: Any
    ) -> float:

        try:
            amount = float(amount or 0)
        except (ValueError, TypeError):
            amount = 0.0

        if amount >= 200000:
            return 30.0

        if amount >= 150000:
            return 24.0

        if amount >= 100000:
            return 18.0

        if amount >= 50000:
            return 10.0

        return 4.0

    @staticmethod
    def _device_score(
        device_score: Any
    ) -> float:

        try:
            value = float(
                device_score
            )
        except (ValueError, TypeError):
            value = 50.0

        # In your dataset a lower DeviceScore is more suspicious.
        if value <= 10:
            return 30.0

        if value <= 25:
            return 24.0

        if value <= 40:
            return 17.0

        if value <= 60:
            return 10.0

        return 4.0

    @staticmethod
    def _hour_score(
        hour: Any
    ) -> float:

        try:
            hour = int(hour)
        except (ValueError, TypeError):
            return 0.0

        # High-risk unusual hours.
        if hour <= 4 or hour >= 23:
            return 15.0

        if hour <= 6 or hour >= 21:
            return 9.0

        return 3.0

    @staticmethod
    def _fraud_score(
        fraud: Any
    ) -> float:

        try:
            fraud_value = int(
                fraud
            )
        except (ValueError, TypeError):
            fraud_value = 0

        return 25.0 if fraud_value == 1 else 0.0

    # ========================================================
    # CALCULATE TRANSACTION RISK
    # ========================================================

    @classmethod
    def calculate_transaction_risk(
        cls,
        transaction: Dict[str, Any]
    ) -> Dict[str, Any]:

        transaction = (
            transaction
            if isinstance(transaction, dict)
            else {}
        )

        amount_component = cls._amount_score(
            transaction.get("Amount")
        )

        device_component = cls._device_score(
            transaction.get("DeviceScore")
        )

        hour_component = cls._hour_score(
            transaction.get("Hour")
        )

        fraud_component = cls._fraud_score(
            transaction.get("Fraud")
        )

        score = (
            amount_component
            + device_component
            + hour_component
            + fraud_component
        )

        # Keep the score between 0 and 100.
        score = round(
            max(
                0.0,
                min(
                    100.0,
                    score
                )
            ),
            2
        )

        policy = GovernanceService.risk_policy(
            score
        )

        reasons = []

        if fraud_component > 0:
            reasons.append(
                "Transaction is already marked as fraud."
            )

        if amount_component >= 18:
            reasons.append(
                "Transaction amount is unusually high."
            )

        if device_component >= 24:
            reasons.append(
                "Device risk score is unusually suspicious."
            )

        if hour_component >= 9:
            reasons.append(
                "Transaction occurred during a high-risk hour."
            )

        if not reasons:
            reasons.append(
                "No major risk signal exceeded the configured thresholds."
            )

        return {
            "risk_score": score,
            "risk_level": policy["risk_level"],
            "decision": policy["decision"],
            "approval_required": policy[
                "approval_required"
            ],
            "policy": policy["policy"],
            "reasons": reasons,
            "components": {
                "amount": amount_component,
                "device": device_component,
                "hour": hour_component,
                "fraud": fraud_component
            },
            "transaction_id": transaction.get(
                "TransactionID"
            )
        }

    # ========================================================
    # GOVERN CURRENT REALTIME TRANSACTIONS
    # ========================================================

    @classmethod
    def evaluate_transactions(
        cls,
        transactions
    ):

        if not isinstance(
            transactions,
            list
        ):
            transactions = []

        results = []

        for transaction in transactions:

            if not isinstance(
                transaction,
                dict
            ):
                continue

            results.append(
                cls.calculate_transaction_risk(
                    transaction
                )
            )

        return results

    # ========================================================
    # EXECUTIVE RISK SUMMARY
    # ========================================================

    @classmethod
    def executive_summary(
        cls,
        transactions
    ):

        evaluations = (
            cls.evaluate_transactions(
                transactions
            )
        )

        if not evaluations:

            return {
                "overall_risk_score": 0.0,
                "overall_risk_level": "LOW",
                "critical_cases": 0,
                "approval_cases": 0,
                "recommended_cases": 0,
                "auto_cases": 0,
                "top_risk_transaction": None
            }

        scores = [
            item["risk_score"]
            for item in evaluations
        ]

        overall_score = round(
            max(scores),
            2
        )

        overall_policy = (
            GovernanceService.risk_policy(
                overall_score
            )
        )

        critical_cases = sum(
            1
            for item in evaluations
            if item["decision"] == "ESCALATE"
        )

        approval_cases = sum(
            1
            for item in evaluations
            if item["decision"]
            == "APPROVAL_REQUIRED"
        )

        recommended_cases = sum(
            1
            for item in evaluations
            if item["decision"]
            == "RECOMMEND"
        )

        auto_cases = sum(
            1
            for item in evaluations
            if item["decision"] == "AUTO"
        )

        highest = max(
            evaluations,
            key=lambda x: x["risk_score"]
        )

        return {
            "overall_risk_score": overall_score,
            "overall_risk_level": (
                overall_policy["risk_level"]
            ),
            "critical_cases": critical_cases,
            "approval_cases": approval_cases,
            "recommended_cases": recommended_cases,
            "auto_cases": auto_cases,
            "top_risk_transaction": highest,
            "evaluations": evaluations
        }

    # ========================================================
    # APPROVAL CREATION
    # ========================================================

    @classmethod
    def create_approval_if_required(
        cls,
        evaluation: Dict[str, Any],
        request_id: str = ""
    ) -> Optional[Dict[str, Any]]:

        if not evaluation.get(
            "approval_required"
        ):

            return None

        requested_action = (
            "Investigate and mitigate "
            f"transaction "
            f"{evaluation.get('transaction_id')}"
        )

        return (
            GovernanceService
            .request_approval(
                request_id=request_id,
                risk_score=evaluation.get(
                    "risk_score",
                    0
                ),
                requested_action=requested_action,
                requested_by="AIOS Risk Governance"
            )
        )
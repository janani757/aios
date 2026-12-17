"""
services/customer_risk_service.py

Customer / Transaction Risk Profiling Engine.

Risk levels:

0 - 39    LOW
40 - 64   MEDIUM
65 - 84   HIGH
85 - 100  CRITICAL

Uses:
- Amount
- DeviceScore
- Hour
- Fraud
- IsolationForest anomaly score

When CustomerID is unavailable, TransactionID is used
as the entity identifier. No fake customer identity is created.
"""

import os
from typing import Any, Dict

import numpy as np
import pandas as pd

from services.fraud_intelligence_service import (
    FraudIntelligenceService
)


# ============================================================
# DATA PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

FRAUD_FILE = os.path.join(
    BASE_DIR,
    "data",
    "fraud.csv"
)


class CustomerRiskService:

    # ========================================================
    # LOAD DATA
    # ========================================================

    @staticmethod
    def _load_data() -> pd.DataFrame:

        if not os.path.exists(FRAUD_FILE):

            raise FileNotFoundError(
                f"Fraud dataset not found: {FRAUD_FILE}"
            )

        return pd.read_csv(
            FRAUD_FILE
        )

    # ========================================================
    # SAFE FLOAT
    # ========================================================

    @staticmethod
    def _float(
        value: Any,
        default: float = 0.0
    ) -> float:

        try:
            return float(value)
        except (
            ValueError,
            TypeError
        ):
            return default

    # ========================================================
    # SAFE INT
    # ========================================================

    @staticmethod
    def _int(
        value: Any,
        default: int = 0
    ) -> int:

        try:
            return int(float(value))
        except (
            ValueError,
            TypeError
        ):
            return default

    # ========================================================
    # ENTITY IDENTIFIER
    # ========================================================

    @staticmethod
    def _get_entity(
        transaction: Dict[str, Any]
    ):

        customer_fields = [
            "CustomerID",
            "CustomerId",
            "Customer",
            "AccountID",
            "AccountId"
        ]

        for field in customer_fields:

            value = transaction.get(
                field
            )

            if (
                value is not None
                and str(value).strip() != ""
            ):

                return (
                    value,
                    "customer"
                )

        return (
            transaction.get(
                "TransactionID"
            ),
            "transaction"
        )

    # ========================================================
    # CALCULATE SINGLE RISK
    # ========================================================

    @classmethod
    def calculate_risk(
        cls,
        transaction: Dict[str, Any],
        anomaly_score: float = 0.0
    ) -> Dict[str, Any]:

        if not isinstance(
            transaction,
            dict
        ):

            transaction = {}

        amount = cls._float(
            transaction.get(
                "Amount"
            )
        )

        device_score = cls._float(
            transaction.get(
                "DeviceScore",
                50
            ),
            50
        )

        hour = cls._int(
            transaction.get(
                "Hour",
                12
            ),
            12
        )

        fraud = cls._int(
            transaction.get(
                "Fraud",
                0
            ),
            0
        )

        anomaly_score = cls._float(
            anomaly_score
        )

        # ====================================================
        # AMOUNT RISK
        # ====================================================

        if amount >= 200000:
            amount_risk = 25.0

        elif amount >= 150000:
            amount_risk = 20.0

        elif amount >= 100000:
            amount_risk = 15.0

        elif amount >= 50000:
            amount_risk = 8.0

        else:
            amount_risk = 3.0

        # ====================================================
        # DEVICE RISK
        # ====================================================
        # Lower DeviceScore is treated as more suspicious
        # according to the current dataset convention.
        # ====================================================

        if device_score <= 10:
            device_risk = 25.0

        elif device_score <= 25:
            device_risk = 20.0

        elif device_score <= 40:
            device_risk = 14.0

        elif device_score <= 60:
            device_risk = 8.0

        else:
            device_risk = 3.0

        # ====================================================
        # TIME RISK
        # ====================================================

        if hour <= 4 or hour >= 23:
            hour_risk = 15.0

        elif hour <= 6 or hour >= 21:
            hour_risk = 10.0

        else:
            hour_risk = 3.0

        # ====================================================
        # KNOWN FRAUD
        # ====================================================

        fraud_risk = (
            25.0
            if fraud == 1
            else 0.0
        )

        # ====================================================
        # ANOMALY CONTRIBUTION
        # ====================================================

        anomaly_component = max(
            0.0,
            min(
                10.0,
                abs(anomaly_score) * 5.0
            )
        )

        # ====================================================
        # TOTAL RISK
        # ====================================================

        total = round(
            min(
                100.0,
                amount_risk
                + device_risk
                + hour_risk
                + fraud_risk
                + anomaly_component
            ),
            2
        )

        # ====================================================
        # LEVEL
        # ====================================================

        if total >= 85:

            risk_level = "CRITICAL"

        elif total >= 65:

            risk_level = "HIGH"

        elif total >= 40:

            risk_level = "MEDIUM"

        else:

            risk_level = "LOW"

        # ====================================================
        # REASONS
        # ====================================================

        reasons = []

        if amount_risk >= 15:

            reasons.append(
                "High transaction value"
            )

        if device_risk >= 20:

            reasons.append(
                "Suspicious device score"
            )

        if hour_risk >= 10:

            reasons.append(
                "Unusual transaction hour"
            )

        if fraud == 1:

            reasons.append(
                "Transaction is marked as fraud"
            )

        if anomaly_component >= 5:

            reasons.append(
                "Transaction shows anomalous behavior"
            )

        if not reasons:

            reasons.append(
                "No major risk indicators detected"
            )

        entity_id, entity_type = (
            cls._get_entity(
                transaction
            )
        )

        return {

            "entity_id":
                entity_id,

            "entity_type":
                entity_type,

            "transaction_id":
                transaction.get(
                    "TransactionID"
                ),

            "risk_score":
                total,

            "risk_level":
                risk_level,

            "known_fraud":
                fraud,

            "amount":
                amount,

            "device_score":
                device_score,

            "hour":
                hour,

            "anomaly_score":
                round(
                    anomaly_score,
                    4
                ),

            "district":
                transaction.get(
                    "District"
                ),

            "payment_method":
                transaction.get(
                    "PaymentMethod"
                ),

            "reasons":
                reasons,

            "components": {

                "amount":
                    round(
                        amount_risk,
                        2
                    ),

                "device":
                    round(
                        device_risk,
                        2
                    ),

                "hour":
                    round(
                        hour_risk,
                        2
                    ),

                "fraud":
                    round(
                        fraud_risk,
                        2
                    ),

                "anomaly":
                    round(
                        anomaly_component,
                        2
                    )
            }
        }

    # ========================================================
    # BUILD PROFILES
    # ========================================================

    @classmethod
    def get_profiles(
        cls,
        limit: int = 50
    ) -> Dict[str, Any]:

        df = cls._load_data()

        if df.empty:

            return {
                "status": "completed",
                "count": 0,
                "profiles": [],
                "risk_distribution": {
                    "LOW": 0,
                    "MEDIUM": 0,
                    "HIGH": 0,
                    "CRITICAL": 0
                },
                "entity_mode": "transaction"
            }

        # ----------------------------------------------------
        # ANOMALY DETECTION
        # ----------------------------------------------------

        anomaly_result = (
            FraudIntelligenceService
            .detect_anomalies(
                limit=len(df)
            )
        )

        anomaly_map = {}

        for item in anomaly_result.get(
            "anomalies",
            []
        ):

            transaction_id = item.get(
                "transaction_id"
            )

            anomaly_map[
                transaction_id
            ] = item.get(
                "anomaly_score",
                0.0
            )

        # ----------------------------------------------------
        # BUILD PROFILES
        # ----------------------------------------------------

        profiles = []

        records = df.to_dict(
            orient="records"
        )

        for transaction in records:

            transaction_id = (
                transaction.get(
                    "TransactionID"
                )
            )

            anomaly_score = (
                anomaly_map.get(
                    transaction_id,
                    0.0
                )
            )

            profile = cls.calculate_risk(
                transaction=transaction,
                anomaly_score=anomaly_score
            )

            profiles.append(
                profile
            )

        # Highest risk first
        profiles.sort(
            key=lambda item: item.get(
                "risk_score",
                0.0
            ),
            reverse=True
        )

        # ----------------------------------------------------
        # SAFE LIMIT
        # ----------------------------------------------------

        try:
            limit = int(limit)
        except (
            ValueError,
            TypeError
        ):
            limit = 50

        if limit <= 0:
            limit = 50

        # Keep a reasonable safety ceiling.
        limit = min(
            limit,
            len(profiles)
        )

        profiles = profiles[
            :limit
        ]

        # ----------------------------------------------------
        # DISTRIBUTION
        # ----------------------------------------------------

        distribution = {
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0,
            "CRITICAL": 0
        }

        for profile in profiles:

            risk_level = profile.get(
                "risk_level"
            )

            if risk_level in distribution:

                distribution[
                    risk_level
                ] += 1

        # ----------------------------------------------------
        # ENTITY MODE
        # ----------------------------------------------------

        has_customer_id = any(
            profile.get(
                "entity_type"
            ) == "customer"
            for profile in profiles
        )

        entity_mode = (
            "customer"
            if has_customer_id
            else "transaction"
        )

        return {

            "status":
                "completed",

            "count":
                len(profiles),

            "profiles":
                profiles,

            "risk_distribution":
                distribution,

            "entity_mode":
                entity_mode
        }

    # ========================================================
    # TOP RISKS
    # ========================================================

    @classmethod
    def top_risks(
        cls,
        limit: int = 10
    ):

        result = cls.get_profiles(
            limit=limit
        )

        return {

            "status":
                result.get(
                    "status"
                ),

            "count":
                result.get(
                    "count",
                    0
                ),

            "profiles":
                result.get(
                    "profiles",
                    []
                )
        }

    # ========================================================
    # SUMMARY
    # ========================================================

    @classmethod
    def summary(
        cls
    ):

        # Use the full dataset for the summary.
        result = cls.get_profiles(
            limit=1000000
        )

        profiles = result.get(
            "profiles",
            []
        )

        if not profiles:

            return {

                "status":
                    "completed",

                "total_entities":
                    0,

                "average_risk":
                    0.0,

                "highest_risk":
                    None,

                "distribution":
                    {
                        "LOW": 0,
                        "MEDIUM": 0,
                        "HIGH": 0,
                        "CRITICAL": 0
                    },

                "entity_mode":
                    "transaction"
            }

        scores = np.array(
            [
                cls._float(
                    profile.get(
                        "risk_score",
                        0
                    )
                )
                for profile in profiles
            ],
            dtype=float
        )

        highest_risk = max(
            profiles,
            key=lambda item: item.get(
                "risk_score",
                0.0
            )
        )

        return {

            "status":
                "completed",

            "total_entities":
                len(profiles),

            "average_risk":
                round(
                    float(
                        np.mean(scores)
                    ),
                    2
                ),

            "highest_risk":
                highest_risk,

            "distribution":
                result.get(
                    "risk_distribution",
                    {}
                ),

            "entity_mode":
                result.get(
                    "entity_mode",
                    "transaction"
                )
        }
"""
fraud_intelligence_service.py

Fraud Trend Prediction + Advanced Anomaly Detection.

Uses the existing fraud.csv dataset.

Outputs:
- fraud trend: INCREASE / DECREASE / STABLE
- trend percentage
- anomaly score for transactions
- anomaly reasons
- high-risk transactions
"""

import os
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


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


class FraudIntelligenceService:

    # ========================================================
    # LOAD DATA
    # ========================================================

    @staticmethod
    def _load_data():

        if not os.path.exists(FRAUD_FILE):
            raise FileNotFoundError(
                f"Fraud dataset not found: {FRAUD_FILE}"
            )

        df = pd.read_csv(
            FRAUD_FILE
        )

        return df

    # ========================================================
    # PREPARE FEATURES
    # ========================================================

    @staticmethod
    def _prepare_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:

        feature_names = [
            "Amount",
            "Hour",
            "DeviceScore"
        ]

        available = [
            x
            for x in feature_names
            if x in df.columns
        ]

        if not available:
            return pd.DataFrame()

        features = df[
            available
        ].copy()

        for column in available:

            features[column] = pd.to_numeric(
                features[column],
                errors="coerce"
            )

        features = features.fillna(
            features.median(
                numeric_only=True
            )
        )

        return features

    # ========================================================
    # TREND PREDICTION
    # ========================================================

    @classmethod
    def predict_fraud_trend(
        cls
    ) -> Dict[str, Any]:

        df = cls._load_data()

        if "Fraud" not in df.columns:
            return {
                "status": "failed",
                "error": (
                    "Fraud column not found."
                )
            }

        if len(df) < 20:
            return {
                "status": "failed",
                "error": (
                    "Not enough transactions "
                    "for trend analysis."
                )
            }

        fraud_series = (
            pd.to_numeric(
                df["Fraud"],
                errors="coerce"
            )
            .fillna(0)
            .astype(int)
        )

        # Use transaction order as the available
        # temporal sequence when no timestamp exists.
        window = max(
            10,
            len(fraud_series) // 10
        )

        recent = fraud_series.tail(
            window
        )

        previous = fraud_series.iloc[
            max(
                0,
                len(fraud_series) - (2 * window)
            ):
            len(fraud_series) - window
        ]

        recent_rate = (
            float(recent.mean())
            * 100
        )

        previous_rate = (
            float(previous.mean())
            * 100
            if len(previous) > 0
            else recent_rate
        )

        change = round(
            recent_rate
            - previous_rate,
            2
        )

        # Avoid pretending this is a time-series forecast
        # when the dataset contains no timestamp field.
        if change >= 2:
            trend = "INCREASE"

        elif change <= -2:
            trend = "DECREASE"

        else:
            trend = "STABLE"

        return {
            "status": "completed",

            "trend": trend,

            "recent_fraud_rate": round(
                recent_rate,
                2
            ),

            "previous_fraud_rate": round(
                previous_rate,
                2
            ),

            "change_percentage_points": change,

            "window_size": int(
                window
            ),

            "method": (
                "rolling transaction-order "
                "comparison; no timestamp field used"
            )
        }

    # ========================================================
    # ANOMALY DETECTION
    # ========================================================

    @classmethod
    def detect_anomalies(
        cls,
        limit: int = 20
    ) -> Dict[str, Any]:

        df = cls._load_data()

        features = cls._prepare_features(
            df
        )

        if features.empty:

            return {
                "status": "failed",
                "error": (
                    "No usable numerical "
                    "transaction features."
                )
            }

        model = IsolationForest(
            n_estimators=200,
            contamination=0.05,
            random_state=42
        )

        model.fit(
            features
        )

        predictions = model.predict(
            features
        )

        raw_scores = (
            -model.decision_function(
                features
            )
        )

        results = df.copy()

        results[
            "_anomaly"
        ] = predictions

        results[
            "_anomaly_score"
        ] = raw_scores

        anomalies = results[
            results["_anomaly"] == -1
        ].copy()

        if anomalies.empty:

            return {
                "status": "completed",
                "count": 0,
                "anomalies": []
            }

        # Higher score = more unusual.
        anomalies = anomalies.sort_values(
            "_anomaly_score",
            ascending=False
        )

        output = []

        for _, row in anomalies.head(
            max(1, int(limit))
        ).iterrows():

            amount = float(
                row.get(
                    "Amount",
                    0
                )
            )

            device_score = float(
                row.get(
                    "DeviceScore",
                    50
                )
            )

            hour = int(
                row.get(
                    "Hour",
                    12
                )
            )

            reasons = []

            if amount >= 150000:
                reasons.append(
                    "Unusually high transaction amount"
                )

            if device_score <= 25:
                reasons.append(
                    "Suspicious device score"
                )

            if hour <= 4 or hour >= 23:
                reasons.append(
                    "Unusual transaction hour"
                )

            if not reasons:
                reasons.append(
                    "Combined transaction pattern is anomalous"
                )

            output.append({
                "transaction_id": (
                    row.get(
                        "TransactionID"
                    )
                ),
                "district": (
                    row.get(
                        "District"
                    )
                ),
                "amount": amount,
                "payment_method": (
                    row.get(
                        "PaymentMethod"
                    )
                ),
                "hour": hour,
                "device_score": device_score,
                "known_fraud": int(
                    row.get(
                        "Fraud",
                        0
                    )
                ),
                "anomaly_score": round(
                    float(
                        row["_anomaly_score"]
                    ),
                    4
                ),
                "reasons": reasons
            })

        return {
            "status": "completed",
            "count": len(output),
            "anomalies": output,
            "method": "IsolationForest"
        }

    # ========================================================
    # COMBINED INTELLIGENCE
    # ========================================================

    @classmethod
    def get_intelligence(
        cls
    ) -> Dict[str, Any]:

        trend = (
            cls.predict_fraud_trend()
        )

        anomalies = (
            cls.detect_anomalies()
        )

        return {
            "trend": trend,
            "anomaly_detection": anomalies
        }
from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent
FRAUD_FILE = PROJECT_DIR / "data" / "fraud.csv"
DB_PATH = BACKEND_DIR / "data" / "predictions.db"


class FraudService:

    @staticmethod
    def load_data():
        """Keep the original CSV available for legacy investigation only."""
        if not FRAUD_FILE.exists():
            raise FileNotFoundError(f"Dataset not found: {FRAUD_FILE}")

        import pandas as pd
        return pd.read_csv(FRAUD_FILE)

    @staticmethod
    def _rows():
        if not DB_PATH.exists():
            return []

        with sqlite3.connect(str(DB_PATH), timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            tables = {
                row[0] for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }

            merged = {}

            for table in ("predictions", "prediction_records"):
                if table not in tables:
                    continue

                for raw in conn.execute(f'SELECT * FROM "{table}"'):
                    item = dict(raw)
                    rid = item.get("id") or item.get("prediction_id")
                    if not rid:
                        continue

                    current = merged.setdefault(str(rid), {})
                    for key, value in item.items():
                        if value is not None:
                            current[key] = value

            return sorted(
                merged.values(),
                key=lambda x: str(x.get("created_at") or ""),
                reverse=True
            )

    @staticmethod
    def _is_fraud(value):
        label = str(value or "").strip().upper()
        label = label.replace("-", "_").replace(" ", "_")
        return (
            "FRAUD" in label
            and "NOT_FRAUD" not in label
            and "SAFE" not in label
        )

    @staticmethod
    def _is_safe(value):
        label = str(value or "").strip().upper().replace(" ", "_")
        return label in {"SAFE", "PREDICTED_SAFE", "NOT_FRAUD", "0", "FALSE"}

    @staticmethod
    def _amount(value):
        try:
            amount = float(value)
            if amount < 0 or amount != amount or amount == float("inf"):
                return 0.0
            return amount
        except (TypeError, ValueError):
            return 0.0

    @classmethod
    def dashboard(cls) -> dict[str, Any]:
        rows = cls._rows()
        total = len(rows)
        fraud_rows = [r for r in rows if cls._is_fraud(r.get("prediction"))]
        safe_rows = [r for r in rows if cls._is_safe(r.get("prediction"))]
        fraud_count = len(fraud_rows)
        classified = fraud_count + len(safe_rows)
        exposure = sum(cls._amount(r.get("amount")) for r in fraud_rows)

        customers = {
            str(r.get("customer_id")).strip()
            for r in rows
            if r.get("customer_id")
            and str(r.get("customer_id")).strip().upper()
            not in {"UNKNOWN", "N/A", "NONE", "NULL", "CUST-000000"}
        }

        rate = (fraud_count / classified * 100) if classified else 0.0

        return {
            "success": True,
            "data_source": "live_application_predictions",
            "historical_dataset_used": False,
            "transactions": total,
            "frauds": fraud_count,
            "fraud_rate": round(rate, 2),
            "risk_score": round(rate, 2),
            "fraud_percentage": round(rate, 2),
            "revenue_saved": 0,
            "fraud_exposure": round(exposure, 2),
            "customers": len(customers),
            "safe_predictions": len(safe_rows),
            "pending_reviews": sum(
                1 for r in rows
                if str(r.get("review_status") or "").upper()
                in {"PENDING", "PENDING_REVIEW", "UNDER_REVIEW"}
            )
        }

    @classmethod
    def get_stats(cls):
        return cls.dashboard()

    @classmethod
    def district_data(cls):
        grouped = {}

        for row in cls._rows():
            district = str(row.get("district") or "Unknown").strip()
            item = grouped.setdefault(district, {
                "District": district,
                "district": district,
                "transactions": 0,
                "frauds": 0,
                "safe": 0,
                "total_amount": 0.0
            })

            item["transactions"] += 1
            item["total_amount"] += cls._amount(row.get("amount"))

            if cls._is_fraud(row.get("prediction")):
                item["frauds"] += 1
            elif cls._is_safe(row.get("prediction")):
                item["safe"] += 1

        result = []

        for item in grouped.values():
            classified = item["frauds"] + item["safe"]
            rate = item["frauds"] / classified * 100 if classified else 0
            item["risk"] = round(rate, 2)
            item["fraud_rate"] = round(rate, 2)
            item["total_amount"] = round(item["total_amount"], 2)
            item["fraud"] = item["frauds"]
            result.append(item)

        return sorted(
            result,
            key=lambda x: (x["frauds"], x["risk"]),
            reverse=True
        )

    @classmethod
    def top_districts(cls):
        return cls.district_data()[:10]

    @classmethod
    def recent_alerts(cls, limit=10):
        alerts = []

        for row in cls._rows():
            if not cls._is_fraud(row.get("prediction")):
                continue

            alerts.append({
                "transaction_id": row.get("transaction_id"),
                "TransactionID": row.get("transaction_id"),
                "district": row.get("district") or "Unknown",
                "District": row.get("district") or "Unknown",
                "amount": cls._amount(row.get("amount")),
                "Amount": cls._amount(row.get("amount")),
                "prediction_id": row.get("id") or row.get("prediction_id"),
                "fraud_probability": row.get("fraud_probability"),
                "review_status": row.get("review_status"),
                "type": "Model-predicted fraud",
                "message": "Model-predicted fraud requires verification."
            })

            if len(alerts) >= limit:
                break

        return alerts

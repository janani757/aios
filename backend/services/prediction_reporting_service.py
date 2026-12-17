import math
import os
import sqlite3
from collections import defaultdict
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "predictions.db"
MAX_TRANSACTION_AMOUNT = float(os.getenv("AIOS_MAX_TRANSACTION_AMOUNT", "100000000"))


def _label(value):
    return str(value or "").strip().upper().replace(" ", "_").replace("-", "_")


def _is_fraud(value):
    label = _label(value)
    if label in {"1", "TRUE"}:
        return True
    return "FRAUD" in label and "NOT_FRAUD" not in label and "SAFE" not in label


def _is_safe(value):
    return _label(value) in {"SAFE", "PREDICTED_SAFE", "NOT_FRAUD", "0", "FALSE"}


def _number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _probability(value):
    result = _number(value)
    if result is None:
        return None
    if result > 1:
        result /= 100.0
    return max(0.0, min(1.0, result))


def _valid_amount(value):
    amount = _number(value)
    if amount is None or amount < 0 or amount > MAX_TRANSACTION_AMOUNT:
        return False, None
    return True, amount


class PredictionReportingService:
    """Single source of truth: predictions created by this application only."""

    @classmethod
    def _read_live_records(cls):
        if not DB_PATH.exists():
            return [], False
        connection = sqlite3.connect(str(DB_PATH), timeout=30)
        connection.row_factory = sqlite3.Row
        merged = {}
        try:
            tables = {
                row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            for table in ("predictions", "prediction_records"):
                if table not in tables:
                    continue
                rows = connection.execute(f'SELECT * FROM "{table}"').fetchall()
                for raw in rows:
                    item = dict(raw)
                    record_id = item.get("id") or item.get("prediction_id")
                    if record_id in (None, ""):
                        continue
                    record_id = str(record_id)
                    current = merged.setdefault(record_id, {"id": record_id, "source_tables": []})
                    for key, value in item.items():
                        if value is not None and value != "":
                            current[key] = value
                    if table not in current["source_tables"]:
                        current["source_tables"].append(table)
            records = []
            for record_id, item in merged.items():
                item["id"] = record_id
                item["prediction_id"] = record_id
                item["transaction_id"] = item.get("transaction_id")
                item["district"] = str(item.get("district") or "Unknown").strip() or "Unknown"
                item["prediction"] = str(item.get("prediction") or "UNKNOWN").strip().upper()
                item["is_predicted_fraud"] = _is_fraud(item["prediction"])
                item["is_predicted_safe"] = _is_safe(item["prediction"])
                item["fraud_probability"] = _probability(item.get("fraud_probability"))
                item["confidence"] = _probability(item.get("confidence"))
                valid, amount = _valid_amount(item.get("amount"))
                item["amount_valid"] = valid
                item["valid_amount"] = amount
                item["amount"] = amount if valid else item.get("amount")
                item["review_status"] = str(item.get("review_status") or "UNKNOWN").upper()

                # SAFE predictions never require fraud review.
                if item.get("is_predicted_safe"):
                    item["review_status"] = "NOT_REQUIRED"

                # Keep existing human decisions; normalize only missing/default fraud status.
                elif (
                    item.get("is_predicted_fraud")
                    and item["review_status"] in {"", "UNKNOWN", "PENDING"}
                ):
                    item["review_status"] = "PENDING_REVIEW"
                item["created_at"] = str(item.get("created_at") or "")
                records.append(item)
            records.sort(key=lambda row: row.get("created_at", ""), reverse=True)
            return records, True
        finally:
            connection.close()

    @classmethod
    def get_records(cls, limit=1000, query=None):
        records, available = cls._read_live_records()
        try:
            limit = max(1, min(int(limit), 10000))
        except (TypeError, ValueError):
            limit = 1000
        if query:
            needle = str(query).strip().lower()
            records = [row for row in records if needle in " ".join(str(row.get(key) or "") for key in ("id", "transaction_id", "district", "prediction")).lower()]
        return {"success": True, "data_source": "live_application_predictions", "database_available": available, "total": len(records), "records": records[:limit]}

    @classmethod
    def get_overlay(cls):
        records, available = cls._read_live_records()
        total = len(records)
        safe_count = sum(1 for row in records if row["is_predicted_safe"])
        fraud_rows = [row for row in records if row["is_predicted_fraud"]]
        safe_rows = [row for row in records if row["is_predicted_safe"]]
        other_count = total - len(fraud_rows) - len(safe_rows)
        pending_count = sum(1 for row in records if row["review_status"] in {"PENDING", "PENDING_REVIEW", "PENDING_APPROVAL", "UNDER_REVIEW"})
        valid_amount_rows = [row for row in records if row["amount_valid"]]
        valid_amount_total = sum(float(row["valid_amount"]) for row in valid_amount_rows)
        safe_amount_total = sum(float(row["valid_amount"]) for row in safe_rows if row["amount_valid"])
        fraud_amount_total = sum(float(row["valid_amount"]) for row in fraud_rows if row["amount_valid"])
        invalid_amount_count = total - len(valid_amount_rows)
        probabilities = [row["fraud_probability"] for row in records if row["fraud_probability"] is not None]
        average_probability = (sum(probabilities) / len(probabilities)) if probabilities else None

        districts = defaultdict(lambda: {
            "district": "", "total_predictions": 0, "predicted_fraud": 0,
            "safe_predictions": 0, "other_predictions": 0,
            "pending_review": 0, "valid_amount_total": 0.0,
            "valid_amount_count": 0, "predicted_fraud_amount": 0.0,
            "_probability_total": 0.0, "_probability_count": 0,
            "latest_prediction": None, "top_payment_method": None,
            "_payments": defaultdict(int)
        })
        customer_ids = set()
        for row in records:
            district = row["district"]
            item = districts[district]
            item["district"] = district
            item["total_predictions"] += 1
            if row["is_predicted_fraud"]:
                item["predicted_fraud"] += 1
                if row["amount_valid"]:
                    item["predicted_fraud_amount"] += float(row["valid_amount"])
            elif row["is_predicted_safe"]:
                item["safe_predictions"] += 1
            else:
                item["other_predictions"] += 1
            if row["review_status"] in {"PENDING", "PENDING_REVIEW", "PENDING_APPROVAL", "UNDER_REVIEW"}:
                item["pending_review"] += 1
            if row["amount_valid"]:
                item["valid_amount_total"] += float(row["valid_amount"])
                item["valid_amount_count"] += 1
            if row["fraud_probability"] is not None:
                item["_probability_total"] += row["fraud_probability"]
                item["_probability_count"] += 1
            payment = str(row.get("payment_method") or "").strip()
            if payment:
                item["_payments"][payment] += 1
            if item["latest_prediction"] is None:
                item["latest_prediction"] = {
                    "prediction_id": row["id"], "transaction_id": row.get("transaction_id"),
                    "prediction": row["prediction"], "fraud_probability": row["fraud_probability"],
                    "amount": row["valid_amount"], "amount_valid": row["amount_valid"],
                    "review_status": row["review_status"], "created_at": row["created_at"]
                }
            customer_id = str(row.get("customer_id") or "").strip()
            if customer_id and customer_id.upper() not in {"UNKNOWN", "N/A", "NONE", "NULL", "CUST-000000"}:
                customer_ids.add(customer_id)

        district_activity = []
        for item in districts.values():
            classified = item["predicted_fraud"] + item["safe_predictions"]
            item["fraud_rate"] = round(item["predicted_fraud"] / classified * 100, 2) if classified else None
            item["risk"] = round(item["_probability_total"] / item["_probability_count"] * 100, 2) if item["_probability_count"] else None
            item["average_fraud_probability"] = round(item["_probability_total"] / item["_probability_count"], 6) if item["_probability_count"] else None
            item["valid_amount_total"] = round(item["valid_amount_total"], 2)
            item["avg_amount"] = round(item["valid_amount_total"] / item["valid_amount_count"], 2) if item["valid_amount_count"] else None
            item["predicted_fraud_amount"] = round(item["predicted_fraud_amount"], 2)
            item["transactions"] = item["total_predictions"]
            item["frauds"] = item["predicted_fraud"]
            item["safe"] = item["safe_predictions"]
            item["top_payment_method"] = max(item["_payments"], key=item["_payments"].get) if item["_payments"] else None
            for key in ("_probability_total", "_probability_count", "_payments", "valid_amount_count"):
                item.pop(key, None)
            district_activity.append(item)
        district_activity.sort(key=lambda row: (row["total_predictions"], row["district"]), reverse=True)

        classified_rows = [row for row in records if row["is_predicted_fraud"] or row["is_predicted_safe"]]
        half = len(classified_rows) // 2
        # Require at least two records in each comparison window.
        recent = classified_rows[:half] if len(classified_rows) >= 4 else []
        previous = classified_rows[half:half * 2] if len(classified_rows) >= 4 else []
        def rate(rows):
            return (sum(1 for row in rows if row["is_predicted_fraud"]) / len(rows) * 100) if rows else None
        recent_rate, previous_rate = rate(recent), rate(previous)
        trend_change = round(recent_rate - previous_rate, 2) if recent_rate is not None and previous_rate is not None else None
        trend = "INSUFFICIENT_DATA" if trend_change is None else ("INCREASE" if trend_change >= 2 else "DECREASE" if trend_change <= -2 else "STABLE")

        top_district = max(district_activity, key=lambda row: (row.get("fraud_rate") if row.get("fraud_rate") is not None else -1, row.get("risk") if row.get("risk") is not None else -1), default=None)
        latest = records[0] if records else None
        latest_public = None if latest is None else {
            "prediction_id": latest["id"], "transaction_id": latest.get("transaction_id"),
            "district": latest["district"], "prediction": latest["prediction"],
            "fraud_probability": latest["fraud_probability"], "amount": latest["valid_amount"],
            "amount_valid": latest["amount_valid"], "review_status": latest["review_status"],
            "created_at": latest["created_at"]
        }
        return {
            "status": "completed", "data_source": "live_application_predictions",
            "database_available": available, "historical_dataset_used": False,
            "prediction_activity": {
                "total_predictions": total, "classified_predictions": len(classified_rows),
                "safe_predictions": safe_count, "predicted_fraud": len(fraud_rows),
                "other_predictions": other_count, "pending_review": pending_count,
                "valid_amount_total": round(valid_amount_total, 2),
                "safe_amount_total": round(safe_amount_total, 2),
                "predicted_fraud_amount": round(fraud_amount_total, 2),
                "invalid_amount_records": invalid_amount_count,
                "average_fraud_probability": round(average_probability, 6) if average_probability is not None else None,
                "latest_prediction": latest_public
            },
            "district_activity": district_activity,
            "trend": {"status": "completed" if trend_change is not None else "insufficient_data", "trend": trend, "recent_rate": round(recent_rate, 2) if recent_rate is not None else None, "previous_rate": round(previous_rate, 2) if previous_rate is not None else None, "change_percentage_points": trend_change, "method": "equal-sized windows of saved application predictions ordered by creation time"},
            "top_risk_district": top_district,
            "verified_customers": {"unique_count": len(customer_ids), "customer_ids_available": bool(customer_ids)},
            "classification_note": "FRAUD/SAFE are model predictions, not confirmed outcomes. Only saved application predictions are included.",
            "amount_note": f"Only finite, non-negative amounts up to ₹{MAX_TRANSACTION_AMOUNT:,.0f} are included in financial totals. Invalid amounts remain visible in records but are excluded from sums.",
            "amount_limit": MAX_TRANSACTION_AMOUNT
        }

    @classmethod
    def get_notifications(cls, limit=100):
        records, available = cls._read_live_records()
        ids = {row["id"] for row in records}
        if not DB_PATH.exists() or not ids:
            return []
        connection = sqlite3.connect(str(DB_PATH), timeout=30)
        connection.row_factory = sqlite3.Row
        try:
            exists = connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='prediction_notifications'").fetchone()
            if not exists:
                return []
            rows = connection.execute("SELECT * FROM prediction_notifications ORDER BY rowid DESC LIMIT ?", (max(1, min(int(limit), 1000)),)).fetchall()
            result, seen = [], set()
            for raw in rows:
                item = dict(raw)
                prediction_id = str(item.get("prediction_id") or "")
                if prediction_id not in ids or prediction_id in seen:
                    continue
                seen.add(prediction_id)
                item["id"] = prediction_id
                result.append(item)
            return result
        finally:
            connection.close()


import os
import sqlite3
from pathlib import Path

from flask import Blueprint, jsonify, request

live_insights_bp = Blueprint("live_insights", __name__)

# Same database used by the prediction module
DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "predictions.db"
)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(DB_PATH))
    connection.row_factory = sqlite3.Row
    return connection


def get_prediction_rows(limit=500):
    if not DB_PATH.exists():
        return []

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                id,
                transaction_id,
                district,
                amount,
                prediction,
                fraud_probability,
                confidence,
                actual_fraud,
                review_status,
                created_at
            FROM predictions
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def is_fraud_prediction(value):
    label = str(value or "").strip().upper()
    normalized = label.replace(" ", "_").replace("-", "_")

    if normalized in {"1", "TRUE"}:
        return True

    return (
        "FRAUD" in normalized
        and "NOT_FRAUD" not in normalized
        and "SAFE" not in normalized
    )


@live_insights_bp.route(
    "/api/aios/live/summary",
    methods=["GET"]
)
def live_summary():
    try:
        rows = get_prediction_rows(5000)

        total = len(rows)
        fraud_count = sum(
            1 for row in rows
            if is_fraud_prediction(row.get("prediction"))
        )
        safe_count = total - fraud_count

        pending = sum(
            1 for row in rows
            if str(row.get("review_status") or "").upper()
            in {"PENDING", "PENDING_REVIEW"}
        )

        return jsonify({
            "success": True,
            "source": "saved_model_predictions",
            "total_predictions": total,
            "predicted_fraud": fraud_count,
            "predicted_safe": safe_count,
            "pending_reviews": pending,
            "last_updated": (
                rows[0].get("created_at") if rows else None
            )
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


@live_insights_bp.route(
    "/api/aios/live/districts",
    methods=["GET"]
)
def live_districts():
    try:
        rows = get_prediction_rows(10000)
        grouped = {}

        for row in rows:
            district = str(row.get("district") or "Unknown").strip()

            if district not in grouped:
                grouped[district] = {
                    "district": district,
                    "prediction_count": 0,
                    "predicted_fraud": 0,
                    "predicted_safe": 0,
                    "pending_reviews": 0,
                    "average_fraud_probability": 0.0,
                    "_probability_total": 0.0,
                    "_probability_count": 0
                }

            item = grouped[district]
            item["prediction_count"] += 1

            if is_fraud_prediction(row.get("prediction")):
                item["predicted_fraud"] += 1
            else:
                item["predicted_safe"] += 1

            if str(row.get("review_status") or "").upper() in {
                "PENDING", "PENDING_REVIEW"
            }:
                item["pending_reviews"] += 1

            probability = row.get("fraud_probability")

            if probability is not None:
                probability = float(probability)

                # Support both 0–1 and 0–100 probability formats
                if probability > 1:
                    probability /= 100

                item["_probability_total"] += probability
                item["_probability_count"] += 1

        result = []

        for item in grouped.values():
            count = item.pop("_probability_count")
            total_probability = item.pop("_probability_total")

            item["average_fraud_probability"] = round(
                total_probability / count, 4
            ) if count else None

            result.append(item)

        result.sort(
            key=lambda item: item["predicted_fraud"],
            reverse=True
        )

        return jsonify({
            "success": True,
            "districts": result
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


@live_insights_bp.route(
    "/api/aios/live/alerts",
    methods=["GET"]
)
def live_alerts():
    try:
        rows = get_prediction_rows(200)

        alerts = [
            row for row in rows
            if is_fraud_prediction(row.get("prediction"))
        ]

        return jsonify({
            "success": True,
            "alerts": alerts[:50]
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


@live_insights_bp.route(
    "/api/aios/live/history",
    methods=["GET"]
)
def live_history():
    try:
        limit = request.args.get("limit", 50, type=int)
        limit = max(1, min(limit, 200))

        return jsonify({
            "success": True,
            "predictions": get_prediction_rows(limit)
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500



# AIOS_INTEGRATED_API_V2
# Integrated analytics are calculated only from saved application predictions.

import sqlite3 as _aios_sqlite
from pathlib import Path as _AiosPath
from flask import jsonify as _aios_jsonify, request as _aios_request


def _aios_prediction_db():
    return _AiosPath(__file__).resolve().parents[1] / "data" / "predictions.db"


def _aios_live_rows():
    path = _aios_prediction_db()
    if not path.exists():
        return []

    db = _aios_sqlite.connect(str(path), timeout=30)
    db.row_factory = _aios_sqlite.Row
    try:
        tables = {
            row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        merged = {}

        for table in ("predictions", "prediction_records"):
            if table not in tables:
                continue
            for raw in db.execute(f'SELECT * FROM "{table}"').fetchall():
                item = dict(raw)
                rid = item.get("id") or item.get("prediction_id")
                if not rid:
                    continue
                current = merged.setdefault(str(rid), {})
                for key, value in item.items():
                    if value is not None and value != "":
                        current[key] = value

        rows = list(merged.values())
        rows.sort(key=lambda x: str(x.get("created_at") or ""), reverse=True)
        return rows
    finally:
        db.close()


def _aios_fraud(value):
    label = str(value or "").strip().upper().replace(" ", "_").replace("-", "_")
    return (
        ("FRAUD" in label or label in {"1", "TRUE"})
        and "NOT_FRAUD" not in label
        and "SAFE" not in label
    )


def _aios_safe(value):
    label = str(value or "").strip().upper().replace(" ", "_")
    return label in {"SAFE", "PREDICTED_SAFE", "NOT_FRAUD", "0", "FALSE"}


def _aios_num(value):
    try:
        number = float(value)
        if number != number or number in (float("inf"), float("-inf")):
            return None
        return number
    except (TypeError, ValueError, OverflowError):
        return None


def _aios_amount(row):
    value = _aios_num(row.get("amount"))
    return value if value is not None and 0 <= value <= 100000000 else 0.0


def _aios_probability(row):
    value = _aios_num(row.get("fraud_probability"))
    if value is None:
        return None
    if value > 1:
        value /= 100
    return max(0.0, min(1.0, value))


def _aios_data(data):
    return _aios_jsonify({"success": True, "data": data})


@live_insights_bp.route("/integrated/summary", methods=["GET"])
def aios_integrated_summary():
    try:
        rows = _aios_live_rows()
        fraud = sum(1 for r in rows if _aios_fraud(r.get("prediction")))
        safe = sum(1 for r in rows if _aios_safe(r.get("prediction")))
        classified = fraud + safe
        pending = sum(
            1 for r in rows
            if str(r.get("review_status") or "").upper()
            in {"PENDING", "PENDING_REVIEW", "PENDING_APPROVAL", "UNDER_REVIEW"}
        )
        customers = {
            str(r.get("customer_id")).strip()
            for r in rows
            if r.get("customer_id") and str(r.get("customer_id")).strip().upper()
            not in {"UNKNOWN", "N/A", "NONE", "NULL", "CUST-000000"}
        }
        amounts = sum(_aios_amount(r) for r in rows)
        fraud_amount = sum(_aios_amount(r) for r in rows if _aios_fraud(r.get("prediction")))
        rate = round(fraud / classified * 100, 2) if classified else 0

        return _aios_data({
            "total_predictions": len(rows),
            "total_transactions": len(rows),
            "predicted_fraud": fraud,
            "fraud_count": fraud,
            "predicted_safe": safe,
            "safe_count": safe,
            "pending_reviews": pending,
            "fraud_rate": rate,
            "risk_score": rate,
            "total_amount": round(amounts, 2),
            "fraud_exposure": round(fraud_amount, 2),
            "customer_count": len(customers),
            "historical_dataset_used": False,
            "data_source": "live_application_predictions"
        })
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


@live_insights_bp.route("/integrated/districts", methods=["GET"])
def aios_integrated_districts():
    try:
        grouped = {}
        for row in _aios_live_rows():
            name = str(row.get("district") or "Unknown").strip() or "Unknown"
            item = grouped.setdefault(name, {
                "district": name, "District": name,
                "prediction_count": 0, "total_predictions": 0,
                "predicted_fraud": 0, "frauds": 0,
                "predicted_safe": 0, "safe": 0,
                "pending_reviews": 0, "_prob_total": 0.0, "_prob_count": 0,
                "total_amount": 0.0, "predicted_fraud_amount": 0.0
            })
            item["prediction_count"] += 1
            item["total_predictions"] += 1
            amount = _aios_amount(row)
            item["total_amount"] += amount

            if _aios_fraud(row.get("prediction")):
                item["predicted_fraud"] += 1
                item["frauds"] += 1
                item["predicted_fraud_amount"] += amount
            elif _aios_safe(row.get("prediction")):
                item["predicted_safe"] += 1
                item["safe"] += 1

            if str(row.get("review_status") or "").upper() in {
                "PENDING", "PENDING_REVIEW", "PENDING_APPROVAL", "UNDER_REVIEW"
            }:
                item["pending_reviews"] += 1

            probability = _aios_probability(row)
            if probability is not None:
                item["_prob_total"] += probability
                item["_prob_count"] += 1

        result = []
        for item in grouped.values():
            classified = item["predicted_fraud"] + item["predicted_safe"]
            rate = item["predicted_fraud"] / classified * 100 if classified else 0
            avg_risk = (
                item["_prob_total"] / item["_prob_count"] * 100
                if item["_prob_count"] else 0
            )
            item["fraud_rate"] = round(rate, 2)
            item["average_risk_score"] = round(avg_risk, 2)
            item["risk_score"] = round(avg_risk, 2)
            item["risk"] = round(avg_risk, 2)
            item["total_amount"] = round(item["total_amount"], 2)
            item["predicted_fraud_amount"] = round(item["predicted_fraud_amount"], 2)
            item.pop("_prob_total")
            item.pop("_prob_count")
            result.append(item)

        result.sort(key=lambda x: x["average_risk_score"], reverse=True)
        return _aios_data(result)
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


@live_insights_bp.route("/integrated/customers", methods=["GET"])
def aios_integrated_customers():
    try:
        grouped = {}
        for row in _aios_live_rows():
            customer = str(row.get("customer_id") or "").strip()
            if not customer or customer.upper() in {
                "UNKNOWN", "N/A", "NONE", "NULL", "CUST-000000"
            }:
                continue

            item = grouped.setdefault(customer, {
                "customer_id": customer, "customer": customer,
                "total_predictions": 0, "predicted_fraud": 0,
                "predicted_safe": 0, "_risk_total": 0.0, "_risk_count": 0
            })
            item["total_predictions"] += 1
            if _aios_fraud(row.get("prediction")):
                item["predicted_fraud"] += 1
            elif _aios_safe(row.get("prediction")):
                item["predicted_safe"] += 1

            probability = _aios_probability(row)
            if probability is not None:
                item["_risk_total"] += probability
                item["_risk_count"] += 1

        result = []
        for item in grouped.values():
            count = item.pop("_risk_count")
            total = item.pop("_risk_total")
            item["risk_score"] = round(total / count * 100, 2) if count else 0
            result.append(item)

        result.sort(key=lambda x: x["risk_score"], reverse=True)
        return _aios_data(result)
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


@live_insights_bp.route("/integrated/alerts", methods=["GET"])
def aios_integrated_alerts():
    try:
        alerts = [
            row for row in _aios_live_rows()
            if _aios_fraud(row.get("prediction"))
        ]
        return _aios_data(alerts[:500])
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


@live_insights_bp.route("/integrated/history", methods=["GET"])
def aios_integrated_history():
    try:
        search = _aios_request.args.get("q", "").strip().lower()
        district = _aios_request.args.get("district", "").strip().lower()
        status = _aios_request.args.get("status", "").strip().upper()
        limit = max(1, min(_aios_request.args.get("limit", 100, type=int), 1000))

        rows = _aios_live_rows()
        if search:
            rows = [
                r for r in rows
                if search in " ".join(str(r.get(k) or "") for k in
                    ("id", "transaction_id", "customer_id", "prediction")).lower()
            ]
        if district:
            rows = [r for r in rows if str(r.get("district") or "").lower() == district]
        if status:
            rows = [r for r in rows if str(r.get("review_status") or "").upper() == status]

        return _aios_data(rows[:limit])
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


@live_insights_bp.route("/integrated/notifications", methods=["GET"])
def aios_integrated_notifications():
    try:
        path = _aios_prediction_db()
        if not path.exists():
            return _aios_data([])

        db = _aios_sqlite.connect(str(path), timeout=30)
        db.row_factory = _aios_sqlite.Row
        try:
            exists = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='prediction_notifications'"
            ).fetchone()
            if not exists:
                return _aios_data([])
            rows = [
                dict(r) for r in db.execute(
                    "SELECT * FROM prediction_notifications ORDER BY rowid DESC LIMIT 200"
                ).fetchall()
            ]
            live_ids = {
                str(r.get("id") or r.get("prediction_id") or "")
                for r in _aios_live_rows()
            }
            rows = [
                r for r in rows
                if str(r.get("prediction_id") or "") in live_ids
            ]
            return _aios_data(rows)
        finally:
            db.close()
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


@live_insights_bp.route("/integrated/incidents", methods=["GET"])
def aios_integrated_incidents():
    try:
        path = _AiosPath(__file__).resolve().parents[1] / "data" / "incidents.db"
        if not path.exists():
            return _aios_data([])

        db = _aios_sqlite.connect(str(path), timeout=30)
        db.row_factory = _aios_sqlite.Row
        try:
            exists = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='incidents'"
            ).fetchone()
            if not exists:
                return _aios_data([])
            rows = [
                dict(r) for r in db.execute(
                    "SELECT * FROM incidents ORDER BY created_at DESC LIMIT 500"
                ).fetchall()
            ]
            return _aios_data(rows)
        finally:
            db.close()
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

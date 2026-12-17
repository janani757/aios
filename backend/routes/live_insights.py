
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



# AIOS_INTEGRATED_API_V1
from flask import jsonify as _aios_jsonify, request as _aios_request
import sqlite3 as _aios_sqlite
from pathlib import Path as _AiosPath

def _aios_prediction_db():
    return _AiosPath(__file__).resolve().parents[1] / "data" / "predictions.db"

def _aios_get_rows(query, params=()):
    db = _aios_sqlite.connect(_aios_prediction_db())
    db.row_factory = _aios_sqlite.Row
    try:
        return [dict(row) for row in db.execute(query, params).fetchall()]
    finally:
        db.close()

def _aios_response(data):
    return _aios_jsonify({"success": True, "data": data})

@live_insights_bp.route("/integrated/summary", methods=["GET"])
def aios_integrated_summary():
    try:
        rows = _aios_get_rows("SELECT * FROM v_dashboard_summary")
        return _aios_response(rows[0] if rows else {})
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

@live_insights_bp.route("/integrated/districts", methods=["GET"])
def aios_integrated_districts():
    try:
        return _aios_response(_aios_get_rows(
            "SELECT * FROM v_district_risk_intelligence ORDER BY average_risk_score DESC"
        ))
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

@live_insights_bp.route("/integrated/customers", methods=["GET"])
def aios_integrated_customers():
    try:
        return _aios_response(_aios_get_rows(
            "SELECT * FROM v_customer_risk_intelligence ORDER BY risk_score DESC"
        ))
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

@live_insights_bp.route("/integrated/alerts", methods=["GET"])
def aios_integrated_alerts():
    try:
        return _aios_response(_aios_get_rows("""
            SELECT * FROM predictions
            WHERE REPLACE(
                    REPLACE(UPPER(COALESCE(prediction,'')), ' ', '_'),
                    '-', '_'
                  ) LIKE '%FRAUD%'
              AND REPLACE(
                    REPLACE(UPPER(COALESCE(prediction,'')), ' ', '_'),
                    '-', '_'
                  ) NOT LIKE '%NOT_FRAUD%'
              AND UPPER(COALESCE(prediction,'')) NOT LIKE '%SAFE%'
            ORDER BY created_at DESC, id DESC
            LIMIT 500
        """))
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

@live_insights_bp.route("/integrated/history", methods=["GET"])
def aios_integrated_history():
    try:
        search = _aios_request.args.get("q", "").strip()
        district = _aios_request.args.get("district", "").strip()
        status = _aios_request.args.get("status", "").strip()
        limit = min(max(int(_aios_request.args.get("limit", 100)), 1), 1000)

        clauses = []
        params = []

        if search:
            clauses.append(
                "(transaction_id LIKE ? OR customer_id LIKE ? OR prediction LIKE ?)"
            )
            term = "%" + search + "%"
            params.extend([term, term, term])

        if district:
            clauses.append("district = ?")
            params.append(district)

        if status:
            clauses.append("review_status = ?")
            params.append(status)

        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        params.append(limit)

        rows = _aios_get_rows(f"""
            SELECT * FROM predictions
            {where}
            ORDER BY created_at DESC, id DESC
            LIMIT ?
        """, params)

        return _aios_response(rows)
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

@live_insights_bp.route("/integrated/notifications", methods=["GET"])
def aios_integrated_notifications():
    try:
        return _aios_response(_aios_get_rows("""
            SELECT * FROM prediction_notifications
            ORDER BY created_at DESC
            LIMIT 200
        """))
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500

@live_insights_bp.route("/integrated/incidents", methods=["GET"])
def aios_integrated_incidents():
    try:
        db_path = _AiosPath(__file__).resolve().parents[1] / "data" / "incidents.db"
        db = _aios_sqlite.connect(db_path)
        db.row_factory = _aios_sqlite.Row
        try:
            rows = [dict(row) for row in db.execute("""
                SELECT * FROM incidents
                ORDER BY created_at DESC
                LIMIT 500
            """).fetchall()]
        finally:
            db.close()
        return _aios_response(rows)
    except Exception as exc:
        return _aios_jsonify({"success": False, "error": str(exc)}), 500


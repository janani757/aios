import os
import sqlite3
import uuid
from datetime import datetime, timezone

import pandas as pd
from flask import Blueprint, request, jsonify

from ml.predict import FraudPredictor
from services.fraud_service import FraudService

predict_bp = Blueprint("predict", __name__)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "predictions.db"
)

def connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id TEXT PRIMARY KEY,
            transaction_id INTEGER,
            district TEXT,
            amount REAL,
            hour INTEGER,
            device_score REAL,
            prediction TEXT,
            fraud_probability REAL,
            confidence REAL,
            actual_fraud INTEGER,
            review_status TEXT,
            created_at TEXT
        )
    """)
    db.commit()
    return db

def dataset():
    return FraudService.load_data()

@predict_bp.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}

    try:
        required = ["amount", "hour", "device_score"]
        if any(k not in data for k in required):
            return jsonify({"error": "amount, hour and device_score are required"}), 400

        result = FraudPredictor.predict(data)

        transaction_id = data.get("transaction_id")
        district = None
        actual_fraud = None

        if transaction_id is not None:
            df = dataset()
            matched = df[df["TransactionID"] == int(transaction_id)]
            if matched.empty:
                return jsonify({"error": "Transaction not found"}), 404
            row = matched.iloc[0]
            district = str(row["District"])
            actual_fraud = int(row["Fraud"])

        record_id = "PRED-" + uuid.uuid4().hex[:12].upper()
        review_status = "PENDING_REVIEW" if result["fraud"] == 1 else "NOT_REQUIRED"

        db = connection()
        db.execute("""
            INSERT INTO predictions
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record_id, transaction_id, district,
            float(data["amount"]), int(data["hour"]),
            float(data["device_score"]), result["prediction"],
            result["fraud_probability"], result["confidence"],
            actual_fraud, review_status,
            datetime.now(timezone.utc).isoformat()
        ))
        db.commit()
        db.close()

        integration_result = {}
        try:
            from services.prediction_integration_service import process_prediction

            integration_result = process_prediction({
                "prediction_id": record_id,
                "transaction_id": transaction_id,
                "district": district,
                "amount": data["amount"],
                "hour": data["hour"],
                "device_score": data["device_score"],
                "prediction": result.get("prediction"),
                "fraud_probability": result.get("fraud_probability", 0),
                "confidence": result.get("confidence")
            })
        except Exception as integration_error:
            integration_result = {
                "integration_errors": [str(integration_error)]
            }

        return jsonify({
            **result,
            "integration": integration_result,
            "prediction_id": record_id,
            "transaction_id": transaction_id,
            "district": district,
            "actual_fraud": actual_fraud,
            "review_status": review_status
        })

    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": "Prediction failed", "details": str(exc)}), 500

@predict_bp.route("/api/transactions", methods=["GET"])
def transactions():
    try:
        df = dataset()
        search = request.args.get("search", "").strip()
        district = request.args.get("district", "").strip()
        fraud = request.args.get("fraud", "").strip()

        if search:
            df = df[
                df["TransactionID"].astype(str).str.contains(search, case=False) |
                df["District"].astype(str).str.contains(search, case=False)
            ]

        if district:
            df = df[df["District"].astype(str) == district]

        if fraud in ("0", "1"):
            df = df[df["Fraud"].astype(int) == int(fraud)]

        total = len(df)
        page = max(1, int(request.args.get("page", 1)))
        limit = min(100, max(1, int(request.args.get("limit", 20))))
        start = (page - 1) * limit

        rows = df.iloc[start:start + limit].to_dict(orient="records")
        return jsonify({"total": total, "page": page, "transactions": rows})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

@predict_bp.route("/api/predictions", methods=["GET"])
def prediction_history():
    db = connection()
    rows = db.execute(
        "SELECT * FROM predictions ORDER BY created_at DESC LIMIT 100"
    ).fetchall()
    db.close()
    return jsonify({"predictions": [dict(r) for r in rows]})

@predict_bp.route("/api/predictions/analytics/district", methods=["GET"])
def prediction_district_analytics():
    db = connection()
    rows = db.execute("""
        SELECT district,
               COUNT(*) AS predictions,
               SUM(CASE WHEN prediction='Fraud' THEN 1 ELSE 0 END) AS predicted_fraud,
               SUM(CASE WHEN prediction='Safe' THEN 1 ELSE 0 END) AS predicted_safe
        FROM predictions
        WHERE district IS NOT NULL
        GROUP BY district
        ORDER BY predicted_fraud DESC
    """).fetchall()
    db.close()
    return jsonify({"districts": [dict(r) for r in rows]})

@predict_bp.route("/api/predictions/<prediction_id>/review", methods=["POST"])
def review_prediction(prediction_id):
    data = request.get_json(silent=True) or {}
    status = str(data.get("status", "")).upper()

    if status not in ("APPROVED", "REJECTED"):
        return jsonify({"error": "Status must be APPROVED or REJECTED"}), 400

    db = connection()
    cursor = db.execute("""
        UPDATE predictions SET review_status=?
        WHERE id=? AND review_status='PENDING_REVIEW'
    """, (status, prediction_id))
    db.commit()
    db.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Pending prediction not found"}), 404

    workflow_result = {}
    try:
        from services.prediction_workflow_service import record_review_event
        workflow_result = record_review_event(prediction_id, status)
    except Exception as workflow_error:
        workflow_result = {"error": str(workflow_error)}

    return jsonify({
        "success": True,
        "prediction_id": prediction_id,
        "review_status": status,
        "workflow": workflow_result
    })


@predict_bp.route("/api/predictions/analytics/summary", methods=["GET"])
def prediction_analytics_summary():
    try:
        from services.prediction_integration_service import prediction_statistics
        return jsonify(prediction_statistics())
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# District-level statistics from saved model predictions
@predict_bp.route("/api/predictions/districts/overview", methods=["GET"])
def prediction_district_overview():
    search = request.args.get("search", "").strip()

    db = connection()
    try:
        rows = db.execute("""
            SELECT
                district,
                COUNT(*) AS total_predictions,
                SUM(CASE WHEN prediction = 'Fraud' THEN 1 ELSE 0 END) AS predicted_fraud,
                SUM(CASE WHEN prediction = 'Safe' THEN 1 ELSE 0 END) AS predicted_safe,
                ROUND(AVG(fraud_probability), 4) AS average_fraud_probability,
                ROUND(MAX(fraud_probability), 4) AS highest_fraud_probability,
                SUM(CASE WHEN review_status = 'PENDING_REVIEW' THEN 1 ELSE 0 END) AS pending_review
            FROM predictions
            WHERE district IS NOT NULL
              AND district != ''
              AND (? = '' OR district LIKE ?)
            GROUP BY district
            ORDER BY predicted_fraud DESC, average_fraud_probability DESC
        """, (search, "%" + search + "%")).fetchall()

        districts = []
        for row in rows:
            item = dict(row)
            probability = float(item.get("average_fraud_probability") or 0)
            item["risk_score"] = round(probability * 100, 2)
            item["risk_level"] = (
                "CRITICAL" if probability >= 0.95 else
                "HIGH" if probability >= 0.75 else
                "MEDIUM" if probability >= 0.50 else
                "LOW"
            )
            districts.append(item)

        return jsonify({
            "source": "saved_model_predictions",
            "total_districts": len(districts),
            "districts": districts
        })
    finally:
        db.close()


# Recent fraud predictions for district alert panels
@predict_bp.route("/api/predictions/districts/alerts", methods=["GET"])
def prediction_district_alerts():
    district = request.args.get("district", "").strip()
    limit = min(100, max(1, int(request.args.get("limit", 20))))

    db = connection()
    try:
        rows = db.execute("""
            SELECT
                id AS prediction_id,
                transaction_id,
                district,
                amount,
                prediction,
                fraud_probability,
                confidence,
                review_status,
                created_at
            FROM predictions
            WHERE prediction = 'Fraud'
              AND (? = '' OR district = ?)
            ORDER BY created_at DESC
            LIMIT ?
        """, (district, district, limit)).fetchall()

        alerts = [dict(row) for row in rows]
        return jsonify({
            "source": "saved_model_predictions",
            "district": district or None,
            "total_alerts": len(alerts),
            "alerts": alerts
        })
    finally:
        db.close()


# Live statistics from saved model predictions
@predict_bp.route("/api/realtime/prediction-status", methods=["GET"])
def saved_prediction_realtime_status():
    db = connection()
    try:
        row = db.execute("""
            SELECT
                COUNT(*) AS total_predictions,
                SUM(CASE WHEN prediction = 'Fraud' THEN 1 ELSE 0 END) AS predicted_fraud,
                SUM(CASE WHEN prediction = 'Safe' THEN 1 ELSE 0 END) AS predicted_safe,
                SUM(CASE WHEN review_status = 'PENDING_REVIEW' THEN 1 ELSE 0 END) AS pending_review,
                SUM(CASE WHEN review_status = 'APPROVED' THEN 1 ELSE 0 END) AS approved,
                SUM(CASE WHEN review_status = 'REJECTED' THEN 1 ELSE 0 END) AS rejected,
                MAX(created_at) AS last_prediction_at
            FROM predictions
        """).fetchone()

        stats = dict(row)
        for key in (
            "total_predictions", "predicted_fraud", "predicted_safe",
            "pending_review", "approved", "rejected"
        ):
            stats[key] = stats.get(key) or 0

        return jsonify({
            "source": "saved_model_predictions",
            "status": "ONLINE",
            "prediction_statistics": stats
        })
    finally:
        db.close()


# Transaction-based risk profiles from saved predictions.
# A transaction ID is not treated as a customer ID.
@predict_bp.route("/api/customer-risk/prediction-profiles", methods=["GET"])
def saved_prediction_risk_profiles():
    limit = min(100, max(1, int(request.args.get("limit", 50))))
    db = connection()
    try:
        rows = db.execute("""
            SELECT
                transaction_id,
                COUNT(*) AS prediction_count,
                SUM(CASE WHEN prediction = 'Fraud' THEN 1 ELSE 0 END) AS fraud_predictions,
                ROUND(AVG(fraud_probability), 4) AS average_fraud_probability,
                ROUND(MAX(fraud_probability), 4) AS highest_fraud_probability,
                MAX(created_at) AS last_prediction_at,
                SUM(CASE WHEN review_status = 'PENDING_REVIEW' THEN 1 ELSE 0 END) AS pending_reviews
            FROM predictions
            WHERE transaction_id IS NOT NULL
            GROUP BY transaction_id
            ORDER BY highest_fraud_probability DESC, last_prediction_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

        profiles = []
        for row in rows:
            item = dict(row)
            score = float(item.get("highest_fraud_probability") or 0) * 100
            item["risk_score"] = round(score, 2)
            item["risk_level"] = (
                "CRITICAL" if score >= 95 else
                "HIGH" if score >= 75 else
                "MEDIUM" if score >= 50 else "LOW"
            )
            item["profile_type"] = "TRANSACTION_REFERENCE"
            profiles.append(item)

        return jsonify({
            "source": "saved_model_predictions",
            "note": "Profiles are grouped by transaction ID, not verified customer identity.",
            "total_profiles": len(profiles),
            "profiles": profiles
        })
    finally:
        db.close()


@predict_bp.route("/api/predictions/<prediction_id>/workflow-history", methods=["GET"])
def prediction_workflow_history(prediction_id):
    try:
        from services.prediction_workflow_service import get_review_history
        return jsonify({
            "prediction_id": prediction_id,
            "history": get_review_history(prediction_id)
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@predict_bp.route("/api/chat/prediction-insights", methods=["POST"])
def prediction_assistant_insights():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "message is required"}), 400

    db = connection()
    try:
        stats = db.execute("""
            SELECT
                COUNT(*) AS total_predictions,
                SUM(CASE WHEN prediction = 'Fraud' THEN 1 ELSE 0 END) AS fraud,
                SUM(CASE WHEN prediction = 'Safe' THEN 1 ELSE 0 END) AS safe,
                SUM(CASE WHEN review_status = 'PENDING_REVIEW' THEN 1 ELSE 0 END) AS pending_review,
                SUM(CASE WHEN review_status = 'APPROVED' THEN 1 ELSE 0 END) AS approved,
                SUM(CASE WHEN review_status = 'REJECTED' THEN 1 ELSE 0 END) AS rejected
            FROM predictions
        """).fetchone()

        district_rows = db.execute("""
            SELECT district,
                   COUNT(*) AS total_predictions,
                   SUM(CASE WHEN prediction = 'Fraud' THEN 1 ELSE 0 END) AS fraud,
                   SUM(CASE WHEN prediction = 'Safe' THEN 1 ELSE 0 END) AS safe,
                   ROUND(AVG(fraud_probability), 4) AS average_probability
            FROM predictions
            WHERE district IS NOT NULL AND district != ''
            GROUP BY district
            ORDER BY fraud DESC
        """).fetchall()

        alert_rows = db.execute("""
            SELECT id, transaction_id, district, fraud_probability,
                   review_status, created_at
            FROM predictions
            WHERE prediction = 'Fraud'
            ORDER BY created_at DESC
            LIMIT 10
        """).fetchall()

        statistics = {
            key: stats[key] or 0
            for key in (
                "total_predictions", "fraud", "safe",
                "pending_review", "approved", "rejected"
            )
        }

        districts = [dict(row) for row in district_rows]
        alerts = [dict(row) for row in alert_rows]

        # Produce an answer only from saved prediction records.
        lower_message = message.lower()
        matching_district = next(
            (d for d in districts
             if d["district"].lower() in lower_message),
            None
        )

        if matching_district:
            answer = (
                "Prediction analytics for " + matching_district["district"] +
                ": " + str(matching_district["total_predictions"]) +
                " predictions, " + str(matching_district["fraud"]) +
                " predicted fraud, " + str(matching_district["safe"]) +
                " predicted safe. Average fraud probability: " +
                str(matching_district["average_probability"]) + "."
            )
        elif any(word in lower_message for word in ("alert", "recent fraud")):
            answer = (
                str(len(alerts)) +
                " recent fraud prediction records are available in the latest alert list."
            )
        else:
            answer = (
                "Saved model prediction summary: " +
                str(statistics["total_predictions"]) + " total predictions; " +
                str(statistics["fraud"]) + " predicted fraud; " +
                str(statistics["safe"]) + " predicted safe; " +
                str(statistics["pending_review"]) + " pending review; " +
                str(statistics["approved"]) + " approved; " +
                str(statistics["rejected"]) + " rejected."
            )

        return jsonify({
            "success": True,
            "source": "saved_model_predictions",
            "question": message,
            "reply": answer,
            "statistics": statistics,
            "district_analytics": districts,
            "latest_fraud_alerts": alerts
        })
    finally:
        db.close()

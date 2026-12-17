import os
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from ml.predict import FraudPredictor



predict_bp = Blueprint("predict", __name__)

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "backend" / "data" / "predictions.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection():
    connection = sqlite3.connect(str(DB_PATH), timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS prediction_records (
                prediction_id TEXT PRIMARY KEY,
                transaction_id TEXT,
                district TEXT NOT NULL,
                amount REAL NOT NULL,
                hour INTEGER NOT NULL,
                device_score REAL NOT NULL,
                payment_method TEXT,
                prediction TEXT NOT NULL,
                fraud_probability REAL,
                confidence REAL,
                review_status TEXT DEFAULT 'PENDING',
                created_at TEXT NOT NULL
            )
        """)
        # Ensure the integrated live-predictions table exists on fresh deployments.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id TEXT PRIMARY KEY,
                transaction_id TEXT,
                customer_id TEXT,
                district TEXT NOT NULL,
                amount REAL NOT NULL,
                hour INTEGER NOT NULL,
                device_score REAL NOT NULL,
                payment_method TEXT,
                prediction TEXT NOT NULL,
                fraud_probability REAL,
                confidence REAL,
                actual_fraud INTEGER,
                review_status TEXT DEFAULT 'PENDING_REVIEW',
                created_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_predictions_created
            ON predictions(created_at)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_predictions_district
            ON predictions(district)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_prediction_district
            ON prediction_records(district)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_prediction_created
            ON prediction_records(created_at)
        """)
        connection.commit()


initialize_database()


def normalize_prediction(result):
    if not isinstance(result, dict):
        result = {"prediction": str(result)}

    label = (
        result.get("prediction")
        or result.get("label")
        or result.get("result")
        or result.get("fraud_status")
        or "UNKNOWN"
    )

    probability = result.get(
        "fraud_probability",
        result.get("probability", result.get("fraud_score", 0))
    )

    try:
        probability = float(probability)
    except (TypeError, ValueError):
        probability = 0.0

    if probability > 1:
        probability = probability / 100.0

    probability = max(0.0, min(1.0, probability))

    confidence = result.get("confidence")

    try:
        confidence = float(confidence) if confidence is not None else (
            probability if "FRAUD" in str(label).upper()
            else 1.0 - probability
        )
    except (TypeError, ValueError):
        confidence = 0.0

    if confidence > 1:
        confidence = confidence / 100.0

    confidence = max(0.0, min(1.0, confidence))

    return {
        **result,
        "prediction": str(label).upper(),
        "fraud_probability": round(probability, 6),
        "confidence": round(confidence, 6)
    }


def prediction_row(row):
    item = dict(row)
    item["id"] = item["prediction_id"]
    item["district"] = item["district"]
    item["District"] = item["district"]
    item["transaction_id"] = item["transaction_id"]
    item["fraud_probability"] = float(
        item["fraud_probability"] or 0
    )
    item["confidence"] = float(item["confidence"] or 0)
    return item


@predict_bp.route("/api/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(silent=True) or {}

        transaction_id = data.get("transaction_id")
        district = str(data.get("district") or "").strip()

        # Live-only mode: never look up a transaction in the historical CSV.
        transaction = None
        if not district:
            return jsonify({
                "success": False,
                "error": "District is required."
            }), 400

        # Manual values are required. For transaction mode,
        # dataset values are used when the corresponding fields are omitted.
        def get_value(key, dataset_key=None):
            return data.get(key)

        amount = get_value("amount", "Amount")
        hour = get_value("hour", "Hour")
        device_score = get_value("device_score", "DeviceScore")

        if amount is None or hour is None or device_score is None:
            return jsonify({
                "success": False,
                "error": "Amount, hour and device score are required."
            }), 400

        try:
            amount = float(amount)
            hour = int(hour)
            device_score = float(device_score)
        except (TypeError, ValueError):
            return jsonify({
                "success": False,
                "error": "Enter valid numeric amount, hour and device score."
            }), 400

        import math

        max_transaction_amount = float(
            __import__("os").getenv(
                "AIOS_MAX_TRANSACTION_AMOUNT",
                "100000000"
            )
        )

        if (
            not math.isfinite(amount)
            or amount < 0
            or amount > max_transaction_amount
        ):
            return jsonify({
                "success": False,
                "error": (
                    "Amount must be a finite value between 0 and "
                    f"{max_transaction_amount:,.2f}."
                )
            }), 400

        if not 0 <= hour <= 23:
            return jsonify({
                "success": False,
                "error": "Hour must be between 0 and 23."
            }), 400

        if not 0 <= device_score <= 100:
            return jsonify({
                "success": False,
                "error": "Device score must be between 0 and 100."
            }), 400

        model_input = {
            "amount": amount,
            "hour": hour,
            "device_score": device_score,
            "district": district,
            "payment_method": data.get("payment_method", "")
        }

        # Use the existing trained prediction model.
        raw_result = FraudPredictor.predict(model_input)
        result = normalize_prediction(raw_result)

        prediction_id = "PRED-" + uuid.uuid4().hex[:12].upper()
        created_at = datetime.now(timezone.utc).isoformat()

        normalized_label = str(result["prediction"]).upper().strip()
        is_fraud_label = (
            "FRAUD" in normalized_label
            and "NOT_FRAUD" not in normalized_label
            and "SAFE" not in normalized_label
        )

        transaction_value = (
            str(transaction_id)
            if transaction_id not in (None, "")
            else None
        )

        raw_customer_id = data.get("customer_id")
        customer_id = (
            str(raw_customer_id).strip()
            if raw_customer_id is not None
            and str(raw_customer_id).strip().upper()
                not in {"", "CUST-000000", "UNKNOWN", "N/A", "NONE", "NULL"}
            else None
        )

        review_status = (
            "PENDING_REVIEW" if is_fraud_label else "NOT_REQUIRED"
        )

        # Save both records atomically. Historical rows are never modified.
        with get_connection() as connection:
            connection.execute("""
                INSERT INTO prediction_records (
                    prediction_id,
                    transaction_id,
                    district,
                    amount,
                    hour,
                    device_score,
                    payment_method,
                    prediction,
                    fraud_probability,
                    confidence,
                    review_status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                prediction_id,
                transaction_value,
                district,
                amount,
                hour,
                device_score,
                str(data.get("payment_method") or ""),
                result["prediction"],
                result["fraud_probability"],
                result["confidence"],
                review_status,
                created_at
            ))

            # The integrated dashboard reads from the predictions table.
            table_exists = connection.execute("""
                SELECT 1
                FROM sqlite_master
                WHERE type = 'table' AND name = 'predictions'
            """).fetchone()

            if not table_exists:
                raise RuntimeError(
                    "Integrated predictions table is missing. "
                    "The prediction was not committed."
                )

            available_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(predictions)"
                ).fetchall()
            }

            integrated_values = {
                "id": prediction_id,
                "transaction_id": transaction_value,
                "district": district,
                "amount": amount,
                "hour": hour,
                "device_score": device_score,
                "payment_method": str(data.get("payment_method") or "").strip().upper(),
                "prediction": result["prediction"],
                "fraud_probability": result["fraud_probability"],
                "confidence": result["confidence"],
                "actual_fraud": None,
                "review_status": review_status,
                "created_at": created_at,
                "customer_id": customer_id
            }

            required_columns = {
                "id", "district", "amount", "hour",
                "device_score", "prediction",
                "fraud_probability", "confidence",
                "review_status", "created_at"
            }

            missing_columns = required_columns - available_columns
            if missing_columns:
                raise RuntimeError(
                    "Integrated predictions table is missing columns: "
                    + ", ".join(sorted(missing_columns))
                )

            insert_columns = [
                column for column in integrated_values
                if column in available_columns
            ]

            column_sql = ", ".join(
                '"' + column + '"' for column in insert_columns
            )
            placeholders = ", ".join("?" for _ in insert_columns)
            values = [integrated_values[column] for column in insert_columns]

            connection.execute(
                f"INSERT INTO predictions ({column_sql}) "
                f"VALUES ({placeholders})",
                values
            )

            connection.commit()

        # Run governance and incident integration after both saves succeed.
        # Integration errors must not erase the successfully saved prediction.
        integration_result = {}
        try:
            from services.prediction_integration_service import process_prediction

            integration_result = process_prediction({
                "prediction_id": prediction_id,
                "transaction_id": transaction_value,
                "district": district,
                "amount": amount,
                "hour": hour,
                "device_score": device_score,
                "payment_method": str(data.get("payment_method") or ""),
                "prediction": result["prediction"],
                "fraud_probability": result["fraud_probability"],
                "confidence": result["confidence"],
                "review_status": review_status,
                "created_at": created_at,
                "customer_id": customer_id
            }) or {}
        except Exception as integration_error:
            integration_result = {
                "success": False,
                "error": str(integration_error)
            }

        return jsonify({
            "success": True,
            "prediction_id": prediction_id,
            "transaction_id": transaction_id,
            "district": district,
            "amount": amount,
            "hour": hour,
            "device_score": device_score,
            "prediction": result["prediction"],
            "fraud_probability": result["fraud_probability"],
            "confidence": result["confidence"],
            "review_status": review_status,
            "integration": integration_result,
            "created_at": created_at,
            "message": "Prediction saved successfully."
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@predict_bp.route("/api/predictions", methods=["GET"])
def get_predictions():
    try:
        district = request.args.get("district", "").strip()
        limit = min(max(request.args.get("limit", 100, type=int), 1), 1000)

        query = "SELECT * FROM prediction_records"
        params = []

        if district:
            query += " WHERE LOWER(district) = LOWER(?)"
            params.append(district)

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        with get_connection() as connection:
            rows = connection.execute(query, params).fetchall()

        records = [prediction_row(row) for row in rows]

        return jsonify({
            "success": True,
            "total": len(records),
            "predictions": records
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@predict_bp.route("/api/predictions/analytics/district", methods=["GET"])
def prediction_district_analytics():
    try:
        with get_connection() as connection:
            rows = connection.execute("""
                SELECT
                    district,
                    COUNT(*) AS predictions,
                    SUM(
                        CASE
                            WHEN UPPER(prediction) LIKE '%FRAUD%'
                            THEN 1 ELSE 0
                        END
                    ) AS predicted_fraud,
                    SUM(
                        CASE
                            WHEN UPPER(prediction) LIKE '%SAFE%'
                            THEN 1 ELSE 0
                        END
                    ) AS predicted_safe,
                    AVG(fraud_probability) AS average_probability
                FROM prediction_records
                GROUP BY district
                ORDER BY predictions DESC
            """).fetchall()

        districts = []

        for row in rows:
            item = dict(row)
            item["risk"] = round(
                float(item["average_probability"] or 0) * 100,
                2
            )
            item["frauds"] = int(item["predicted_fraud"] or 0)
            item["transactions"] = int(item["predictions"] or 0)
            districts.append(item)

        return jsonify({
            "success": True,
            "districts": districts,
            "data": districts
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@predict_bp.route("/api/predictions/analytics/summary", methods=["GET"])
def prediction_summary():
    try:
        with get_connection() as connection:
            row = connection.execute("""
                SELECT
                    COUNT(*) AS total_predictions,
                    SUM(
                        CASE WHEN UPPER(prediction) LIKE '%FRAUD%'
                        THEN 1 ELSE 0 END
                    ) AS predicted_fraud,
                    SUM(
                        CASE WHEN UPPER(prediction) LIKE '%SAFE%'
                        THEN 1 ELSE 0 END
                    ) AS predicted_safe,
                    AVG(fraud_probability) AS average_probability
                FROM prediction_records
            """).fetchone()

        summary = dict(row)

        for key in ("total_predictions", "predicted_fraud", "predicted_safe"):
            summary[key] = int(summary.get(key) or 0)

        summary["average_probability"] = round(
            float(summary.get("average_probability") or 0),
            6
        )

        return jsonify({
            "success": True,
            "summary": summary
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@predict_bp.route("/api/predictions/<prediction_id>/review", methods=["POST"])
def review_prediction(prediction_id):
    try:
        data = request.get_json(silent=True) or {}
        status = str(data.get("review_status") or data.get("status") or "").strip().upper()

        allowed = {"APPROVED", "REJECTED", "REVIEWED", "PENDING"}
        if status not in allowed:
            return jsonify({
                "success": False,
                "error": "Invalid review status."
            }), 400

        with get_connection() as connection:
            prediction = connection.execute(
                "SELECT * FROM prediction_records WHERE prediction_id = ?",
                (prediction_id,)
            ).fetchone()

            if prediction is None:
                prediction = connection.execute(
                    "SELECT * FROM predictions WHERE id = ?",
                    (prediction_id,)
                ).fetchone()

            if prediction is None:
                return jsonify({
                    "success": False,
                    "error": "Prediction not found."
                }), 404

            prediction_data = dict(prediction)
            label = str(prediction_data.get("prediction") or "").strip().upper()
            is_fraud = (
                "FRAUD" in label
                and "NOT_FRAUD" not in label
                and "NOT FRAUD" not in label
                and "SAFE" not in label
            )

            connection.execute(
                "UPDATE prediction_records SET review_status = ? WHERE prediction_id = ?",
                (status, prediction_id)
            )
            connection.execute(
                "UPDATE predictions SET review_status = ? WHERE id = ?",
                (status, prediction_id)
            )
            connection.commit()

            reviewed_row = connection.execute(
                "SELECT * FROM prediction_records WHERE prediction_id = ?",
                (prediction_id,)
            ).fetchone()

        incident = None

        # Only an explicitly APPROVED fraud prediction can create an incident.
        if is_fraud and status == "APPROVED":
            try:
                from services.incident_store import create as create_incident
                from services.incident_store import get as get_incident
            except ImportError:
                from backend.services.incident_store import create as create_incident
                from backend.services.incident_store import get as get_incident

            raw_probability = prediction_data.get("fraud_probability") or 0
            try:
                risk_score = float(raw_probability)
                if risk_score <= 1:
                    risk_score *= 100
                risk_score = max(0.0, min(100.0, risk_score))
            except (ValueError, TypeError):
                risk_score = 0.0

            risk_level = (
                "HIGH" if risk_score >= 70
                else "MEDIUM" if risk_score >= 40
                else "LOW"
            )

            raw_transaction_id = prediction_data.get("transaction_id")
            try:
                transaction_id = int(raw_transaction_id) if raw_transaction_id is not None else None
            except (ValueError, TypeError):
                transaction_id = None

            # Deterministic ID prevents duplicate incidents for the same prediction.
            incident_id = "INC-" + str(prediction_id).replace("PRED-", "")

            incident = get_incident(incident_id)
            if incident is None:
                try:
                    incident = create_incident(
                        incident_type="APPROVED_FRAUD_PREDICTION",
                        transaction_id=transaction_id,
                        risk_score=risk_score,
                        risk_level=risk_level,
                        status="OPEN",
                        incident_id=incident_id,
                        payload={
                            "source": "prediction_review",
                            "prediction_id": prediction_id,
                            "prediction": label,
                            "review_status": status,
                            "district": prediction_data.get("district"),
                            "amount": prediction_data.get("amount"),
                            "fraud_probability": raw_probability,
                            "customer_id": prediction_data.get("customer_id"),
                            "created_by": "AIOS"
                        }
                    )
                except Exception:
                    # If another request created it concurrently, retrieve that record.
                    incident = get_incident(incident_id)
                    if incident is None:
                        raise

        response_prediction = (
            prediction_row(reviewed_row)
            if reviewed_row is not None
            else prediction_data
        )

        return jsonify({
            "success": True,
            "prediction": response_prediction,
            "incident_created": incident is not None,
            "incident": incident
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@predict_bp.route("/api/predictions/districts/overview", methods=["GET"])
def prediction_district_overview():
    return prediction_district_analytics()


@predict_bp.route("/api/realtime/prediction-status", methods=["GET"])
def prediction_realtime_status():
    return prediction_summary()

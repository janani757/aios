import os
import sqlite3
from flask import Blueprint, jsonify

from services.fraud_service import FraudService

map_bp = Blueprint("map", __name__)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "predictions.db"
)


def normalize_district(value):
    return str(value or "").strip().casefold()


def get_prediction_analytics():
    """
    Read saved model predictions.
    Original dataset fraud labels are not modified.
    """

    if not os.path.exists(DB_PATH):
        return {}

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    try:
        rows = db.execute("""
            SELECT
                district,
                COUNT(*) AS prediction_count,
                SUM(
                    CASE WHEN LOWER(prediction) = 'fraud'
                    THEN 1 ELSE 0 END
                ) AS predicted_fraud,
                SUM(
                    CASE WHEN LOWER(prediction) = 'safe'
                    THEN 1 ELSE 0 END
                ) AS predicted_safe
            FROM predictions
            WHERE district IS NOT NULL
              AND TRIM(district) != ''
            GROUP BY LOWER(TRIM(district))
        """).fetchall()

        result = {}

        for row in rows:
            count = int(row["prediction_count"] or 0)
            fraud = int(row["predicted_fraud"] or 0)
            safe = int(row["predicted_safe"] or 0)

            result[normalize_district(row["district"])] = {
                "prediction_count": count,
                "predicted_fraud": fraud,
                "predicted_safe": safe,
                "prediction_risk": round(
                    (fraud / count) * 100, 2
                ) if count else 0
            }

        return result

    finally:
        db.close()


@map_bp.route("/api/map", methods=["GET"])
def map_data():
    try:
        # Preserve existing CSV-based district statistics.
        districts = FraudService.district_data()

        # Add saved model prediction statistics.
        prediction_data = get_prediction_analytics()

        response = []

        for district in districts:
            item = dict(district)

            name = (
                item.get("District")
                or item.get("district")
                or item.get("name")
                or ""
            )

            prediction = prediction_data.get(
                normalize_district(name),
                {}
            )

            item.update({
                "prediction_count": prediction.get(
                    "prediction_count", 0
                ),
                "predicted_fraud": prediction.get(
                    "predicted_fraud", 0
                ),
                "predicted_safe": prediction.get(
                    "predicted_safe", 0
                ),
                "prediction_risk": prediction.get(
                    "prediction_risk", 0
                )
            })

            response.append(item)

        # Include districts that have predictions but were not
        # present in the original CSV district aggregation.
        existing = {
            normalize_district(
                item.get("District") or item.get("district")
            )
            for item in response
        }

        for key, prediction in prediction_data.items():
            if key in existing:
                continue

            response.append({
                "District": key.title(),
                "district": key.title(),
                "transactions": 0,
                "frauds": 0,
                "fraud": 0,
                "risk": 0,
                "fraud_rate": 0,
                "avg_amount": 0,
                **prediction
            })

        return jsonify({
            "success": True,
            "data": response
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
            "data": []
        }), 500

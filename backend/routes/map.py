from flask import Blueprint, jsonify
from services.prediction_reporting_service import PredictionReportingService

map_bp = Blueprint("map", __name__)


@map_bp.get("/api/map")
def map_data():
    try:
        overlay = PredictionReportingService.get_overlay()
        districts = []
        for row in overlay.get("district_activity", []):
            districts.append({
                "District": row.get("district"),
                "district": row.get("district"),
                "prediction_count": row.get("total_predictions", 0),
                "transactions": row.get("total_predictions", 0),
                "predicted_fraud": row.get("predicted_fraud", 0),
                "frauds": row.get("predicted_fraud", 0),
                "predicted_safe": row.get("safe_predictions", 0),
                "safe": row.get("safe_predictions", 0),
                "risk": row.get("risk"),
                "fraud_rate": row.get("fraud_rate"),
                "avg_amount": row.get("avg_amount"),
                "valid_amount_total": row.get("valid_amount_total", 0),
                "latest_prediction": row.get("latest_prediction")
            })
        return jsonify({"success": True, "data_source": "live_application_predictions", "data": districts}), 200
    except Exception as error:
        return jsonify({"success": False, "error": str(error), "data": []}), 500

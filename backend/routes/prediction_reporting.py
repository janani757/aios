from flask import Blueprint, jsonify, request
from services.prediction_reporting_service import PredictionReportingService

prediction_reporting_bp = Blueprint("prediction_reporting", __name__, url_prefix="/api/prediction-reporting")


@prediction_reporting_bp.get("/overlay")
def prediction_reporting_overlay():
    try:
        return jsonify(PredictionReportingService.get_overlay()), 200
    except Exception as error:
        return jsonify({"status": "error", "error": str(error)}), 500


@prediction_reporting_bp.get("/records")
def prediction_reporting_records():
    try:
        result = PredictionReportingService.get_records(
            request.args.get("limit", 1000), request.args.get("q")
        )
        return jsonify(result), 200
    except Exception as error:
        return jsonify({"success": False, "error": str(error)}), 500


@prediction_reporting_bp.get("/investigate")
def prediction_reporting_investigate():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"success": False, "error": "Provide a prediction ID or transaction ID."}), 400
    result = PredictionReportingService.get_records(10000, query)
    exact = [row for row in result["records"] if query.lower() in {str(row.get("id", "")).lower(), str(row.get("transaction_id", "")).lower()}]
    if not exact:
        return jsonify({"success": True, "found": False, "message": "No live prediction record found."}), 200
    return jsonify({"success": True, "found": True, "record": exact[0]}), 200


@prediction_reporting_bp.get("/notifications")
def prediction_reporting_notifications():
    try:
        items = PredictionReportingService.get_notifications(request.args.get("limit", 100))
        return jsonify({"success": True, "count": len(items), "notifications": items}), 200
    except Exception as error:
        return jsonify({"success": False, "error": str(error)}), 500


@prediction_reporting_bp.get("/operations")
def prediction_reporting_operations():
    try:
        from services.action_engine import ActionEngine
        limit = request.args.get("limit", 100)
        return jsonify({"success": True, "operations": ActionEngine.get_history(limit)}), 200
    except Exception as error:
        return jsonify({"success": False, "error": str(error), "operations": []}), 500

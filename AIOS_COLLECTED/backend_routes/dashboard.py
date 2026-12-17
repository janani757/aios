from flask import Blueprint, jsonify

from services.fraud_service import FraudService


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/api/dashboard", methods=["GET"])
def dashboard():

    try:

        data = FraudService.dashboard()

        return jsonify({

            "success": True,

            "data": data

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500
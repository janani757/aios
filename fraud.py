from flask import Blueprint, jsonify
from services.fraud_service import FraudService

fraud_bp = Blueprint("fraud", __name__)


# Tamil Nadu district fraud map
@fraud_bp.route("/api/fraud")
def fraud():

    return jsonify(FraudService.district_data())


# Fraud statistics
@fraud_bp.route("/api/fraud/stats")
def fraud_stats():

    return jsonify(FraudService.dashboard())


# Top risky districts
@fraud_bp.route("/api/fraud/top")
def top_districts():

    return jsonify(FraudService.top_districts())


# Recent fraud alerts
@fraud_bp.route("/api/fraud/recent")
def recent_alerts():

    return jsonify(FraudService.recent_alerts())
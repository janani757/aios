from services.prediction_reporting_service import PredictionReportingService


class BusinessImpactService:
    @classmethod
    def get_business_impact(cls):
        overlay = PredictionReportingService.get_overlay()
        activity = overlay["prediction_activity"]
        districts = overlay["district_activity"]
        fraud_count = activity["predicted_fraud"]
        classified = activity["classified_predictions"]
        rate = round(fraud_count / classified * 100, 2) if classified else None
        probability = activity.get("average_fraud_probability")
        risk = "NO_DATA" if not classified else ("CRITICAL" if (probability or 0) >= .85 else "HIGH" if (probability or 0) >= .65 else "MEDIUM" if (probability or 0) >= .40 else "LOW")
        top = overlay.get("top_risk_district") or {}
        records = PredictionReportingService.get_records(10000).get("records", [])
        threshold = 100000
        high_value = sum(1 for row in records if row.get("is_predicted_fraud") and row.get("amount_valid") and float(row.get("valid_amount") or 0) >= threshold)
        return {
            "data_source": "live_application_predictions",
            "historical_dataset_used": False,
            "transactions": {"total": activity["total_predictions"], "fraud": fraud_count, "safe": activity["safe_predictions"], "fraud_rate": rate},
            "financial_impact": {"fraud_amount": activity["predicted_fraud_amount"], "estimated_prevented_amount": None, "potential_exposure": None, "high_value_fraud_amount": None, "currency": "INR", "classification": "predicted_fraud_exposure_not_confirmed_loss"},
            "customers": {"affected_customers": overlay["verified_customers"]["unique_count"] if overlay["verified_customers"]["customer_ids_available"] else None, "metric_type": "verified_customer_ids" if overlay["verified_customers"]["customer_ids_available"] else "not_available_customer_id_missing"},
            "risk": {"overall_risk": risk, "top_risk_area": top.get("district"), "top_risk_area_fraud_cases": top.get("predicted_fraud", 0), "top_risk_area_amount": top.get("predicted_fraud_amount", 0), "top_payment_method": None},
            "high_value_fraud": {"threshold": threshold, "cases": high_value, "label": "high-value model-predicted fraud records"},
            "assumptions": {"estimated_prevention_rate": None, "note": "No prevented revenue or recovered amount is claimed. Values are based only on saved model predictions."},
            "executive_recommendation": "Review pending model-predicted fraud records and verify outcomes before classifying them as confirmed fraud."
        }

    @classmethod
    def executive_summary(cls):
        impact = cls.get_business_impact()
        return {
            "overall_risk": impact["risk"]["overall_risk"],
            "fraud_exposure": impact["financial_impact"]["fraud_amount"],
            "estimated_protected_revenue": None,
            "potential_loss": None,
            "affected_customers": impact["customers"]["affected_customers"],
            "critical_incidents": impact["high_value_fraud"]["cases"],
            "top_risk_area": impact["risk"]["top_risk_area"],
            "major_pattern": "Live prediction pattern" if impact["transactions"]["total"] else "No live prediction pattern available.",
            "recommended_action": impact["executive_recommendation"]
        }

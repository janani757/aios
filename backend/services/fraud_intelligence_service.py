from services.prediction_reporting_service import PredictionReportingService


class FraudIntelligenceService:
    @classmethod
    def predict_fraud_trend(cls):
        trend = PredictionReportingService.get_overlay().get("trend", {})
        return {**trend, "data_source": "live_application_predictions", "classification": "model_predictions_not_confirmed_fraud"}

    @classmethod
    def detect_anomalies(cls, limit=20):
        # Only saved predictions from this application are evaluated.
        # No historical CSV, fraud labels, or fraud probability is used
        # to calculate anomaly indicators.
        payload = PredictionReportingService.get_records(limit=1000)

        if not isinstance(payload, dict):
            payload = {}

        records = payload.get("records", [])
        if not isinstance(records, list):
            records = []

        # Deduplicate by prediction ID, never by transaction ID:
        # transaction IDs may be missing or UNKNOWN.
        unique = {}
        for index, row in enumerate(records):
            if not isinstance(row, dict):
                continue
            prediction_id = row.get("prediction_id") or row.get("id")
            key = str(prediction_id) if prediction_id else f"record-{index}"
            if key not in unique:
                unique[key] = row

        rows = list(unique.values())

        def number(value):
            try:
                result = float(value)
                if result != result or result in (float("inf"), float("-inf")):
                    return None
                return result
            except (TypeError, ValueError, OverflowError):
                return None

        def percentile(values, fraction):
            ordered = sorted(values)
            if not ordered:
                return None
            position = (len(ordered) - 1) * fraction
            lower = int(position)
            upper = min(lower + 1, len(ordered) - 1)
            weight = position - lower
            return ordered[lower] * (1 - weight) + ordered[upper] * weight

        valid_amounts = []
        for row in rows:
            amount = number(row.get("valid_amount", row.get("amount")))
            if amount is not None and amount > 0 and row.get("amount_valid") is not False:
                valid_amounts.append(amount)

        # IQR is an explainable statistical screening rule, not an ML score.
        q1 = percentile(valid_amounts, 0.25) if len(valid_amounts) >= 5 else None
        q3 = percentile(valid_amounts, 0.75) if len(valid_amounts) >= 5 else None
        upper_fence = q3 + 1.5 * (q3 - q1) if q1 is not None and q3 is not None else None

        anomalies = []
        missing_transaction_ids = 0
        unknown_payment_methods = 0
        invalid_amounts = 0

        for row in rows:
            amount = number(row.get("valid_amount", row.get("amount")))
            device_score = number(row.get("device_score"))
            transaction_id = row.get("transaction_id")

            if not transaction_id or str(transaction_id).strip().upper() in ("UNKNOWN", "NONE", "NULL"):
                missing_transaction_ids += 1

            if str(row.get("payment_method") or "").strip().upper() in ("", "UNKNOWN"):
                unknown_payment_methods += 1

            if amount is None or amount <= 0 or row.get("amount_valid") is False:
                invalid_amounts += 1

            indicators = []

            if upper_fence is not None and amount is not None and amount > upper_fence:
                indicators.append({
                    "code": "AMOUNT_IQR_OUTLIER",
                    "description": "Transaction amount is above the live-record IQR upper fence.",
                    "threshold": round(upper_fence, 2)
                })

            # Device score is documented in the observed 0-100 scale.
            # This transparent screening threshold is not a fraud prediction.
            if device_score is not None and 0 <= device_score <= 100 and device_score <= 20:
                indicators.append({
                    "code": "LOW_DEVICE_SCORE",
                    "description": "Device score is 20 or below on the observed 0-100 scale.",
                    "threshold": 20
                })

            if indicators:
                anomalies.append({
                    "prediction_id": row.get("prediction_id") or row.get("id"),
                    "transaction_id": transaction_id,
                    "district": row.get("district") or "Unknown",
                    "amount": amount,
                    "hour": row.get("hour"),
                    "device_score": device_score,
                    "payment_method": row.get("payment_method") or "Unknown",
                    "prediction": row.get("prediction"),
                    "indicators": indicators,
                    "severity": "REVIEW_REQUIRED"
                })

        anomalies.sort(
            key=lambda item: (
                len(item["indicators"]),
                item["amount"] if item["amount"] is not None else 0
            ),
            reverse=True
        )

        return {
            "status": "evaluated" if rows else "insufficient_data",
            "count": len(anomalies),
            "records_evaluated": len(rows),
            "amount_samples": len(valid_amounts),
            "amount_rule": {
                "status": "active" if upper_fence is not None else "insufficient_sample",
                "method": "IQR upper fence (Q3 + 1.5 x IQR)",
                "upper_fence": round(upper_fence, 2) if upper_fence is not None else None
            },
            "device_rule": {
                "status": "active",
                "method": "Device score <= 20 on observed 0-100 scale"
            },
            "anomalies": anomalies[:max(1, int(limit))],
            "data_quality": {
                "missing_or_unknown_transaction_ids": missing_transaction_ids,
                "unknown_payment_methods": unknown_payment_methods,
                "invalid_amount_records": invalid_amounts
            },
            "data_source": "live_application_predictions",
            "historical_dataset_used": False,
            "ml_model_used": False,
            "message": (
                "Live prediction records were screened using explainable rules. "
                "Anomaly indicators are not confirmed fraud and are separate from fraud probability. "
                "The current sample is not used to claim unsupervised ML performance."
                if rows else
                "No live prediction records are available for anomaly evaluation."
            )
        }

    @classmethod
    def get_intelligence(cls):
        return {"trend": cls.predict_fraud_trend(), "anomalies": cls.detect_anomalies(), "data_source": "live_application_predictions"}

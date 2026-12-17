import os

VALID_REVIEW_STATUSES = {
    "NOT_REQUIRED", "PENDING_REVIEW", "APPROVED", "REJECTED", "ESCALATED"
}

def clean_optional_id(value):
    if value is None:
        return None
    value = str(value).strip()
    if value.lower() in {
        "", "none", "null", "nan", "n/a", "na", "unknown",
        "undefined", "cust-000000", "customer-000000", "unknown-customer"
    }:
        return None
    return value

def normalize_district(value):
    if value is None:
        return None
    value = str(value).strip()
    if value.lower() in {
        "", "unknown", "none", "null", "nan", "n/a", "na",
        "undefined", "not available", "not_available"
    }:
        return None
    return value

def normalize_payment_method(value):
    if value is None:
        return None
    value = str(value).strip().upper()
    aliases = {
        "GOOGLE PAY": "UPI", "GPAY": "UPI", "PHONEPE": "UPI",
        "PHONE PE": "UPI", "PAYTM UPI": "UPI",
        "DEBIT": "DEBIT_CARD", "DEBIT CARD": "DEBIT_CARD",
        "CREDIT": "CREDIT_CARD", "CREDIT CARD": "CREDIT_CARD",
        "NET BANKING": "NET_BANKING",
        "INTERNET BANKING": "NET_BANKING",
        "BANK TRANSFER": "BANK_TRANSFER"
    }
    value = aliases.get(value, value)
    allowed = {
        "UPI", "CARD", "CREDIT_CARD", "DEBIT_CARD",
        "NET_BANKING", "WALLET", "CASH", "BANK_TRANSFER"
    }
    return value if value in allowed else None

def normalize_prediction(value):
    if value is None:
        return None
    value = str(value).strip().upper()
    aliases = {
        "1": "FRAUD", "TRUE": "FRAUD", "YES": "FRAUD",
        "FRAUDULENT": "FRAUD", "0": "SAFE", "FALSE": "SAFE",
        "NO": "SAFE", "LEGITIMATE": "SAFE", "NORMAL": "SAFE"
    }
    value = aliases.get(value, value)
    return value if value in {"FRAUD", "SAFE"} else None

def normalize_review_status(prediction, existing_status=None):
    prediction = normalize_prediction(prediction)
    if prediction == "SAFE":
        return "NOT_REQUIRED"
    if prediction == "FRAUD":
        status = str(existing_status or "").strip().upper()
        if status in {"PENDING_REVIEW", "APPROVED", "REJECTED", "ESCALATED"}:
            return status
        return "PENDING_REVIEW"
    return "PENDING_REVIEW"

def get_fraud_threshold(default=0.5):
    try:
        value = float(os.getenv("AIOS_FRAUD_THRESHOLD", default))
        return value if 0 <= value <= 1 else float(default)
    except (ValueError, TypeError):
        return float(default)

def classify_risk(probability):
    try:
        score = float(probability)
    except (ValueError, TypeError):
        return "NOT_AVAILABLE"
    if not 0 <= score <= 1:
        return "NOT_AVAILABLE"
    if score < 0.30:
        return "LOW"
    if score < 0.70:
        return "MEDIUM"
    return "HIGH"

def normalize_prediction_record(record):
    if not isinstance(record, dict):
        raise TypeError("Prediction record must be a dictionary")
    result = dict(record)
    prediction = normalize_prediction(
        result.get("prediction") or result.get("predicted_class") or result.get("label")
    )
    result["prediction"] = prediction
    result["review_status"] = normalize_review_status(
        prediction, result.get("review_status")
    )
    result["customer_id"] = clean_optional_id(result.get("customer_id"))
    result["district"] = normalize_district(result.get("district"))
    method = normalize_payment_method(result.get("payment_method"))
    if method:
        result["payment_method"] = method
    probability = result.get("fraud_probability", result.get("probability"))
    result["risk_band"] = classify_risk(probability)
    return result

def calculate_verified_metrics(actual_labels, predicted_labels):
    if actual_labels is None or predicted_labels is None:
        return {"status": "NOT_AVAILABLE"}
    actual, predicted = list(actual_labels), list(predicted_labels)
    if not actual or len(actual) != len(predicted):
        return {"status": "NOT_AVAILABLE"}

    def binary(value):
        value = str(value).strip().upper()
        if value in {"1", "TRUE", "FRAUD", "YES"}:
            return 1
        if value in {"0", "FALSE", "SAFE", "NO", "LEGITIMATE"}:
            return 0
        raise ValueError("Unsupported label")

    try:
        y_true = [binary(x) for x in actual]
        y_pred = [binary(x) for x in predicted]
    except (ValueError, TypeError):
        return {"status": "NOT_AVAILABLE"}

    tp = sum(a == 1 and p == 1 for a, p in zip(y_true, y_pred))
    tn = sum(a == 0 and p == 0 for a, p in zip(y_true, y_pred))
    fp = sum(a == 0 and p == 1 for a, p in zip(y_true, y_pred))
    fn = sum(a == 1 and p == 0 for a, p in zip(y_true, y_pred))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "status": "AVAILABLE",
        "sample_size": len(y_true),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": {
            "true_positive": tp, "true_negative": tn,
            "false_positive": fp, "false_negative": fn
        }
    }

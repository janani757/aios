from collections import Counter
from .aios_integrity import normalize_prediction_record

def build_live_analytics(records):
    """
    Supply persisted live prediction/operation records only.
    Do not pass historical training CSV rows.
    """
    normalized = [normalize_prediction_record(r) for r in records]
    total = len(normalized)
    fraud = sum(r.get("prediction") == "FRAUD" for r in normalized)
    safe = sum(r.get("prediction") == "SAFE" for r in normalized)
    unknown_district = sum(not r.get("district") for r in normalized)

    district_counts = Counter(
        r["district"] for r in normalized if r.get("district")
    )
    payment_counts = Counter(
        r["payment_method"] for r in normalized if r.get("payment_method")
    )
    risk_counts = Counter(r.get("risk_band", "NOT_AVAILABLE") for r in normalized)

    routes = Counter()
    for record in normalized:
        source = record.get("source_location")
        destination = record.get("destination_location")
        if source and destination:
            routes[(str(source), str(destination))] += 1

    return {
        "source": "LIVE_OPERATIONAL_RECORDS",
        "sample_size": total,
        "fraud_count": fraud,
        "safe_count": safe,
        "fraud_percentage": round(fraud * 100 / total, 2) if total else 0,
        "unknown_district_count": unknown_district,
        "district_counts": dict(district_counts),
        "payment_method_counts": dict(payment_counts),
        "risk_band_counts": dict(risk_counts),
        "transaction_routes": [
            {"source": source, "destination": destination, "count": count}
            for (source, destination), count in routes.items()
        ]
    }

def filter_live_records(records, prediction=None, district=None, payment_method=None):
    result = []
    for record in records:
        normalized = normalize_prediction_record(record)
        if prediction and normalized.get("prediction") != str(prediction).upper():
            continue
        if district and normalized.get("district") != district:
            continue
        if payment_method and normalized.get("payment_method") != str(payment_method).upper():
            continue
        result.append(normalized)
    return result

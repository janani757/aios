import csv
import io
from datetime import datetime, timezone
from .aios_integrity import normalize_prediction_record

def build_report_summary(records):
    normalized = [normalize_prediction_record(r) for r in records]
    total = len(normalized)
    fraud = sum(r.get("prediction") == "FRAUD" for r in normalized)
    safe = sum(r.get("prediction") == "SAFE" for r in normalized)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": "LIVE_OPERATIONAL_RECORDS",
        "sample_size": total,
        "fraud_count": fraud,
        "safe_count": safe,
        "fraud_percentage": round(fraud * 100 / total, 2) if total else 0,
        "unknown_district_count": sum(not r.get("district") for r in normalized)
    }

def build_live_csv(records):
    """
    Exports only the live records supplied by the caller.
    Never pass the historical training dataset here.
    """
    output = io.StringIO()
    fields = [
        "prediction_id", "customer_id", "prediction",
        "fraud_probability", "risk_band", "review_status",
        "district", "payment_method", "created_at"
    ]
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()

    for record in records:
        normalized = normalize_prediction_record(record)
        writer.writerow(normalized)

    return output.getvalue()

def build_district_report(records):
    result = {}
    for record in records:
        normalized = normalize_prediction_record(record)
        district = normalized.get("district")
        if not district:
            continue
        bucket = result.setdefault(district, {
            "total": 0, "fraud": 0, "safe": 0
        })
        bucket["total"] += 1
        if normalized.get("prediction") == "FRAUD":
            bucket["fraud"] += 1
        elif normalized.get("prediction") == "SAFE":
            bucket["safe"] += 1

    for bucket in result.values():
        bucket["fraud_percentage"] = round(
            bucket["fraud"] * 100 / bucket["total"], 2
        ) if bucket["total"] else 0

    return result

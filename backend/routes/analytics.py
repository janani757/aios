from flask import Blueprint, jsonify

from services.fraud_service import FraudService


analytics_bp = Blueprint(
    "analytics",
    __name__,
)


# ============================================================
# SHARED DATA LOADER
# ============================================================

def load_data():
    """
    Analytics source: saved predictions created by this application.
    Historical CSV is deliberately excluded from dashboard analytics.
    """
    import pandas as pd

    rows = FraudService._rows()
    records = []

    for row in rows:
        records.append({
            "PaymentMethod": row.get("payment_method") or "Unknown",
            "TransactionID": row.get("transaction_id") or row.get("id"),
            "Fraud": 1 if FraudService._is_fraud(row.get("prediction")) else 0,
            "Hour": row.get("hour"),
            "District": row.get("district") or "Unknown",
            "Amount": FraudService._amount(row.get("amount")),
        })

    return pd.DataFrame(
        records,
        columns=[
            "PaymentMethod", "TransactionID", "Fraud",
            "Hour", "District", "Amount"
        ]
    )


# ============================================================
# PAYMENT ANALYTICS
# ============================================================

@analytics_bp.route(
    "/api/analytics/payment",
    methods=["GET"],
)
def payment_analytics():

    try:
        df = load_data()

        if df is None or df.empty:
            return jsonify({
                "success": True,
                "data": [],
            })

        required_columns = [
            "PaymentMethod",
            "TransactionID",
            "Fraud",
        ]

        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing:
            return jsonify({
                "success": False,
                "error": (
                    "Missing dataset columns: "
                    + ", ".join(missing)
                ),
                "data": [],
            }), 500

        result = (
            df.groupby(
                "PaymentMethod",
                dropna=False,
            )
            .agg(
                transactions=(
                    "TransactionID",
                    "count",
                ),
                frauds=(
                    "Fraud",
                    "sum",
                ),
            )
            .reset_index()
        )

        result["PaymentMethod"] = (
            result["PaymentMethod"]
            .fillna("Unknown")
            .astype(str)
        )

        result["fraud_rate"] = (
            result["frauds"]
            / result["transactions"].replace(0, 1)
            * 100
        ).round(2)

        return jsonify({
            "success": True,
            "data": result.to_dict(
                orient="records",
            ),
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
            "data": [],
        }), 500


# ============================================================
# HOURLY ANALYTICS
# ============================================================

@analytics_bp.route(
    "/api/analytics/hourly",
    methods=["GET"],
)
def hourly_analytics():

    try:
        df = load_data()

        if df is None or df.empty:
            return jsonify({
                "success": True,
                "data": [],
            })

        required_columns = [
            "Hour",
            "TransactionID",
            "Fraud",
        ]

        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing:
            return jsonify({
                "success": False,
                "error": (
                    "Missing dataset columns: "
                    + ", ".join(missing)
                ),
                "data": [],
            }), 500

        result = (
            df.groupby(
                "Hour",
                dropna=False,
            )
            .agg(
                transactions=(
                    "TransactionID",
                    "count",
                ),
                frauds=(
                    "Fraud",
                    "sum",
                ),
            )
            .reset_index()
            .sort_values("Hour")
        )

        result["fraud_rate"] = (
            result["frauds"]
            / result["transactions"].replace(0, 1)
            * 100
        ).round(2)

        return jsonify({
            "success": True,
            "data": result.to_dict(
                orient="records",
            ),
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
            "data": [],
        }), 500


# ============================================================
# DISTRICT ANALYTICS
# ============================================================

@analytics_bp.route(
    "/api/analytics/district",
    methods=["GET"],
)
def district_analytics():

    try:
        df = load_data()

        if df is None or df.empty:
            return jsonify({
                "success": True,
                "data": [],
            })

        required_columns = [
            "District",
            "TransactionID",
            "Fraud",
            "Amount",
        ]

        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing:
            return jsonify({
                "success": False,
                "error": (
                    "Missing dataset columns: "
                    + ", ".join(missing)
                ),
                "data": [],
            }), 500

        working = df.copy()

        working["District"] = (
            working["District"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

        working["Fraud"] = (
            working["Fraud"]
            .fillna(0)
            .astype(float)
        )

        working["Amount"] = (
            working["Amount"]
            .fillna(0)
            .astype(float)
        )

        # ----------------------------------------------------
        # Main district aggregation
        # ----------------------------------------------------

        result = (
            working.groupby(
                "District",
                dropna=False,
            )
            .agg(
                transactions=(
                    "TransactionID",
                    "count",
                ),
                frauds=(
                    "Fraud",
                    "sum",
                ),
                total_amount=(
                    "Amount",
                    "sum",
                ),
            )
            .reset_index()
        )

        result["transactions"] = (
            result["transactions"]
            .astype(int)
        )

        result["frauds"] = (
            result["frauds"]
            .astype(int)
        )

        result["fraud_rate"] = (
            result["frauds"]
            / result["transactions"].replace(0, 1)
            * 100
        ).round(2)

        # ----------------------------------------------------
        # High-value fraud
        # ----------------------------------------------------

        high_value = (
            working[
                (working["Fraud"] == 1)
                & (working["Amount"] >= 150000)
            ]
            .groupby("District")
            .size()
            .to_dict()
        )

        result["high_value_fraud"] = (
            result["District"]
            .map(high_value)
            .fillna(0)
            .astype(int)
        )

        # ----------------------------------------------------
        # Average amount
        # ----------------------------------------------------

        average_amount = (
            working.groupby(
                "District",
                dropna=False,
            )["Amount"]
            .mean()
            .to_dict()
        )

        result["avg_amount"] = (
            result["District"]
            .map(average_amount)
            .fillna(0)
            .astype(float)
            .round(2)
        )

        # ----------------------------------------------------
        # Risk
        # ----------------------------------------------------

        result["risk"] = (
            result["fraud_rate"]
        )

        # ----------------------------------------------------
        # Sort by fraud count
        # ----------------------------------------------------

        result = result.sort_values(
            by=[
                "frauds",
                "risk",
            ],
            ascending=[
                False,
                False,
            ],
        )

        # ----------------------------------------------------
        # Build JSON records
        # ----------------------------------------------------

        records = []

        for _, row in result.iterrows():

            district = str(
                row["District"]
            )

            transactions = int(
                row["transactions"]
            )

            frauds = int(
                row["frauds"]
            )

            fraud_rate = float(
                row["fraud_rate"]
            )

            total_amount = float(
                row["total_amount"]
            )

            high_value_fraud = int(
                row["high_value_fraud"]
            )

            avg_amount = float(
                row["avg_amount"]
            )

            risk = float(
                row["risk"]
            )

            records.append({
                "District": district,
                "district": district,
                "transactions": transactions,
                "frauds": frauds,
                "fraud": frauds,
                "fraud_rate": fraud_rate,
                "risk": risk,
                "total_amount": total_amount,
                "high_value_fraud": high_value_fraud,
                "avg_amount": avg_amount,
            })

        return jsonify({
            "success": True,
            "data": records,
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
            "data": [],
        }), 500


# ============================================================
# COMPATIBILITY ALIAS
# ============================================================

@analytics_bp.route(
    "/api/analytics/districts",
    methods=["GET"],
)
def district_analytics_alias():

    return district_analytics()
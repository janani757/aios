from __future__ import annotations

import os
from typing import Any, Dict, List

import pandas as pd


# ============================================================
# DATASET PATH
# ============================================================

BACKEND_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

PROJECT_DIR = os.path.dirname(
    BACKEND_DIR
)

FRAUD_FILE = os.path.join(
    PROJECT_DIR,
    "data",
    "fraud.csv",
)


# ============================================================
# ANALYTICS SERVICE
# ============================================================

class AnalyticsService:

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    @staticmethod
    def load_data() -> pd.DataFrame:
        if not os.path.exists(FRAUD_FILE):
            raise FileNotFoundError(
                f"Dataset not found: {FRAUD_FILE}"
            )

        return pd.read_csv(FRAUD_FILE)

    # --------------------------------------------------------
    # DASHBOARD COMPATIBILITY
    # --------------------------------------------------------

    @staticmethod
    def get_dashboard() -> Dict[str, Any]:
        df = AnalyticsService.load_data()

        if df.empty:
            return {
                "success": True,
                "transactions": 0,
                "frauds": 0,
                "fraud_rate": 0.0,
                "districts": [],
            }

        transactions = int(len(df))

        if "Fraud" in df.columns:
            frauds = int(
                pd.to_numeric(
                    df["Fraud"],
                    errors="coerce"
                )
                .fillna(0)
                .sum()
            )
        else:
            frauds = 0

        fraud_rate = (
            (frauds / transactions) * 100
            if transactions > 0
            else 0.0
        )

        districts = AnalyticsService.district_analysis()

        return {
            "success": True,
            "transactions": transactions,
            "frauds": frauds,
            "fraud_rate": round(fraud_rate, 2),
            "districts": districts,
        }

    # --------------------------------------------------------
    # DISTRICT ANALYSIS
    # --------------------------------------------------------

    @staticmethod
    def district_analysis() -> List[Dict[str, Any]]:
        df = AnalyticsService.load_data()

        if df.empty:
            return []

        required = [
            "District",
            "TransactionID",
            "Fraud",
            "Amount",
        ]

        missing = [
            column
            for column in required
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                "Missing dataset columns: "
                + ", ".join(missing)
            )

        working = df.copy()

        working["District"] = (
            working["District"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

        working["Fraud"] = (
            pd.to_numeric(
                working["Fraud"],
                errors="coerce"
            )
            .fillna(0)
        )

        working["Amount"] = (
            pd.to_numeric(
                working["Amount"],
                errors="coerce"
            )
            .fillna(0)
        )

        result = (
            working
            .groupby(
                "District",
                dropna=False
            )
            .agg(
                transactions=(
                    "TransactionID",
                    "count"
                ),
                frauds=(
                    "Fraud",
                    "sum"
                ),
                total_amount=(
                    "Amount",
                    "sum"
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
            /
            result["transactions"].replace(
                0,
                1
            )
            *
            100
        ).round(2)

        result["risk"] = result["fraud_rate"]

        result = result.sort_values(
            by="risk",
            ascending=False
        )

        records: List[Dict[str, Any]] = []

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

            records.append({
                "District": district,
                "district": district,
                "transactions": transactions,
                "frauds": frauds,
                "fraud": frauds,
                "fraud_rate": fraud_rate,
                "risk": fraud_rate,
                "total_amount": total_amount,
            })

        return records

    # --------------------------------------------------------
    # PAYMENT METHOD ANALYSIS
    # --------------------------------------------------------

    @staticmethod
    def payment_method_analysis() -> List[Dict[str, Any]]:
        df = AnalyticsService.load_data()

        if df.empty:
            return []

        required = [
            "PaymentMethod",
            "TransactionID",
            "Fraud",
        ]

        missing = [
            column
            for column in required
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                "Missing dataset columns: "
                + ", ".join(missing)
            )

        result = (
            df
            .groupby(
                "PaymentMethod",
                dropna=False
            )
            .agg(
                transactions=(
                    "TransactionID",
                    "count"
                ),
                frauds=(
                    "Fraud",
                    "sum"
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
            /
            result["transactions"].replace(
                0,
                1
            )
            *
            100
        ).round(2)

        return result.to_dict(
            orient="records"
        )

    # --------------------------------------------------------
    # HOURLY ANALYSIS
    # --------------------------------------------------------

    @staticmethod
    def hourly_analysis() -> List[Dict[str, Any]]:
        df = AnalyticsService.load_data()

        if df.empty:
            return []

        required = [
            "Hour",
            "TransactionID",
            "Fraud",
        ]

        missing = [
            column
            for column in required
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                "Missing dataset columns: "
                + ", ".join(missing)
            )

        result = (
            df
            .groupby(
                "Hour",
                dropna=False
            )
            .agg(
                transactions=(
                    "TransactionID",
                    "count"
                ),
                frauds=(
                    "Fraud",
                    "sum"
                ),
            )
            .reset_index()
            .sort_values("Hour")
        )

        result["fraud_rate"] = (
            result["frauds"]
            /
            result["transactions"].replace(
                0,
                1
            )
            *
            100
        ).round(2)

        return result.to_dict(
            orient="records"
        )

    # --------------------------------------------------------
    # SALES CHART
    # --------------------------------------------------------

    @staticmethod
    def sales_chart() -> List[Dict[str, Any]]:
        df = AnalyticsService.load_data()

        if df.empty or "Amount" not in df.columns:
            return []

        columns = []

        if "TransactionID" in df.columns:
            columns.append("TransactionID")

        columns.append("Amount")

        result = (
            df[columns]
            .tail(100)
        )

        return result.to_dict(
            orient="records"
        )

    # --------------------------------------------------------
    # FRAUD CHART
    # --------------------------------------------------------

    @staticmethod
    def fraud_chart() -> List[Dict[str, Any]]:
        df = AnalyticsService.load_data()

        if df.empty or "Fraud" not in df.columns:
            return []

        frauds = int(
            pd.to_numeric(
                df["Fraud"],
                errors="coerce"
            )
            .fillna(0)
            .sum()
        )

        normal = max(
            0,
            len(df) - frauds
        )

        return [
            {
                "name": "Fraud",
                "value": frauds,
            },
            {
                "name": "Normal",
                "value": normal,
            },
        ]

    # --------------------------------------------------------
    # DISTRICT SALES
    # --------------------------------------------------------

    @staticmethod
    def district_sales() -> List[Dict[str, Any]]:
        df = AnalyticsService.load_data()

        if df.empty:
            return []

        required = [
            "District",
            "Amount",
        ]

        missing = [
            column
            for column in required
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                "Missing dataset columns: "
                + ", ".join(missing)
            )

        result = (
            df
            .groupby(
                "District",
                dropna=False
            )["Amount"]
            .sum()
            .reset_index()
            .sort_values(
                "Amount",
                ascending=False
            )
        )

        return result.to_dict(
            orient="records"
        )

    # --------------------------------------------------------
    # AI SUMMARY
    # --------------------------------------------------------

    @staticmethod
    def ai_summary() -> Dict[str, Any]:
        dashboard = (
            AnalyticsService.get_dashboard()
        )

        districts = (
            AnalyticsService.district_analysis()
        )

        top_district = (
            districts[0]
            if districts
            else None
        )

        return {
            "transactions": dashboard.get(
                "transactions",
                0
            ),
            "frauds": dashboard.get(
                "frauds",
                0
            ),
            "fraud_rate": dashboard.get(
                "fraud_rate",
                0.0
            ),
            "top_risk_district": top_district,
        }
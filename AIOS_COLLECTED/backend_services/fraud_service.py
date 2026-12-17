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
# SERVICE
# ============================================================

class FraudService:

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    @staticmethod
    def load_data() -> pd.DataFrame:

        if not os.path.exists(
            FRAUD_FILE
        ):
            raise FileNotFoundError(
                f"Dataset not found: {FRAUD_FILE}"
            )

        df = pd.read_csv(
            FRAUD_FILE
        )

        return df


    # --------------------------------------------------------
    # DASHBOARD STATISTICS
    # --------------------------------------------------------

    @staticmethod
    def dashboard() -> Dict[str, Any]:

        df = FraudService.load_data()

        if df.empty:
            return {
                "success": True,
                "transactions": 0,
                "frauds": 0,
                "fraud_rate": 0,
                "risk_score": 0,
                "revenue_saved": 0,
            }

        transactions = int(
            len(df)
        )

        frauds = int(
            pd.to_numeric(
                df["Fraud"],
                errors="coerce",
            )
            .fillna(0)
            .sum()
        )

        fraud_rate = (
            frauds
            /
            transactions
            *
            100
            if transactions
            else 0
        )

        amount = (
            pd.to_numeric(
                df["Amount"],
                errors="coerce",
            )
            .fillna(0)
        )

        fraud_amount = float(
            amount[
                pd.to_numeric(
                    df["Fraud"],
                    errors="coerce",
                )
                .fillna(0)
                .astype(int)
                == 1
            ].sum()
        )

        protected_revenue = (
            fraud_amount * 0.60
        )

        customers = (
            int(
                df["CustomerID"]
                .nunique()
            )
            if "CustomerID" in df.columns
            else transactions
        )

        return {
            "success": True,
            "transactions": transactions,
            "frauds": frauds,
            "fraud_rate": round(
                fraud_rate,
                2,
            ),
            "risk_score": round(
                fraud_rate,
                2,
            ),
            "revenue_saved": round(
                protected_revenue,
                2,
            ),
            "customers": customers,
            "fraud_percentage": round(
                fraud_rate,
                2,
            ),
        }


    # --------------------------------------------------------
    # COMPATIBILITY METHOD
    # --------------------------------------------------------

    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """
        ChatBotService expects this method.
        Reuse the existing dashboard calculation instead
        of duplicating logic.
        """
        return FraudService.dashboard()


    # --------------------------------------------------------
    # DISTRICT DATA
    # --------------------------------------------------------

    @staticmethod
    def district_data() -> List[Dict[str, Any]]:

        df = FraudService.load_data()

        if df.empty:
            return []

        required = [
            "District",
            "TransactionID",
            "Fraud",
        ]

        for column in required:
            if column not in df.columns:
                raise ValueError(
                    f"Missing dataset column: {column}"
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
                errors="coerce",
            )
            .fillna(0)
        )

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
            )
            .reset_index()
        )

        result["frauds"] = (
            result["frauds"]
            .astype(int)
        )

        result["transactions"] = (
            result["transactions"]
            .astype(int)
        )

        result["risk"] = (
            result["frauds"]
            /
            result["transactions"].replace(
                0,
                1,
            )
            *
            100
        ).round(2)

        result = result.sort_values(
            "risk",
            ascending=False,
        )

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

            risk = float(
                row["risk"]
            )

            records.append({
                "District": district,
                "district": district,
                "transactions": transactions,
                "frauds": frauds,
                "fraud": frauds,
                "risk": risk,
                "fraud_rate": risk,
            })

        return records


    # --------------------------------------------------------
    # TOP DISTRICTS
    # --------------------------------------------------------

    @staticmethod
    def top_districts() -> List[Dict[str, Any]]:

        rows = (
            FraudService
            .district_data()
        )

        return rows[:10]


    # --------------------------------------------------------
    # RECENT ALERTS
    # --------------------------------------------------------

    @staticmethod
    def recent_alerts(
        limit: int = 10,
    ) -> List[Dict[str, Any]]:

        df = FraudService.load_data()

        if df.empty:
            return []

        working = df.copy()

        if "Fraud" not in working.columns:
            return []

        working["Fraud"] = (
            pd.to_numeric(
                working["Fraud"],
                errors="coerce",
            )
            .fillna(0)
        )

        fraud_rows = working[
            working["Fraud"] == 1
        ]

        if fraud_rows.empty:
            return []

        fraud_rows = fraud_rows.tail(
            limit
        )

        records = []

        for _, row in fraud_rows.iterrows():

            amount = float(
                pd.to_numeric(
                    row.get(
                        "Amount",
                        0,
                    ),
                    errors="coerce",
                )
                or 0
            )

            transaction_id = row.get(
                "TransactionID",
                row.get(
                    "transaction_id",
                    row.get(
                        "id",
                        None,
                    ),
                ),
            )

            district = row.get(
                "District",
                "Unknown",
            )

            records.append({
                "transaction_id":
                    transaction_id,

                "TransactionID":
                    transaction_id,

                "district":
                    str(district),

                "District":
                    str(district),

                "amount":
                    amount,

                "Amount":
                    amount,

                "type":
                    "Fraud Detected",

                "message":
                    "Fraud Detected",
            })

        return list(
            reversed(records)
        )
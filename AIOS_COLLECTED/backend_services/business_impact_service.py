"""
business_impact_service.py

Enterprise Business Impact Engine.

Calculates business-facing fraud metrics from the
existing fraud.csv dataset.
"""

import os
from typing import Any, Dict

import pandas as pd


# ============================================================
# DATA PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

FRAUD_FILE = os.path.join(
    BASE_DIR,
    "data",
    "fraud.csv"
)


class BusinessImpactService:

    # ========================================================
    # LOAD DATA
    # ========================================================

    @staticmethod
    def _load_data():

        if not os.path.exists(FRAUD_FILE):

            raise FileNotFoundError(
                f"Fraud dataset not found: {FRAUD_FILE}"
            )

        return pd.read_csv(FRAUD_FILE)

    # ========================================================
    # BUSINESS IMPACT
    # ========================================================

    @classmethod
    def get_business_impact(
        cls
    ) -> Dict[str, Any]:

        df = cls._load_data()

        total_transactions = int(
            len(df)
        )

        # ----------------------------------------------------
        # FRAUD RECORDS
        # ----------------------------------------------------

        if "Fraud" in df.columns:

            fraud_mask = (
                pd.to_numeric(
                    df["Fraud"],
                    errors="coerce"
                )
                .fillna(0)
                .eq(1)
            )

            fraud_df = df[
                fraud_mask
            ].copy()

        else:

            fraud_df = df.iloc[0:0].copy()

        fraud_transactions = int(
            len(fraud_df)
        )

        # ----------------------------------------------------
        # AMOUNT
        # ----------------------------------------------------

        if "Amount" in fraud_df.columns:

            fraud_df["Amount"] = (
                pd.to_numeric(
                    fraud_df["Amount"],
                    errors="coerce"
                )
                .fillna(0)
            )

        fraud_amount = round(
            float(
                fraud_df["Amount"].sum()
            )
            if "Amount" in fraud_df.columns
            else 0.0,
            2
        )

        # ----------------------------------------------------
        # FRAUD RATE
        # ----------------------------------------------------

        fraud_rate = 0.0

        if total_transactions > 0:

            fraud_rate = round(
                (
                    fraud_transactions
                    / total_transactions
                )
                * 100,
                2
            )

        # ----------------------------------------------------
        # HIGH-VALUE FRAUD
        # ----------------------------------------------------

        high_value_threshold = 100000

        if "Amount" in fraud_df.columns:

            high_value_df = fraud_df[
                fraud_df["Amount"]
                >= high_value_threshold
            ]

        else:

            high_value_df = fraud_df

        high_value_cases = int(
            len(high_value_df)
        )

        high_value_amount = round(
            float(
                high_value_df["Amount"].sum()
            )
            if "Amount" in high_value_df.columns
            else 0.0,
            2
        )

        # ----------------------------------------------------
        # ESTIMATED PREVENTED AMOUNT
        # ----------------------------------------------------
        #
        # This is explicitly a scenario estimate.
        # It is not claimed as actual recovered revenue.
        # ----------------------------------------------------

        estimated_prevention_rate = 0.60

        estimated_prevented_amount = round(
            fraud_amount
            * estimated_prevention_rate,
            2
        )

        potential_exposure = round(
            max(
                fraud_amount
                - estimated_prevented_amount,
                0
            ),
            2
        )

        # ----------------------------------------------------
        # CUSTOMER IMPACT
        # ----------------------------------------------------

        customer_column = None

        for candidate in [
            "CustomerID",
            "CustomerId",
            "Customer",
            "AccountID",
            "AccountId"
        ]:

            if candidate in fraud_df.columns:

                customer_column = candidate
                break

        if customer_column:

            affected_customers = int(
                fraud_df[
                    customer_column
                ]
                .dropna()
                .nunique()
            )

            customer_metric_type = (
                "unique_customer_identifier"
            )

        else:

            affected_customers = (
                fraud_transactions
            )

            customer_metric_type = (
                "fraud_transactions_proxy"
            )

        # ----------------------------------------------------
        # TOP DISTRICT
        # ----------------------------------------------------

        top_risk_area = None
        top_risk_area_cases = 0
        top_risk_area_amount = 0.0

        if (
            "District" in fraud_df.columns
            and not fraud_df.empty
        ):

            district_stats = (
                fraud_df
                .groupby("District")
                .agg(
                    fraud_cases=(
                        "Fraud",
                        "count"
                    ),
                    fraud_amount=(
                        "Amount",
                        "sum"
                    )
                )
                .sort_values(
                    "fraud_cases",
                    ascending=False
                )
            )

            if not district_stats.empty:

                top_risk_area = str(
                    district_stats.index[0]
                )

                top_risk_area_cases = int(
                    district_stats.iloc[0][
                        "fraud_cases"
                    ]
                )

                top_risk_area_amount = round(
                    float(
                        district_stats.iloc[0][
                            "fraud_amount"
                        ]
                    ),
                    2
                )

        # ----------------------------------------------------
        # TOP PAYMENT METHOD
        # ----------------------------------------------------

        top_payment_method = None

        if (
            "PaymentMethod" in fraud_df.columns
            and not fraud_df.empty
        ):

            counts = (
                fraud_df[
                    "PaymentMethod"
                ]
                .value_counts()
            )

            if not counts.empty:

                top_payment_method = str(
                    counts.index[0]
                )

        # ----------------------------------------------------
        # OVERALL BUSINESS RISK
        # ----------------------------------------------------

        if fraud_rate >= 20:

            overall_risk = "CRITICAL"

        elif fraud_rate >= 15:

            overall_risk = "HIGH"

        elif fraud_rate >= 8:

            overall_risk = "MEDIUM"

        else:

            overall_risk = "LOW"

        # ----------------------------------------------------
        # RECOMMENDATION
        # ----------------------------------------------------

        if overall_risk == "CRITICAL":

            recommendation = (
                "Immediately increase transaction "
                "verification and escalate critical "
                "fraud incidents."
            )

        elif overall_risk == "HIGH":

            recommendation = (
                "Increase monitoring and verification "
                "for high-value and anomalous transactions."
            )

        elif overall_risk == "MEDIUM":

            recommendation = (
                "Strengthen transaction monitoring and "
                "review emerging fraud patterns."
            )

        else:

            recommendation = (
                "Continue current controls and monitor "
                "fraud trends."
            )

        # ----------------------------------------------------
        # FINAL RESULT
        # ----------------------------------------------------

        return {

            "data_source": "data/fraud.csv",

            "transactions": {
                "total": total_transactions,
                "fraud": fraud_transactions,
                "fraud_rate": fraud_rate
            },

            "financial_impact": {

                "fraud_amount": fraud_amount,

                "estimated_prevented_amount":
                    estimated_prevented_amount,

                "potential_exposure":
                    potential_exposure,

                "high_value_fraud_amount":
                    high_value_amount
            },

            "customers": {

                "affected_customers":
                    affected_customers,

                "metric_type":
                    customer_metric_type
            },

            "risk": {

                "overall_risk":
                    overall_risk,

                "top_risk_area":
                    top_risk_area,

                "top_risk_area_fraud_cases":
                    top_risk_area_cases,

                "top_risk_area_amount":
                    top_risk_area_amount,

                "top_payment_method":
                    top_payment_method
            },

            "high_value_fraud": {

                "threshold":
                    high_value_threshold,

                "cases":
                    high_value_cases
            },

            "assumptions": {

                "estimated_prevention_rate":
                    estimated_prevention_rate,

                "note": (
                    "Estimated prevented amount is a "
                    "scenario metric. Actual prevention "
                    "requires confirmed mitigation or "
                    "recovery records."
                )
            },

            "executive_recommendation":
                recommendation
        }

    # ========================================================
    # EXECUTIVE SUMMARY
    # ========================================================

    @classmethod
    def executive_summary(
        cls
    ) -> Dict[str, Any]:

        impact = cls.get_business_impact()

        return {

            "overall_risk":
                impact["risk"]["overall_risk"],

            "fraud_exposure":
                impact["financial_impact"]
                ["fraud_amount"],

            "estimated_protected_revenue":
                impact["financial_impact"]
                ["estimated_prevented_amount"],

            "potential_loss":
                impact["financial_impact"]
                ["potential_exposure"],

            "affected_customers":
                impact["customers"]
                ["affected_customers"],

            "critical_incidents":
                impact["high_value_fraud"]
                ["cases"],

            "top_risk_area":
                impact["risk"]
                ["top_risk_area"],

            "major_pattern": (
                (
                    "High-value fraud concentrated in "
                    f"{impact['risk']['top_risk_area']}"
                )
                if impact["risk"]["top_risk_area"]
                else
                "No district pattern available."
            ),

            "recommended_action":
                impact[
                    "executive_recommendation"
                ]
        }
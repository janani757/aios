import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

SALES_FILE = os.path.join(BASE_DIR, "data", "sales.csv")
FRAUD_FILE = os.path.join(BASE_DIR, "data", "fraud.csv")

# Read datasets
sales_df = pd.read_csv(SALES_FILE, encoding="latin1")
fraud_df = pd.read_csv(FRAUD_FILE)

# Convert Order Date to datetime
sales_df["Order Date"] = pd.to_datetime(sales_df["Order Date"])


def get_dashboard():
    return {
        "total_sales": round(float(sales_df["Sales"].sum()), 2),
        "total_profit": round(float(sales_df["Profit"].sum()), 2),
        "orders": int(len(sales_df)),
        "customers": int(sales_df["Customer ID"].nunique()),
        "fraud_cases": int(fraud_df["Fraud"].sum())
    }


def sales_chart():
    chart = (
        sales_df.groupby(sales_df["Order Date"].dt.strftime("%b"))["Sales"]
        .sum()
        .reset_index()
    )

    chart.columns = ["Month", "Sales"]

    month_order = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]

    chart["Month"] = pd.Categorical(
        chart["Month"],
        categories=month_order,
        ordered=True
    )

    chart = chart.sort_values("Month")

    return chart.to_dict(orient="records")


def fraud_chart():

    fraud_count = int(fraud_df["Fraud"].sum())

    return [
        {
            "name": "Fraud",
            "value": fraud_count
        },
        {
            "name": "Safe",
            "value": len(fraud_df) - fraud_count
        }
    ]


def district_sales():

    district = (
        sales_df.groupby("State")["Sales"]
        .sum()
        .reset_index()
    )

    district.columns = ["District", "Sales"]

    district = district.sort_values(
        by="Sales",
        ascending=False
    )

    return district.to_dict(orient="records")


def ai_summary():

    best_state = (
        sales_df.groupby("State")["Sales"]
        .sum()
        .idxmax()
    )

    total_sales = round(float(sales_df["Sales"].sum()), 2)
    total_profit = round(float(sales_df["Profit"].sum()), 2)
    fraud_cases = int(fraud_df["Fraud"].sum())

    return {
        "sales_trend": f"Total sales reached ${total_sales:,.2f}.",
        "best_district": best_state,
        "fraud_analysis": f"{fraud_cases} fraud transactions detected.",
        "recommendation": f"Increase inventory and marketing investment in {best_state}."
    }
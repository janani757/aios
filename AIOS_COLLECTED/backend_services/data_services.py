import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

SALES_FILE = os.path.join(DATA_DIR, "sales.csv")
FRAUD_FILE = os.path.join(DATA_DIR, "fraud.csv")


# ----------------------------
# Load datasets
# ----------------------------

sales_df = pd.read_csv(SALES_FILE)
fraud_df = pd.read_csv(FRAUD_FILE)


# ----------------------------
# KPI
# ----------------------------

def get_dashboard():

    total_sales = float(sales_df["Sales"].sum())

    total_profit = float(sales_df["Profit"].sum())

    total_orders = int(sales_df["Orders"].sum())

    total_customers = int(sales_df["Customers"].sum())

    fraud_cases = int(fraud_df["Fraud"].sum())

    return {
        "total_sales": round(total_sales,2),
        "total_profit": round(total_profit,2),
        "orders": total_orders,
        "customers": total_customers,
        "fraud_cases": fraud_cases
    }


# ----------------------------
# Sales Chart
# ----------------------------

def sales_chart():

    chart = (
        sales_df
        .groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    return chart.to_dict(orient="records")


# ----------------------------
# Fraud Chart
# ----------------------------

def fraud_chart():

    chart = (
        fraud_df
        .groupby("PaymentMethod")["Fraud"]
        .sum()
        .reset_index()
    )

    return chart.to_dict(orient="records")


# ----------------------------
# District Sales
# ----------------------------

def district_sales():

    district = (
        sales_df
        .groupby("District")["Sales"]
        .sum()
        .reset_index()
    )

    return district.to_dict(orient="records")


# ----------------------------
# AI Insights
# ----------------------------

def ai_summary():

    highest = (
        sales_df
        .groupby("District")["Sales"]
        .sum()
        .idxmax()
    )

    lowest = (
        sales_df
        .groupby("District")["Sales"]
        .sum()
        .idxmin()
    )

    total_fraud = int(fraud_df["Fraud"].sum())

    return {
        "highest_sales": highest,
        "lowest_sales": lowest,
        "fraud_cases": total_fraud,
        "recommendation":
            f"Increase inventory in {highest}. "
            f"Launch marketing campaign in {lowest}. "
            f"Monitor {total_fraud} fraud transactions."
    }
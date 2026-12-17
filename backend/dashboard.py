import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

SALES_FILE = os.path.join(BASE_DIR, "data", "sales.csv")
FRAUD_FILE = os.path.join(BASE_DIR, "data", "fraud_transactions.csv")


def dashboard_data():

    sales = pd.read_csv(SALES_FILE)
    fraud = pd.read_csv(FRAUD_FILE)

    return {
        "total_sales": float(sales["Sales"].sum()),
        "total_profit": float(sales["Profit"].sum()),
        "orders": int(len(sales)),
        "customers": int(sales["Customer ID"].nunique()),
        "fraud_cases": int(
            fraud["is_fraud"].sum()
            if "is_fraud" in fraud.columns
            else 0
        )
    }
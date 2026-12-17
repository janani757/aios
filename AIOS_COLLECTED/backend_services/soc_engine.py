import pandas as pd
import random
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

FRAUD_FILE = os.path.join(BASE_DIR, "data", "fraud_transactions.csv")


def get_soc_status():

    fraud = pd.read_csv(FRAUD_FILE)

    fraud_count = (
        int(fraud["is_fraud"].sum())
        if "is_fraud" in fraud.columns
        else 0
    )

    alerts = []

    if fraud_count > 0:

        alerts.append({
            "level": "HIGH",
            "title": "Fraud Activity",
            "message": f"{fraud_count} fraudulent transactions detected."
        })

    sales_drop = random.choice([True, False])

    if sales_drop:

        alerts.append({
            "level": "MEDIUM",
            "title": "Sales Warning",
            "message": "Sales dropped by 12% compared to yesterday."
        })

    server_load = random.randint(20, 95)

    if server_load > 80:

        alerts.append({
            "level": "HIGH",
            "title": "Server Load",
            "message": f"CPU usage reached {server_load}%."
        })

    ai_confidence = random.randint(88, 99)

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "server_load": server_load,
        "fraud_cases": fraud_count,
        "ai_confidence": ai_confidence,
        "alerts": alerts
    }
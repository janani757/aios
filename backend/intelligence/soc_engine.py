from backend.ml.fraud_predict import predict_fraud
import random

def soc_live():

    district_sales = [
        {"district": "Chennai", "sales": 1200000},
        {"district": "Coimbatore", "sales": 900000},
        {"district": "Madurai", "sales": 650000},
        {"district": "Salem", "sales": 450000},
        {"district": "Trichy", "sales": 550000},
    ]

    total_sales = sum(d["sales"] for d in district_sales)

    fraud = predict_fraud(
        amount=random.randint(1000, 25000),
        frequency=random.randint(1, 10),
        device_change=random.randint(0, 1)
    )

    alerts = []

    if fraud["risk"] == "HIGH":
        alerts.append("🚨 High fraud risk detected")

    return {
        "total_sales": total_sales,
        "district_sales": district_sales,
        "fraud": fraud,
        "alerts": alerts
    }
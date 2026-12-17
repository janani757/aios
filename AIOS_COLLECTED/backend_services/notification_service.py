import os
import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

FRAUD_FILE = os.path.join(BASE_DIR, "data", "fraud.csv")


class NotificationService:

    @staticmethod
    def get_notifications(limit=10):

        df = pd.read_csv(FRAUD_FILE)

        fraud_df = (
            df[df["Fraud"] == 1]
            .sort_values(
                by="TransactionID",
                ascending=False
            )
            .head(limit)
        )

        notifications = []

        for _, row in fraud_df.iterrows():

            notifications.append({

                "id": int(row["TransactionID"]),

                "title": "Fraud Detected",

                "message": (
                    f"Suspicious transaction detected in "
                    f"{row['District']}"
                ),

                "district": row["District"],

                "amount": float(row["Amount"]),

                "payment_method": row["PaymentMethod"],

                "hour": int(row["Hour"]),

                "device_score": int(row["DeviceScore"]),

                "severity": (
                    "High"
                    if row["Amount"] >= 100000
                    else "Medium"
                )

            })

        return notifications
import os
import random
import pandas as pd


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


class RealtimeService:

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
    # LATEST TRANSACTIONS
    # ========================================================

    @staticmethod
    def latest_transactions(limit=10):

        df = RealtimeService._load_data()

        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 10

        if limit <= 0:
            limit = 10

        df = df.sort_values(
            by="TransactionID",
            ascending=False
        )

        df = df.head(limit)

        return df.to_dict(
            orient="records"
        )

    # ========================================================
    # FULL TRANSACTION LOOKUP
    # ========================================================

    @staticmethod
    def get_transaction(transaction_id):

        df = RealtimeService._load_data()

        try:
            transaction_id = int(
                transaction_id
            )
        except (ValueError, TypeError):
            return None

        row = df[
            df["TransactionID"] ==
            transaction_id
        ]

        if row.empty:
            return None

        return row.iloc[0].to_dict()

    # ========================================================
    # LIVE STATS
    # ========================================================

    @staticmethod
    def live_stats():

        df = RealtimeService._load_data()

        total_transactions = len(df)

        frauds = int(
            df["Fraud"].sum()
        )

        fraud_rate = round(
            (
                frauds /
                total_transactions
            ) * 100,
            2
        ) if total_transactions else 0

        return {

            "transactions":
                total_transactions,

            "frauds":
                frauds,

            "fraud_rate":
                fraud_rate,

            "system_status":
                "ONLINE",

            "active_alerts":
                random.randint(
                    1,
                    5
                )
        }

    # ========================================================
    # AIOS CONTEXT
    # ========================================================

    @staticmethod
    def get_aios_context():

        try:

            stats = (
                RealtimeService
                .live_stats()
            )

            latest = (
                RealtimeService
                .latest_transactions(10)
            )

            return {

                "status":
                    "available",

                "stats":
                    stats,

                "latest_transactions":
                    latest
            }

        except Exception as exc:

            return {

                "status":
                    "failed",

                "error":
                    str(exc),

                "stats":
                    {},

                "latest_transactions":
                    []
            }
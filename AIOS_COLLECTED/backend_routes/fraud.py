import traceback

from flask import Blueprint, jsonify

from services.fraud_service import FraudService


# ============================================================
# BLUEPRINT
# ============================================================

fraud_bp = Blueprint(
    "fraud",
    __name__,
)


# ============================================================
# DISTRICT FRAUD DATA
# ============================================================

@fraud_bp.route(
    "/api/fraud",
    methods=["GET"],
)
def fraud():

    try:

        return jsonify(
            FraudService.district_data()
        )

    except Exception as exc:

        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": str(exc),
        }), 500


# ============================================================
# FRAUD STATISTICS
# ============================================================

@fraud_bp.route(
    "/api/fraud/stats",
    methods=["GET"],
)
def fraud_stats():

    try:

        return jsonify(
            FraudService.dashboard()
        )

    except Exception as exc:

        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": str(exc),
        }), 500


# ============================================================
# TOP RISKY DISTRICTS
# ============================================================

@fraud_bp.route(
    "/api/fraud/top",
    methods=["GET"],
)
def top_districts():

    try:

        return jsonify(
            FraudService.top_districts()
        )

    except Exception as exc:

        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": str(exc),
        }), 500


# ============================================================
# RECENT FRAUD ALERTS
# ============================================================

@fraud_bp.route(
    "/api/fraud/recent",
    methods=["GET"],
)
def recent_alerts():

    try:

        return jsonify(
            FraudService.recent_alerts()
        )

    except Exception as exc:

        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": str(exc),
        }), 500


# ============================================================
# FULL TRANSACTION LOOKUP
# ============================================================

@fraud_bp.route(
    "/api/fraud/transaction/<int:transaction_id>",
    methods=["GET"],
)
def fraud_transaction(
    transaction_id
):

    try:

        service = FraudService()

        data = service.load_data()


        if data is None:

            return jsonify({
                "success": False,
                "error":
                    "Fraud dataset is unavailable.",
            }), 503


        # ====================================================
        # PANDAS DATAFRAME
        # ====================================================

        if hasattr(
            data,
            "columns",
        ):

            columns = list(
                data.columns
            )


            id_column = None


            for candidate in (
                "TransactionID",
                "transaction_id",
                "TransactionId",
                "transactionId",
                "id",
            ):

                if candidate in columns:

                    id_column = candidate
                    break


            if id_column is None:

                return jsonify({
                    "success": False,
                    "error":
                        "Transaction ID column was not found in the fraud dataset.",
                }), 500


            matches = data[
                data[id_column]
                .astype(str)
                .str.strip()
                ==
                str(transaction_id)
            ]


            if matches.empty:

                return jsonify({
                    "success": False,
                    "error":
                        f"Transaction #{transaction_id} not found.",
                    "code":
                        "TRANSACTION_NOT_FOUND",
                }), 404


            record = (
                matches.iloc[0]
                .to_dict()
            )


            return jsonify({
                "success": True,
                "data": record,
            })


        # ====================================================
        # LIST OF DICTIONARIES
        # ====================================================

        if isinstance(
            data,
            list,
        ):

            for item in data:

                if not isinstance(
                    item,
                    dict,
                ):
                    continue


                current_id = (
                    item.get(
                        "TransactionID"
                    )
                    or item.get(
                        "transaction_id"
                    )
                    or item.get(
                        "transactionId"
                    )
                    or item.get(
                        "id"
                    )
                )


                if (
                    str(current_id)
                    .strip()
                    ==
                    str(transaction_id)
                ):

                    return jsonify({
                        "success": True,
                        "data": item,
                    })


            return jsonify({
                "success": False,
                "error":
                    f"Transaction #{transaction_id} not found.",
                "code":
                    "TRANSACTION_NOT_FOUND",
            }), 404


        # ====================================================
        # UNSUPPORTED FORMAT
        # ====================================================

        return jsonify({
            "success": False,
            "error":
                "Unsupported fraud dataset format.",
        }), 500


    except Exception as exc:

        traceback.print_exc()

        return jsonify({
            "success": False,
            "error":
                str(exc),
        }), 500
from flask import (
    Blueprint,
    jsonify
)

from services.realtime_service import (
    RealtimeService
)


realtime_bp = Blueprint(
    "realtime",
    __name__
)


# ============================================================
# REALTIME STATS
# ============================================================

@realtime_bp.route(
    "/api/realtime",
    methods=["GET"]
)
def realtime():

    try:

        return jsonify({
            "success": True,
            "data":
                RealtimeService.live_stats()
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# LATEST TRANSACTIONS
# ============================================================

@realtime_bp.route(
    "/api/realtime/transactions",
    methods=["GET"]
)
def latest_transactions():

    try:

        return jsonify({
            "success": True,
            "data":
                RealtimeService
                .latest_transactions(10)
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# FULL TRANSACTION LOOKUP
# ============================================================

@realtime_bp.route(
    "/api/realtime/transaction/<int:transaction_id>",
    methods=["GET"]
)
def get_transaction(
    transaction_id
):

    try:

        transaction = (
            RealtimeService
            .get_transaction(
                transaction_id
            )
        )

        if transaction is None:

            return jsonify({
                "success": False,
                "error":
                    f"Transaction #{transaction_id} not found."
            }), 404

        return jsonify({
            "success": True,
            "data": transaction
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


# ============================================================
# AIOS REALTIME CONTEXT
# ============================================================

@realtime_bp.route(
    "/api/realtime/aios",
    methods=["GET"]
)
def realtime_aios():

    try:

        return jsonify({
            "success": True,
            "data":
                RealtimeService
                .get_aios_context()
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
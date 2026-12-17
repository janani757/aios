"""
routes/actions.py

Autonomous action execution and verification APIs.
"""

from flask import (
    Blueprint,
    jsonify,
    request
)

from services.action_engine import (
    ActionEngine
)


actions_bp = Blueprint(
    "actions",
    __name__
)


@actions_bp.route(
    "/api/actions/history",
    methods=["GET"]
)
def action_history():

    try:

        limit = request.args.get(
            "limit",
            100
        )

        return jsonify({
            "success": True,
            "data": ActionEngine.get_history(
                limit
            )
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


@actions_bp.route(
    "/api/actions/state",
    methods=["GET"]
)
def action_state():

    try:

        return jsonify({
            "success": True,
            "data": ActionEngine.get_state()
        })

    except Exception as exc:

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500


@actions_bp.route(
    "/api/actions/execute",
    methods=["POST"]
)
def execute_action():

    data = request.get_json(
        silent=True
    ) or {}

    action = data.get(
        "action"
    )

    payload = data.get(
        "payload",
        {}
    )

    request_id = data.get(
        "request_id",
        "MANUAL-ACTION"
    )

    if not action:

        return jsonify({
            "success": False,
            "error": "action is required."
        }), 400

    result = ActionEngine.execute(
        action=action,
        payload=payload,
        request_id=request_id,
        max_retries=data.get(
            "max_retries",
            2
        )
    )

    return jsonify(result), (
        200
        if result.get("success")
        else 500
    )
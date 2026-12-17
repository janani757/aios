from flask import Blueprint, jsonify

from services.soc_service import SOCService


soc_bp = Blueprint(
    "soc",
    __name__
)


@soc_bp.route(
    "/api/soc",
    methods=["GET"]
)
def soc():

    return jsonify(
        SOCService.get_status()
    )
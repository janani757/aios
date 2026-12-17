from flask import Blueprint, jsonify

from services.notification_service import NotificationService


notification_bp = Blueprint(
    "notification",
    __name__
)


@notification_bp.route(
    "/api/notifications",
    methods=["GET"]
)
def get_notifications():

    try:

        notifications = NotificationService.get_notifications()

        return jsonify({

            "success": True,

            "count": len(notifications),

            "notifications": notifications

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500
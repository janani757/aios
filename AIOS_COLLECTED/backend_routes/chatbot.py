from flask import Blueprint, request, jsonify

from services.chatbot_service import ChatBotService


chat_bp = Blueprint(
    "chat",
    __name__,
)


@chat_bp.route(
    "/api/chat",
    methods=["POST"],
)
def chat():

    try:
        data = request.get_json(
            silent=True
        )

        if not isinstance(data, dict):

            return jsonify({
                "success": False,
                "reply":
                    "No request data received.",
            }), 400


        question = str(
            data.get(
                "message",
                "",
            )
        ).strip()


        if not question:

            return jsonify({
                "success": False,
                "reply":
                    "Please enter a question.",
            }), 400


        # ChatBotService does not have reply().
        # The actual available method is respond().
        result = (
            ChatBotService.respond(
                question
            )
        )


        # Normalize the service response.
        if isinstance(
            result,
            dict,
        ):

            reply = (
                result.get("reply")
                or result.get("response")
                or result.get("message")
                or result.get("result")
            )

            if reply is None:
                reply = str(result)

        else:

            reply = str(result)


        return jsonify({
            "success": True,
            "question": question,
            "reply": reply,
        })


    except Exception as exc:

        print(
            f"[CHATBOT ERROR] {exc}"
        )

        return jsonify({
            "success": False,
            "reply":
                f"AIOS Error: {exc}",
        }), 500
import os
import importlib
import traceback

from flask import Flask, jsonify
from flask_cors import CORS


# ============================================================
# APP
# ============================================================

app = Flask(__name__)

app.secret_key = os.getenv(
    "SECRET_KEY",
    "AIOS-DEVELOPMENT-SECRET-CHANGE-IN-PRODUCTION",
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.getenv(
            "SESSION_COOKIE_SECURE",
            "false",
        ).lower()
        == "true"
    ),
    PERMANENT_SESSION_LIFETIME=3600,
)


# ============================================================
# CORS
# ============================================================

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:3000",
                "http://127.0.0.1:3000",
            ],
            "supports_credentials": True,
        }
    },
    supports_credentials=True,
)


# ============================================================
# BLUEPRINT REGISTRATION
# ============================================================

registered_blueprints = []
failed_blueprints = []


def register_blueprint_from_module(
    module_name,
    blueprint_names=None,
    required=False,
):
    try:
        module = importlib.import_module(module_name)

    except Exception as exc:

        failed_blueprints.append(
            {
                "module": module_name,
                "error": str(exc),
            }
        )

        if required:
            raise

        return False

    candidates = []

    if blueprint_names:
        candidates.extend(blueprint_names)

    if not candidates:
        for name in dir(module):
            if name.endswith("_bp"):
                candidates.append(name)

    for blueprint_name in candidates:

        blueprint = getattr(
            module,
            blueprint_name,
            None,
        )

        if blueprint is None:
            continue

        try:
            app.register_blueprint(blueprint)

            registered_blueprints.append(
                {
                    "module": module_name,
                    "blueprint": blueprint_name,
                }
            )

            return True

        except Exception as exc:

            failed_blueprints.append(
                {
                    "module": module_name,
                    "blueprint": blueprint_name,
                    "error": str(exc),
                }
            )

            if required:
                raise

    if required:
        raise RuntimeError(
            f"No valid Blueprint found in {module_name}"
        )

    return False


# ============================================================
# EXISTING CORE ROUTES
# ============================================================

CORE_ROUTES = [
    (
        "routes.dashboard",
        ["dashboard_bp"],
        True,
    ),
    (
        "routes.fraud",
        ["fraud_bp"],
        True,
    ),
    (
        "routes.map",
        ["map_bp"],
        True,
    ),
    (
        "routes.analytics",
        ["analytics_bp"],
        True,
    ),
    (
        "routes.chatbot",
        ["chat_bp"],
        True,
    ),
    (
        "routes.predict",
        ["predict_bp"],
        True,
    ),
    (
        "routes.notification",
        ["notification_bp"],
        True,
    ),
    (
        "routes.realtime",
        ["realtime_bp"],
        True,
    ),
    (
        "routes.soc",
        ["soc_bp"],
        True,
    ),
]


for module_name, blueprint_names, required in CORE_ROUTES:

    register_blueprint_from_module(
        module_name,
        blueprint_names,
        required,
    )


# ============================================================
# AIOS EXTENDED ROUTES
# ============================================================

AIOS_ROUTES = [
    (
        "routes.aios",
        ["aios_bp"],
    ),
    (
        "routes.business_impact",
        [
            "business_impact_bp",
            "business_bp",
        ],
    ),
    (
        "routes.executive_intelligence",
        [
            "executive_intelligence_bp",
            "executive_bp",
        ],
    ),
    (
        "routes.fraud_intelligence",
        [
            "fraud_intelligence_bp",
            "fraud_ai_bp",
        ],
    ),
    (
        "routes.customer_risk",
        [
            "customer_risk_bp",
        ],
    ),
    (
        "routes.incidents",
        [
            "incident_bp",
            "incidents_bp",
        ],
    ),
    (
        "routes.governance",
        [
            "governance_bp",
        ],
    ),
    (
        "routes.actions",
        [
            "actions_bp",
            "action_bp",
        ],
    ),
    (
        "routes.risk",
        [
            "risk_bp",
        ],
    ),
    (
        "routes.realtime_aios",
        [
            "realtime_aios_bp",
        ],
    ),
]


for module_name, blueprint_names in AIOS_ROUTES:

    register_blueprint_from_module(
        module_name,
        blueprint_names,
        False,
    )


# ============================================================
# MAP ACCESS
# ============================================================

register_blueprint_from_module(
    "routes.map_access",
    ["map_access_bp"],
    False,
)


# ============================================================
# HEALTH
# ============================================================

@app.route("/health", methods=["GET"])
def health():

    return jsonify(
        {
            "service": "Autonomous Enterprise AIOS",
            "status": "healthy",
        }
    )


# ============================================================
# ROOT
# ============================================================

@app.route("/", methods=["GET"])
def home():

    return jsonify(
        {
            "project": "Autonomous Enterprise AIOS",
            "title": "Enterprise AI Operating System",
            "description": (
                "AI Powered Fraud Detection "
                "& Enterprise Intelligence"
            ),
            "status": "Running",
        }
    )


# ============================================================
# SYSTEM INFO
# ============================================================

@app.route(
    "/api/system/info",
    methods=["GET"],
)
def system_info():

    return jsonify(
        {
            "success": True,
            "system": "Autonomous Enterprise AIOS",
            "status": "ONLINE",
            "registered_blueprints":
                registered_blueprints,
            "failed_optional_blueprints":
                failed_blueprints,
        }
    )


# ============================================================
# ROUTE LIST
# ============================================================

@app.route(
    "/api/system/routes",
    methods=["GET"],
)
def system_routes():

    routes = []

    for rule in app.url_map.iter_rules():

        methods = sorted(
            method
            for method in rule.methods
            if method not in {
                "HEAD",
                "OPTIONS",
            }
        )

        routes.append(
            {
                "endpoint": rule.endpoint,
                "path": str(rule),
                "methods": methods,
            }
        )

    routes.sort(
        key=lambda item: item["path"]
    )

    return jsonify(
        {
            "success": True,
            "count": len(routes),
            "routes": routes,
        }
    )


# ============================================================
# ERRORS
# ============================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify(
        {
            "success": False,
            "error": "Endpoint not found.",
        }
    ), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify(
        {
            "success": False,
            "error": "HTTP method not allowed.",
        }
    ), 405


@app.errorhandler(500)
def internal_error(error):

    traceback.print_exc()

    return jsonify(
        {
            "success": False,
            "error": "Internal AIOS server error.",
        }
    ), 500


# ============================================================
# STARTUP
# ============================================================

def print_startup_banner():

    print()
    print("=" * 65)
    print("          AUTONOMOUS ENTERPRISE AIOS")
    print("=" * 65)

    print(
        "Backend      : http://127.0.0.1:5000"
    )
    print(
        "Health       : http://127.0.0.1:5000/health"
    )
    print(
        "AIOS Task    : http://127.0.0.1:5000/api/aios/task"
    )
    print(
        "Fraud        : http://127.0.0.1:5000/api/fraud"
    )
    print(
        "Realtime     : http://127.0.0.1:5000/api/realtime"
    )
    print(
        "Governance   : http://127.0.0.1:5000/api/governance/summary"
    )
    print(
        "Map Access   : http://127.0.0.1:5000/api/map-access/status"
    )
    print()
    print(
        f"Registered Blueprints: "
        f"{len(registered_blueprints)}"
    )
    print(
        f"Optional Failures: "
        f"{len(failed_blueprints)}"
    )
    print("=" * 65)
    print("Server starting...")
    print("=" * 65)
    print()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    print_startup_banner()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        threaded=True,
    )
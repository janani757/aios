
import os
import importlib
import traceback

from flask import Flask, jsonify, request
from flask_cors import CORS


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

app = Flask(__name__)

IS_PRODUCTION = (
    os.getenv("FLASK_ENV", "").lower() == "production"
    or bool(os.getenv("RENDER"))
    or bool(os.getenv("PORT"))
)

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    if IS_PRODUCTION:
        raise RuntimeError(
            "SECRET_KEY must be configured in production."
        )
    SECRET_KEY = "AIOS-LOCAL-DEVELOPMENT-ONLY-CHANGE-ME"

app.secret_key = SECRET_KEY

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.getenv(
            "SESSION_COOKIE_SECURE",
            "true" if IS_PRODUCTION else "false"
        ).lower() == "true"
    ),
    PERMANENT_SESSION_LIFETIME=3600,
)


# ============================================================
# CORS CONFIGURATION
# ============================================================

ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if origin.strip()
]

CORS(
    app,
    origins=ALLOWED_ORIGINS,
    methods=[
        "GET", "POST", "PUT",
        "PATCH", "DELETE", "OPTIONS"
    ],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "X-CSRF-Token"
    ],
    supports_credentials=True
)


# ============================================================
# BLUEPRINT REGISTRATION
# ============================================================

REGISTERED_BLUEPRINTS = []
OPTIONAL_BLUEPRINT_ERRORS = []


def register_route(module_name, blueprint_names, required=False):

    try:
        module = importlib.import_module(module_name)

    except Exception as exc:
        OPTIONAL_BLUEPRINT_ERRORS.append({
            "module": module_name,
            "error": str(exc)
        })

        if required:
            raise

        return False

    for blueprint_name in blueprint_names:

        blueprint = getattr(module, blueprint_name, None)

        if blueprint is None:
            continue

        try:
            app.register_blueprint(blueprint)

            REGISTERED_BLUEPRINTS.append({
                "module": module_name,
                "blueprint": blueprint_name
            })

            return True

        except Exception as exc:
            OPTIONAL_BLUEPRINT_ERRORS.append({
                "module": module_name,
                "blueprint": blueprint_name,
                "error": str(exc)
            })

            if required:
                raise

    if required:
        raise RuntimeError(
            f"No valid blueprint found in {module_name}"
        )

    return False


# ============================================================
# CORE AIOS ROUTES
# ============================================================

CORE_ROUTES = [
    ("routes.dashboard", ["dashboard_bp"]),
    ("routes.fraud", ["fraud_bp"]),
    ("routes.map", ["map_bp"]),
    ("routes.analytics", ["analytics_bp"]),
    ("routes.chatbot", ["chat_bp"]),
    ("routes.predict", ["predict_bp"]),
    ("routes.notification", ["notification_bp"]),
    ("routes.realtime", ["realtime_bp"]),
    ("routes.soc", ["soc_bp"]),
]

for module_name, blueprint_names in CORE_ROUTES:
    register_route(
        module_name,
        blueprint_names,
        required=True
    )


# ============================================================
# LIVE PREDICTION INSIGHTS
# ============================================================

LIVE_INSIGHTS_READY = register_route(
    "routes.live_insights",
    ["live_insights_bp"],
    required=True
)


# ============================================================
# AIOS ORCHESTRATOR
# ============================================================

AIOS_ORCHESTRATOR_READY = register_route(
    "routes.aios",
    ["aios_bp"],
    required=True
)


# ============================================================
# AUTHENTICATION
# ============================================================

register_route(
    "routes.auth",
    ["auth_bp"],
    required=True
)


# ============================================================
# INCIDENT MANAGEMENT
# ============================================================

register_route(
    "routes.incidents",
    ["incidents_bp"],
    required=True
)


# ============================================================
# MAP ACCESS
# ============================================================

register_route(
    "routes.map_access",
    ["map_access_bp"],
    required=True
)


# ============================================================
# OPTIONAL ENTERPRISE MODULES
# ============================================================

OPTIONAL_ROUTES = [
    ("routes.business_impact", [
        "business_impact_bp",
        "business_bp"
    ]),
    ("routes.fraud_intelligence", [
        "fraud_intelligence_bp",
        "fraud_ai_bp"
    ]),
    ("routes.customer_risk", [
        "customer_risk_bp"
    ]),
    ("routes.governance", [
        "governance_bp"
    ]),
    ("routes.actions", [
        "actions_bp",
        "action_bp"
    ]),
    ("routes.risk", [
        "risk_bp"
    ]),
]

OPTIONAL_ROUTES.append(("routes.prediction_reporting", ["prediction_reporting_bp"]))

for module_name, blueprint_names in OPTIONAL_ROUTES:
    register_route(
        module_name,
        blueprint_names,
        required=False
    )


# ============================================================
# INCIDENT DATABASE
# ============================================================

try:
    from services.incident_store import IncidentStore

    IncidentStore.init_db()
    INCIDENT_STORE_READY = True

except Exception as exc:
    INCIDENT_STORE_READY = False

    OPTIONAL_BLUEPRINT_ERRORS.append({
        "module": "services.incident_store",
        "error": str(exc)
    })


# ============================================================
# SECURITY MODULE
# ============================================================

try:
    from security.auth import (
        get_bearer_token,
        authenticate_request
    )

    SECURITY_MODULE_READY = True

except Exception as exc:
    SECURITY_MODULE_READY = False

    OPTIONAL_BLUEPRINT_ERRORS.append({
        "module": "security.auth",
        "error": str(exc)
    })


# ============================================================
# PUBLIC ROUTES
# ============================================================

PUBLIC_PATHS = {
    "/",
    "/health",
    "/api/auth/register",
    "/api/auth/login",
    "/api/auth/logout",
}


# ============================================================
# JWT AUTHENTICATION MIDDLEWARE
# ============================================================

@app.before_request
def protect_api():

    # CORS preflight
    if request.method == "OPTIONS":
        return "", 204

    path = request.path

    # Protect API and integrated routes
    protected_path = path.startswith((
        "/api/",
        "/integrated/"
    ))

    if not protected_path:
        return None

    # Public endpoints
    if path in PUBLIC_PATHS:
        return None

    # Security module unavailable
    if not SECURITY_MODULE_READY:
        return jsonify({
            "success": False,
            "error": "Security module unavailable.",
            "code": "SECURITY_MODULE_ERROR"
        }), 503

    # Check bearer token
    token = get_bearer_token()

    if not token:
        return jsonify({
            "success": False,
            "error": "Authentication required.",
            "code": "AUTH_REQUIRED"
        }), 401

    # Validate JWT
    user, error_response, status_code = authenticate_request()

    if error_response:
        return error_response, status_code

    return None


# ============================================================
# CORS RESPONSE HEADERS
# ============================================================

@app.after_request
def add_cors_headers(response):

    origin = request.headers.get("Origin")

    if origin and origin.rstrip("/") in ALLOWED_ORIGINS:

        response.headers["Access-Control-Allow-Origin"] = origin

        response.headers[
            "Access-Control-Allow-Credentials"
        ] = "true"

        response.headers[
            "Access-Control-Allow-Headers"
        ] = "Content-Type, Authorization, X-CSRF-Token"

        response.headers[
            "Access-Control-Allow-Methods"
        ] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"

        response.headers["Vary"] = "Origin"

    return response


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "service": "Autonomous Enterprise AIOS",
        "status": "healthy",
        "authentication": "enabled",
        "jwt": SECURITY_MODULE_READY,
        "incident_persistence": INCIDENT_STORE_READY,
        "live_insights": LIVE_INSIGHTS_READY,
        "aios_orchestrator": AIOS_ORCHESTRATOR_READY
    })


# ============================================================
# ROOT
# ============================================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "project": "Autonomous Enterprise AIOS",
        "title": "Enterprise AI Operating System",
        "description": (
            "AI Powered Fraud Detection "
            "& Enterprise Intelligence"
        ),
        "status": "ONLINE",
        "authentication": "REQUIRED",
        "genai_copilot": True,
        "autonomous_orchestrator": AIOS_ORCHESTRATOR_READY
    })


# ============================================================
# SYSTEM INFORMATION
# ============================================================

@app.route("/api/system/info", methods=["GET"])
def system_info():

    return jsonify({
        "success": True,
        "system": "Autonomous Enterprise AIOS",
        "status": "ONLINE",
        "authentication": "JWT",
        "genai_copilot": True,
        "autonomous_orchestrator": AIOS_ORCHESTRATOR_READY,
        "live_insights": LIVE_INSIGHTS_READY,
        "roles": [
            "admin",
            "executive",
            "security",
            "analyst"
        ],
        "security_module": SECURITY_MODULE_READY,
        "incident_persistence": INCIDENT_STORE_READY,
        "registered_blueprints": REGISTERED_BLUEPRINTS,
        "optional_errors": OPTIONAL_BLUEPRINT_ERRORS
    })


# ============================================================
# ROUTE LIST
# ============================================================

@app.route("/api/system/routes", methods=["GET"])
def system_routes():

    routes = []

    for rule in app.url_map.iter_rules():

        methods = sorted(
            method
            for method in rule.methods
            if method not in {"HEAD", "OPTIONS"}
        )

        routes.append({
            "endpoint": rule.endpoint,
            "path": str(rule),
            "methods": methods
        })

    routes.sort(key=lambda item: item["path"])

    return jsonify({
        "success": True,
        "count": len(routes),
        "routes": routes
    })


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "success": False,
        "error": "Endpoint not found."
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({
        "success": False,
        "error": "HTTP method not allowed."
    }), 405


@app.errorhandler(500)
def internal_error(error):

    traceback.print_exc()

    return jsonify({
        "success": False,
        "error": "Internal AIOS server error."
    }), 500


# ============================================================
# STARTUP BANNER
# ============================================================

def print_startup_banner():

    print("\n" + "=" * 60)
    print(" AUTONOMOUS ENTERPRISE AIOS")
    print("=" * 60)

    print(" Dashboard       : /api/dashboard")
    print(" Authentication  : /api/auth/login")
    print(" Fraud           : /api/fraud")
    print(" Prediction      : /api/predict")
    print(" Live Insights   : /integrated/")
    print(" Incidents       : /api/incidents")
    print(" Map             : /api/map")

    print("-" * 60)

    print(
        " Security        :",
        "ENABLED" if SECURITY_MODULE_READY else "ERROR"
    )

    print(
        " Incident DB     :",
        "READY" if INCIDENT_STORE_READY else "ERROR"
    )

    print(
        " Live Insights   :",
        "READY" if LIVE_INSIGHTS_READY else "ERROR"
    )

    print(
        " AIOS Orchestrator:",
        "READY" if AIOS_ORCHESTRATOR_READY else "ERROR"
    )

    print("=" * 60 + "\n")


# ============================================================
# APPLICATION START
# ============================================================

if __name__ == "__main__":

    print_startup_banner()

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv(
            "FLASK_DEBUG",
            "false"
        ).lower() == "true",
        threaded=True
    )

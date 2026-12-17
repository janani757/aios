import os
import importlib
import traceback

from flask import Flask, jsonify, request
from flask_cors import CORS


# ============================================================
# APPLICATION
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
    origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "X-CSRF-Token",
    ],
    supports_credentials=True,
)


# ============================================================
# BLUEPRINT TRACKING
# ============================================================

REGISTERED_BLUEPRINTS = []
OPTIONAL_BLUEPRINT_ERRORS = []


def register_route(
    module_name,
    blueprint_names,
    required=False,
):
    try:
        module = importlib.import_module(
            module_name
        )

    except Exception as exc:
        OPTIONAL_BLUEPRINT_ERRORS.append(
            {
                "module": module_name,
                "error": str(exc),
            }
        )

        if required:
            raise

        return False

    for blueprint_name in blueprint_names:

        blueprint = getattr(
            module,
            blueprint_name,
            None,
        )

        if blueprint is None:
            continue

        try:
            app.register_blueprint(
                blueprint
            )

            REGISTERED_BLUEPRINTS.append(
                {
                    "module": module_name,
                    "blueprint": blueprint_name,
                }
            )

            return True

        except Exception as exc:

            OPTIONAL_BLUEPRINT_ERRORS.append(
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
            f"No valid blueprint found in {module_name}"
        )

    return False


# ============================================================
# CORE AIOS ROUTES
# ============================================================

CORE_ROUTES = [

    (
        "routes.dashboard",
        ["dashboard_bp"],
    ),

    (
        "routes.fraud",
        ["fraud_bp"],
    ),

    (
        "routes.map",
        ["map_bp"],
    ),

    (
        "routes.analytics",
        ["analytics_bp"],
    ),

    # Enterprise GenAI / Copilot
    (
        "routes.chatbot",
        ["chat_bp"],
    ),

    (
        "routes.predict",
        ["predict_bp"],
    ),

    (
        "routes.notification",
        ["notification_bp"],
    ),

    (
        "routes.realtime",
        ["realtime_bp"],
    ),

    (
        "routes.soc",
        ["soc_bp"],
    ),
]


for module_name, blueprint_names in CORE_ROUTES:
    register_route(
        module_name,
        blueprint_names,
        required=True,
    )


# ============================================================
# AUTONOMOUS AIOS ORCHESTRATOR
# ============================================================

AIOS_ORCHESTRATOR_READY = register_route(
    "routes.aios",
    ["aios_bp"],
    required=True,
)


# ============================================================
# AUTHENTICATION
# ============================================================

register_route(
    "routes.auth",
    ["auth_bp"],
    required=True,
)


# ============================================================
# INCIDENT MANAGEMENT
# ============================================================

register_route(
    "routes.incidents",
    ["incidents_bp"],
    required=True,
)


# ============================================================
# MAP ACCESS
# ============================================================

register_route(
    "routes.map_access",
    ["map_access_bp"],
    required=True,
)


# ============================================================
# OPTIONAL ENTERPRISE ROUTES
# ============================================================

OPTIONAL_ROUTES = [

    (
        "routes.business_impact",
        [
            "business_impact_bp",
            "business_bp",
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
]


for module_name, blueprint_names in OPTIONAL_ROUTES:
    register_route(
        module_name,
        blueprint_names,
        required=False,
    )


# ============================================================
# INCIDENT DATABASE
# ============================================================

try:

    from services.incident_store import (
        IncidentStore,
    )

    IncidentStore.init_db()

    INCIDENT_STORE_READY = True

except Exception as exc:

    INCIDENT_STORE_READY = False

    OPTIONAL_BLUEPRINT_ERRORS.append(
        {
            "module":
                "services.incident_store",
            "error":
                str(exc),
        }
    )


# ============================================================
# SECURITY MODULE
# ============================================================

try:

    from security.auth import (
        get_bearer_token,
        authenticate_request,
    )

    SECURITY_MODULE_READY = True

except Exception as exc:

    SECURITY_MODULE_READY = False

    OPTIONAL_BLUEPRINT_ERRORS.append(
        {
            "module":
                "security.auth",
            "error":
                str(exc),
        }
    )


# ============================================================
# PUBLIC API PATHS
# ============================================================

PUBLIC_PATHS = {
    "/",
    "/health",
    "/api/auth/register",
    "/api/auth/login",
    "/api/auth/logout",
}


def is_public_request():
    return request.path in PUBLIC_PATHS


# ============================================================
# GLOBAL API AUTHENTICATION
# ============================================================

@app.before_request
def protect_api():

    # --------------------------------------------------------
    # CORS PREFLIGHT
    # --------------------------------------------------------
    # OPTIONS must never require JWT.
    # --------------------------------------------------------

    if request.method == "OPTIONS":
        return "", 204

    path = request.path

    # Non-API routes
    if not path.startswith("/api/"):
        return None

    # Public endpoints
    if is_public_request():
        return None

    # Security module
    if not SECURITY_MODULE_READY:

        return jsonify(
            {
                "success": False,
                "error":
                    "Security module unavailable.",
                "code":
                    "SECURITY_MODULE_ERROR",
            }
        ), 503

    # JWT
    token = get_bearer_token()

    if not token:

        return jsonify(
            {
                "success": False,
                "error":
                    "Authentication required.",
                "code":
                    "AUTH_REQUIRED",
            }
        ), 401

    # Validate token
    (
        user,
        error_response,
        status_code,
    ) = authenticate_request()

    if error_response:

        return (
            error_response,
            status_code,
        )

    return None


# ============================================================
# CORS RESPONSE HEADERS
# ============================================================

@app.after_request
def add_cors_headers(response):

    origin = request.headers.get(
        "Origin"
    )

    allowed_origins = {
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    }

    if origin in allowed_origins:

        response.headers[
            "Access-Control-Allow-Origin"
        ] = origin

        response.headers[
            "Access-Control-Allow-Credentials"
        ] = "true"

        response.headers[
            "Access-Control-Allow-Headers"
        ] = (
            "Content-Type, "
            "Authorization, "
            "X-CSRF-Token"
        )

        response.headers[
            "Access-Control-Allow-Methods"
        ] = (
            "GET, POST, PUT, PATCH, "
            "DELETE, OPTIONS"
        )

        response.headers[
            "Vary"
        ] = "Origin"

    return response


# ============================================================
# HEALTH
# ============================================================

@app.route(
    "/health",
    methods=["GET"],
)
def health():

    return jsonify(
        {
            "service":
                "Autonomous Enterprise AIOS",

            "status":
                "healthy",

            "authentication":
                "enabled",

            "jwt":
                SECURITY_MODULE_READY,

            "incident_persistence":
                INCIDENT_STORE_READY,

            "aios_orchestrator":
                AIOS_ORCHESTRATOR_READY,
        }
    )


# ============================================================
# ROOT
# ============================================================

@app.route(
    "/",
    methods=["GET"],
)
def home():

    return jsonify(
        {
            "project":
                "Autonomous Enterprise AIOS",

            "title":
                "Enterprise AI Operating System",

            "description":
                "AI Powered Fraud Detection & Enterprise Intelligence",

            "status":
                "ONLINE",

            "authentication":
                "REQUIRED",

            "genai_copilot":
                True,

            "autonomous_orchestrator":
                AIOS_ORCHESTRATOR_READY,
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

            "system":
                "Autonomous Enterprise AIOS",

            "status":
                "ONLINE",

            "authentication":
                "JWT",

            "genai_copilot":
                True,

            "autonomous_orchestrator":
                AIOS_ORCHESTRATOR_READY,

            "agent_pipeline":
                [
                    "user_request",
                    "orchestrator",
                    "memory_retrieval",
                    "genai_reasoning",
                    "planner",
                    "delegation",
                    "browser_research",
                    "workers_execution",
                    "supervisor",
                    "governance",
                    "action_engine",
                    "post_state_verification",
                    "reflection_learning",
                    "final_response",
                ],

            "roles": [
                "admin",
                "executive",
                "security",
                "analyst",
            ],

            "security_module":
                SECURITY_MODULE_READY,

            "incident_persistence":
                INCIDENT_STORE_READY,

            "registered_blueprints":
                REGISTERED_BLUEPRINTS,

            "optional_errors":
                OPTIONAL_BLUEPRINT_ERRORS,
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
                "endpoint":
                    rule.endpoint,

                "path":
                    str(rule),

                "methods":
                    methods,
            }
        )

    routes.sort(
        key=lambda item:
            item["path"]
    )

    return jsonify(
        {
            "success": True,
            "count": len(routes),
            "routes": routes,
        }
    )


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify(
        {
            "success": False,
            "error":
                "Endpoint not found.",
        }
    ), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify(
        {
            "success": False,
            "error":
                "HTTP method not allowed.",
        }
    ), 405


@app.errorhandler(500)
def internal_error(error):

    traceback.print_exc()

    return jsonify(
        {
            "success": False,
            "error":
                "Internal AIOS server error.",
        }
    ), 500


# ============================================================
# STARTUP BANNER
# ============================================================

def print_startup_banner():

    print()
    print("=" * 72)
    print(
        "           AUTONOMOUS ENTERPRISE AIOS"
    )
    print("=" * 72)

    print(
        "Backend      : "
        "http://127.0.0.1:5000"
    )

    print(
        "GenAI Copilot: routes.chatbot"
    )

    print(
        "AIOS Agentic : routes.aios"
    )

    print(
        "Auth         : /api/auth/login"
    )

    print(
        "Fraud        : /api/fraud"
    )

    print(
        "Prediction   : /api/predict"
    )

    print(
        "Incidents    : /api/incidents"
    )

    print(
        "Map          : /api/map"
    )

    print()

    print(
        "Authentication : "
        + (
            "ENABLED"
            if SECURITY_MODULE_READY
            else "ERROR"
        )
    )

    print(
        "JWT            : "
        + (
            "ENABLED"
            if SECURITY_MODULE_READY
            else "ERROR"
        )
    )

    print(
        "Incident DB    : "
        + (
            "READY"
            if INCIDENT_STORE_READY
            else "ERROR"
        )
    )

    print(
        "AIOS Orchestrator : "
        + (
            "LOADED"
            if AIOS_ORCHESTRATOR_READY
            else "ERROR"
        )
    )

    print()

    print(
        "Registered Blueprints: "
        f"{len(REGISTERED_BLUEPRINTS)}"
    )

    print(
        "Optional Errors: "
        f"{len(OPTIONAL_BLUEPRINT_ERRORS)}"
    )

    print("=" * 72)
    print("Server starting...")
    print("=" * 72)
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
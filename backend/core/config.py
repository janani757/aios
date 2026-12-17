from __future__ import annotations

import os
from pathlib import Path


# ============================================================
# BASE DIRECTORIES
# ============================================================

BASE_DIR = Path(
    __file__
).resolve().parent.parent

PROJECT_DIR = BASE_DIR.parent


# ============================================================
# ENVIRONMENT
# ============================================================

try:
    from dotenv import load_dotenv

    # backend/.env
    load_dotenv(
        BASE_DIR / ".env"
    )

    # project-root .env, if present
    load_dotenv(
        PROJECT_DIR / ".env"
    )

except Exception:
    pass


# ============================================================
# APPLICATION
# ============================================================

APP_NAME = os.getenv(
    "APP_NAME",
    "Autonomous Enterprise AIOS"
)

APP_ENV = os.getenv(
    "APP_ENV",
    "development"
)

DEBUG = (
    os.getenv(
        "DEBUG",
        "true"
    ).lower()
    in (
        "1",
        "true",
        "yes",
        "on",
    )
)


# ============================================================
# SERVER
# ============================================================

HOST = os.getenv(
    "HOST",
    "127.0.0.1"
)

PORT = int(
    os.getenv(
        "PORT",
        "5000"
    )
)


# ============================================================
# GEMINI API KEYS
# ============================================================

GEMINI_API_KEY1 = (
    os.getenv(
        "GEMINI_API_KEY1"
    )
    or
    os.getenv(
        "GEMINI_API_KEY_1"
    )
    or
    ""
).strip()


GEMINI_API_KEY2 = (
    os.getenv(
        "GEMINI_API_KEY2"
    )
    or
    os.getenv(
        "GEMINI_API_KEY_2"
    )
    or
    ""
).strip()


GEMINI_API_KEY3 = (
    os.getenv(
        "GEMINI_API_KEY3"
    )
    or
    os.getenv(
        "GEMINI_API_KEY_3"
    )
    or
    ""
).strip()


# ------------------------------------------------------------
# Backward compatibility
#
# Older modules may still import GEMINI_API_KEY.
# Give them the first available key.
# ------------------------------------------------------------

GEMINI_API_KEY = (
    os.getenv(
        "GEMINI_API_KEY"
    )
    or
    GEMINI_API_KEY1
    or
    GEMINI_API_KEY2
    or
    GEMINI_API_KEY3
    or
    os.getenv(
        "GOOGLE_API_KEY"
    )
    or
    ""
).strip()


# ------------------------------------------------------------
# All configured keys
# ------------------------------------------------------------

GEMINI_API_KEYS = []

for key in (
    GEMINI_API_KEY1,
    GEMINI_API_KEY2,
    GEMINI_API_KEY3,
):

    if key and key not in GEMINI_API_KEYS:
        GEMINI_API_KEYS.append(key)


# ------------------------------------------------------------
# Final fallback for older single-key setups
# ------------------------------------------------------------

if (
    not GEMINI_API_KEYS
    and
    GEMINI_API_KEY
):

    GEMINI_API_KEYS.append(
        GEMINI_API_KEY
    )


# ------------------------------------------------------------
# Do NOT crash the application during import.
#
# Some AIOS components support fallback mode when Gemini
# is unavailable. Therefore configuration should expose
# the state instead of stopping the complete backend.
# ------------------------------------------------------------

GEMINI_ENABLED = (
    len(GEMINI_API_KEYS) > 0
)


# ============================================================
# GEMINI MODEL
# ============================================================

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.6-flash"
)


MODEL_NAME = (
    GEMINI_MODEL
)


# ============================================================
# DATABASE
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    ""
)

SQLITE_DB = os.getenv(
    "SQLITE_DB",
    str(
        BASE_DIR
        / "data"
        / "aios.db"
    )
)

INCIDENT_DB = os.getenv(
    "AIOS_INCIDENT_DB",
    str(
        BASE_DIR
        / "data"
        / "incidents.db"
    )
)


# ============================================================
# JWT
# ============================================================

JWT_SECRET_KEY = os.getenv(
    "JWT_SECRET_KEY",
    "aios-development-secret"
)

# Production must never run with the bundled development signing key.
if APP_ENV.lower() == "production":
    if JWT_SECRET_KEY == "aios-development-secret" or len(JWT_SECRET_KEY) < 32:
        raise RuntimeError("Set a strong JWT_SECRET_KEY (at least 32 characters) in production.")
    DEBUG = False

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

JWT_EXPIRES_HOURS = int(
    os.getenv(
        "JWT_EXPIRES_HOURS",
        "24"
    )
)


# ============================================================
# CORS
# ============================================================

CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000"
)


# ============================================================
# FRAUD DATASET
# ============================================================

FRAUD_FILE = os.getenv(
    "FRAUD_FILE",
    str(
        PROJECT_DIR
        / "data"
        / "fraud.csv"
    )
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_gemini_keys():
    """
    Return a fresh list of configured Gemini keys.
    """
    return list(
        GEMINI_API_KEYS
    )


def get_primary_gemini_key():
    """
    Return the first available Gemini key.
    """
    if GEMINI_API_KEYS:
        return GEMINI_API_KEYS[0]

    return None


def has_gemini():
    """
    True when at least one Gemini key exists.
    """
    return bool(
        GEMINI_API_KEYS
    )


def config_summary():
    """
    Safe diagnostic summary.
    Never returns API key values.
    """
    return {
        "app_name":
            APP_NAME,

        "environment":
            APP_ENV,

        "debug":
            DEBUG,

        "host":
            HOST,

        "port":
            PORT,

        "gemini_enabled":
            GEMINI_ENABLED,

        "gemini_keys":
            len(GEMINI_API_KEYS),

        "gemini_model":
            GEMINI_MODEL,

        "incident_db":
            INCIDENT_DB,

        "fraud_file":
            FRAUD_FILE,
    }
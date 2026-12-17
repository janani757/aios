import os


class Config:

    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "enterprise_aios")
    DEBUG = True

    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///enterprise_aios.db"
    )

    # AI / ML
    MODEL_PATH = os.getenv("MODEL_PATH", "ml/model.pkl")

    # CORS
    CORS_HEADERS = "Content-Type"

    # Enterprise APIs
    API_VERSION = "v2"

    # Dashboard
    DEFAULT_STATE = "Tamil Nadu"

    # Realtime
    REFRESH_INTERVAL = 5000  # milliseconds

    # Notifications
    MAX_NOTIFICATIONS = 20

    # Analytics
    ANALYTICS_HISTORY_DAYS = 30
import os
import sqlite3
import secrets
from datetime import datetime, timezone

import jwt
from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

os.makedirs(
    DATA_DIR,
    exist_ok=True
)


AUTH_DB = os.path.join(
    DATA_DIR,
    "aios_auth.db"
)


JWT_SECRET = os.getenv(
    "JWT_SECRET",
    os.getenv(
        "SECRET_KEY",
        "AIOS-DEVELOPMENT-SECRET-CHANGE-IN-PRODUCTION"
    )
)

JWT_ALGORITHM = "HS256"

TOKEN_EXPIRY_SECONDS = int(
    os.getenv(
        "JWT_EXPIRY_SECONDS",
        "3600"
    )
)


# ============================================================
# DATABASE
# ============================================================

def get_connection():
    connection = sqlite3.connect(
        AUTH_DB
    )

    connection.row_factory = sqlite3.Row

    return connection


def init_auth_db():

    connection = get_connection()

    try:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'analyst',
                created_at TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            )
            """
        )

        connection.commit()

    finally:

        connection.close()


# Initialize when imported
init_auth_db()


# ============================================================
# USER HELPERS
# ============================================================

def normalize_email(
    email
):
    return str(
        email or ""
    ).strip().lower()


def validate_registration(
    name,
    email,
    password
):

    name = str(
        name or ""
    ).strip()

    email = normalize_email(
        email
    )

    password = str(
        password or ""
    )


    if len(name) < 2:

        raise ValueError(
            "Name must contain at least 2 characters."
        )


    if "@" not in email:

        raise ValueError(
            "Enter a valid email address."
        )


    if len(password) < 6:

        raise ValueError(
            "Password must contain at least 6 characters."
        )


    return (
        name,
        email,
        password
    )


# ============================================================
# USER CREATION
# ============================================================

def create_user(
    name,
    email,
    password,
    role=None
):

    (
        name,
        email,
        password
    ) = validate_registration(
        name,
        email,
        password
    )


    connection = get_connection()

    try:

        existing = connection.execute(
            """
            SELECT id
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()


        if existing:

            raise ValueError(
                "An account with this email already exists."
            )


        user_count = connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM users
            """
        ).fetchone()["count"]


        # First registered account = admin.
        assigned_role = (
            "admin"
            if user_count == 0
            else (
                role
                if role in {
                    "admin",
                    "executive",
                    "security",
                    "analyst",
                }
                else "analyst"
            )
        )


        password_hash = generate_password_hash(
            password
        )


        created_at = datetime.now(
            timezone.utc
        ).isoformat()


        cursor = connection.execute(
            """
            INSERT INTO users (
                name,
                email,
                password_hash,
                role,
                created_at,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (
                name,
                email,
                password_hash,
                assigned_role,
                created_at,
            )
        )


        connection.commit()


        return get_user_by_id(
            cursor.lastrowid
        )


    except sqlite3.IntegrityError:

        raise ValueError(
            "An account with this email already exists."
        )


    finally:

        connection.close()


# ============================================================
# USER LOOKUP
# ============================================================

def get_user_by_id(
    user_id
):

    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT
                id,
                name,
                email,
                role,
                created_at,
                is_active
            FROM users
            WHERE id = ?
            """,
            (
                user_id,
            )
        ).fetchone()


        if not row:
            return None


        return dict(row)


    finally:

        connection.close()


def find_user(
    email
):

    email = normalize_email(
        email
    )


    connection = get_connection()

    try:

        row = connection.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (
                email,
            )
        ).fetchone()


        if not row:
            return None


        return dict(row)


    finally:

        connection.close()


# ============================================================
# PUBLIC USER
# ============================================================

def public_user(
    user
):

    if not user:
        return None


    return {
        "id":
            user.get("id"),

        "name":
            user.get("name"),

        "email":
            user.get("email"),

        "role":
            user.get("role"),

        "created_at":
            user.get("created_at"),

        "is_active":
            bool(
                user.get(
                    "is_active",
                    True
                )
            ),
    }


# ============================================================
# AUTHENTICATE
# ============================================================

def authenticate(
    email,
    password
):

    user = find_user(
        email
    )


    if not user:

        return None


    if not bool(
        user.get(
            "is_active",
            1
        )
    ):

        return None


    password_ok = check_password_hash(
        user["password_hash"],
        str(password or "")
    )


    if not password_ok:

        return None


    return public_user(
        user
    )


# ============================================================
# JWT
# ============================================================

def issue_token(
    user
):

    if not user:

        raise ValueError(
            "User is required."
        )


    now = datetime.now(
        timezone.utc
    )


    csrf_token = secrets.token_urlsafe(
        32
    )


    payload = {

        "sub":
            str(
                user["id"]
            ),

        "name":
            user["name"],

        "email":
            user["email"],

        "role":
            user["role"],

        "iat":
            int(
                now.timestamp()
            ),

        "exp":
            int(
                now.timestamp()
            ) + TOKEN_EXPIRY_SECONDS,

        "csrf":
            csrf_token,
    }


    token = jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )


    return (
        token,
        csrf_token
    )


def decode_token(
    token
):

    if not token:

        raise ValueError(
            "Missing access token."
        )


    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[
            JWT_ALGORITHM
        ]
    )


# ============================================================
# COMPATIBILITY CLASS
# ============================================================

class AuthService:

    init_db = staticmethod(
        init_auth_db
    )

    create_user = staticmethod(
        create_user
    )

    find_user = staticmethod(
        find_user
    )

    authenticate = staticmethod(
        authenticate
    )

    public_user = staticmethod(
        public_user
    )

    issue_token = staticmethod(
        issue_token
    )

    decode_token = staticmethod(
        decode_token
    )

    get_user_by_id = staticmethod(
        get_user_by_id
    )

    @staticmethod
    def create_access_token(
        user
    ):

        return issue_token(
            user
        )
import hashlib
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone

import jwt
from cryptography.fernet import Fernet
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "aios_security.db")
KEY_PATH = os.path.join(DATA_DIR, ".aios_data.key")
JWT_SECRET = os.getenv("JWT_SECRET", "CHANGE-ME-AIOS-JWT-SECRET")
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = 8 * 60

os.makedirs(DATA_DIR, exist_ok=True)


def _fernet():
    key = os.getenv("AIOS_DATA_KEY")
    if not key:
        if not os.path.exists(KEY_PATH):
            with open(KEY_PATH, "wb") as handle:
                handle.write(Fernet.generate_key())
        with open(KEY_PATH, "rb") as handle:
            key = handle.read()
    return Fernet(key)


def _email_hash(email: str) -> str:
    return hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                email_hash TEXT UNIQUE NOT NULL,
                encrypted_profile BLOB NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


init_db()


def create_user(name: str, email: str, password: str):
    name = name.strip()
    email = email.strip().lower()
    if not name:
        raise ValueError("Name is required")
    if "@" not in email:
        raise ValueError("Enter a valid email address")
    if len(password) < 6:
        raise ValueError("Password must contain at least 6 characters")

    email_hash = _email_hash(email)
    user_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    with _conn() as conn:
        exists = conn.execute(
            "SELECT 1 FROM users WHERE email_hash = ?",
            (email_hash,),
        ).fetchone()
        if exists:
            raise ValueError("ACCOUNT_EXISTS")

        total = conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]
        role = "admin" if total == 0 else "analyst"

        profile = {
            "user_id": user_id,
            "name": name,
            "email": email,
            "role": role,
            "password_hash": generate_password_hash(password),
        }

        encrypted = _fernet().encrypt(json.dumps(profile).encode("utf-8"))
        conn.execute(
            "INSERT INTO users(user_id,email_hash,encrypted_profile,created_at,updated_at) VALUES(?,?,?,?,?)",
            (user_id, email_hash, encrypted, now, now),
        )
        conn.commit()

    return public_user(profile)


def find_user(email: str):
    email_hash = _email_hash(email)
    with _conn() as conn:
        row = conn.execute(
            "SELECT encrypted_profile FROM users WHERE email_hash = ?",
            (email_hash,),
        ).fetchone()
    if not row:
        return None
    profile = json.loads(_fernet().decrypt(row["encrypted_profile"]).decode("utf-8"))
    return profile


def authenticate(email: str, password: str):
    user = find_user(email)
    if not user or not check_password_hash(user["password_hash"], password):
        return None
    return user


def public_user(user):
    return {
        "user_id": user["user_id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
    }


def issue_token(user):
    now = datetime.now(timezone.utc)
    csrf = uuid.uuid4().hex
    payload = {
        "sub": user["user_id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "csrf": csrf,
        "iat": int(now.timestamp()),
        "exp": int(now.timestamp()) + TOKEN_MINUTES * 60,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM), csrf


def decode_token(token: str):
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[JWT_ALGORITHM],
        options={"require": ["sub", "exp", "iat"]},
    )

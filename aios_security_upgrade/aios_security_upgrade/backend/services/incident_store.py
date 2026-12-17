import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "aios_incidents.db")
os.makedirs(DATA_DIR, exist_ok=True)


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                incident_type TEXT NOT NULL,
                transaction_id INTEGER,
                risk_score REAL DEFAULT 0,
                risk_level TEXT DEFAULT 'MEDIUM',
                status TEXT DEFAULT 'OPEN',
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()


init_db()


def _now():
    return datetime.now(timezone.utc).isoformat()


def create(payload, incident_type="workflow_incident"):
    incident_id = payload.get("incident_id") or f"INC-{uuid.uuid4().hex[:10].upper()}"
    now = _now()
    record = dict(payload)
    record["incident_id"] = incident_id

    with _conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO incidents VALUES (?,?,?,?,?,?,?,?,?)",
            (
                incident_id,
                incident_type,
                record.get("transaction_id"),
                float(record.get("risk_score", 0) or 0),
                str(record.get("risk_level", "MEDIUM")),
                str(record.get("status", "OPEN")),
                json.dumps(record),
                now,
                now,
            ),
        )
        conn.commit()
    return record


def list_all():
    with _conn() as conn:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY created_at DESC"
        ).fetchall()
    result = []
    for row in rows:
        result.append(json.loads(row["payload"]))
    return result


def get(incident_id):
    with _conn() as conn:
        row = conn.execute(
            "SELECT payload FROM incidents WHERE incident_id = ?",
            (incident_id,),
        ).fetchone()
    return json.loads(row["payload"]) if row else None


def update(incident_id, **changes):
    current = get(incident_id)
    if not current:
        return None
    current.update(changes)
    now = _now()
    with _conn() as conn:
        conn.execute(
            "UPDATE incidents SET status=?, risk_score=?, risk_level=?, payload=?, updated_at=? WHERE incident_id=?",
            (
                str(current.get("status", "OPEN")),
                float(current.get("risk_score", 0) or 0),
                str(current.get("risk_level", "MEDIUM")),
                json.dumps(current),
                now,
                incident_id,
            ),
        )
        conn.commit()
    return current

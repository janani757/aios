from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

BACKEND_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DEFAULT_DB_PATH = os.path.join(
    BACKEND_DIR,
    "data",
    "incidents.db"
)

DB_PATH = os.getenv(
    "AIOS_INCIDENT_DB",
    DEFAULT_DB_PATH
)


# ============================================================
# CONNECTION
# ============================================================

def get_connection() -> sqlite3.Connection:
    os.makedirs(
        os.path.dirname(DB_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(
        DB_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def init_db() -> None:
    connection = get_connection()

    try:
        connection.execute(
            """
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
            """
        )

        connection.commit()

    finally:
        connection.close()


# Initialize on import.
init_db()


# ============================================================
# HELPERS
# ============================================================

def _now() -> str:
    return datetime.now(
        timezone.utc
    ).isoformat()


def _serialize_payload(
    payload: Any
) -> str:

    if payload is None:
        payload = {}

    if isinstance(payload, str):
        return payload

    return json.dumps(
        payload,
        default=str
    )


def _deserialize_payload(
    payload: Any
) -> Any:

    if not isinstance(payload, str):
        return payload

    try:
        return json.loads(payload)
    except Exception:
        return payload


def _row_to_dict(
    row: Optional[sqlite3.Row]
) -> Optional[Dict[str, Any]]:

    if row is None:
        return None

    data = dict(row)

    if "payload" in data:
        data["payload"] = _deserialize_payload(
            data["payload"]
        )

    return data


# ============================================================
# CREATE
# ============================================================

def create(
    incident_type: str,
    transaction_id: Optional[int] = None,
    risk_score: float = 0,
    risk_level: str = "MEDIUM",
    status: str = "OPEN",
    payload: Any = None,
    incident_id: Optional[str] = None,
) -> Dict[str, Any]:

    init_db()

    incident_id = (
        incident_id
        or f"INC-{uuid.uuid4().hex[:12].upper()}"
    )

    timestamp = _now()

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO incidents (
                incident_id,
                incident_type,
                transaction_id,
                risk_score,
                risk_level,
                status,
                payload,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident_id,
                incident_type,
                transaction_id,
                float(risk_score or 0),
                risk_level or "MEDIUM",
                status or "OPEN",
                _serialize_payload(payload),
                timestamp,
                timestamp,
            )
        )

        connection.commit()

        row = connection.execute(
            """
            SELECT *
            FROM incidents
            WHERE incident_id = ?
            """,
            (incident_id,)
        ).fetchone()

        return _row_to_dict(row) or {}

    finally:
        connection.close()


# ============================================================
# GET
# ============================================================

def get(
    incident_id: str
) -> Optional[Dict[str, Any]]:

    init_db()

    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT *
            FROM incidents
            WHERE incident_id = ?
            """,
            (incident_id,)
        ).fetchone()

        return _row_to_dict(row)

    finally:
        connection.close()


# ============================================================
# LIST ALL
# ============================================================

def list_all(
    limit: int = 100
) -> List[Dict[str, Any]]:

    init_db()

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM incidents
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (
                max(1, int(limit)),
            )
        ).fetchall()

        return [
            _row_to_dict(row)
            for row in rows
        ]

    finally:
        connection.close()


# ============================================================
# UPDATE
# ============================================================

def update(
    incident_id: str,
    status: Optional[str] = None,
    risk_score: Optional[float] = None,
    risk_level: Optional[str] = None,
    payload: Any = None,
) -> Optional[Dict[str, Any]]:

    init_db()

    existing = get(
        incident_id
    )

    if existing is None:
        return None

    new_status = (
        status
        if status is not None
        else existing.get(
            "status",
            "OPEN"
        )
    )

    new_risk_score = (
        float(risk_score)
        if risk_score is not None
        else float(
            existing.get(
                "risk_score",
                0
            ) or 0
        )
    )

    new_risk_level = (
        risk_level
        if risk_level is not None
        else existing.get(
            "risk_level",
            "MEDIUM"
        )
    )

    new_payload = (
        payload
        if payload is not None
        else existing.get(
            "payload",
            {}
        )
    )

    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE incidents
            SET
                risk_score = ?,
                risk_level = ?,
                status = ?,
                payload = ?,
                updated_at = ?
            WHERE incident_id = ?
            """,
            (
                new_risk_score,
                new_risk_level,
                new_status,
                _serialize_payload(new_payload),
                _now(),
                incident_id,
            )
        )

        connection.commit()

        row = connection.execute(
            """
            SELECT *
            FROM incidents
            WHERE incident_id = ?
            """,
            (incident_id,)
        ).fetchone()

        return _row_to_dict(row)

    finally:
        connection.close()


# ============================================================
# DELETE
# ============================================================

def delete(
    incident_id: str
) -> bool:

    init_db()

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM incidents
            WHERE incident_id = ?
            """,
            (incident_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ============================================================
# ACTIVE INCIDENTS
# ============================================================

def list_active(
    limit: int = 100
) -> List[Dict[str, Any]]:

    init_db()

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM incidents
            WHERE status IN (
                'OPEN',
                'ACTIVE',
                'IN_PROGRESS'
            )
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (
                max(1, int(limit)),
            )
        ).fetchall()

        return [
            _row_to_dict(row)
            for row in rows
        ]

    finally:
        connection.close()


# ============================================================
# COUNT
# ============================================================

def count(
    status: Optional[str] = None
) -> int:

    init_db()

    connection = get_connection()

    try:
        if status is None:
            row = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM incidents
                """
            ).fetchone()
        else:
            row = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM incidents
                WHERE status = ?
                """,
                (status,)
            ).fetchone()

        return int(
            row["total"]
            if row
            else 0
        )

    finally:
        connection.close()


# ============================================================
# COMPATIBILITY CLASS
# app.py currently expects IncidentStore.init_db()
# ============================================================

class IncidentStore:

    @staticmethod
    def init_db():
        return init_db()

    @staticmethod
    def create(
        incident_type: str,
        transaction_id: Optional[int] = None,
        risk_score: float = 0,
        risk_level: str = "MEDIUM",
        status: str = "OPEN",
        payload: Any = None,
        incident_id: Optional[str] = None,
    ):
        return create(
            incident_type=incident_type,
            transaction_id=transaction_id,
            risk_score=risk_score,
            risk_level=risk_level,
            status=status,
            payload=payload,
            incident_id=incident_id,
        )

    @staticmethod
    def get(
        incident_id: str
    ):
        return get(
            incident_id
        )

    @staticmethod
    def list_all(
        limit: int = 100
    ):
        return list_all(
            limit
        )

    @staticmethod
    def update(
        incident_id: str,
        status: Optional[str] = None,
        risk_score: Optional[float] = None,
        risk_level: Optional[str] = None,
        payload: Any = None,
    ):
        return update(
            incident_id=incident_id,
            status=status,
            risk_score=risk_score,
            risk_level=risk_level,
            payload=payload,
        )

    @staticmethod
    def delete(
        incident_id: str
    ):
        return delete(
            incident_id
        )

    @staticmethod
    def list_active(
        limit: int = 100
    ):
        return list_active(
            limit
        )

    @staticmethod
    def count(
        status: Optional[str] = None
    ):
        return count(
            status
        )
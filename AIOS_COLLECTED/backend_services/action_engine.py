"""
services/action_engine.py

Safe autonomous action + verification engine.

Actions currently supported inside AIOS state:

- flag_transaction
- create_security_case
- notify_security
- mark_for_review

The engine:
1. Executes the action.
2. Retries failures.
3. Verifies the resulting state.
4. Records governance events.
"""

import json
import os
from datetime import datetime, timezone
from threading import Lock
from typing import Any, Dict, Optional
from uuid import uuid4

from services.governance_service import GovernanceService


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

STATE_FILE = os.path.join(
    DATA_DIR,
    "aios_action_state.json"
)


class ActionEngine:

    _lock = Lock()

    DEFAULT_STATE = {
        "flagged_transactions": {},
        "security_cases": {},
        "security_notifications": [],
        "review_queue": {},
        "action_history": []
    }

    # ========================================================
    # TIME
    # ========================================================

    @staticmethod
    def _now():
        return datetime.now(
            timezone.utc
        ).isoformat()

    # ========================================================
    # STATE
    # ========================================================

    @classmethod
    def _load_state(cls):

        os.makedirs(
            DATA_DIR,
            exist_ok=True
        )

        if not os.path.exists(
            STATE_FILE
        ):

            cls._save_state(
                cls.DEFAULT_STATE.copy()
            )

            return cls.DEFAULT_STATE.copy()

        try:

            with open(
                STATE_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            if not isinstance(
                data,
                dict
            ):

                return cls.DEFAULT_STATE.copy()

            for key, value in cls.DEFAULT_STATE.items():

                if key not in data:
                    data[key] = value.copy()

            return data

        except Exception:

            return cls.DEFAULT_STATE.copy()

    @classmethod
    def _save_state(
        cls,
        state
    ):

        os.makedirs(
            DATA_DIR,
            exist_ok=True
        )

        temp_file = (
            STATE_FILE + ".tmp"
        )

        with open(
            temp_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                state,
                file,
                indent=2,
                default=str
            )

        os.replace(
            temp_file,
            STATE_FILE
        )

    # ========================================================
    # GOVERNANCE
    # ========================================================

    @staticmethod
    def _audit(
        *,
        event_type,
        action,
        reason,
        request_id="",
        metadata=None
    ):

        return GovernanceService.log_event(
            event_type=event_type,
            agent="action-engine",
            action=action,
            reason=reason,
            data_used=metadata or {},
            model="AIOS-Action-Engine",
            final_action=action,
            request_id=request_id,
            metadata=metadata or {}
        )

    # ========================================================
    # EXECUTE
    # ========================================================

    @classmethod
    def execute(
        cls,
        action: str,
        payload: Optional[Dict[str, Any]] = None,
        request_id: str = "",
        max_retries: int = 2
    ):

        payload = (
            payload
            if isinstance(
                payload,
                dict
            )
            else {}
        )

        action_id = (
            f"ACT-{uuid4().hex[:12].upper()}"
        )

        attempts = 0
        last_error = None

        while attempts <= max_retries:

            attempts += 1

            try:

                result = cls._perform_action(
                    action=action,
                    payload=payload,
                    action_id=action_id
                )

                verification = cls.verify(
                    action=action,
                    result=result,
                    payload=payload
                )

                state = cls._load_state()

                history_record = {
                    "action_id": action_id,
                    "action": action,
                    "payload": payload,
                    "attempts": attempts,
                    "status": (
                        "verified"
                        if verification["verified"]
                        else "verification_failed"
                    ),
                    "executed_at": cls._now(),
                    "verification": verification
                }

                state[
                    "action_history"
                ].append(
                    history_record
                )

                state[
                    "action_history"
                ] = state[
                    "action_history"
                ][-2000:]

                cls._save_state(
                    state
                )

                cls._audit(
                    event_type=(
                        "ACTION_VERIFIED"
                        if verification["verified"]
                        else "ACTION_VERIFICATION_FAILED"
                    ),
                    action=action,
                    reason=(
                        "Autonomous action executed and "
                        "post-action state verified."
                        if verification["verified"]
                        else
                        "Action executed but verification failed."
                    ),
                    request_id=request_id,
                    metadata={
                        "action_id": action_id,
                        "attempts": attempts,
                        "verification": verification
                    }
                )

                return {
                    "success": (
                        verification["verified"]
                    ),
                    "action_id": action_id,
                    "action": action,
                    "attempts": attempts,
                    "result": result,
                    "verification": verification
                }

            except Exception as exc:

                last_error = str(
                    exc
                )

                cls._audit(
                    event_type="ACTION_ATTEMPT_FAILED",
                    action=action,
                    reason=str(exc),
                    request_id=request_id,
                    metadata={
                        "action_id": action_id,
                        "attempt": attempts
                    }
                )

        return {
            "success": False,
            "action_id": action_id,
            "action": action,
            "attempts": attempts,
            "error": last_error,
            "verification": {
                "verified": False
            }
        }

    # ========================================================
    # PERFORM
    # ========================================================

    @classmethod
    def _perform_action(
        cls,
        *,
        action,
        payload,
        action_id
    ):

        with cls._lock:

            state = cls._load_state()

            timestamp = cls._now()

            # ------------------------------------------------
            # FLAG TRANSACTION
            # ------------------------------------------------

            if action == "flag_transaction":

                transaction_id = payload.get(
                    "transaction_id"
                )

                if transaction_id is None:

                    raise ValueError(
                        "transaction_id is required."
                    )

                key = str(
                    transaction_id
                )

                record = {
                    "transaction_id":
                        transaction_id,
                    "status":
                        "flagged",
                    "reason":
                        payload.get(
                            "reason",
                            "AIOS risk detection"
                        ),
                    "risk_score":
                        payload.get(
                            "risk_score"
                        ),
                    "flagged_at":
                        timestamp,
                    "action_id":
                        action_id
                }

                state[
                    "flagged_transactions"
                ][key] = record

                cls._save_state(
                    state
                )

                return record

            # ------------------------------------------------
            # SECURITY CASE
            # ------------------------------------------------

            if action == "create_security_case":

                case_id = (
                    f"CASE-"
                    f"{uuid4().hex[:10].upper()}"
                )

                record = {
                    "case_id":
                        case_id,
                    "transaction_id":
                        payload.get(
                            "transaction_id"
                        ),
                    "risk_score":
                        payload.get(
                            "risk_score"
                        ),
                    "risk_level":
                        payload.get(
                            "risk_level"
                        ),
                    "status":
                        "OPEN",
                    "created_at":
                        timestamp,
                    "action_id":
                        action_id
                }

                state[
                    "security_cases"
                ][case_id] = record

                cls._save_state(
                    state
                )

                return record

            # ------------------------------------------------
            # SECURITY NOTIFICATION
            # ------------------------------------------------

            if action == "notify_security":

                notification = {
                    "notification_id":
                        f"NOTIFY-{uuid4().hex[:10].upper()}",
                    "message":
                        payload.get(
                            "message",
                            "AIOS security notification"
                        ),
                    "severity":
                        payload.get(
                            "severity",
                            "HIGH"
                        ),
                    "transaction_id":
                        payload.get(
                            "transaction_id"
                        ),
                    "created_at":
                        timestamp,
                    "action_id":
                        action_id
                }

                state[
                    "security_notifications"
                ].append(
                    notification
                )

                state[
                    "security_notifications"
                ] = state[
                    "security_notifications"
                ][-500:]

                cls._save_state(
                    state
                )

                return notification

            # ------------------------------------------------
            # REVIEW QUEUE
            # ------------------------------------------------

            if action == "mark_for_review":

                transaction_id = payload.get(
                    "transaction_id"
                )

                if transaction_id is None:

                    raise ValueError(
                        "transaction_id is required."
                    )

                key = str(
                    transaction_id
                )

                record = {
                    "transaction_id":
                        transaction_id,
                    "status":
                        "PENDING_REVIEW",
                    "reason":
                        payload.get(
                            "reason",
                            "AIOS review required"
                        ),
                    "created_at":
                        timestamp,
                    "action_id":
                        action_id
                }

                state[
                    "review_queue"
                ][key] = record

                cls._save_state(
                    state
                )

                return record

            raise ValueError(
                f"Unsupported action: {action}"
            )

    # ========================================================
    # VERIFY
    # ========================================================

    @classmethod
    def verify(
        cls,
        *,
        action,
        result,
        payload
    ):

        state = cls._load_state()

        # ----------------------------------------------------
        # FLAG TRANSACTION
        # ----------------------------------------------------

        if action == "flag_transaction":

            transaction_id = payload.get(
                "transaction_id"
            )

            key = str(
                transaction_id
            )

            stored = (
                state[
                    "flagged_transactions"
                ].get(key)
            )

            return {
                "verified":
                    stored is not None
                    and stored.get(
                        "status"
                    ) == "flagged",
                "check":
                    "flagged_transactions"
            }

        # ----------------------------------------------------
        # SECURITY CASE
        # ----------------------------------------------------

        if action == "create_security_case":

            case_id = result.get(
                "case_id"
            )

            stored = (
                state[
                    "security_cases"
                ].get(case_id)
            )

            return {
                "verified":
                    stored is not None
                    and stored.get(
                        "status"
                    ) == "OPEN",
                "check":
                    "security_cases"
            }

        # ----------------------------------------------------
        # SECURITY NOTIFICATION
        # ----------------------------------------------------

        if action == "notify_security":

            notification_id = result.get(
                "notification_id"
            )

            exists = any(
                item.get(
                    "notification_id"
                ) == notification_id
                for item in state[
                    "security_notifications"
                ]
            )

            return {
                "verified": exists,
                "check":
                    "security_notifications"
            }

        # ----------------------------------------------------
        # REVIEW
        # ----------------------------------------------------

        if action == "mark_for_review":

            transaction_id = payload.get(
                "transaction_id"
            )

            key = str(
                transaction_id
            )

            stored = (
                state[
                    "review_queue"
                ].get(key)
            )

            return {
                "verified":
                    stored is not None
                    and stored.get(
                        "status"
                    ) == "PENDING_REVIEW",
                "check":
                    "review_queue"
            }

        return {
            "verified": False,
            "check": "unsupported"
        }

    # ========================================================
    # STATE
    # ========================================================

    @classmethod
    def get_state(cls):

        return cls._load_state()

    # ========================================================
    # HISTORY
    # ========================================================

    @classmethod
    def get_history(
        cls,
        limit=100
    ):

        state = cls._load_state()

        try:
            limit = int(
                limit
            )
        except (
            ValueError,
            TypeError
        ):
            limit = 100

        if limit <= 0:
            return []

        return state[
            "action_history"
        ][-limit:]
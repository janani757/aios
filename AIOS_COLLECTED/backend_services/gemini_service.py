import json
import os
from typing import Any, Dict, Optional, List

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


MODEL_NAME = (
    os.getenv("GEMINI_MODEL")
    or "gemini-3.6-flash"
)


# ============================================================
# GEMINI API KEYS
#
# Your current .env uses:
#
# GEMINI_API_KEY1=...
# GEMINI_API_KEY2=...
#
# Also support:
# GEMINI_API_KEY_1
# GEMINI_API_KEY_2
# GEMINI_API_KEY
# GOOGLE_API_KEY
# ============================================================

def _load_api_keys() -> List[str]:

    candidates = [
        os.getenv("GEMINI_API_KEY1"),
        os.getenv("GEMINI_API_KEY_1"),

        os.getenv("GEMINI_API_KEY2"),
        os.getenv("GEMINI_API_KEY_2"),

        os.getenv("GEMINI_API_KEY"),
        os.getenv("GOOGLE_API_KEY"),
    ]

    keys = []

    for key in candidates:

        if not key:
            continue

        key = str(key).strip()

        if not key:
            continue

        if key not in keys:
            keys.append(key)

    return keys


GEMINI_API_KEYS = _load_api_keys()


# ============================================================
# CLIENT STATE
# ============================================================

_clients: Dict[int, Any] = {}

_active_key_index = 0


# ============================================================
# KEY HELPERS
# ============================================================

def _refresh_keys():

    global GEMINI_API_KEYS

    GEMINI_API_KEYS = _load_api_keys()


def _get_key_count() -> int:

    _refresh_keys()

    return len(GEMINI_API_KEYS)


def _get_client(
    key_index: Optional[int] = None,
):

    global _clients

    _refresh_keys()

    if not GEMINI_API_KEYS:

        raise RuntimeError(
            "No Gemini API keys are configured in backend/.env"
        )

    if key_index is None:

        key_index = _active_key_index

    if key_index < 0:
        key_index = 0

    if key_index >= len(
        GEMINI_API_KEYS
    ):

        raise RuntimeError(
            "Invalid Gemini API key index."
        )

    if key_index not in _clients:

        _clients[key_index] = (
            genai.Client(
                api_key=
                    GEMINI_API_KEYS[
                        key_index
                    ]
            )
        )

    return _clients[key_index]


def _set_active_key(
    key_index: int
):

    global _active_key_index

    if not GEMINI_API_KEYS:
        return

    if (
        0 <= key_index <
        len(GEMINI_API_KEYS)
    ):

        _active_key_index = key_index


def _next_key_index(
    current_index: int
) -> Optional[int]:

    _refresh_keys()

    if not GEMINI_API_KEYS:
        return None

    next_index = (
        current_index + 1
    )

    if next_index >= len(
        GEMINI_API_KEYS
    ):

        return None

    return next_index


# ============================================================
# ERROR CLASSIFICATION
# ============================================================

def _is_quota_error(
    exc: Exception
) -> bool:

    message = str(
        exc
    ).upper()

    return (
        "429" in message
        or
        "RESOURCE_EXHAUSTED" in message
        or
        "QUOTA" in message
        or
        "RATE LIMIT" in message
        or
        "TOO MANY REQUESTS" in message
    )


def _is_auth_error(
    exc: Exception
) -> bool:

    message = str(
        exc
    ).upper()

    return (
        "401" in message
        or
        "403" in message
        or
        "UNAUTHENTICATED" in message
        or
        "PERMISSION_DENIED" in message
        or
        "INVALID API KEY" in message
        or
        "API KEY NOT VALID" in message
    )


def _handle_gemini_error(
    exc: Exception
):

    message = str(
        exc
    )

    if _is_quota_error(
        exc
    ):

        raise RuntimeError(
            "All configured Gemini API keys "
            "are currently exhausted or rate-limited."
        ) from exc

    if _is_auth_error(
        exc
    ):

        raise RuntimeError(
            "All configured Gemini API keys "
            "failed authentication."
        ) from exc

    raise RuntimeError(
        f"Gemini API error: {message}"
    ) from exc


# ============================================================
# GENERIC ROTATION EXECUTOR
# ============================================================

def _generate_with_rotation(
    prompt: str,
    config: Optional[Any] = None,
):

    _refresh_keys()

    if not GEMINI_API_KEYS:

        raise RuntimeError(
            "No Gemini API keys are configured "
            "in backend/.env"
        )

    start_index = _active_key_index

    errors = []

    attempted = set()

    index = start_index

    while index is not None:

        if index in attempted:
            break

        attempted.add(index)

        try:

            client = _get_client(
                index
            )

            response = (
                client.models.generate_content(
                    model=MODEL_NAME,
                    contents=str(prompt),
                    config=config,
                )
            )

            # Current key worked.
            _set_active_key(index)

            return response

        except Exception as exc:

            errors.append(
                f"key_{index + 1}: {exc}"
            )

            # Rotate on quota/auth problems.
            if (
                _is_quota_error(exc)
                or
                _is_auth_error(exc)
            ):

                next_index = (
                    _next_key_index(
                        index
                    )
                )

                if next_index is None:
                    break

                index = next_index
                continue

            # For non-quota errors, don't
            # unnecessarily rotate.
            raise

    raise RuntimeError(
        "Gemini failed with all configured keys. "
        + " | ".join(errors)
    )


# ============================================================
# BASIC LLM
# ============================================================

def call_llm(
    prompt: str,
    system_instruction: Optional[str] = None,
) -> str:

    if not prompt or not str(
        prompt
    ).strip():

        return ""

    config = None

    if system_instruction:

        config = (
            types.GenerateContentConfig(
                system_instruction=
                    system_instruction
            )
        )

    try:

        response = (
            _generate_with_rotation(
                prompt,
                config,
            )
        )

        text = getattr(
            response,
            "text",
            None,
        )

        if not text:
            return ""

        return text.strip()

    except Exception as exc:

        _handle_gemini_error(
            exc
        )

        return ""


# ============================================================
# JSON LLM
# ============================================================

def call_llm_json(
    prompt: str,
    system_instruction: Optional[str] = None,
) -> Dict[str, Any]:

    if not prompt or not str(
        prompt
    ).strip():

        return {}

    json_instruction = """
Return ONLY valid JSON.
Do not use markdown fences.
Do not add explanations outside JSON.
"""

    combined_system = (
        f"{system_instruction or ''}\n\n"
        f"{json_instruction}"
    )

    config = (
        types.GenerateContentConfig(
            system_instruction=
                combined_system,
            response_mime_type=
                "application/json",
        )
    )

    try:

        response = (
            _generate_with_rotation(
                prompt,
                config,
            )
        )

        text = getattr(
            response,
            "text",
            None,
        )

        if not text:
            return {}

        cleaned = text.strip()

        if cleaned.startswith(
            "```"
        ):

            cleaned = (
                cleaned
                .replace(
                    "```json",
                    "",
                )
                .replace(
                    "```",
                    "",
                )
                .strip()
            )

        try:

            result = json.loads(
                cleaned
            )

            if isinstance(
                result,
                dict,
            ):

                return result

            return {}

        except json.JSONDecodeError:

            start = cleaned.find(
                "{"
            )

            end = cleaned.rfind(
                "}"
            )

            if (
                start >= 0
                and
                end > start
            ):

                try:

                    result = json.loads(
                        cleaned[
                            start:
                            end + 1
                        ]
                    )

                    if isinstance(
                        result,
                        dict,
                    ):

                        return result

                except json.JSONDecodeError:
                    pass

            return {}

    except Exception as exc:

        _handle_gemini_error(
            exc
        )

        return {}


# ============================================================
# CONTEXT-AWARE AIOS RESPONSE
# ============================================================

def call_llm_with_context(
    question: str,
    context: str,
) -> str:

    system_instruction = """
You are the AI reasoning layer of
Autonomous Enterprise AIOS.

You are an enterprise fraud,
security and risk intelligence assistant.

Rules:

1. Use supplied enterprise context as the
   primary source of truth.

2. Never invent statistics,
   transactions, risk scores, districts,
   financial values or security events.

3. Distinguish observed facts from
   recommendations and assumptions.

4. For fraud questions explain:
   - what happened
   - evidence
   - risk
   - business impact
   - safest action

5. Never claim an autonomous action happened
   unless execution and verification are present
   in the supplied context.

6. Consider governance and human approval
   for high-impact actions.

7. Be concise and dashboard-friendly.
"""

    prompt = f"""
ENTERPRISE AIOS LIVE CONTEXT
============================

{context}

USER QUESTION
=============

{question}

Answer directly using the enterprise context.
"""

    return call_llm(
        prompt,
        system_instruction,
    )


# ============================================================
# INTENT
# ============================================================

def analyze_intent(
    question: str,
) -> str:

    system_instruction = """
Classify the request into exactly ONE category:

fraud
risk
anomaly
transaction
district
business
security
governance
incident
realtime
general

Return ONLY the category name.
"""

    try:

        result = call_llm(
            question,
            system_instruction,
        )

        result = (
            result
            .strip()
            .lower()
        )

        valid = {
            "fraud",
            "risk",
            "anomaly",
            "transaction",
            "district",
            "business",
            "security",
            "governance",
            "incident",
            "realtime",
            "general",
        }

        if result in valid:

            return result

        return "general"

    except Exception:

        return "general"


# ============================================================
# HEALTH CHECK
# ============================================================

def health_check():

    _refresh_keys()

    if not GEMINI_API_KEYS:

        return {
            "status":
                "unhealthy",
            "model":
                MODEL_NAME,
            "keys_configured":
                0,
            "error":
                "No Gemini API keys configured.",
        }

    try:

        response = (
            _generate_with_rotation(
                "Reply with exactly: OK",
                types.GenerateContentConfig(
                    system_instruction=(
                        "Respond with exactly "
                        "the word OK."
                    )
                ),
            )
        )

        text = getattr(
            response,
            "text",
            ""
        ).strip()

        return {
            "status":
                "healthy",

            "model":
                MODEL_NAME,

            "keys_configured":
                len(
                    GEMINI_API_KEYS
                ),

            "active_key":
                _active_key_index + 1,

            "response":
                text or "OK",
        }

    except Exception as exc:

        return {
            "status":
                "unhealthy",

            "model":
                MODEL_NAME,

            "keys_configured":
                len(
                    GEMINI_API_KEYS
                ),

            "error":
                str(exc),
        }
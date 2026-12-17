"""
memory_service.py

Memory service for Enterprise AIOS.

Provides:
- Save memory
- Retrieve recent memories
- Search memories
- Get all memories
- Clear memories
- Memory count

Note:
This version stores memory in-process.
For permanent memory across server restarts, we can later connect
this service to SQLite/PostgreSQL/vector memory.
"""

from datetime import datetime
from threading import Lock


# ============================================================
# MEMORY DATABASE
# ============================================================

_memory_db = []

_memory_lock = Lock()

MAX_MEMORY = 100


# ============================================================
# SAVE MEMORY
# ============================================================

def save_memory(goal: str, result: str):
    """
    Save a goal/question and its result into AIOS memory.
    """

    if not goal:
        return {
            "success": False,
            "message": "Memory goal is empty."
        }

    memory = {
        "goal": str(goal).strip(),
        "result": str(result).strip(),
        "timestamp": datetime.now().isoformat()
    }

    with _memory_lock:

        _memory_db.append(memory)

        # Keep only latest MAX_MEMORY records
        if len(_memory_db) > MAX_MEMORY:
            del _memory_db[:-MAX_MEMORY]

    return {
        "success": True,
        "memory": memory
    }


# ============================================================
# GET RECENT MEMORY
# ============================================================

def get_recent_memory(limit: int = 10):
    """
    Return the latest memories.
    """

    try:
        limit = int(limit)
    except (ValueError, TypeError):
        limit = 10

    if limit <= 0:
        return []

    with _memory_lock:
        return list(_memory_db[-limit:])


# ============================================================
# GET ALL MEMORY
# ============================================================

def get_memory():
    """
    Return all stored AIOS memories.
    """

    with _memory_lock:
        return list(_memory_db)


# ============================================================
# SEARCH MEMORY
# ============================================================

def search_memory(query: str):
    """
    Search stored memories using simple text matching.
    """

    if not query:
        return []

    query = str(query).lower().strip()

    results = []

    with _memory_lock:

        for memory in _memory_db:

            goal = memory.get("goal", "").lower()
            result = memory.get("result", "").lower()

            if query in goal or query in result:
                results.append(memory)

    return results[-20:]


# ============================================================
# CLEAR MEMORY
# ============================================================

def clear_memory():
    """
    Clear all AIOS memories.
    """

    with _memory_lock:
        _memory_db.clear()

    return {
        "success": True,
        "message": "AIOS memory cleared successfully."
    }


# ============================================================
# MEMORY COUNT
# ============================================================

def memory_count():
    """
    Return number of stored memories.
    """

    with _memory_lock:
        return len(_memory_db)
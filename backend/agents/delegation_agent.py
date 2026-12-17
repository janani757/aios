"""
delegation_agent.py

Department delegation engine for Autonomous Enterprise AIOS.

Responsibilities:
- Analyze the user goal
- Assign relevant tasks to departments
- Use Gemini through the central gemini_service
- Return a predictable structure even when Gemini fails
"""

import json
import re

from services.gemini_service import call_llm


# ============================================================
# DEFAULT DEPARTMENTS
# ============================================================

DEFAULT_DEPARTMENTS = [
    "Sales",
    "Marketing",
    "Operations",
    "Security",
    "Technology"
]


# ============================================================
# FALLBACK DELEGATION
# ============================================================

def _fallback_delegation(goal, departments):
    """
    Safe fallback when Gemini cannot generate delegation.
    """

    goal_lower = goal.lower()

    result = {}

    for department in departments:

        tasks = []

        if department == "Sales":
            if any(word in goal_lower for word in [
                "sales",
                "revenue",
                "customer",
                "lead",
                "conversion"
            ]):
                tasks.append({
                    "task": "Analyze sales opportunities and identify actions to improve revenue.",
                    "priority": "High"
                })

        elif department == "Marketing":
            if any(word in goal_lower for word in [
                "sales",
                "marketing",
                "customer",
                "lead",
                "brand",
                "growth"
            ]):
                tasks.append({
                    "task": "Identify marketing strategies that can improve customer acquisition and growth.",
                    "priority": "Medium"
                })

        elif department == "Operations":
            if any(word in goal_lower for word in [
                "operations",
                "process",
                "efficiency",
                "strategy",
                "business",
                "company"
            ]):
                tasks.append({
                    "task": "Analyze operational improvements required to support the requested strategy.",
                    "priority": "Medium"
                })

        elif department == "Security":
            if any(word in goal_lower for word in [
                "security",
                "cybersecurity",
                "risk",
                "threat",
                "fraud",
                "privacy",
                "compliance"
            ]):
                tasks.append({
                    "task": "Analyze cybersecurity risks and recommend appropriate security controls.",
                    "priority": "High"
                })

        elif department == "Technology":
            if any(word in goal_lower for word in [
                "technology",
                "ai",
                "automation",
                "software",
                "system",
                "cybersecurity",
                "security"
            ]):
                tasks.append({
                    "task": "Identify technology and AI solutions required to support the strategy.",
                    "priority": "Medium"
                })

        result[department] = {
            "department": department,
            "status": "assigned" if tasks else "not_required",
            "tasks": tasks
        }

    return result


# ============================================================
# JSON EXTRACTION
# ============================================================

def _extract_json(text):
    """
    Extract JSON from Gemini response.
    Handles markdown code fences.
    """

    if not text:
        return None

    text = text.strip()

    # Remove markdown code fences
    text = re.sub(
        r"```json\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"```\s*",
        "",
        text
    )

    text = text.strip()

    # Direct JSON
    try:
        return json.loads(text)
    except Exception:
        pass

    # Find first JSON object
    start = text.find("{")
    end = text.rfind("}")

    if start != -1 and end != -1 and end > start:

        candidate = text[start:end + 1]

        try:
            return json.loads(candidate)
        except Exception:
            return None

    return None


# ============================================================
# NORMALIZE DELEGATION
# ============================================================

def _normalize_delegation(data, departments):

    normalized = {}

    if not isinstance(data, dict):
        return _fallback_delegation(
            "",
            departments
        )

    for department in departments:

        department_data = data.get(
            department,
            {}
        )

        if not isinstance(department_data, dict):
            department_data = {}

        tasks = department_data.get(
            "tasks",
            []
        )

        if not isinstance(tasks, list):
            tasks = []

        clean_tasks = []

        for task in tasks:

            if isinstance(task, str):

                clean_tasks.append({
                    "task": task,
                    "priority": "Medium"
                })

            elif isinstance(task, dict):

                description = (
                    task.get("task")
                    or task.get("description")
                    or task.get("action")
                )

                if description:

                    clean_tasks.append({
                        "task": str(description),
                        "priority": task.get(
                            "priority",
                            "Medium"
                        )
                    })

        normalized[department] = {
            "department": department,
            "status": (
                "assigned"
                if clean_tasks
                else "not_required"
            ),
            "tasks": clean_tasks
        }

    return normalized


# ============================================================
# MAIN DELEGATION FUNCTION
# ============================================================

def delegate_departments(
    goal,
    departments=None
):
    """
    Delegate a goal to the appropriate departments.

    Parameters
    ----------
    goal : str
        Main AIOS user request.

    departments : list[str]
        Departments available to AIOS.

    Returns
    -------
    dict
        Department-wise delegation.
    """

    if not goal:

        return {
            department: {
                "department": department,
                "status": "not_required",
                "tasks": []
            }
            for department in (
                departments or DEFAULT_DEPARTMENTS
            )
        }

    if departments is None:

        departments = DEFAULT_DEPARTMENTS

    # --------------------------------------------------------
    # GEMINI PROMPT
    # --------------------------------------------------------

    prompt = f"""
You are the Department Delegation Agent
inside an Autonomous Enterprise AI Operating System.

USER GOAL:
{goal}

AVAILABLE DEPARTMENTS:
{", ".join(departments)}

Your job is to determine which departments
are actually relevant to this goal.

Possible departments:

- Sales
- Marketing
- Operations
- Security
- Technology

For every relevant department:
1. Create 1-3 concrete tasks.
2. Make the tasks actionable.
3. Assign a priority:
   High
   Medium
   Low

For departments that are not relevant:
return an empty tasks list.

IMPORTANT:

- Do not invent departments.
- Do not duplicate the same task unnecessarily.
- Do not assign every task to every department.
- Keep tasks specific.
- Return ONLY valid JSON.
- Do not use markdown.
- Do not add explanations outside JSON.

Required JSON format:

{{
  "Sales": {{
    "department": "Sales",
    "status": "assigned",
    "tasks": [
      {{
        "task": "Example task",
        "priority": "High"
      }}
    ]
  }},

  "Marketing": {{
    "department": "Marketing",
    "status": "not_required",
    "tasks": []
  }},

  "Operations": {{
    "department": "Operations",
    "status": "not_required",
    "tasks": []
  }},

  "Security": {{
    "department": "Security",
    "status": "assigned",
    "tasks": [
      {{
        "task": "Example security task",
        "priority": "High"
      }}
    ]
  }},

  "Technology": {{
    "department": "Technology",
    "status": "assigned",
    "tasks": [
      {{
        "task": "Example technology task",
        "priority": "Medium"
      }}
    ]
  }}
}}
"""

    # --------------------------------------------------------
    # GEMINI CALL
    # --------------------------------------------------------

    try:

        response = call_llm(prompt)

        data = _extract_json(response)

        if data is not None:

            return _normalize_delegation(
                data,
                departments
            )

    except Exception as e:

        print(
            "Delegation Gemini error:",
            str(e)
        )

    # --------------------------------------------------------
    # FALLBACK
    # --------------------------------------------------------

    return _fallback_delegation(
        goal,
        departments
    )
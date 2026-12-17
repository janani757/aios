"""
supervisor_agent.py

AIOS Supervisor Agent.

Reviews planned/executed tasks using the central Gemini service.
"""

import json
from services.gemini_service import call_llm


def review_tasks(tasks):
    """
    Review a list of AIOS tasks.

    Returns priority, risk, estimated duration and approval status.
    """

    if not tasks:
        return []

    reviewed = []

    for task in tasks:

        # Support both plain strings and task dictionaries
        if isinstance(task, dict):
            task_text = (
                task.get("description")
                or task.get("task")
                or task.get("action")
                or str(task)
            )
        else:
            task_text = str(task)

        prompt = f"""
You are the Supervisor Agent of an Autonomous Enterprise AI Operating System.

Analyze the following task:

TASK:
{task_text}

Return ONLY valid JSON in exactly this format:

{{
    "priority": "High",
    "risk": "Low",
    "estimated_days": 5,
    "status": "Approved"
}}

Rules:
- priority must be High, Medium, or Low.
- risk must be High, Medium, or Low.
- estimated_days must be a positive integer.
- status must be Approved, Review, or Rejected.
- Do not include markdown.
- Do not include explanations outside JSON.
"""

        response = call_llm(prompt)

        if not response:
            reviewed.append({
                "task": task_text,
                "priority": "Medium",
                "risk": "Medium",
                "estimated_days": 7,
                "status": "Review"
            })
            continue

        if response.startswith("Gemini Error:"):
            reviewed.append({
                "task": task_text,
                "priority": "Medium",
                "risk": "Medium",
                "estimated_days": 7,
                "status": "Review",
                "error": response
            })
            continue

        try:
            text = response.strip()

            # Remove markdown fences if Gemini returns them
            if text.startswith("```json"):
                text = text[7:]

            if text.startswith("```"):
                text = text[3:]

            if text.endswith("```"):
                text = text[:-3]

            text = text.strip()

            data = json.loads(text)

            priority = data.get("priority", "Medium")
            risk = data.get("risk", "Medium")
            estimated_days = data.get("estimated_days", 7)
            status = data.get("status", "Review")

            # Validate values
            if priority not in ["High", "Medium", "Low"]:
                priority = "Medium"

            if risk not in ["High", "Medium", "Low"]:
                risk = "Medium"

            try:
                estimated_days = int(estimated_days)
                if estimated_days <= 0:
                    estimated_days = 7
            except (ValueError, TypeError):
                estimated_days = 7

            if status not in ["Approved", "Review", "Rejected"]:
                status = "Review"

            reviewed.append({
                "task": task_text,
                "priority": priority,
                "risk": risk,
                "estimated_days": estimated_days,
                "status": status
            })

        except (json.JSONDecodeError, TypeError, ValueError):

            reviewed.append({
                "task": task_text,
                "priority": "Medium",
                "risk": "Medium",
                "estimated_days": 7,
                "status": "Review",
                "error": "Supervisor received an invalid JSON response."
            })

    return reviewed
"""
AIOS Planner Agent

Creates structured execution plans for the
Autonomous Enterprise AIOS.
"""

import json

from services.gemini_service import call_llm


class PlannerAgent:

    def __init__(self):

        self.name = "planner"

    # ========================================================
    # CREATE PLAN
    # ========================================================

    def create_plan(
        self,
        user_request,
        memories=None
    ):

        memories = (
            memories
            if isinstance(
                memories,
                list
            )
            else []
        )

        prompt = f"""
You are the Planning Agent of an
Autonomous Enterprise AI Operating System.

USER REQUEST:
{user_request}

RELEVANT MEMORY:
{memories}

AVAILABLE ACTIONS:

memory
research
browser
execute
analyze
report

ACTION RULES:

memory:
Use when existing AIOS memory should be consulted.

research:
Use when current or external web information
is required.

browser:
Use when a specific web page or external source
must be inspected.

execute:
Use for internal strategic or operational execution.

analyze:
Use for enterprise analysis.

report:
Use when the user explicitly requests a report.

PLANNING RULES:

1. Break the request into clear executable steps.
2. Use research/browser only when external information
   is genuinely useful.
3. Use memory when previous decisions or investigations
   are relevant.
4. Do not create fake actions.
5. Keep the plan concise.
6. Return ONLY valid JSON.
7. Do not return markdown fences.

VALID JSON FORMAT:

[
  {{
    "step": 1,
    "action": "research",
    "query": "exact research query",
    "description": "What should be researched"
  }},
  {{
    "step": 2,
    "action": "execute",
    "description": "What should be executed"
  }}
]
"""

        response = call_llm(
            prompt
        )

        return self._parse_plan(
            response
        )

    # ========================================================
    # PARSE PLAN
    # ========================================================

    @staticmethod
    def _parse_plan(
        response
    ):

        if not response:

            return []

        try:

            cleaned = str(
                response
            ).strip()

            if cleaned.startswith(
                "```json"
            ):

                cleaned = (
                    cleaned[
                        len("```json"):
                    ]
                    .replace(
                        "```",
                        ""
                    )
                    .strip()
                )

            elif cleaned.startswith(
                "```"
            ):

                cleaned = (
                    cleaned
                    .replace(
                        "```",
                        ""
                    )
                    .strip()
                )

            plan = json.loads(
                cleaned
            )

            if not isinstance(
                plan,
                list
            ):

                return []

            normalized = []

            for index, step in enumerate(
                plan,
                start=1
            ):

                if not isinstance(
                    step,
                    dict
                ):
                    continue

                action = str(
                    step.get(
                        "action",
                        "execute"
                    )
                ).lower().strip()

                allowed_actions = {
                    "memory",
                    "research",
                    "browser",
                    "execute",
                    "analyze",
                    "report"
                }

                if action not in allowed_actions:
                    action = "execute"

                normalized.append({
                    "step": step.get(
                        "step",
                        index
                    ),
                    "action": action,
                    "query": step.get(
                        "query",
                        ""
                    ),
                    "description": (
                        step.get(
                            "description"
                        )
                        or step.get(
                            "task"
                        )
                        or step.get(
                            "query"
                        )
                        or ""
                    )
                })

            return normalized

        except Exception:

            return [{
                "step": 1,
                "action": "execute",
                "description": str(
                    response
                )
            }]
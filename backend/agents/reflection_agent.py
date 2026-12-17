"""
reflection_agent.py

AIOS Reflection Agent.

Analyzes the execution cycle and produces:
- mistakes
- improvements
- optimized next steps
"""

import json

from services.gemini_service import call_llm


def reflection_agent(goal, ceo=None, plan=None, execution=None):
    """
    Analyze the AIOS execution and generate improvements.
    """

    ceo = ceo or {}
    plan = plan or []
    execution = execution or []

    prompt = f"""
You are the Reflection Agent of an Autonomous Enterprise AI Operating System.

Analyze the AIOS execution cycle and determine how the next cycle can be improved.

GOAL:
{goal}

CEO STRATEGY:
{ceo}

EXECUTION PLAN:
{plan}

EXECUTION RESULTS:
{execution}

Analyze:

1. Mistakes or weaknesses
2. Improvements
3. Optimized next steps

Rules:
- Do not claim that an action happened if it did not.
- Distinguish assumptions from actual results.
- Give practical improvements.
- Keep the recommendations actionable.
- Return ONLY valid JSON.

Required JSON format:

{{
    "mistakes": [],
    "improvements": [],
    "optimized_plan": []
}}
"""

    response = call_llm(prompt)

    # Gemini/API failure
    if not response:
        return {
            "status": "failed",
            "mistakes": [],
            "improvements": [],
            "optimized_plan": [],
            "error": "Empty Gemini response."
        }

    if response.startswith("Gemini Error:"):
        return {
            "status": "failed",
            "mistakes": [],
            "improvements": [],
            "optimized_plan": [],
            "error": response
        }

    try:
        text = response.strip()

        # Remove markdown code fences
        if text.startswith("```json"):
            text = text[len("```json"):].strip()

        elif text.startswith("```"):
            text = text[len("```"):].strip()

        if text.endswith("```"):
            text = text[:-3].strip()

        data = json.loads(text)

        mistakes = data.get("mistakes", [])
        improvements = data.get("improvements", [])
        optimized_plan = data.get("optimized_plan", [])

        if not isinstance(mistakes, list):
            mistakes = [str(mistakes)]

        if not isinstance(improvements, list):
            improvements = [str(improvements)]

        if not isinstance(optimized_plan, list):
            optimized_plan = [str(optimized_plan)]

        return {
            "status": "completed",
            "mistakes": mistakes,
            "improvements": improvements,
            "optimized_plan": optimized_plan
        }

    except (json.JSONDecodeError, TypeError, ValueError):
        return {
            "status": "completed",
            "mistakes": [],
            "improvements": [],
            "optimized_plan": [],
            "raw_reflection": response
        }
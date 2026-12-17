from services.gemini_service import call_llm


def ceo_brain(goal, memory):
    """
    CEO-level reasoning layer.

    Takes:
        goal   -> user / CEO request
        memory -> previously retrieved enterprise context

    Returns:
        Structured reasoning that can be consumed by the
        AIOS planner / orchestrator.
    """

    if not goal:
        return {
            "status": "INVALID",
            "goal": "",
            "reasoning": "No enterprise goal was provided.",
        }

    memory_context = memory or []


    prompt = f"""
You are the CEO Brain of an Autonomous Enterprise AIOS.

Your job is to reason about an enterprise request before
planning or executing actions.

USER / CEO REQUEST:
{goal}

RELEVANT MEMORY:
{memory_context}

Analyze the request and provide:

1. Executive understanding
2. Current situation
3. Likely root cause
4. Important risks
5. Expected next developments
6. Recommended strategy
7. Whether AI action may be appropriate
8. Whether human approval may be required

Do not execute actions.
Do not invent facts.
Use the provided enterprise context when available.

Return a concise executive-level analysis.
"""


    try:

        response = call_llm(
            prompt
        )


        return {
            "status": "COMPLETED",
            "role": "CEO_BRAIN",
            "goal": goal,
            "memory_used": memory_context,
            "reasoning": response,
        }


    except Exception as exc:

        return {
            "status": "FAILED",
            "role": "CEO_BRAIN",
            "goal": goal,
            "memory_used": memory_context,
            "error": str(exc),
        }
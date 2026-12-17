from backend.services.gemini_service import call_llm

def autonomous_agent(goal: str):
    """
    AI breaks goal → plans → executes steps (basic loop)
    """

    prompt = f"""
    You are an autonomous AI agent.

    Goal: {goal}

    Step 1: Break goal into tasks
    Step 2: Execute step-by-step reasoning
    Step 3: Return final result clearly

    Keep output structured.
    """

    result = call_llm(prompt)
    return result
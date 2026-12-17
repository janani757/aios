from backend.services.gemini_service import call_llm

def ceo_agent(goal: str):
    prompt = f"""
    You are CEO Agent.

    Goal: {goal}

    Break into:
    - Plan
    - Subtasks
    - Strategy
    """
    return call_llm(prompt)


def worker_agent(plan: str):
    prompt = f"""
    You are Worker Agent.

    Execute this plan step by step:
    {plan}
    """
    return call_llm(prompt)


def reviewer_agent(output: str):
    prompt = f"""
    You are Reviewer Agent.

    Check this output:
    {output}

    Improve it and fix issues.
    """
    return call_llm(prompt)
from backend.services.gemini_service import call_llm

AGENTS = {
    "CEO": "strategic decision maker",
    "Developer": "build solutions",
    "Analyst": "business intelligence",
    "Security": "fraud detection",
    "Operator": "execute tasks",
    "Optimizer": "improve performance"
}


def run_enterprise_swarm(task: str):
    results = {}

    for name, role in AGENTS.items():
        prompt = f"""
You are {name} agent.

Role:
{role}

Task:
{task}

Return structured output.
"""
        results[name] = call_llm(prompt)

    return results
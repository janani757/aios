from backend.services.gemini_service import call_llm

AGENTS = {
    "planner": "Break task into steps",
    "executor": "Execute solution",
    "reviewer": "Check errors and risks",
    "security": "Detect fraud/security issues",
    "optimizer": "Improve performance",
    "researcher": "Find knowledge patterns"
}


def run_swarm(task: str):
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
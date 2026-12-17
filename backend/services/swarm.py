from backend.services.gemini_service import call_llm

AGENTS = {
    "developer": "Build technical solution",
    "security": "Detect fraud, risks, vulnerabilities",
    "analyst": "Market + Tamil Nadu business insights",
    "executor": "Convert plan into actions"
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

Give structured output.
"""
        results[name] = call_llm(prompt)

    return results
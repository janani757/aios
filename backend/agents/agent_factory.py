from backend.services.gemini_service import call_llm

def create_agent(task):
    prompt = f"""
Create AI agent:

Task:
{task}

Return role and behavior.
"""
    return call_llm(prompt)
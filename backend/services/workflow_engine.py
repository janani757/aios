from backend.services.gemini_service import call_llm

def generate_workflow(goal):
    prompt = f"""
Create execution workflow:

Goal: {goal}

Steps:
1. Input
2. Processing
3. AI Agents
4. Output
"""
    return call_llm(prompt)
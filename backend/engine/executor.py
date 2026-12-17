from backend.services.gemini_service import call_llm

def executor(task):
    return call_llm(f"Execute step by step: {task}")
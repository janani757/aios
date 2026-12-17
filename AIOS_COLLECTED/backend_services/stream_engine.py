from backend.services.gemini_service import call_llm

def stream_ai(prompt):
    response = call_llm(prompt)

    for word in response.split():
        yield word + " "
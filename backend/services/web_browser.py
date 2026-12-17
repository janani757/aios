import requests
from bs4 import BeautifulSoup
from backend.services.gemini_service import call_llm


def browse(url: str, task: str):
    """
    Simple web AI agent:
    1. Fetch webpage
    2. Extract text
    3. Send to Gemini for reasoning
    """

    try:
        response = requests.get(url, timeout=10)
        html = response.text

        soup = BeautifulSoup(html, "html.parser")

        # extract clean text
        text = soup.get_text(separator=" ", strip=True)

        # limit size (IMPORTANT)
        text = text[:4000]

        prompt = f"""
You are an AI web assistant.

TASK:
{task}

WEBSITE CONTENT:
{text}

Give a clear final answer.
"""

        return call_llm(prompt)

    except Exception as e:
        return f"❌ Web Browser Error: {str(e)}"
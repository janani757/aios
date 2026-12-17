import requests
from bs4 import BeautifulSoup
from backend.services.gemini_service import call_llm

def browse_and_think(url: str, query: str):
    html = requests.get(url).text
    text = BeautifulSoup(html, "html.parser").get_text()

    prompt = f"""
    You are AI browser agent.

    Page content:
    {text[:3000]}

    Task:
    {query}
    """

    return call_llm(prompt)
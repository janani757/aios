import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv("backend/.env")

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")


def generate_report(goal, execution_results):

    try:

        prompt = f"""
Goal:
{goal}

Execution Results:
{execution_results}

Generate an enterprise report.

Include:
- Executive Summary
- Achievements
- Risks
- Recommendations

Keep it concise.
"""

        response = model.generate_content(prompt)

        return {
            "goal": goal,
            "status": "SUCCESS",
            "report": response.text.strip()
        }

    except Exception as e:

        return {
            "goal": goal,
            "status": "FAILED",
            "report": str(e)
        }
"""
AIOS Browser Agent

Planner/Orchestrator bridge to BrowserResearchService.
"""

from services.browser_agent import (
    BrowserResearchService
)


class BrowserAgent:

    def __init__(self):

        self.browser = BrowserResearchService()

    # ========================================================
    # EXECUTE RESEARCH TASK
    # ========================================================

    def execute(
        self,
        step
    ):

        if not isinstance(
            step,
            dict
        ):

            return {
                "agent": "browser",
                "action": "research",
                "status": "failed",
                "error": "Invalid browser task."
            }

        query = (
            step.get("query")
            or step.get("research_query")
            or step.get("description")
            or step.get("task")
            or ""
        )

        query = str(
            query
        ).strip()

        if not query:

            return {
                "agent": "browser",
                "action": "research",
                "status": "failed",
                "error": (
                    "No research query supplied."
                )
            }

        try:

            result = (
                BrowserResearchService.research(
                    query=query,
                    limit=5
                )
            )

            return {
                "agent": "browser",
                "action": "research",
                "query": query,
                **result
            }

        except Exception as exc:

            return {
                "agent": "browser",
                "action": "research",
                "query": query,
                "status": "failed",
                "mode": "error",
                "error": str(exc)
            }

    # ========================================================
    # DIRECT RUN
    # ========================================================

    def run(
        self,
        query: str
    ):

        return self.execute({
            "action": "research",
            "query": query
        })


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def execute_browser_task(
    step
):

    return BrowserAgent().execute(
        step
    )
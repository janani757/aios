"""
browser_agent.py

Enterprise AIOS browser/research service.

Primary mode:
    Gemini + Google Search grounding

Fallback mode:
    When Gemini web-search quota is exhausted,
    AIOS continues with a safe fallback result.

This prevents optional web research from breaking
the entire autonomous workflow.
"""

from typing import Dict, Any, List

from google import genai
from google.genai import types

from core.config import (
    GEMINI_API_KEY,
    MODEL_NAME
)


# ============================================================
# GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)

RESEARCH_MODEL = MODEL_NAME


# ============================================================
# HELPER: IS QUOTA ERROR?
# ============================================================

def _is_quota_error(error: Any) -> bool:

    text = str(error or "").upper()

    return (
        "429" in text
        or "RESOURCE_EXHAUSTED" in text
        or "QUOTA" in text
        or "RATE LIMIT" in text
    )


# ============================================================
# FALLBACK RESEARCH
# ============================================================

def _fallback_research(
    query: str,
    reason: str = ""
) -> Dict[str, Any]:

    return {
        "status": "completed",
        "mode": "fallback",
        "query": query,
        "sources": [],
        "summary": (
            "External web research is temporarily unavailable.\n\n"
            "AIOS fallback research mode has been activated so "
            "the autonomous workflow can continue safely.\n\n"
            f"Research topic:\n{query}\n\n"
            "The system should continue using available internal "
            "enterprise context, fraud analytics, SOC information, "
            "memory, and AI reasoning.\n\n"
            "Reason:\n"
            f"{reason or 'External research service unavailable.'}\n\n"
            "Recommended next step:\n"
            "Retry web-grounded research after the API quota "
            "becomes available."
        )
    }


# ============================================================
# EXTRACT SOURCES
# ============================================================

def _extract_sources(
    response
) -> List[Dict[str, str]]:

    sources = []

    try:

        candidates = getattr(
            response,
            "candidates",
            []
        )

        if not candidates:
            return sources

        candidate = candidates[0]

        grounding_metadata = getattr(
            candidate,
            "grounding_metadata",
            None
        )

        if not grounding_metadata:
            return sources

        chunks = getattr(
            grounding_metadata,
            "grounding_chunks",
            []
        )

        for chunk in chunks:

            web = getattr(
                chunk,
                "web",
                None
            )

            if not web:
                continue

            url = getattr(
                web,
                "uri",
                None
            )

            title = getattr(
                web,
                "title",
                None
            )

            if not url:
                continue

            sources.append({
                "title": title or "Web Source",
                "url": url
            })

    except Exception:
        # Source extraction must never break research.
        pass

    # Deduplicate
    unique = []
    seen = set()

    for source in sources:

        url = source.get(
            "url",
            ""
        )

        if not url or url in seen:
            continue

        seen.add(url)

        unique.append(source)

    return unique


# ============================================================
# GEMINI GROUNDED RESEARCH
# ============================================================

def _grounded_research(
    query: str
) -> Dict[str, Any]:

    query = str(
        query or ""
    ).strip()

    if not query:

        return {
            "status": "failed",
            "mode": "none",
            "query": "",
            "sources": [],
            "summary": "Research query is empty.",
            "error": "Research query is empty."
        }

    prompt = f"""
You are the Web Research Agent of an
Autonomous Enterprise AI Operating System.

Research request:
{query}

Use current public web information.

Requirements:

1. Prefer recent and authoritative sources.
2. Do not invent facts.
3. Clearly distinguish sourced information
   from assumptions.
4. Identify important findings.
5. Identify risks and caveats.
6. Give practical recommendations for Enterprise AIOS.
7. Mention source information when available.
8. Do not claim that any recommendation
   was actually implemented.

Return:

RESEARCH SUMMARY

KEY FINDINGS

RISKS / CAVEATS

AIOS RECOMMENDATIONS

SOURCES
"""

    try:

        response = client.models.generate_content(
            model=RESEARCH_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        google_search=types.GoogleSearch()
                    )
                ]
            )
        )

        text = ""

        if hasattr(
            response,
            "text"
        ):

            text = (
                response.text
                or ""
            ).strip()

        if not text:

            text = str(
                response
            ).strip()

        # ----------------------------------------------------
        # Detect returned quota errors
        # ----------------------------------------------------

        if _is_quota_error(text):

            return _fallback_research(
                query,
                text
            )

        sources = _extract_sources(
            response
        )

        return {
            "status": "completed",
            "mode": "web_grounded",
            "query": query,
            "summary": text,
            "sources": sources
        }

    except Exception as exc:

        # ----------------------------------------------------
        # QUOTA → SAFE FALLBACK
        # ----------------------------------------------------

        if _is_quota_error(exc):

            return _fallback_research(
                query,
                str(exc)
            )

        return {
            "status": "failed",
            "mode": "web_grounded",
            "query": query,
            "summary": "",
            "sources": [],
            "error": str(exc)
        }


# ============================================================
# PUBLIC RESEARCH API
# ============================================================

def browser_research(
    query: str
) -> Dict[str, Any]:

    return _grounded_research(
        query
    )


# ============================================================
# BROWSER RESEARCH SERVICE
# ============================================================

class BrowserResearchService:

    @staticmethod
    def research(
        query: str,
        limit: int = 5
    ) -> Dict[str, Any]:

        # "limit" retained for compatibility
        # with the existing AIOS architecture.
        return _grounded_research(
            query
        )

    @staticmethod
    def search(
        query: str,
        limit: int = 5
    ):

        result = _grounded_research(
            query
        )

        return result.get(
            "sources",
            []
        )

    @staticmethod
    def fetch_page(
        url: str
    ) -> Dict[str, Any]:

        return {
            "success": False,
            "url": url,
            "error": (
                "Direct page fetching is not used "
                "by the current Gemini-grounded "
                "research implementation."
            )
        }


# ============================================================
# BACKWARD COMPATIBILITY
# ============================================================

def browse(
    url: str,
    task: str
) -> Dict[str, Any]:

    query = (
        f"Analyze the following web resource/topic.\n"
        f"URL: {url}\n"
        f"Task: {task}"
    )

    return _grounded_research(
        query
    )
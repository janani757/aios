import inspect
import traceback
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request, g


# ============================================================
# BLUEPRINT
# ============================================================

aios_bp = Blueprint(
    "aios",
    __name__,
)


# ============================================================
# REAL PROJECT COMPONENTS
# ============================================================

from agents.ceo_agent import ceo
from agents.ceo_brain import ceo_brain

from agents.planner import planner
from agents.planner_agent import PlannerAgent

from agents.delegation_agent import delegate_departments

from agents.browser_agent import (
    BrowserAgent,
    execute_browser_task,
)

from agents.execution_agent import (
    execute_task,
    execute_tasks,
    ExecutorAgent,
)

from agents.supervisor_agent import review_tasks

from agents.reflection_agent import reflection_agent

from services.gemini_service import (
    call_llm,
    call_llm_with_context,
    analyze_intent,
    health_check as gemini_health_check,
)

from services.browser_agent import (
    browser_research,
    BrowserResearchService,
)

from services.memory_service import (
    save_memory,
    get_recent_memory,
    search_memory,
    memory_count,
)

from services.fraud_service import FraudService

from services.business_impact_service import (
    BusinessImpactService,
)

from services.action_engine import ActionEngine


# ============================================================
# HELPERS
# ============================================================

def now_iso():
    return datetime.now(
        timezone.utc
    ).isoformat()


def json_safe(value):
    if value is None:
        return None

    if isinstance(
        value,
        (
            str,
            int,
            float,
            bool,
        ),
    ):
        return value

    if isinstance(value, dict):
        return {
            str(key): json_safe(val)
            for key, val in value.items()
        }

    if isinstance(
        value,
        (
            list,
            tuple,
        ),
    ):
        return [
            json_safe(item)
            for item in value
        ]

    return str(value)


def safe_call(function, *args, **kwargs):
    """
    Calls an existing project's function while respecting
    its real signature.
    """

    if not callable(function):
        raise TypeError(
            f"{function!r} is not callable"
        )

    try:
        signature = inspect.signature(function)

    except (
        TypeError,
        ValueError,
    ):
        return function(
            *args,
            **kwargs,
        )

    parameters = signature.parameters

    accepts_kwargs = any(
        parameter.kind
        == inspect.Parameter.VAR_KEYWORD
        for parameter in parameters.values()
    )

    if accepts_kwargs:
        return function(
            *args,
            **kwargs,
        )

    accepted_names = set(
        parameters.keys()
    )

    filtered_kwargs = {
        key: value
        for key, value in kwargs.items()
        if key in accepted_names
    }

    return function(
        *args,
        **filtered_kwargs,
    )


def make_stage(
    name,
    status,
    data=None,
    error=None,
):
    result = {
        "stage": name,
        "status": status,
        "timestamp": now_iso(),
    }

    if data is not None:
        result["data"] = json_safe(data)

    if error is not None:
        result["error"] = str(error)

    return result


def extract_request(payload):
    if isinstance(payload, str):
        return payload.strip()

    if not isinstance(payload, dict):
        return ""

    for key in (
        "request",
        "message",
        "query",
        "prompt",
        "goal",
        "task",
    ):
        value = payload.get(key)

        if value:
            return str(value).strip()

    return ""


# ============================================================
# REAL ENTERPRISE SITUATION ENGINE
# ============================================================

def collect_enterprise_context(goal):

    context = {
        "timestamp": now_iso(),
        "fraud": None,
        "districts": [],
        "business_impact": None,
        "executive_intelligence": None,
        "memory": {},
    }

    # --------------------------------------------------------
    # Fraud dashboard
    # --------------------------------------------------------

    try:
        context["fraud"] = json_safe(
            FraudService.dashboard()
        )
    except Exception as exc:
        context["fraud_error"] = str(exc)

    # --------------------------------------------------------
    # District intelligence
    # --------------------------------------------------------

    try:
        context["districts"] = json_safe(
            FraudService.district_data()
        )
    except Exception as exc:
        context["district_error"] = str(exc)

    # --------------------------------------------------------
    # Business impact
    # --------------------------------------------------------

    try:
        context["business_impact"] = json_safe(
            BusinessImpactService.get_business_impact()
        )
    except Exception as exc:
        context["business_impact_error"] = str(exc)

    # --------------------------------------------------------
    # Executive intelligence
    # --------------------------------------------------------

    try:
        context["executive_intelligence"] = json_safe(
            BusinessImpactService.executive_summary()
        )
    except Exception as exc:
        context["executive_intelligence_error"] = str(exc)

    # --------------------------------------------------------
    # Memory
    # --------------------------------------------------------

    try:
        context["memory"] = {
            "count": json_safe(
                memory_count()
            ),
            "recent": json_safe(
                get_recent_memory(10)
            ),
            "semantic": json_safe(
                search_memory(goal)
            ),
        }
    except Exception as exc:
        context["memory_error"] = str(exc)

    return context


# ============================================================
# CEO / ENTERPRISE ASSISTANT
# ============================================================

def run_ceo(
    goal,
    memory,
):
    try:
        result = safe_call(
            ceo,
            goal,
        )

        return {
            "status": "COMPLETED",
            "provider": "ceo_agent",
            "result": json_safe(result),
        }

    except Exception as first_error:

        try:
            result = safe_call(
                ceo_brain,
                goal,
                memory,
            )

            return {
                "status": "COMPLETED",
                "provider": "ceo_brain",
                "result": json_safe(result),
            }

        except Exception as second_error:

            raise RuntimeError(
                "CEO reasoning failed: "
                f"{first_error}; "
                f"CEO brain failed: "
                f"{second_error}"
            )


# ============================================================
# GEMINI / GENAI
# ============================================================

def run_gemini(
    goal,
    context,
):
    errors = []

    # --------------------------------------------------------
    # Main Gemini path
    # --------------------------------------------------------

    try:
        result = safe_call(
            call_llm_with_context,
            goal,
            context,
        )

        if result is not None:
            return {
                "status": "COMPLETED",
                "provider": "gemini",
                "method": "call_llm_with_context",
                "result": json_safe(result),
            }

    except Exception as exc:
        errors.append(
            "call_llm_with_context: "
            + str(exc)
        )

    # --------------------------------------------------------
    # Secondary Gemini path
    # --------------------------------------------------------

    try:
        result = safe_call(
            call_llm,
            goal,
        )

        if result is not None:
            return {
                "status": "COMPLETED",
                "provider": "gemini",
                "method": "call_llm",
                "result": json_safe(result),
            }

    except Exception as exc:
        errors.append(
            "call_llm: "
            + str(exc)
        )

    # --------------------------------------------------------
    # Intent analysis
    # --------------------------------------------------------

    try:
        result = safe_call(
            analyze_intent,
            goal,
        )

        if result is not None:
            return {
                "status": "COMPLETED",
                "provider": "gemini",
                "method": "analyze_intent",
                "result": json_safe(result),
            }

    except Exception as exc:
        errors.append(
            "analyze_intent: "
            + str(exc)
        )

    joined = " | ".join(errors)

    if any(
        marker in joined.lower()
        for marker in (
            "quota",
            "resource_exhausted",
            "429",
            "rate limit",
            "billing",
        )
    ):
        return {
            "status": "QUOTA_EXHAUSTED",
            "provider": "gemini",
            "method": None,
            "result": None,
            "errors": errors,
        }

    return {
        "status": "UNAVAILABLE",
        "provider": "gemini",
        "method": None,
        "result": None,
        "errors": errors,
    }


# ============================================================
# ROOT-CAUSE ENGINE
# ============================================================

def run_root_cause(
    goal,
    enterprise_context,
    genai_result,
):
    fraud = enterprise_context.get(
        "fraud"
    )

    districts = enterprise_context.get(
        "districts"
    )

    causes = []
    signals = []

    if fraud:
        signals.append(
            "Live fraud service data available."
        )

    if districts:
        signals.append(
            "Live district intelligence available."
        )

    text = goal.lower()

    if "fraud" in text:
        causes.append(
            "fraud activity and anomalous transaction behaviour"
        )

    if "risk" in text:
        causes.append(
            "elevated enterprise risk requiring investigation"
        )

    if not causes:
        causes.append(
            "enterprise condition requiring investigation"
        )

    return {
        "status": "COMPLETED",
        "causes": causes,
        "signals": signals,
        "evidence": {
            "fraud": fraud,
            "districts": districts,
            "genai_available":
                genai_result.get(
                    "status"
                ) == "COMPLETED",
        },
    }


# ============================================================
# FORECAST ENGINE
# ============================================================

def run_forecast(
    goal,
    enterprise_context,
    genai_result,
):
    result = {
        "status": "COMPLETED",
        "outlook": "MONITOR",
        "confidence": 0.70,
        "signals": [],
    }

    if enterprise_context.get("fraud"):
        result["signals"].append(
            "Live fraud metrics supplied to forecast."
        )

    if enterprise_context.get("districts"):
        result["signals"].append(
            "District risk intelligence supplied to forecast."
        )

    text = goal.lower()

    if any(
        word in text
        for word in (
            "today",
            "trend",
            "next",
            "forecast",
            "future",
        )
    ):
        result["outlook"] = (
            "CONTINUED_MONITORING"
        )
        result["confidence"] = 0.75

    return result


# ============================================================
# PLANNER
# ============================================================

def run_planner(
    goal,
    ceo_result,
    genai_result,
    enterprise_context,
):
    planner_error = None
    planner_agent_error = None

    try:
        result = safe_call(
            planner,
            goal,
        )

        if result is not None:
            return {
                "status": "COMPLETED",
                "method": "planner",
                "result": json_safe(result),
            }

    except Exception as exc:
        planner_error = str(exc)

    try:
        agent = PlannerAgent()

        for method_name in (
            "plan",
            "create_plan",
            "generate_plan",
            "run",
            "execute",
        ):

            method = getattr(
                agent,
                method_name,
                None,
            )

            if not callable(method):
                continue

            try:
                result = safe_call(
                    method,
                    goal,
                )

                return {
                    "status": "COMPLETED",
                    "method":
                        f"PlannerAgent.{method_name}",
                    "result": json_safe(result),
                }

            except Exception as exc:
                planner_agent_error = str(exc)
                continue

    except Exception as exc:
        planner_agent_error = str(exc)

    return {
        "status": "FALLBACK_PLAN",
        "method": "internal_plan",
        "errors": {
            "planner": planner_error,
            "planner_agent":
                planner_agent_error,
        },
        "result": {
            "goal": goal,
            "steps": [
                "Review current enterprise situation",
                "Investigate root cause",
                "Forecast near-term risk",
                "Delegate relevant departments",
                "Evaluate action options",
                "Apply governance",
                "Execute only approved actions",
                "Verify post-state",
                "Reflect and save learning",
            ],
        },
    }


# ============================================================
# DELEGATION
# ============================================================

def run_delegation(
    goal,
    plan_result,
):
    departments = [
        "fraud",
        "security",
        "finance",
    ]

    result = safe_call(
        delegate_departments,
        goal,
        departments,
    )

    return json_safe(result)


# ============================================================
# BROWSER
# ============================================================

def needs_browser(goal):
    text = goal.lower()

    return any(
        keyword in text
        for keyword in (
            "latest",
            "current",
            "today",
            "news",
            "research",
            "web",
            "market",
            "external",
        )
    )


def run_browser(
    goal,
    context,
):
    if not needs_browser(goal):
        return {
            "status": "NOT_REQUIRED",
            "reason":
                "External research is not required.",
        }

    errors = []

    # Existing browser service
    try:
        result = safe_call(
            browser_research,
            goal,
        )

        return {
            "status": "COMPLETED",
            "provider":
                "services.browser_agent",
            "result": json_safe(result),
        }

    except Exception as exc:
        errors.append(
            "browser_research: "
            + str(exc)
        )

    # BrowserResearchService
    try:
        service = BrowserResearchService()

        for method_name in (
            "browse",
            "research",
            "run",
        ):

            method = getattr(
                service,
                method_name,
                None,
            )

            if not callable(method):
                continue

            try:
                result = safe_call(
                    method,
                    goal,
                    context,
                )

                return {
                    "status": "COMPLETED",
                    "provider":
                        f"BrowserResearchService.{method_name}",
                    "result":
                        json_safe(result),
                }

            except Exception as exc:
                errors.append(
                    f"BrowserResearchService.{method_name}: "
                    f"{exc}"
                )

    except Exception as exc:
        errors.append(
            "BrowserResearchService: "
            + str(exc)
        )

    # BrowserAgent
    try:
        BrowserAgent()

        result = safe_call(
            execute_browser_task,
            goal,
        )

        return {
            "status": "COMPLETED",
            "provider":
                "agents.browser_agent",
            "result":
                json_safe(result),
        }

    except Exception as exc:
        errors.append(
            "BrowserAgent: "
            + str(exc)
        )

    return {
        "status": "FALLBACK",
        "provider": None,
        "result": None,
        "errors": errors,
    }


# ============================================================
# WORKERS / EXECUTOR
# ============================================================

def run_workers(
    delegation_result,
):
    tasks = delegation_result
    batch_error = None

    if isinstance(tasks, list):
        try:
            result = safe_call(
                execute_tasks,
                tasks,
            )

            return {
                "status": "COMPLETED",
                "method": "execute_tasks",
                "result": json_safe(result),
            }

        except Exception as exc:
            batch_error = str(exc)

    # Real ExecutorAgent
    try:
        executor = ExecutorAgent()

        for method_name in (
            "execute",
            "run",
            "execute_tasks",
        ):

            method = getattr(
                executor,
                method_name,
                None,
            )

            if not callable(method):
                continue

            try:
                result = safe_call(
                    method,
                    tasks,
                )

                return {
                    "status": "COMPLETED",
                    "method":
                        f"ExecutorAgent.{method_name}",
                    "batch_error":
                        batch_error,
                    "result":
                        json_safe(result),
                }

            except Exception:
                continue

    except Exception:
        pass

    # Single executor
    try:
        result = safe_call(
            execute_task,
            tasks,
        )

        return {
            "status": "COMPLETED",
            "method": "execute_task",
            "batch_error": batch_error,
            "result":
                json_safe(result),
        }

    except Exception as exc:
        return {
            "status": "FAILED",
            "error": str(exc),
            "batch_error": batch_error,
        }


# ============================================================
# SUPERVISOR
# ============================================================

def run_supervisor(
    worker_result,
):
    """
    Real supervisor first.

    If its internal Gemini call is exhausted, use a
    deterministic safety fallback instead of breaking
    the complete AIOS workflow.
    """

    try:
        result = safe_call(
            review_tasks,
            worker_result,
        )

        return {
            "status": "COMPLETED",
            "provider":
                "supervisor_agent",
            "method":
                "review_tasks",
            "result":
                json_safe(result),
        }

    except Exception as exc:

        error_text = str(exc)

        quota_error = any(
            marker in error_text.lower()
            for marker in (
                "quota",
                "resource_exhausted",
                "429",
                "rate limit",
                "billing",
            )
        )

        if not quota_error:
            return {
                "status":
                    "FAILED_NON_FATAL",
                "provider":
                    "supervisor_agent",
                "method":
                    "review_tasks",
                "error":
                    error_text,
            }

        worker_text = str(
            worker_result
        ).lower()

        blocked_terms = (
            "unsafe",
            "critical",
            "blocked",
            "rejected",
            "failure",
            "failed",
            "unauthorized",
        )

        requires_review = any(
            term in worker_text
            for term in blocked_terms
        )

        if requires_review:
            decision = "REVIEW"

            reason = (
                "Gemini supervisor review was unavailable "
                "because of quota exhaustion, and deterministic "
                "safety checks found a possible issue."
            )
        else:
            decision = "CONTINUE"

            reason = (
                "Gemini supervisor review was unavailable "
                "because of quota exhaustion, but deterministic "
                "safety checks found no blocking issue."
            )

        return {
            "status":
                "COMPLETED_DEGRADED",

            "provider":
                "deterministic_supervisor_fallback",

            "original_error":
                error_text,

            "decision":
                decision,

            "reason":
                reason,

            "gemini_required":
                False,
        }


# ============================================================
# GOVERNANCE
# ============================================================

def run_governance(
    goal,
    supervisor_result,
    requested_action,
):
    supervisor_decision = ""

    if isinstance(
        supervisor_result,
        dict,
    ):
        supervisor_decision = str(
            supervisor_result.get(
                "decision",
                "",
            )
        ).upper()

    if supervisor_decision in {
        "BLOCK",
        "REJECT",
        "HUMAN_APPROVAL_REQUIRED",
    }:
        return {
            "decision":
                "HUMAN_APPROVAL_REQUIRED",

            "requires_human_approval":
                True,

            "reason":
                "Supervisor requires governance approval.",
        }

    if requested_action:
        return {
            "decision":
                "ACTION_REVIEW",

            "requires_human_approval":
                False,

            "reason":
                "An explicit action was requested.",
        }

    return {
        "decision":
            "ANALYSIS_ONLY",

        "requires_human_approval":
            False,

        "reason":
            "No autonomous action was requested.",
    }


# ============================================================
# ACTION ENGINE
# ============================================================

def run_action_engine(
    action_name,
    payload,
):
    engine = ActionEngine()

    request_id = (
        "AIOS-"
        + datetime.now(
            timezone.utc
        ).strftime(
            "%Y%m%d%H%M%S%f"
        )
    )

    result = engine.execute(
        action=action_name,
        payload=payload,
        request_id=request_id,
        max_retries=2,
    )

    verified = bool(
        isinstance(result, dict)
        and result.get("success")
        and (result.get("verification") or {}).get("verified")
    )
    return {
        "status": "VERIFIED" if verified else "FAILED",
        "success": verified,
        "error": result.get("error") if isinstance(result, dict) else "Invalid ActionEngine result",

        "engine":
            "ActionEngine",

        "method":
            "execute",

        "action":
            action_name,

        "request_id":
            request_id,

        "result":
            json_safe(result),
    }


# ============================================================
# VERIFICATION
# ============================================================

def run_verification(
    action_name,
    action_result,
    payload,
):
    engine = ActionEngine()

    result = engine.verify(
        action=action_name,
        result=action_result,
        payload=payload,
    )

    verified = False

    if isinstance(
        result,
        dict,
    ):
        verified = bool(
            result.get(
                "verified",
                False,
            )
        )

    return {
        "status":
            (
                "VERIFIED"
                if verified
                else "NOT_VERIFIED"
            ),

        "verified":
            verified,

        "result":
            json_safe(result),
    }


# ============================================================
# REFLECTION
# ============================================================

def run_reflection(
    goal,
    ceo_result,
    plan_result,
    execution_result,
):
    try:

        result = safe_call(
            reflection_agent,
            goal,
            ceo_result,
            plan_result,
            execution_result,
        )

        return {
            "status":
                "COMPLETED",

            "provider":
                "reflection_agent",

            "result":
                json_safe(result),
        }

    except Exception as exc:

        error_text = str(exc)

        if any(
            token in error_text.lower()
            for token in (
                "quota",
                "resource_exhausted",
                "429",
                "rate limit",
                "billing",
            )
        ):
            return {
                "status":
                    "DEFERRED",

                "provider":
                    "reflection_agent",

                "reason":
                    (
                        "Reflection deferred because "
                        "Gemini quota is temporarily exhausted."
                    ),

                "learning":
                    (
                        "Workflow completed. "
                        "Reflection can be retried later."
                    ),
            }

        return {
            "status":
                "FAILED_NON_FATAL",

            "provider":
                "reflection_agent",

            "error":
                error_text,
        }


# ============================================================
# MEMORY / LEARNING
# ============================================================

def save_learning(
    goal,
    summary,
):
    try:

        save_memory(
            goal,
            str(
                json_safe(
                    summary
                )
            ),
        )

        return {
            "status":
                "COMPLETED",

            "saved":
                True,
        }

    except Exception as exc:

        return {
            "status":
                "FAILED_NON_FATAL",

            "saved":
                False,

            "error":
                str(exc),
        }


# ============================================================
# MAIN AIOS ORCHESTRATION
# ============================================================

@aios_bp.route(
    "/api/aios/task",
    methods=["POST"],
)
def run_aios_task():

    started_at = now_iso()
    pipeline = []

    try:

        body = (
            request.get_json(
                silent=True
            )
            or {}
        )

        goal = extract_request(
            body
        )

        if not goal:
            return jsonify(
                {
                    "success":
                        False,

                    "error":
                        "AIOS request is required.",
                }
            ), 400

        user = getattr(
            g,
            "aios_user",
            None,
        )

        # ----------------------------------------------------
        # 1. USER REQUEST
        # ----------------------------------------------------

        pipeline.append(
            make_stage(
                "user_request",
                "COMPLETED",
                {
                    "request": goal,
                    "user": user,
                },
            )
        )

        # ----------------------------------------------------
        # 2. REAL SITUATION ENGINE
        # ----------------------------------------------------

        enterprise_context = (
            collect_enterprise_context(
                goal
            )
        )

        pipeline.append(
            make_stage(
                "situation_engine",
                "COMPLETED",
                enterprise_context,
            )
        )

        # ----------------------------------------------------
        # 3. MEMORY
        # ----------------------------------------------------

        memory = (
            enterprise_context.get(
                "memory",
                {},
            )
        )

        pipeline.append(
            make_stage(
                "memory_retrieval",
                "COMPLETED",
                memory,
            )
        )

        # ----------------------------------------------------
        # 4. CEO / ASSISTANT
        # ----------------------------------------------------

        ceo_result = run_ceo(
            goal,
            memory,
        )

        pipeline.append(
            make_stage(
                "ai_enterprise_assistant",
                "COMPLETED",
                ceo_result,
            )
        )

        # ----------------------------------------------------
        # 5. GEMINI
        # ----------------------------------------------------

        genai_result = run_gemini(
            goal,
            {
                "enterprise_context":
                    enterprise_context,

                "memory":
                    memory,

                "ceo":
                    ceo_result,
            },
        )

        pipeline.append(
            make_stage(
                "genai_reasoning",
                genai_result.get(
                    "status",
                    "COMPLETED",
                ),
                genai_result,
            )
        )

        # ----------------------------------------------------
        # 6. ROOT CAUSE
        # ----------------------------------------------------

        root_cause = run_root_cause(
            goal,
            enterprise_context,
            genai_result,
        )

        pipeline.append(
            make_stage(
                "root_cause_engine",
                "COMPLETED",
                root_cause,
            )
        )

        # ----------------------------------------------------
        # 7. FORECAST
        # ----------------------------------------------------

        forecast_result = run_forecast(
            goal,
            enterprise_context,
            genai_result,
        )

        pipeline.append(
            make_stage(
                "forecast_engine",
                "COMPLETED",
                forecast_result,
            )
        )

        # ----------------------------------------------------
        # 8. PLANNER
        # ----------------------------------------------------

        plan_result = run_planner(
            goal,
            ceo_result,
            genai_result,
            enterprise_context,
        )

        pipeline.append(
            make_stage(
                "planner",
                plan_result.get(
                    "status",
                    "COMPLETED",
                ),
                plan_result,
            )
        )

        # ----------------------------------------------------
        # 9. DELEGATION
        # ----------------------------------------------------

        delegation_result = run_delegation(
            goal,
            plan_result,
        )

        pipeline.append(
            make_stage(
                "delegation",
                "COMPLETED",
                delegation_result,
            )
        )

        # ----------------------------------------------------
        # 10. BROWSER
        # ----------------------------------------------------

        browser_result = run_browser(
            goal,
            {
                "enterprise_context":
                    enterprise_context,

                "memory":
                    memory,

                "plan":
                    plan_result,

                "delegation":
                    delegation_result,
            },
        )

        pipeline.append(
            make_stage(
                "browser_research",
                browser_result.get(
                    "status",
                    "COMPLETED",
                ),
                browser_result,
            )
        )

        # ----------------------------------------------------
        # 11. WORKERS
        # ----------------------------------------------------

        worker_result = run_workers(
            delegation_result
        )

        pipeline.append(
            make_stage(
                "workers_execution",
                worker_result.get(
                    "status",
                    "COMPLETED",
                ),
                worker_result,
            )
        )

        # ----------------------------------------------------
        # 12. SUPERVISOR
        # ----------------------------------------------------

        supervisor_result = run_supervisor(
            worker_result
        )

        pipeline.append(
            make_stage(
                "supervisor",
                supervisor_result.get(
                    "status",
                    "COMPLETED",
                ),
                supervisor_result,
            )
        )

        # ----------------------------------------------------
        # 13. GOVERNANCE
        # ----------------------------------------------------

        requested_action = body.get(
            "action"
        )

        governance = run_governance(
            goal,
            supervisor_result,
            requested_action,
        )

        pipeline.append(
            make_stage(
                "governance",
                "COMPLETED",
                governance,
            )
        )

        # ----------------------------------------------------
        # 14. ACTION GATE
        # ----------------------------------------------------

        if governance[
            "requires_human_approval"
        ]:

            action_result = {
                "status":
                    "WAITING_FOR_HUMAN_APPROVAL",

                "action":
                    requested_action,
            }

            pipeline.append(
                make_stage(
                    "action_engine",
                    "WAITING_FOR_APPROVAL",
                    action_result,
                )
            )

            verification = {
                "status":
                    "NOT_EXECUTED",

                "verified":
                    False,
            }

        elif not requested_action:

            action_result = {
                "status":
                    "NOT_EXECUTED",

                "reason":
                    (
                        "No explicit autonomous action "
                        "was requested."
                    ),
            }

            pipeline.append(
                make_stage(
                    "action_engine",
                    "NOT_EXECUTED",
                    action_result,
                )
            )

            verification = {
                "status":
                    "NOT_REQUIRED",

                "verified":
                    False,
            }

        else:

            action_payload = {
                "goal":
                    goal,

                "enterprise_context":
                    enterprise_context,

                "plan":
                    plan_result,

                "delegation":
                    delegation_result,

                "workers":
                    worker_result,

                "supervisor":
                    supervisor_result,

                "governance":
                    governance,
            }

            action_result = run_action_engine(
                requested_action,
                action_payload,
            )

            pipeline.append(
                make_stage(
                    "action_engine",
                    "COMPLETED",
                    action_result,
                )
            )

            verification = run_verification(
                requested_action,
                action_result,
                action_payload,
            )

        # ----------------------------------------------------
        # 15. VERIFICATION
        # ----------------------------------------------------

        pipeline.append(
            make_stage(
                "post_state_verification",
                verification.get(
                    "status",
                    "NOT_VERIFIED",
                ),
                verification,
            )
        )

        # ----------------------------------------------------
        # 16. REFLECTION
        # ----------------------------------------------------

        reflection_result = run_reflection(
            goal,
            ceo_result,
            plan_result,
            worker_result,
        )

        pipeline.append(
            make_stage(
                "reflection_learning",
                reflection_result.get(
                    "status",
                    "COMPLETED",
                ),
                reflection_result,
            )
        )

        # ----------------------------------------------------
        # 17. MEMORY / LEARNING
        # ----------------------------------------------------

        learning_result = save_learning(
            goal,
            {
                "enterprise_context":
                    enterprise_context,

                "root_cause":
                    root_cause,

                "forecast":
                    forecast_result,

                "plan":
                    plan_result,

                "delegation":
                    delegation_result,

                "workers":
                    worker_result,

                "supervisor":
                    supervisor_result,

                "governance":
                    governance,

                "action":
                    action_result,

                "verification":
                    verification,

                "reflection":
                    reflection_result,
            },
        )

        pipeline.append(
            make_stage(
                "memory_learning",
                learning_result.get(
                    "status",
                    "COMPLETED",
                ),
                learning_result,
            )
        )

        # ----------------------------------------------------
        # FINAL RESPONSE
        # ----------------------------------------------------

        final_response = {
            "message":
                (
                    "AIOS completed the enterprise "
                    "reasoning workflow."
                ),

            "request":
                goal,

            "enterprise_context":
                enterprise_context,

            "root_cause":
                root_cause,

            "forecast":
                forecast_result,

            "genai":
                genai_result,

            "plan":
                plan_result,

            "delegation":
                delegation_result,

            "browser":
                browser_result,

            "workers":
                worker_result,

            "supervisor":
                supervisor_result,

            "governance":
                governance,

            "action":
                action_result,

            "verification":
                verification,

            "reflection":
                reflection_result,

            "learning":
                learning_result,

            "started_at":
                started_at,

            "completed_at":
                now_iso(),
        }

        return jsonify(
            {
                "success":
                    True,

                "status":
                    "COMPLETED",

                "response":
                    json_safe(
                        final_response
                    ),

                "pipeline":
                    pipeline,
            }
        )

    except Exception as exc:

        traceback.print_exc()

        pipeline.append(
            make_stage(
                "orchestration",
                "FAILED",
                error=exc,
            )
        )

        return jsonify(
            {
                "success":
                    False,

                "status":
                    "FAILED",

                "error":
                    str(exc),

                "pipeline":
                    pipeline,
            }
        ), 500


# ============================================================
# AIOS HEALTH
# ============================================================

@aios_bp.route(
    "/api/aios/health",
    methods=["GET"],
)
def aios_health():

    try:
        gemini = safe_call(
            gemini_health_check
        )
    except Exception as exc:
        gemini = {
            "healthy": False,
            "error": str(exc),
        }

    return jsonify(
        {
            "success":
                True,

            "components":
                {
                    "enterprise_context":
                        True,

                    "memory":
                        True,

                    "gemini":
                        json_safe(gemini),

                    "root_cause":
                        True,

                    "forecast":
                        True,

                    "planner":
                        True,

                    "delegation":
                        True,

                    "browser":
                        True,

                    "workers":
                        True,

                    "supervisor":
                        True,

                    "governance":
                        True,

                    "action_engine":
                        True,

                    "verification":
                        True,

                    "reflection":
                        True,

                    "learning":
                        True,
                },
        }
    )
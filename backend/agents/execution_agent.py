"""
AIOS Execution Agent
--------------------
Handles execution of tasks assigned by the AIOS orchestrator.

Supports both:
    execute_task(...)
and:
    ExecutorAgent(...)
"""

from typing import Any, Dict, List

from services.gemini_service import call_llm


def _extract_task(task: Any) -> str:
    """Convert different task formats into a task string."""

    if isinstance(task, str):
        return task.strip()

    if isinstance(task, dict):
        for key in ("task", "description", "request", "goal"):
            value = task.get(key)
            if value:
                return str(value).strip()

    return str(task).strip()


def execute_task(
    task: Any,
    department: str = "General",
    action: str = "execute",
) -> Dict[str, Any]:
    """
    Execute a single AIOS task using Gemini.
    """

    task_text = _extract_task(task)

    if not task_text:
        return {
            "agent": "executor",
            "department": department,
            "action": action,
            "status": "failed",
            "error": "No task was provided.",
        }

    prompt = f"""
You are the Execution Agent inside an Autonomous Enterprise AIOS.

Department: {department}
Action: {action}

Task:
{task_text}

Execute the task and provide a useful professional result.

IMPORTANT RULES:
1. Do not invent company data.
2. Do not invent dates.
3. Do not claim that real-world actions were performed.
4. If actual company data is unavailable, clearly say that the result is
   based on assumptions or a general strategic framework.
5. Do not create fake KPI values.
6. Provide actionable recommendations.
7. Keep the result directly related to the task.

Return a professional execution report.
"""

    try:
        result = call_llm(prompt)

        if isinstance(result, str) and result.startswith("Gemini Error:"):
            return {
                "agent": "executor",
                "department": department,
                "action": action,
                "status": "failed",
                "task": task_text,
                "error": result,
            }

        return {
            "agent": "executor",
            "department": department,
            "action": action,
            "status": "completed",
            "task": task_text,
            "result": result,
        }

    except Exception as exc:
        return {
            "agent": "executor",
            "department": department,
            "action": action,
            "status": "failed",
            "task": task_text,
            "error": f"Execution Agent Error: {exc}",
        }


class ExecutorAgent:
    """
    Class interface expected by AIOSOrchestrator.
    """

    def __init__(self, department: str = "General"):
        self.department = department
        self.name = "executor"

    def execute(
        self,
        task: Any,
        action: str = "execute",
        department: str = None,
    ) -> Dict[str, Any]:
        """
        Execute a task through the shared execution function.
        """

        selected_department = department or self.department

        return execute_task(
            task=task,
            department=selected_department,
            action=action,
        )

    def run(
        self,
        task: Any,
        action: str = "execute",
        department: str = None,
    ) -> Dict[str, Any]:
        """
        Alias for execute() for compatibility.
        """

        return self.execute(
            task=task,
            action=action,
            department=department,
        )


def execution_agent(
    task: Any,
    department: str = "General",
    action: str = "execute",
) -> Dict[str, Any]:
    """
    Functional compatibility wrapper.
    """

    return execute_task(
        task=task,
        department=department,
        action=action,
    )


def execute_tasks(tasks: List[Any]) -> List[Dict[str, Any]]:
    """
    Execute multiple tasks sequentially.
    """

    results = []

    for task in tasks:

        department = "General"
        action = "execute"

        if isinstance(task, dict):
            department = task.get("department", "General")
            action = task.get("action", "execute")

        result = execute_task(
            task=task,
            department=department,
            action=action,
        )

        results.append(result)

    return results


if __name__ == "__main__":

    print("\n========================================")
    print("AIOS EXECUTION AGENT TEST")
    print("========================================")

    executor = ExecutorAgent()

    result = executor.execute(
        {
            "task": "Analyze current sales performance",
            "priority": "High",
        }
    )

    print(result)
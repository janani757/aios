from backend.agents.ceo_agent import ceo_agent
from backend.agents.swarm import run_swarm
from backend.services.decision_engine import make_decision
from backend.services.memory_service import learn


def run_workflow(goal: str):

    ceo_plan = ceo_agent(goal)

    swarm_result = run_swarm(goal)

    decision = make_decision(ceo_plan, swarm_result)

    learn(goal, {
        "ceo": ceo_plan,
        "swarm": swarm_result,
        "decision": decision
    })

    return {
        "ceo_plan": ceo_plan,
        "swarm": swarm_result,
        "decision": decision
    }
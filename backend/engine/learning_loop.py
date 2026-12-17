from agents.reflection_agent import reflection_agent
from utils.json_parser import safe_json

def run_learning_loop(goal, ceo, plan, execution):
    reflection_raw = reflection_agent(goal, ceo, plan, execution)
    reflection = safe_json(reflection_raw)

    return {
        "reflection": reflection,
        "status": "self-improved"
    }
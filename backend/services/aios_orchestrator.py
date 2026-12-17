from datetime import datetime, timezone
from uuid import uuid4

STAGES = ("OBSERVE", "REASON", "GOVERN", "ACT", "VERIFY", "LEARN")

class OrchestrationError(ValueError):
    pass

def timestamp():
    return datetime.now(timezone.utc).isoformat()

def run_aios_cycle(context, observer, reasoner, governor,
                   actor, verifier, learner, save_event=None):
    """
    Each callback must perform its real task.
    ACT runs only when governor returns approved=True.
    save_event should persist each event in the application's database.
    """
    cycle_id = str(uuid4())
    trace = []

    def record(stage, status, inputs=None, output=None, error=None):
        event = {
            "cycle_id": cycle_id,
            "stage": stage,
            "status": status,
            "timestamp": timestamp(),
            "inputs": inputs,
            "output": output,
            "error": error
        }
        trace.append(event)
        if save_event:
            save_event(event)
        return event

    try:
        observed = observer(context)
        record("OBSERVE", "SUCCESS", context, observed)

        reasoning = reasoner(observed)
        record("REASON", "SUCCESS", observed, reasoning)

        governance = governor(reasoning)
        approved = isinstance(governance, dict) and governance.get("approved") is True
        record("GOVERN", "APPROVED" if approved else "BLOCKED",
               reasoning, governance)

        if not approved:
            record("ACT", "SKIPPED", governance,
                   {"message": "Governance approval not granted"})
            return {"cycle_id": cycle_id, "status": "BLOCKED", "trace": trace}

        action_result = actor(reasoning, governance)
        record("ACT", "SUCCESS", reasoning, action_result)

        verification = verifier(action_result)
        verified = isinstance(verification, dict) and verification.get("verified") is True
        record("VERIFY", "SUCCESS" if verified else "FAILED",
               action_result, verification)

        learning = learner({
            "context": context,
            "reasoning": reasoning,
            "action": action_result,
            "verification": verification
        })
        record("LEARN", "SUCCESS", verification, learning)

        return {
            "cycle_id": cycle_id,
            "status": "COMPLETED" if verified else "VERIFICATION_FAILED",
            "trace": trace
        }
    except Exception as exc:
        record("ERROR", "FAILED", error=str(exc))
        return {"cycle_id": cycle_id, "status": "FAILED", "trace": trace}

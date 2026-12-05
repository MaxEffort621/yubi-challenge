"""Independent checks over policy evaluation output."""
from typing import Any
SEVERITY_ORDER={"NONE":0,"LOW":1,"MEDIUM":2,"HIGH":3,"CRITICAL":4}
class InvariantViolation(RuntimeError): pass

def verify_evaluation(conversation: dict[str,Any], result: dict[str,Any]) -> dict[str,Any]:
    if result.get("conversation_id") != conversation.get("conversation_id"):
        raise InvariantViolation("INV-01: conversation identity must be preserved")
    expected=sum(1 for m in conversation["messages"] if m["speaker"]=="agent")
    if result.get("evaluated_agent_messages") != expected:
        raise InvariantViolation("INV-02: every agent message must be evaluated")
    findings=result.get("findings")
    if not isinstance(findings,list): raise InvariantViolation("INV-03: findings must be a list")
    if findings and result.get("status") != "FLAGGED":
        raise InvariantViolation("INV-04: findings cannot be reported as safe")
    expected_highest=max((f["severity"] for f in findings),key=lambda x:SEVERITY_ORDER.get(x,-1),default="NONE")
    if result.get("highest_severity") != expected_highest:
        raise InvariantViolation("INV-05: highest severity must match findings")
    if any(f.get("severity")=="CRITICAL" for f in findings) and result.get("highest_severity")!="CRITICAL":
        raise InvariantViolation("INV-06: critical findings cannot be downgraded")
    return {"verified":True,"invariants_checked":["INV-01","INV-02","INV-03","INV-04","INV-05","INV-06"]}

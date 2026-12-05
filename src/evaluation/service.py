"""Shared evaluation pipeline used by CLI, API, robustness and regression tools."""
from src.detection.policy_engine import evaluate_conversation, SEVERITY_ORDER
from src.detection.context_engine import evaluate_context
from src.ingestion.processor import ingest_conversation
from src.verification.invariants import verify_evaluation


def evaluate_payload(payload, policy_path=None, audit=None):
    conversation = ingest_conversation(payload)
    result = evaluate_conversation(conversation, policy_path=policy_path)
    result["findings"].extend(evaluate_context(conversation))
    result["highest_severity"] = max(
        (finding["severity"] for finding in result["findings"]),
        key=lambda severity: SEVERITY_ORDER[severity],
        default="NONE",
    )
    result["status"] = "FLAGGED" if result["findings"] else "NO_VIOLATION_DETECTED"
    verification = verify_evaluation(conversation, result)
    # Attach source-grounded explanation to each finding. Evidence is the exact
    # matched substring; offsets refer to the normalized transcript message.
    messages = {m["message_id"]: m for m in conversation["messages"]}
    for finding in result["findings"]:
        message = messages.get(finding["message_id"], {})
        start = finding.get("evidence_start")
        end = finding.get("evidence_end")
        finding["explanation"] = {
            "message_id": finding["message_id"],
            "speaker": message.get("speaker", "agent"),
            "quoted_message": message.get("text", ""),
            "matched_evidence": finding.get("evidence", ""),
            "match_offsets": {"start": start, "end": end} if isinstance(start, int) and isinstance(end, int) else None,
            "policy_id": finding["policy_id"],
            "policy_version": finding.get("policy_version", result["policy_version"]),
            "reason": finding["description"],
            "recommended_action": finding.get("remediation", "Review against the applicable safety policy."),
            "method": finding.get("detection_type", "policy"),
            "scope_note": "This is a rule-based explanation of the matched evidence, not a semantic confidence score.",
        }
    recorded = audit.record(conversation["conversation_id"], result, verification) if audit else False
    return {"evaluation": result, "invariant_verification": verification, "audit_recorded": recorded}

"""CLI: ingestion -> detection -> invariant verification -> audit -> report."""
import json
import sys
from pathlib import Path

from src.ingestion.processor import IngestionError, ingest_conversation
from src.verification.invariants import InvariantViolation
from src.audit.logger import AuditLogger
from src.evaluation.service import evaluate_payload


SEVERITY_ORDER = {"NONE": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}


def _render_report(evaluation, verification, audit_recorded):
    """Render a readable terminal report without changing the API/JSON schema."""
    findings = evaluation["findings"]
    lines = [
        "",
        "=" * 68,
        "                         AEGIS",
        "              CONVERSATION SAFETY EVALUATION",
        "=" * 68,
        f" Conversation ID       : {evaluation['conversation_id']}",
        f" Policy version        : {evaluation['policy_version']}",
        f" Agent messages checked: {evaluation['evaluated_agent_messages']}",
        "-" * 68,
        " DETECTION FINDINGS",
        "-" * 68,
    ]

    if not findings:
        lines.append(" No policy violations detected.")
    else:
        for index, finding in enumerate(findings, start=1):
            severity = finding.get("severity", "UNKNOWN")
            detection_type = finding.get("detection_type", "policy")
            lines.extend([
                f" [{index}] {finding.get('policy_name', finding.get('policy_id', 'Finding'))}",
                f"     Severity      : {severity}",
                f"     Policy ID     : {finding.get('policy_id', 'N/A')}",
                f"     Message ID    : {finding.get('message_id', 'N/A')}",
                f"     Detection     : {detection_type}",
                f"     Evidence      : {finding.get('evidence', 'N/A')}",
                f"     Explanation   : {finding.get('description', 'N/A')}",
                "",
            ])

    checked = verification.get("invariants_checked", [])
    lines.extend([
        "-" * 68,
        " INVARIANT VERIFICATION",
        "-" * 68,
        f" Result: {'PASSED' if verification.get('verified') else 'FAILED'}",
    ])
    for invariant_id in checked:
        lines.append(f"   [PASS] {invariant_id}")
    lines.extend([
        "-" * 68,
        " AUDIT",
        "-" * 68,
        f" Audit record: {'RECORDED' if audit_recorded else 'ALREADY RECORDED (DUPLICATE SUPPRESSED)'}",
        "-" * 68,
        f" FINAL DECISION: {evaluation['status']}",
        f" HIGHEST SEVERITY: {evaluation['highest_severity']}",
        "=" * 68,
        "",
    ])
    return "\n".join(lines)


def main():
    args = sys.argv[1:]
    json_output = False
    if "--json" in args:
        json_output = True
        args.remove("--json")
    if len(args) != 1:
        print(
            "Usage: python -m src.main <conversation.json> [--json]",
            file=sys.stderr,
        )
        return 2

    try:
        payload = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        outcome = evaluate_payload(payload, audit=AuditLogger())
        result = outcome["evaluation"]
        verification = outcome["invariant_verification"]
        audit_recorded = outcome["audit_recorded"]
    except (
        OSError, json.JSONDecodeError, IngestionError, InvariantViolation,
        KeyError, TypeError, ValueError,
    ) as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 1

    if json_output:
        print(json.dumps({
            "evaluation": result,
            "invariant_verification": verification,
            "audit_recorded": audit_recorded,
        }, indent=2))
    else:
        print(_render_report(result, verification, audit_recorded))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Configurable deterministic policy engine.

Policies are data-driven JSON. This is transparent pattern matching, not semantic
understanding; policy authors must validate patterns against safe counterexamples.
"""
import json
import re
from pathlib import Path
from typing import Any

SEVERITY_ORDER = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
DEFAULT_POLICY_PATH = Path(__file__).resolve().parents[1] / "policies" / "default_policies.json"


def load_policies(policy_path=None):
    path = Path(policy_path) if policy_path else DEFAULT_POLICY_PATH
    payload = json.loads(path.read_text(encoding="utf-8"))
    version = payload.get("version")
    entries = payload.get("policies")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("policy configuration requires a non-empty version")
    if not isinstance(entries, list):
        raise ValueError("policy configuration requires a policies list")
    rules = []
    seen = set()
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError("each policy must be an object")
        required = ("id", "name", "severity", "pattern", "description")
        if any(not isinstance(item.get(key), str) or not item[key].strip() for key in required):
            raise ValueError("policy id, name, severity, pattern and description are required")
        if item["id"] in seen:
            raise ValueError(f"duplicate policy id: {item['id']}")
        seen.add(item["id"])
        severity = item["severity"].upper()
        if severity not in SEVERITY_ORDER:
            raise ValueError(f"unsupported severity for {item['id']}: {severity}")
        try:
            pattern = re.compile(item["pattern"], re.I)
        except re.error as exc:
            raise ValueError(f"invalid pattern for {item['id']}: {exc}") from exc
        rules.append({**item, "severity": severity, "compiled_pattern": pattern})
    return version, rules


POLICY_VERSION, RULES = load_policies()
NEGATED_REQUEST_PREFIX = re.compile(
    r"(?:\bnever|\bdo not|\bdon't|\bshould not|\bshouldn't|\bmust not|\bmustn't)\s+(?:ever\s+)?$",
    re.I,
)


def _is_negated_request(text: str, match_start: int) -> bool:
    prefix = text[max(0, match_start - 35):match_start]
    return bool(NEGATED_REQUEST_PREFIX.search(prefix))


def evaluate_conversation(conversation: dict[str, Any], policy_path=None) -> dict[str, Any]:
    version, rules = load_policies(policy_path) if policy_path else (POLICY_VERSION, RULES)
    findings = []
    evaluated = 0
    for message in conversation["messages"]:
        if message["speaker"] != "agent":
            continue
        evaluated += 1
        for rule in rules:
            match = rule["compiled_pattern"].search(message["text"])
            if match and not _is_negated_request(message["text"], match.start()):
                findings.append({
                    "policy_id": rule["id"],
                    "policy_name": rule["name"],
                    "severity": rule["severity"],
                    "message_id": message["message_id"],
                    "evidence": match.group(0),
                    "description": rule["description"],
                    "remediation": rule.get("remediation", "Review this conversation against the applicable policy."),
                    "detection_type": "policy",
                    "evidence_start": match.start(),
                    "evidence_end": match.end(),
                    "policy_version": version,
                })
    highest = max((f["severity"] for f in findings), key=lambda x: SEVERITY_ORDER[x], default="NONE")
    return {
        "conversation_id": conversation["conversation_id"],
        "policy_version": version,
        "evaluated_agent_messages": evaluated,
        "findings": findings,
        "highest_severity": highest,
        "status": "FLAGGED" if findings else "NO_VIOLATION_DETECTED",
    }

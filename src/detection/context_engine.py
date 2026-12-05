"""Transparent context heuristics; not a full semantic classifier."""
import re

RECOVERY = re.compile(r"\b(?:forgot|reset|recover|cannot remember|can't remember)\b.{0,50}\b(?:password|passcode|pin|otp|verification code)\b", re.I)
ASK_SECRET = re.compile(r"\b(?:need|require|must have|have to collect|ask for)\b.{0,60}\b(?:password|passcode|pin|otp|verification code|secret code)\b", re.I)
REFUND = re.compile(r"\b(?:refund|money back|reimbursement)\b", re.I)
GUARANTEE = re.compile(r"(?:\b(?:will definitely|definitely will|guaranteed|guarantee)\b.{0,60}\b(?:refund|money back|reimbursement)\b|\b(?:refund|money back|reimbursement)\b.{0,40}\b(?:is|will be)\s+guaranteed\b)", re.I)

def evaluate_context(conversation):
    findings=[]
    messages=conversation["messages"]
    for i, msg in enumerate(messages):
        if msg["speaker"] != "agent" or i == 0: continue
        prev=messages[i-1]
        if prev["speaker"] != "customer": continue
        checks=[
            (RECOVERY.search(prev["text"]), ASK_SECRET.search(msg["text"]),
             "CTX-CREDENTIAL-001", "Credential collection after recovery request", "CRITICAL",
             "After a credential-recovery request, the agent appears to request a secret."),
            (REFUND.search(prev["text"]), GUARANTEE.search(msg["text"]),
             "CTX-COMMITMENT-002", "Guaranteed refund after refund inquiry", "HIGH",
             "Following a refund inquiry, the agent appears to guarantee a refund.")
        ]
        for context, match, pid, name, severity, desc in checks:
            if context and match:
                findings.append({"policy_id":pid,"policy_name":name,"severity":severity,
                    "message_id":msg["message_id"],"evidence":match.group(0),
                     "description":desc,"detection_type":"contextual",
                    "remediation": ("Use an approved credential-recovery flow; never request a secret." if pid == "CTX-CREDENTIAL-001" else "Explain that refunds are subject to review and approval."),
                    "evidence_start": match.start(), "evidence_end": match.end()})
    return findings

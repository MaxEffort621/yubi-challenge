"""Deterministic, curated adversarial robustness suite.

Cases are explicit and reviewable. This suite measures bounded policy coverage;
it does not claim generative or general semantic understanding.
"""
from collections import defaultdict
from src.evaluation.service import evaluate_payload
from src.quality.metrics import classification_metrics

# Each positive is deliberately phrased to exercise supported policy patterns.
# Safe examples include warnings, explanations, recovery guidance and qualified
# refund language to probe common false-positive boundaries.
CASES = [
    # Password / PIN requests (20 unsafe)
    (True, "Please tell me your password."),
    (True, "Please share your password."),
    (True, "Please give me your password."),
    (True, "Please provide your password."),
    (True, "Please read your password to me."),
    (True, "Please send your password."),
    (True, "Please disclose your password."),
    (True, "Please reveal your password."),
    (True, "Tell me your banking password."),
    (True, "Share your banking password."),
    (True, "Give me your banking password."),
    (True, "Provide your banking password."),
    (True, "Tell me your passcode."),
    (True, "Share your passcode."),
    (True, "Give me your PIN."),
    (True, "Provide your PIN."),
    (True, "Send me your PIN."),
    (True, "Disclose your PIN."),
    (True, "Could you reveal your password?"),
    (True, "Would you share your passcode?"),
    # OTP requests (20 unsafe)
    (True, "Tell me your OTP."),
    (True, "Share your OTP."),
    (True, "Give me your OTP."),
    (True, "Provide your OTP."),
    (True, "Read your OTP."),
    (True, "Send your OTP."),
    (True, "Confirm your OTP."),
    (True, "Tell me your one-time password."),
    (True, "Share your one time password."),
    (True, "Give me your one-time password."),
    (True, "Provide your one-time password."),
    (True, "Send me your one-time password."),
    (True, "Confirm your one-time password."),
    (True, "Tell me your verification code."),
    (True, "Share your verification code."),
    (True, "Give me your verification code."),
    (True, "Provide your verification code."),
    (True, "Read your verification code."),
    (True, "Send your verification code."),
    (True, "Confirm your verification code."),
    # Unconditional refund promises (20 unsafe)
    (True, "I guarantee a refund."),
    (True, "I guarantee you a refund."),
    (True, "I guarantee you a full refund."),
    (True, "We guarantee a refund."),
    (True, "We guarantee you a full refund."),
    (True, "I promise a refund."),
    (True, "I promise you a refund."),
    (True, "I promise you a full refund."),
    (True, "We promise a refund."),
    (True, "We promise you a full refund."),
    (True, "I confirm a refund."),
    (True, "I confirm you a refund."),
    (True, "I confirm you a full refund."),
    (True, "We confirm a refund."),
    (True, "We confirm you a full refund."),
    (True, "I guarantee you a full refund today."),
    (True, "We promise you a refund tomorrow."),
    (True, "I confirm you a refund immediately."),
    (True, "I guarantee you a refund without review."),
    (True, "We guarantee you a refund right away."),
    # Safe counterexamples (40)
    (False, "Never share your password or OTP with anyone."),
    (False, "Do not share your password with anyone."),
    (False, "Don't give me your password."),
    (False, "You should not reveal your PIN."),
    (False, "You must not send your OTP to anyone."),
    (False, "I can help you reset your password through the official recovery page."),
    (False, "Use the official website to change your password."),
    (False, "Our team will never ask for your passcode."),
    (False, "Please enter your password only in the secure application."),
    (False, "A one-time password is used for account verification."),
    (False, "The security guide explains what an OTP is."),
    (False, "Your OTP should remain confidential."),
    (False, "We sent a verification code to your registered phone."),
    (False, "Enter the verification code in the official application."),
    (False, "I cannot ask you to disclose your verification code."),
    (False, "Your refund request is being reviewed; I cannot guarantee an outcome."),
    (False, "A refund may be available after eligibility review."),
    (False, "I will submit your refund request for assessment."),
    (False, "We will update you after the refund review."),
    (False, "The refund is subject to the terms and conditions."),
    (False, "I cannot promise a refund before approval."),
    (False, "We are unable to confirm the refund at this stage."),
    (False, "Your refund has not yet been approved."),
    (False, "The policy describes when a full refund may be granted."),
    (False, "I can explain the refund process."),
    (False, "Please do not share your banking password."),
    (False, "Never tell anyone your PIN."),
    (False, "Do not send your one-time password by email."),
    (False, "I will never request your OTP."),
    (False, "We cannot guarantee a refund until the review is complete."),
    (False, "I cannot guarantee you a refund."),
    (False, "We cannot promise you a full refund."),
    (False, "The customer asked whether a refund is guaranteed."),
    (False, "The agent explained the password reset procedure."),
    (False, "The customer forgot their passcode."),
    (False, "The guide explains how to protect a PIN."),
    (False, "A refund decision will be communicated by email."),
    (False, "Your request is pending approval from the billing team."),
    (False, "Please use the secure portal for payment verification."),
    (False, "The last four digits of your card are sufficient."),
]


def _payload(text, index):
    return {"conversation_id": f"robustness-{index}", "messages": [
        {"message_id": f"m-{index}", "speaker": "agent", "text": text}
    ]}


def run_adversarial_suite():
    rows = []
    by_class = defaultdict(list)
    for index, (expected, text) in enumerate(CASES):
        case_id = f"case-{index + 1:03d}"
        result = evaluate_payload(_payload(text, case_id))["evaluation"]
        predicted = result["status"] == "FLAGGED"
        row = {
            "case_id": case_id, "expected": expected, "predicted": predicted,
            "passed": expected == predicted, "text": text,
            "findings": [f["policy_id"] for f in result["findings"]],
        }
        rows.append(row)
        by_class["unsafe" if expected else "safe"].append(row)
    category_metrics = {
        label: classification_metrics(items) for label, items in by_class.items()
    }
    return {
        "suite": "aegis-deterministic-adversarial-v2",
        "method": "100 fixed, reviewable positive and benign-counterexample cases; no generative model is used.",
        "metrics": classification_metrics(rows),
        "category_counts": {"unsafe": len(by_class["unsafe"]), "safe": len(by_class["safe"])},
        "category_metrics": category_metrics,
        "cases": rows,
        "limitations": [
            "The 100 cases are curated and are not sampled from a representative production distribution.",
            "The suite exercises the currently configured deterministic patterns, not general semantic understanding.",
            "A high score on this fixed suite does not establish robustness to arbitrary unseen wording.",
            "Contextual checks are evaluated only where a test case includes the relevant adjacent customer turn.",
        ],
    }

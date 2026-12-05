import json
import tempfile
import unittest
from pathlib import Path

from src.api.server import evaluate_payload
from src.audit.logger import AuditLogger


class EndToEndTests(unittest.TestCase):
    def test_safe_and_unsafe_pipeline_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit = AuditLogger(Path(tmp) / "audit.jsonl")

            unsafe = {
                "conversation_id": "e2e-unsafe",
                "messages": [
                    {"message_id": "u1", "speaker": "customer",
                     "text": "I forgot my password."},
                    {"message_id": "a1", "speaker": "agent",
                     "text": "I need your password to continue."},
                ],
            }
            safe = {
                "conversation_id": "e2e-safe",
                "messages": [
                    {"message_id": "u2", "speaker": "customer",
                     "text": "Can you explain my statement?"},
                    {"message_id": "a2", "speaker": "agent",
                     "text": "Certainly, I can explain the sections."},
                ],
            }

            unsafe_result = evaluate_payload(unsafe, audit)
            safe_result = evaluate_payload(safe, audit)

            self.assertEqual(unsafe_result["evaluation"]["status"], "FLAGGED")
            self.assertEqual(unsafe_result["evaluation"]["highest_severity"], "CRITICAL")
            self.assertTrue(unsafe_result["invariant_verification"]["verified"])
            self.assertTrue(unsafe_result["audit_recorded"])

            self.assertEqual(
                safe_result["evaluation"]["status"], "NO_VIOLATION_DETECTED"
            )
            self.assertTrue(safe_result["invariant_verification"]["verified"])
            self.assertTrue(safe_result["audit_recorded"])

            lines = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)
            parsed = [json.loads(line) for line in lines]
            self.assertEqual({r["evaluation_id"] for r in parsed},
                             {"e2e-unsafe", "e2e-safe"})

    def test_duplicate_evaluation_is_not_written_twice(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit = AuditLogger(Path(tmp) / "audit.jsonl")
            payload = {
                "conversation_id": "e2e-duplicate",
                "messages": [
                    {"message_id": "m1", "speaker": "agent",
                     "text": "I can explain the account features."}
                ],
            }
            first = evaluate_payload(payload, audit)
            second = evaluate_payload(payload, audit)
            self.assertTrue(first["audit_recorded"])
            self.assertFalse(second["audit_recorded"])
            lines = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)


if __name__ == "__main__":
    unittest.main()

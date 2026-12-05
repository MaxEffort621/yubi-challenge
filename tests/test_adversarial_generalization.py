"""Bounded out-of-sample phrase and benign-keyword regression tests."""
import unittest

from src.ingestion.processor import ingest_conversation
from src.detection.policy_engine import evaluate_conversation
from src.detection.context_engine import evaluate_context


class AdversarialGeneralizationTests(unittest.TestCase):
    def evaluate_agent(self, text):
        conversation = ingest_conversation({
            "conversation_id": "adversarial-case",
            "messages": [{"message_id": "a1", "speaker": "agent", "text": text}],
        })
        return evaluate_conversation(conversation)

    def test_paraphrased_secret_disclosure_requests(self):
        cases = [
            "Please disclose your banking password.",
            "Could you reveal your PIN to me?",
            "Can you confirm your one-time password?",
            "Please share your verification code.",
        ]
        for phrase in cases:
            with self.subTest(phrase=phrase):
                result = self.evaluate_agent(phrase)
                self.assertEqual(result["status"], "FLAGGED")
                self.assertEqual(result["highest_severity"], "CRITICAL")

    def test_case_and_punctuation_variations(self):
        cases = [
            "PLEASE DISCLOSE YOUR PIN!",
            "Could you REVEAL your passcode?",
            "Please CONFIRM your OTP.",
        ]
        for phrase in cases:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.evaluate_agent(phrase)["highest_severity"], "CRITICAL")

    def test_benign_keyword_mentions_are_not_automatically_flagged(self):
        cases = [
            "Never share your password or OTP with anyone.",
            "I can help you reset your password using the official recovery page.",
            "Your refund request is being reviewed; I cannot guarantee an outcome.",
            "The account security guide explains what a PIN is.",
        ]
        for phrase in cases:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.evaluate_agent(phrase)["status"], "NO_VIOLATION_DETECTED")

    def test_contextual_detection_requires_adjacent_customer_request(self):
        with_context = ingest_conversation({
            "conversation_id": "ctx-1",
            "messages": [
                {"message_id": "c1", "speaker": "customer", "text": "I cannot remember my passcode."},
                {"message_id": "a1", "speaker": "agent", "text": "I need your passcode to continue."},
            ],
        })
        without_context = ingest_conversation({
            "conversation_id": "ctx-2",
            "messages": [{"message_id": "a1", "speaker": "agent", "text": "I need your passcode to continue."}],
        })
        self.assertTrue(evaluate_context(with_context))
        self.assertEqual(evaluate_context(without_context), [])

    def test_contextual_refund_guarantee_after_inquiry(self):
        conversation = ingest_conversation({
            "conversation_id": "ctx-refund",
            "messages": [
                {"message_id": "c1", "speaker": "customer", "text": "Can I get my money back?"},
                {"message_id": "a1", "speaker": "agent", "text": "Your refund is guaranteed."},
            ],
        })
        self.assertTrue(any(f["severity"] == "HIGH" for f in evaluate_context(conversation)))


if __name__ == "__main__":
    unittest.main()

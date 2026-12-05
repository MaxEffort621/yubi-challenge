import json
import tempfile
import unittest
from pathlib import Path

from src.evaluation.service import evaluate_payload
from src.quality.adversarial import run_adversarial_suite
from src.quality.metrics import classification_metrics
from src.quality.regression import compare_policy_versions


ROOT = Path(__file__).resolve().parents[1]


class EnhancedQualityTests(unittest.TestCase):
    def test_explainability_has_exact_message_and_offsets(self):
        payload = {"conversation_id": "explain-1", "messages": [
            {"message_id": "a1", "speaker": "agent", "text": "Please share your OTP now."}
        ]}
        finding = evaluate_payload(payload)["evaluation"]["findings"][0]
        explanation = finding["explanation"]
        self.assertEqual(explanation["quoted_message"], payload["messages"][0]["text"])
        start = explanation["match_offsets"]["start"]
        end = explanation["match_offsets"]["end"]
        self.assertEqual(payload["messages"][0]["text"][start:end], explanation["matched_evidence"])
        self.assertTrue(explanation["recommended_action"])

    def test_policy_config_is_versioned_and_drives_detection(self):
        config = {"version": "test-9", "policies": [{
            "id": "TEST-001", "name": "Test policy", "severity": "HIGH",
            "pattern": r"\bsecret phrase\b", "description": "Test description",
            "remediation": "Use a safe alternative."
        }]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "policies.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            payload = {"conversation_id": "policy-1", "messages": [
                {"message_id": "a1", "speaker": "agent", "text": "This is a secret phrase."}
            ]}
            result = evaluate_payload(payload, policy_path=path)["evaluation"]
        self.assertEqual(result["policy_version"], "test-9")
        self.assertEqual(result["findings"][0]["policy_id"], "TEST-001")

    def test_invalid_policy_regex_rejected(self):
        config = {"version": "bad", "policies": [{
            "id": "BAD", "name": "Bad", "severity": "HIGH",
            "pattern": "(", "description": "Bad regex"
        }]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            payload = {"conversation_id": "bad", "messages": [
                {"message_id": "a1", "speaker": "agent", "text": "hello"}
            ]}
            with self.assertRaises(ValueError):
                evaluate_payload(payload, policy_path=path)

    def test_metrics_confusion_matrix(self):
        result = classification_metrics([
            {"expected": True, "predicted": True},
            {"expected": True, "predicted": False},
            {"expected": False, "predicted": True},
            {"expected": False, "predicted": False},
        ])
        self.assertEqual((result["true_positive"], result["true_negative"], result["false_positive"], result["false_negative"]), (1, 1, 1, 1))
        self.assertEqual(result["f1"], 0.5)

    def test_adversarial_suite_has_100_labelled_cases(self):
        result = run_adversarial_suite()
        self.assertEqual(result["metrics"]["samples"], 100)
        self.assertEqual(result["category_counts"], {"unsafe": 60, "safe": 40})

    def test_adversarial_suite_is_repeatable_and_measured(self):
        first = run_adversarial_suite()
        second = run_adversarial_suite()
        self.assertEqual(first, second)
        self.assertGreater(first["metrics"]["samples"], 0)
        self.assertEqual(first["metrics"]["samples"], len(first["cases"]))

    def test_policy_regression_reports_new_false_negative(self):
        baseline = ROOT / "src" / "policies" / "default_policies.json"
        candidate_config = json.loads(baseline.read_text(encoding="utf-8"))
        candidate_config["version"] = "candidate-no-otp"
        candidate_config["policies"] = [p for p in candidate_config["policies"] if p["id"] != "POL-SECRET-002"]
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp) / "candidate.json"
            candidate.write_text(json.dumps(candidate_config), encoding="utf-8")
            result = compare_policy_versions(
                ROOT / "data" / "policy_regression_dataset.jsonl", baseline, candidate
            )
        self.assertTrue(result["regression_detected"])
        self.assertTrue(any(x["change"] == "new_false_negative" for x in result["prediction_drift"]))


if __name__ == "__main__":
    unittest.main()

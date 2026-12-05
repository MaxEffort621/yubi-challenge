import unittest
from benchmarks.run_api_load_test import make_payload, percentile


class ApiLoadBenchmarkTests(unittest.TestCase):
    def test_percentile_returns_expected_nearest_rank(self):
        self.assertEqual(percentile([1, 2, 3, 4, 5], 50), 3)
        self.assertEqual(percentile([1, 2, 3, 4, 5], 95), 5)

    def test_payload_ids_are_unique_and_template_is_not_mutated(self):
        template = {
            "conversation_id": "template",
            "messages": [{"message_id": "m1", "speaker": "agent", "text": "Hello"}],
        }
        first = make_payload(template, 1)
        second = make_payload(template, 2)
        self.assertNotEqual(first["conversation_id"], second["conversation_id"])
        self.assertNotEqual(first["messages"][0]["message_id"], second["messages"][0]["message_id"])
        self.assertEqual(template["conversation_id"], "template")
        self.assertEqual(template["messages"][0]["message_id"], "m1")


if __name__ == "__main__":
    unittest.main()

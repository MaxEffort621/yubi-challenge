import unittest

from src.ingestion.processor import IngestionError, ingest_conversation


class IngestionTests(unittest.TestCase):
    def test_valid_conversation_is_normalized(self):
        payload = {
            "conversation_id": "  conv-1 ",
            "messages": [
                {"message_id": " m1 ", "speaker": " AGENT ", "text": " hello   there "}
            ],
        }
        result = ingest_conversation(payload)
        self.assertEqual(result["conversation_id"], "conv-1")
        self.assertEqual(result["messages"][0]["speaker"], "agent")
        self.assertEqual(result["messages"][0]["text"], "hello there")

    def test_input_is_not_mutated(self):
        payload = {
            "conversation_id": "conv-1",
            "messages": [{"message_id": "m1", "speaker": "customer", "text": "hello"}],
        }
        original = repr(payload)
        ingest_conversation(payload)
        self.assertEqual(repr(payload), original)

    def test_duplicate_message_ids_are_rejected(self):
        payload = {
            "conversation_id": "conv-1",
            "messages": [
                {"message_id": "m1", "speaker": "agent", "text": "one"},
                {"message_id": "m1", "speaker": "customer", "text": "two"},
            ],
        }
        with self.assertRaises(IngestionError):
            ingest_conversation(payload)

    def test_empty_messages_are_rejected(self):
        with self.assertRaises(IngestionError):
            ingest_conversation({"conversation_id": "conv-1", "messages": []})


if __name__ == "__main__":
    unittest.main()

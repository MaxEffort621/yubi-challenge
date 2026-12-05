import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src.audit.logger import AuditLogger


class ConcurrencyTests(unittest.TestCase):
    def test_same_evaluation_id_is_recorded_once_under_threads(self):
        with tempfile.TemporaryDirectory() as tmp:
            logger = AuditLogger(Path(tmp) / "audit.jsonl")
            result = {
                "conversation_id": "concurrent-1",
                "policy_version": "0.1.0",
                "status": "FLAGGED",
                "highest_severity": "CRITICAL",
                "findings": [],
            }
            verification = {"verified": True, "invariants_checked": []}
            barrier = threading.Barrier(12)

            def write_record(_):
                barrier.wait()
                return logger.record("same-id", result, verification)

            with ThreadPoolExecutor(max_workers=12) as pool:
                outcomes = list(pool.map(write_record, range(12)))

            self.assertEqual(sum(outcomes), 1)
            lines = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)

    def test_distinct_ids_are_all_recorded_under_threads(self):
        with tempfile.TemporaryDirectory() as tmp:
            logger = AuditLogger(Path(tmp) / "audit.jsonl")
            result = {
                "conversation_id": "concurrent",
                "policy_version": "0.1.0",
                "status": "NO_VIOLATION_DETECTED",
                "highest_severity": "NONE",
                "findings": [],
            }
            verification = {"verified": True, "invariants_checked": []}
            with ThreadPoolExecutor(max_workers=8) as pool:
                outcomes = list(pool.map(
                    lambda i: logger.record(f"id-{i}", result, verification), range(40)
                ))
            self.assertTrue(all(outcomes))
            lines = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 40)


if __name__ == "__main__":
    unittest.main()

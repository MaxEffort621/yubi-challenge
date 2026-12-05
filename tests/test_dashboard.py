import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen

from src.api.server import make_handler
from src.audit.logger import AuditLogger


class DashboardRouteTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            make_handler(AuditLogger(self.temp_dir.name + "/audit.jsonl")),
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp_dir.cleanup()

    def test_dashboard_route_serves_frontend(self):
        with urlopen(self.base + "/") as response:
            body = response.read().decode("utf-8")
            self.assertEqual(response.status, 200)
            self.assertIn("AEGIS", body)
            self.assertIn("Run both sample evaluations", body)
            self.assertIn("/evaluate", body)

    def test_health_route_still_works(self):
        with urlopen(self.base + "/health") as response:
            self.assertEqual(response.status, 200)
            self.assertIn('"status": "ok"', response.read().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()


class AnalyticsEndpointTests(unittest.TestCase):
    def test_analytics_aggregate_audit_records(self):
        import json, tempfile
        from pathlib import Path
        from src.api.server import build_analytics
        with tempfile.TemporaryDirectory() as directory:
            audit = Path(directory) / "audit.jsonl"
            records = [
                {"evaluation_id":"e1","conversation_id":"c1","status":"FLAGGED","highest_severity":"CRITICAL","findings":[{"policy_id":"POL-SECRET-002"}],"invariant_verification":{"verified":True}},
                {"evaluation_id":"e2","conversation_id":"c2","status":"NO_VIOLATION_DETECTED","highest_severity":"NONE","findings":[],"invariant_verification":{"verified":True}},
            ]
            audit.write_text("\n".join(json.dumps(x) for x in records)+"\n",encoding="utf-8")
            result=build_analytics(audit)
            self.assertEqual(result["total_evaluations"],2)
            self.assertEqual(result["flagged"],1)
            self.assertEqual(result["safe"],1)
            self.assertEqual(result["invariants_verified"],2)
            self.assertEqual(result["policy_counts"],{"POL-SECRET-002":1})
            self.assertEqual(len(result["recent"]),2)

    def test_analytics_empty_log_is_valid(self):
        import tempfile
        from pathlib import Path
        from src.api.server import build_analytics
        with tempfile.TemporaryDirectory() as directory:
            result=build_analytics(Path(directory)/"missing.jsonl")
            self.assertEqual(result["total_evaluations"],0)
            self.assertEqual(result["recent"],[])

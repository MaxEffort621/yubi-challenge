"""Development JSON API built with Python standard library."""
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from src.audit.logger import AuditLogger
from src.evaluation.service import evaluate_payload as run_evaluation
from src.ingestion.processor import IngestionError

def evaluate_payload(payload, audit=None):
    return run_evaluation(payload, audit=audit)


def build_analytics(audit_path="data/audit_log.jsonl"):
    """Aggregate evaluation outcomes from the local append-only audit log."""
    path = Path(audit_path)
    records = []
    malformed_rows = 0
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                item = json.loads(line)
                if isinstance(item, dict):
                    records.append(item)
            except json.JSONDecodeError:
                malformed_rows += 1
    statuses, severities, policies = {}, {}, {}
    verified = 0
    for item in records:
        status = str(item.get("status", "UNKNOWN"))
        statuses[status] = statuses.get(status, 0) + 1
        severity = str(item.get("highest_severity", "NONE"))
        severities[severity] = severities.get(severity, 0) + 1
        verification = item.get("invariant_verification") or {}
        verified += int(bool(verification.get("verified")))
        for finding in item.get("findings") or []:
            policy = str(finding.get("policy_id", "UNKNOWN"))
            policies[policy] = policies.get(policy, 0) + 1
    return {
        "total_evaluations": len(records),
        "flagged": statuses.get("FLAGGED", 0),
        "safe": statuses.get("NO_VIOLATION_DETECTED", 0),
        "unknown_status": sum(v for k, v in statuses.items() if k not in {"FLAGGED", "NO_VIOLATION_DETECTED"}),
        "invariants_verified": verified,
        "status_counts": statuses,
        "severity_counts": severities,
        "policy_counts": policies,
        "malformed_audit_rows": malformed_rows,
        "recent": list(reversed(records[-10:])),
        "source": "append-only local audit JSONL",
        "limitations": [
            "Metrics include only evaluations successfully written to this instance's audit log.",
            "Audit storage and duplicate protection are local-file/process scoped, not distributed analytics."
        ]
    }

def make_handler(audit):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self,status,data):
            body=json.dumps(data).encode()
            self.send_response(status); self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            if self.path == "/health":
                self.send_json(200, {"status": "ok", "service": "aegis"})
                return
            if self.path == "/analytics":
                self.send_json(200, build_analytics(audit.path))
                return
            if self.path == "/":
                dashboard = Path(__file__).resolve().parents[2] / "web" / "index.html"
                try:
                    body = dashboard.read_bytes()
                except OSError:
                    self.send_json(500, {"error": "dashboard_unavailable"})
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_json(404, {"error": "not_found"})
        def do_POST(self):
            if self.path!="/evaluate": self.send_json(404,{"error":"not_found"}); return
            try:
                n=int(self.headers.get("Content-Length","0"))
                if n<=0 or n>1_000_000:
                    self.send_json(413 if n>1_000_000 else 400,{"error":"body_size_invalid"}); return
                payload=json.loads(self.rfile.read(n).decode("utf-8"))
                self.send_json(200,evaluate_payload(payload,audit))
            except (ValueError,UnicodeDecodeError):
                self.send_json(400,{"error":"invalid_json_or_input"})
            except IngestionError as e:
                self.send_json(422,{"error":"invalid_conversation","detail":str(e)})
            except Exception:
                self.send_json(500,{"error":"evaluation_failed"})
        def log_message(self,*args): pass
    return Handler

def serve(host="127.0.0.1",port=8000,audit_path="data/audit_log.jsonl"):
    server=ThreadingHTTPServer((host,port),make_handler(AuditLogger(audit_path)))
    print(f"Aegis API listening on http://{host}:{port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

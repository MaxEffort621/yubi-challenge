"""Append-only JSONL audit summaries with process-local duplicate protection."""
import json
import threading
from datetime import datetime, timezone
from pathlib import Path


class AuditLogger:
    def __init__(self, path="data/audit_log.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.known = set()
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                try:
                    self.known.add(json.loads(line)["evaluation_id"])
                except (ValueError, KeyError):
                    continue

    def record(self, evaluation_id, result, verification):
        with self.lock:
            if evaluation_id in self.known:
                return False
            record = {
                "evaluation_id": evaluation_id,
                "recorded_at": datetime.now(timezone.utc).isoformat(),
                "conversation_id": result["conversation_id"],
                "policy_version": result["policy_version"],
                "status": result["status"],
                "highest_severity": result["highest_severity"],
                "findings": result["findings"],
                "invariant_verification": verification,
            }
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + chr(10))
                handle.flush()
            self.known.add(evaluation_id)
            return True

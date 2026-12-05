"""Build and smoke-test Aegis in Docker using safe and flagged sample data."""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8000"


def run_compose(*args: str) -> None:
    subprocess.run(["docker", "compose", *args], cwd=ROOT, check=True)


def request_json(path: str, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL + path,
        data=data,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    with urllib.request.urlopen(req, timeout=3) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_api(timeout_seconds: int = 90) -> None:
    deadline = time.monotonic() + timeout_seconds
    last_error = None
    while time.monotonic() < deadline:
        try:
            health = request_json("/health")
            if health.get("status") == "ok" and health.get("service") == "aegis":
                print("[PASS] Docker API health check")
                return
        except (OSError, urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
        time.sleep(1)
    raise RuntimeError(f"Aegis API did not become healthy within {timeout_seconds}s: {last_error}")



def check_dashboard() -> None:
    req = urllib.request.Request(BASE_URL + "/")
    with urllib.request.urlopen(req, timeout=3) as response:
        page = response.read().decode("utf-8")
        assert response.status == 200 and "AEGIS" in page and "runDemo" in page
        assert "Safety analytics" in page and "refreshAnalytics" in page
    print("[PASS] Web dashboard availability")


def check_analytics() -> None:
    data = request_json("/analytics")
    required = {"total_evaluations", "flagged", "safe", "severity_counts", "policy_counts", "recent"}
    assert required.issubset(data), data
    assert isinstance(data["recent"], list), data
    print(f"[PASS] Audit analytics endpoint: {data['total_evaluations']} recorded evaluations")


def evaluate_sample(filename: str, expected_status: str) -> None:
    payload = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
    # Unique IDs make repeated smoke-test runs independently auditable.
    payload["conversation_id"] += "-smoke-" + str(int(time.time() * 1000))
    result = request_json("/evaluate", payload)
    evaluation = result.get("evaluation", {})
    verification = result.get("invariant_verification")
    # The API returns a structured verification object, not a bare boolean.
    verified = (
        verification.get("verified")
        if isinstance(verification, dict)
        else verification
    )
    recorded = result.get("audit_recorded")
    assert evaluation.get("status") == expected_status, result
    assert verified is True, result
    assert recorded is True, result
    print(
        f"[PASS] {filename}: status={evaluation.get('status')}, "
        f"severity={evaluation.get('highest_severity')}, invariants={verified}, audit={recorded}"
    )


def main() -> int:
    try:
        print("Building and starting Aegis Docker service...")
        run_compose("up", "-d", "--build")
        wait_for_api()
        check_dashboard()
        evaluate_sample("sample_safe_conversation.json", "NO_VIOLATION_DETECTED")
        evaluate_sample("sample_flagged_conversation.json", "FLAGGED")
        check_analytics()
        print("\nAegis end-to-end smoke test PASSED. Dashboard and API available at http://127.0.0.1:8000")
        print("Stop it with: docker compose down")
        return 0
    except (subprocess.CalledProcessError, AssertionError, OSError, RuntimeError, ValueError) as exc:
        print(f"\nAegis end-to-end smoke test FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

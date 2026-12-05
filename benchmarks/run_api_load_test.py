"""Concurrent HTTP load test for a running Aegis API (stdlib only).

This measures client-observed HTTP latency, unlike the in-process benchmark.
It does not claim production capacity or statistical confidence intervals.
"""
import argparse
import concurrent.futures
import json
import math
import statistics
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SAMPLE = ROOT / "data" / "sample_safe_conversation.json"


def percentile(values, p):
    ordered = sorted(values)
    if not ordered:
        return None
    index = max(0, math.ceil((p / 100) * len(ordered)) - 1)
    return round(ordered[index], 3)


def make_payload(template, index):
    payload = json.loads(json.dumps(template))
    payload["conversation_id"] = f"api-load-{time.time_ns()}-{index}"
    for i, message in enumerate(payload.get("messages", [])):
        message["message_id"] = f"load-{index}-{i}"
    return payload


def request_once(base_url, template, index, timeout):
    payload = make_payload(template, index)
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + "/evaluate", data=body,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            response_body = response.read()
            elapsed = (time.perf_counter() - start) * 1000
            if response.status != 200:
                return elapsed, False, f"http_{response.status}"
            try:
                result = json.loads(response_body)
            except json.JSONDecodeError:
                return elapsed, False, "invalid_response_json"
            if not isinstance(result, dict) or "evaluation" not in result:
                return elapsed, False, "unexpected_response_schema"
            return elapsed, True, None
    except urllib.error.HTTPError as exc:
        return (time.perf_counter() - start) * 1000, False, f"http_{exc.code}"
    except Exception as exc:
        return (time.perf_counter() - start) * 1000, False, type(exc).__name__


def run_load(base_url, total, concurrency, timeout, template):
    health = urllib.request.urlopen(base_url.rstrip("/") + "/health", timeout=timeout)
    if health.status != 200:
        raise RuntimeError(f"Health check failed: HTTP {health.status}")
    # Warm-up is excluded from reported measurements.
    warmup = request_once(base_url, template, -1, timeout)
    if not warmup[1]:
        raise RuntimeError(f"Warm-up request failed: {warmup[2]}")

    latencies, errors = [], {}
    completed = 0
    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(request_once, base_url, template, i, timeout) for i in range(total)]
        for future in concurrent.futures.as_completed(futures):
            latency, ok, error = future.result()
            latencies.append(latency)
            if ok:
                completed += 1
            else:
                errors[error] = errors.get(error, 0) + 1
    wall = time.perf_counter() - start
    result = {
        "benchmark": "aegis-http-api-concurrency-v1",
        "base_url": base_url,
        "requests_requested": total,
        "requests_completed": completed,
        "requests_failed": total - completed,
        "concurrency": concurrency,
        "wall_time_seconds": round(wall, 4),
        "throughput_requests_per_second": round(completed / wall, 2) if wall else 0,
        "latency_ms": {
            "min": round(min(latencies), 3) if latencies else None,
            "mean": round(statistics.mean(latencies), 3) if latencies else None,
            "p50": percentile(latencies, 50),
            "p95": percentile(latencies, 95),
            "p99": percentile(latencies, 99),
            "max": round(max(latencies), 3) if latencies else None,
        },
        "errors": errors,
        "measurement_scope": "Client-observed HTTP requests to one running Aegis instance; includes local HTTP and JSON serialization overhead.",
        "limitations": [
            "Single-host local test; not a production or distributed deployment benchmark.",
            "One safe sample transcript is repeated with unique IDs; workload diversity is limited.",
            "One run is descriptive and does not establish statistical confidence intervals.",
        ],
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--requests", type=int, default=500)
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=15)
    parser.add_argument("--output", default="results/api_load_test.json")
    parser.add_argument("--sample", default=str(DEFAULT_SAMPLE))
    args = parser.parse_args()
    if args.requests < 1 or args.concurrency < 1:
        parser.error("--requests and --concurrency must be positive")
    template = json.loads(Path(args.sample).read_text(encoding="utf-8"))
    result = run_load(args.url, args.requests, args.concurrency, args.timeout, template)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"\nSaved: {output}")
    if result["requests_failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

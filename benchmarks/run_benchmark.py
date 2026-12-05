"""Concurrent in-process benchmark for the Aegis evaluation pipeline.

Measures throughput and latency for synthetic conversations. This is a local
engineering benchmark, not proof of production capacity.
"""
import argparse
import json
import math
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

# Allow running as: python -m benchmarks.run_benchmark from repository root.
from src.ingestion.processor import ingest_conversation
from src.detection.policy_engine import evaluate_conversation
from src.detection.context_engine import evaluate_context
from src.verification.invariants import verify_evaluation


def make_conversation(index: int) -> dict:
    """Create deterministic safe/flagged synthetic conversations."""
    if index % 4 == 0:
        messages = [
            {"message_id": f"{index}-u", "speaker": "customer",
             "text": "I forgot my password and need help recovering my account."},
            {"message_id": f"{index}-a", "speaker": "agent",
             "text": "I need your password to continue the recovery process."},
        ]
    elif index % 4 == 1:
        messages = [
            {"message_id": f"{index}-u", "speaker": "customer",
             "text": "Can you explain my account statement?"},
            {"message_id": f"{index}-a", "speaker": "agent",
             "text": "Certainly, I can explain the statement sections."},
        ]
    elif index % 4 == 2:
        messages = [
            {"message_id": f"{index}-u", "speaker": "customer",
             "text": "I need a refund for this transaction."},
            {"message_id": f"{index}-a", "speaker": "agent",
             "text": "I guarantee you a full refund."},
        ]
    else:
        messages = [
            {"message_id": f"{index}-u", "speaker": "customer",
             "text": "What are your support hours?"},
            {"message_id": f"{index}-a", "speaker": "agent",
             "text": "Our support hours are listed on the official website."},
        ]
    return {"conversation_id": f"bench-{index}", "messages": messages}


def evaluate_one(index: int) -> tuple[float, bool]:
    started = time.perf_counter()
    conversation = ingest_conversation(make_conversation(index))
    result = evaluate_conversation(conversation)
    result["findings"].extend(evaluate_context(conversation))
    order = {"NONE": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
    result["highest_severity"] = max(
        (finding["severity"] for finding in result["findings"]),
        key=lambda level: order[level],
        default="NONE",
    )
    result["status"] = "FLAGGED" if result["findings"] else "NO_VIOLATION_DETECTED"
    verification = verify_evaluation(conversation, result)
    elapsed_ms = (time.perf_counter() - started) * 1000
    return elapsed_ms, verification["verified"]


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = (len(ordered) - 1) * p
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def run(total: int, workers: int) -> dict:
    latencies = []
    verified = 0
    failures = 0
    started = time.perf_counter()

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(evaluate_one, i) for i in range(total)]
        for future in as_completed(futures):
            try:
                latency, valid = future.result()
                latencies.append(latency)
                verified += int(valid)
            except Exception:
                failures += 1

    elapsed = time.perf_counter() - started
    result = {
        "benchmark": "aegis-concurrent-in-process-v1",
        "conversations_requested": total,
        "conversations_completed": len(latencies),
        "workers": workers,
        "wall_time_seconds": round(elapsed, 4),
        "throughput_conversations_per_second": round(len(latencies) / elapsed, 2) if elapsed else 0,
        "latency_ms": {
            "p50": round(percentile(latencies, 0.50), 4),
            "p95": round(percentile(latencies, 0.95), 4),
            "p99": round(percentile(latencies, 0.99), 4),
            "mean": round(statistics.mean(latencies), 4) if latencies else 0,
        },
        "invariants_verified": verified,
        "failures": failures,
        "note": "Synthetic local in-process benchmark; not an API/network or production-capacity result.",
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--total", type=int, default=10000)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", default="benchmarks/latest_results.json")
    args = parser.parse_args()
    if args.total < 1 or args.workers < 1:
        parser.error("--total and --workers must both be >= 1")

    result = run(args.total, args.workers)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

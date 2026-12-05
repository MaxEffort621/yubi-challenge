"""Run Aegis validation and save every generated result under results/."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def run_step(title: str, command: list[str], output_file: str | None = None) -> str:
    print("\n" + "=" * 76, flush=True)
    print(title, flush=True)
    print("$ " + " ".join(command), flush=True)
    print("=" * 76, flush=True)

    completed = subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    output = completed.stdout or ""
    print(output, end="" if output.endswith("\n") or not output else "\n", flush=True)

    if output_file:
        destination = RESULTS / output_file
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(output, encoding="utf-8")

    if completed.returncode:
        raise subprocess.CalledProcessError(completed.returncode, command, output=output)
    return output


def run_benchmark(py: str, total: int, filename: str) -> str:
    destination = RESULTS / filename
    command = [
        py, "-m", "benchmarks.run_benchmark",
        "--total", str(total), "--workers", "8",
        "--output", str(destination.relative_to(ROOT)),
    ]
    output = run_step(f"SYNTHETIC CONCURRENCY BENCHMARK ({total:,})", command,
                      f"benchmark_{total // 1000}k.txt")
    # The benchmark module writes the machine-readable JSON directly to destination.
    if not destination.exists():
        raise RuntimeError(f"Benchmark did not create expected output: {destination}")
    return output


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    started_at = datetime.now(timezone.utc).isoformat()
    completed_stages: list[str] = []
    failed_stage = None
    py = sys.executable

    try:
        run_step(
            "1/6 — AUTOMATED TEST SUITE",
            [py, "-m", "unittest", "discover", "-s", "tests", "-v"],
            "test_results.txt",
        )
        completed_stages.append("Automated unit test suite")

        run_step(
            "2/7 — ADVERSARIAL ROBUSTNESS EVALUATION",
            [py, "scripts/run_adversarial.py"],
            "adversarial_robustness.json",
        )
        completed_stages.append("Deterministic adversarial robustness evaluation")

        run_step(
            "3/7 — SAFE CONVERSATION HUMAN-READABLE REPORT",
            [py, "-m", "src.main", "data/sample_safe_conversation.json"],
            "safe_evaluation.txt",
        )
        run_step(
            "3b/7 — SAFE CONVERSATION STRUCTURED JSON",
            [py, "-m", "src.main", "data/sample_safe_conversation.json", "--json"],
            "safe_evaluation.json",
        )
        completed_stages.append("Safe conversation evaluation (text and JSON)")

        run_step(
            "4/7 — FLAGGED CONVERSATION HUMAN-READABLE REPORT",
            [py, "-m", "src.main", "data/sample_flagged_conversation.json"],
            "flagged_evaluation.txt",
        )
        run_step(
            "4b/7 — FLAGGED CONVERSATION STRUCTURED JSON",
            [py, "-m", "src.main", "data/sample_flagged_conversation.json", "--json"],
            "flagged_evaluation.json",
        )
        completed_stages.append("Flagged conversation evaluation (text and JSON)")

        run_benchmark(py, 10000, "benchmark_10k.json")
        completed_stages.append("10K synthetic in-process benchmark")
        run_benchmark(py, 100000, "benchmark_100k.json")
        completed_stages.append("100K synthetic in-process benchmark")

        run_step(
            "7/7 — DOCKER, DASHBOARD, API AND END-TO-END CHECKS",
            [py, "scripts/run_e2e.py"],
            "docker_e2e.txt",
        )
        completed_stages.append("Docker/API/dashboard end-to-end smoke test")

    except (subprocess.CalledProcessError, RuntimeError) as exc:
        failed_stage = str(exc)
        print(f"\nAEGIS FULL VALIDATION FAILED: {failed_stage}", file=sys.stderr)

    elapsed = time.perf_counter() - started
    passed = failed_stage is None
    summary = [
        "AEGIS FULL VALIDATION " + ("PASSED" if passed else "FAILED"),
        f"Started (UTC): {started_at}",
        f"Finished (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"Elapsed seconds: {elapsed:.2f}",
        "",
        "Completed stages:",
        *[f"- {stage}" for stage in completed_stages],
    ]
    if failed_stage:
        summary += ["", f"Failure: {failed_stage}"]
    else:
        summary += [
            "",
            "Docker API/dashboard URL: http://127.0.0.1:8000",
            "Stop the service with: docker compose down",
        ]

    summary_text = "\n".join(summary) + "\n"
    (RESULTS / "execution_summary.txt").write_text(summary_text, encoding="utf-8")
    print("\n" + summary_text, flush=True)
    print(f"Saved execution artifacts in: {RESULTS}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

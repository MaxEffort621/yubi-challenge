# Aegis performance benchmark

Run from the repository root with the project venv active:

```powershell
python -m benchmarks.run_benchmark --total 10000 --workers 8
```

For a larger synthetic workload:

```powershell
python -m benchmarks.run_benchmark --total 100000 --workers 8
```

Optional output path:

```powershell
python -m benchmarks.run_benchmark --total 10000 --workers 8 --output benchmarks/my_results.json
```

The harness measures the in-process pipeline (ingestion, deterministic policy checks,
context checks, invariant verification) using a Python thread pool. It reports wall-clock
throughput and per-conversation p50/p95/p99/mean latency.

It does not include HTTP/network overhead, persistent audit writes, audio transcription,
or distributed deployment. Python threads may not improve CPU-bound throughput because
of the GIL. Run on the target laptop and record the actual output, Python version,
OS, worker count, and workload size in the submission.

## HTTP API concurrency benchmark

Start the API (or Docker Compose service) first, then run:

```bash
python benchmarks/run_api_load_test.py --requests 500 --concurrency 10
```

Try additional concurrency levels separately, for example `--concurrency 1`, `5`, `10`, and `25`. Results are saved to `results/api_load_test.json`. This measures client-observed HTTP latency and throughput against one running instance; it is not equivalent to the in-process benchmark and does not establish production capacity. Use the same machine, transcript, request count, and concurrency settings when comparing builds.

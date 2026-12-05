# Day 4 Work Log

## Deliverables
- Concurrent synthetic workload benchmark using ThreadPoolExecutor.
- Throughput and latency reporting (p50, p95, p99, mean).
- 10,000-conversation default workload and configurable 100,000 workload.
- Thread-safety tests for duplicate and distinct audit evaluation IDs.
- Benchmark limitations documented.

## Important interpretation
The benchmark is in-process and synthetic. It does not prove production capacity or include HTTP/network overhead, persistent audit writes, transcription, or distributed deployment. Python threads can be limited for CPU-bound work by the GIL. Record measurements from the actual target machine.

## Commands
```powershell
python -m unittest discover -s tests -v
python -m benchmarks.run_benchmark --total 10000 --workers 8
python -m benchmarks.run_benchmark --total 100000 --workers 8
```

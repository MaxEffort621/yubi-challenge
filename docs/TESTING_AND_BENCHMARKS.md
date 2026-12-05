# Testing and Benchmarking

## Automated tests

Run:
```powershell
python -m unittest discover -s tests -v
```

The suite covers:
- transcript validation and normalization
- deterministic policy checks
- contextual checks
- invariant verification
- audit idempotency and thread safety
- API pipeline integration
- end-to-end safe and flagged scenarios

## Synthetic performance benchmark

10,000:
```powershell
python -m benchmarks.run_benchmark --total 10000 --workers 8
```

100,000:
```powershell
python -m benchmarks.run_benchmark --total 100000 --workers 8
```

The recorded local results supplied during development were:

| Metric | 10K | 100K |
|---|---:|---:|
| Wall time (s) | 0.496 | 5.29 |
| Throughput (/s) | 20,160.12 | 18,903.73 |
| p50 (ms) | 0.0339 | 0.0342 |
| p95 (ms) | 0.0572 | 0.0629 |
| p99 (ms) | 0.1423 | 0.1497 |
| Failures | 0 | 0 |
| Invariants verified | 10,000 | 100,000 |

These are local synthetic in-process measurements, not API/network or production-capacity measurements. Re-run on the final submission machine and retain the generated JSON result.


## Adversarial phrase regression coverage

`tests/test_adversarial_generalization.py` checks paraphrased credential/OTP
requests, capitalization and punctuation variation, benign keyword mentions,
and contextual credential/refund cases. This is a bounded held-out phrase set.
It does not establish recall/precision on real call data or robustness against
arbitrary paraphrases and live opposing agents.


## Unified validation command

Run `python scripts/run_all.py` from the repository root to execute the unit
suite, print safe and flagged CLI reports, run the 10K and 100K synthetic
in-process benchmarks, and finish with the Docker/dashboard/API end-to-end
smoke tests. The script stops and returns a non-zero exit code if any stage
fails. Benchmark results are written to `benchmarks/latest_results.json`.

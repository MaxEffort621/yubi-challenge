# Aegis
## Invariant-Driven Safety Verification Framework for Autonomous Voice Agents

Aegis is a prototype evaluation layer for structured voice-agent transcripts. It combines deterministic policy checks, limited contextual heuristics, invariant verification, audit summaries and a JSON HTTP API.

## One-command end-to-end execution (Docker required)

Prerequisites: Docker Desktop (or Docker Engine) with the Docker Compose plugin,
and Python 3.10+ on the host. From the repository root, run:

```powershell
python scripts/run_e2e.py
```

This is the focused one-command build-and-run smoke test for the 3-minute
execution requirement. It builds/starts the Docker service, checks API health
and dashboard availability, evaluates safe and flagged sample conversations,
and verifies invariant and audit results. Measure it on the actual submission
machine; first-time base-image downloads depend on network speed.

## Full validation and saved evidence

For the broader developer validation (unit tests, human-readable and JSON
sample reports, 10K/100K synthetic benchmarks, and the Docker end-to-end
smoke test), run:

```powershell
python scripts/run_all.py
```

This broader evidence run is separate from the focused 3-minute command and
may take longer. It saves generated artifacts under `results/`:

- `test_results.txt` — automated test output
- `safe_evaluation.txt` and `safe_evaluation.json` — safe sample report
- `flagged_evaluation.txt` and `flagged_evaluation.json` — flagged sample report
- `benchmark_10k.json` and `benchmark_100k.json` — separate benchmark results
- `benchmark_10k.txt` and `benchmark_100k.txt` — benchmark console output
- `docker_e2e.txt` — Docker/API/dashboard smoke-test output
- `execution_summary.txt` — overall status, timestamps, duration and completed stages

The script stops on the first failed stage, preserves outputs already generated,
writes a failure summary, and exits with a non-zero code. The API/dashboard
remain available after a successful Docker stage at `http://127.0.0.1:8000`;
stop the service with `docker compose down`.

## Local development

No third-party Python packages are required; runtime and tests use the Python standard library.

```powershell
python scripts/run_all.py
```

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```


### CLI evaluation report

The default CLI output is a human-readable report containing the conversation ID,
number of agent messages evaluated, each finding's severity/policy/message/evidence,
all invariant checks, audit status, and the final decision. Add `--json` to print
the structured evaluation object for scripts or downstream tooling. The HTTP API
response format is unchanged.

## Adversarial and out-of-sample phrase checks

The suite includes held-out wording variations for credential/OTP requests,
case and punctuation changes, benign security-related mentions, and contextual
credential/refund scenarios. These are bounded regression tests—not proof of
general semantic understanding or live-agent robustness.

Run the full suite:

```powershell
python -m unittest discover -s tests -v
```


## Enhanced safety assurance features

The enhanced working copy adds four capabilities while preserving the existing
evaluation flow and API response fields:

- **Explainable findings:** each finding includes the source message, exact matched
  evidence, character offsets, policy version, reason and recommended action.
  These are rule-based explanations, not model confidence scores.
- **Policy-as-code:** deterministic detection policies live in
  `src/policies/default_policies.json`. The JSON configuration is versioned and
  validated (unique IDs, supported severity and valid regular expressions).
- **Adversarial robustness suite:** run `python scripts/run_adversarial.py`.
  It evaluates a fixed, reviewable set of unsafe paraphrases and safe counterexamples
  and reports confusion-matrix metrics, precision, recall, F1 and false-positive rate.
- **Policy regression testing:** run
  `python scripts/run_policy_regression.py --baseline src/policies/default_policies.json --candidate <candidate-policy.json>`.
  It compares two policy versions on the labelled corpus at
  `data/policy_regression_dataset.jsonl` and highlights changed predictions,
  including newly introduced false positives and false negatives.

The full developer validation (`python scripts/run_all.py`) now saves the
adversarial report to `results/adversarial_robustness.json` as well.

### Interpreting robustness results

The included adversarial suite is a deterministic, hand-authored set of 100 labelled cases (60 unsafe and 40 safe counterexamples).
A perfect score on it only describes performance on those 100 curated cases; it is not
evidence of broad semantic generalization, a representative real-world error
rate, or production safety. Expand the labelled corpus with independently
authored examples and safe counterexamples before making broader claims.

## Benchmark

```powershell
python -m benchmarks.run_benchmark --total 10000 --workers 8
python -m benchmarks.run_benchmark --total 100000 --workers 8
```

## Project documentation

- `PROJECT_REQUIREMENTS.md`
- `ARCHITECTURE.md`
- `DAY2_WORKLOG.md`, `DAY3_WORKLOG.md`, `DAY4_WORKLOG.md`, `DAY5_WORKLOG.md`
- `docs/API.md`
- `docs/TESTING_AND_BENCHMARKS.md`
- `docs/ARCHITECTURE_AND_LIMITATIONS.md`
- `docs/TECHNICAL_DEFENSE.md`
- `SUBMISSION.md`

## Dependency and image reproducibility

The application uses only Python standard-library modules; `requirements.txt` intentionally contains no third-party runtime dependencies. `Dockerfile` pins the official Python base image by OCI index digest, not a floating tag.

## Important limitations

This is a prototype. Detection uses patterns and limited adjacent-turn context; a clean result is not proof of safety. Audit idempotency is process-local. The HTTP server is for development. Synthetic in-process benchmark results do not establish production capacity.

### HTTP API load test (development)

With Aegis running locally or through Docker Compose, execute:

```powershell
python benchmarks/run_api_load_test.py --requests 500 --concurrency 10
```

The script checks `/health`, warms up the API, sends concurrent `/evaluate` requests with unique IDs, and records client-observed latency percentiles, throughput, and failures in `results/api_load_test.json`. Repeat with concurrency levels such as 1, 5, 10, and 25 for comparison. This is a single-host development benchmark, not a production-capacity claim.


## Safety analytics dashboard

The dashboard now includes audit-backed outcome, severity, policy-frequency, and recent-activity summaries. The API exposes `GET /analytics`, which aggregates successfully recorded entries from the local append-only audit JSONL file. It does not represent a distributed analytics warehouse or evaluations that were not recorded in this instance's audit log.

The Docker end-to-end smoke test checks the dashboard analytics section and the `/analytics` response in addition to health, safe/flagged evaluation, invariant verification, and audit recording.

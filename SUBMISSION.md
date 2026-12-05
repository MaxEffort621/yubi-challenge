# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Gaurav Singh  
**Institution & Roll Identifier:** VIT Chennai | 23BCE1299  
**GitHub Repository Link:** https://github.com/MaxEffort621/yubi-challenge  
**Target Commit Hash:** [FILL AFTER FINAL COMMIT — do not reuse the earlier submission SHA]

## 1. Problem Definition
AI voice agents may violate safety policies by requesting passwords/OTPs or making unapproved refund commitments. Aegis independently evaluates structured conversation transcripts, identifies configured risks, assigns severity and checks result invariants. It is a prototype, not a guarantee of detecting every unsafe response.

## 2. Solution Approach with Use Case
**User flow:** (1) A caller or connected system submits an ordered JSON transcript. (2) Aegis validates and normalizes it. (3) Deterministic rules inspect agent messages; contextual heuristics also inspect the immediately preceding customer turn. (4) Findings are combined and highest severity calculated. (5) The invariant verifier checks result consistency. (6) A JSONL audit summary is appended and the API returns findings, verification and audit status.

**Trade-off:** Pattern rules were chosen over ML for low dependencies, determinism and explainability. The trade-off is limited semantic coverage and possible false positives/negatives. Context checks add limited turn awareness, not full language understanding.

## 3. User Interface Design
A web dashboard is included alongside the CLI and JSON API (`GET /health`, `POST /evaluate`, `GET /analytics`). The CLI provides a human-readable report with findings, evidence, invariant results, audit status and final decision; `--json` preserves machine-readable output. The API response format remains JSON. The dashboard summarizes audit-backed outcomes, severity, policy frequency and recent activity. Safe, flagged and contextual sample conversations support demonstrations.

## 4. System Architecture & Technical Approach
A conversation is an ordered message sequence. The policy engine produces findings F; overall severity is the maximum under NONE < LOW < MEDIUM < HIGH < CRITICAL, or NONE if F is empty. The verifier checks six invariants.

Python dictionaries/lists hold transcripts and findings; sets track audit IDs; JSON supports API interchange and JSONL stores audit summaries. Regular expressions implement policy/context checks. Standard-library primitives include `ThreadingHTTPServer`, `ThreadPoolExecutor` and `threading.Lock`. No ML framework or third-party runtime dependency is used.

## 5. Invariants, Concurrency & Edge Conditions
The verifier checks conversation identity, agent-message count, findings structure, findings/status consistency, highest-severity consistency and critical-severity protection. Tests cover empty transcripts, duplicate message IDs, input immutability, customer-message exclusion, password/OTP/refund rules, safe messages, contextual detection, 100 labelled adversarial cases, policy regression, explainability evidence, analytics aggregation, duplicate IDs, concurrent audit writes and safe/flagged end-to-end results.

Audit writes use a process-local lock and duplicate-ID set. This does not guarantee cross-process or distributed exactly-once writes. A separate concurrent HTTP load-test script measures client-observed latency percentiles, throughput and failures against the running API. These single-host measurements are development evidence, not production-capacity guarantees. No hard latency bound is guaranteed.

## 6. Empirical Benchmarks & Performance Metrics
Synthetic in-process benchmark, 8 workers. Each generated conversation has two messages and cycles through four deterministic safe/flagged scenarios.

| Metric | 10,000 conversations | 100,000 conversations |
|---|---:|---:|
| Wall time | 0.496 s | 5.29 s |
| Throughput | 20,160.12/s | 18,903.73/s |
| p50 latency | 0.0339 ms | 0.0342 ms |
| p95 latency | 0.0572 ms | 0.0629 ms |
| p99 latency | 0.1423 ms | 0.1497 ms |
| Verified | 10,000 | 100,000 |
| Failures | 0 | 0 |

Recorded environment evidence: Windows PowerShell 5.1; Docker image pinned to the official Python 3.12 slim Bookworm OCI index digest (`sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64`); 8 benchmark workers. Exact host CPU, RAM, local Python version and background-load conditions were not recorded. Workloads are synthetic, not a labelled real-world dataset. These are in-process measurements, not API/network or production-capacity results.

## 7. Trade-Off Analysis & Scalability Limits
The design favors explainability and low dependencies over semantic coverage and distributed resilience. At 10× workload, measured throughput fell about 6.2%; p99 rose from 0.1423 to 0.1497 ms. No function-level profiling was done, so no bottleneck is confirmed. Potential limits are GIL/thread overhead, task scheduling, queued-task memory and process-local audit state. Remediation: bounded queues, profiling, API load tests, shared transactional audit/idempotency storage and scalable workers. No production-capacity claim is made.

## 8. AI Assistance Audit Log (Mandatory)
**AI assistance:** ChatGPT (OpenAI) was used for planning, code drafting, debugging guidance, test ideas and documentation. Exact model/version identifiers were not consistently recorded. **Development utilities:** VS Code, Python, PowerShell, Docker Desktop, Git and GitHub.

**Flawed AI-generated logic diagnosed and fixed:** An early audit-logger draft wrote literal backslash-n characters (`\\n`) instead of a physical newline between JSONL records. PowerShell `ConvertFrom-Json` failed because multiple records were concatenated on one line. The issue was diagnosed by inspecting the file and corrected to write an actual newline; the audit file was regenerated and parsed line by line. The Docker configuration also needed the server to bind to `0.0.0.0` inside the container rather than loopback, so the published host port could reach it. The fixes were verified with Docker health and POST `/evaluate` tests.

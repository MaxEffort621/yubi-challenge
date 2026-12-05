# Day 2 Work Log

## Deliverables
1. Four deterministic starter policy rules.
2. Findings include policy ID, severity, message ID, evidence and explanation.
3. Independent invariant verifier for identity preservation, complete agent-message evaluation, findings structure, status consistency and severity consistency.
4. CLI pipeline: ingestion -> policy evaluation -> invariant verification.
5. Safe and flagged sample transcripts.
6. Policy and invariant tests.

## Design choices
- Only agent messages are evaluated by the initial policy rules.
- The policy engine is deterministic and does not require an LLM.
- Verification is separate from detection so the safety checks can be tested independently.

## Known limitations
Regex-based checks do not understand nuanced context. Payment-card-like number detection is heuristic. Persistent audit storage, API, dashboard, concurrency and load testing are not implemented in this milestone. No production-readiness or 100,000-call capacity claim is made.

## Verification
Run `python -m unittest discover -s tests -v` and record the actual local output.

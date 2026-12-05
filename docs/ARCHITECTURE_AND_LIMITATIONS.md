# Architecture and Limitations

## End-to-end flow

1. Ingestion validates and normalizes a structured transcript.
2. Policy engine evaluates agent messages against deterministic rules.
3. Context engine examines an agent response against the immediately preceding customer turn.
4. Findings are combined and the highest severity is derived.
5. Invariant verifier checks identity, evaluated-message count, findings/status consistency, and severity consistency.
6. Audit logger appends a JSONL summary without storing raw transcript text.
7. API returns evaluation and verification results.

## Current invariants

- Conversation identity is preserved.
- Every agent message is counted as evaluated.
- Findings must be a list.
- Findings cannot be returned with a no-violation status.
- Highest severity must match the findings.
- Critical findings cannot be downgraded.

## Limitations

- Rules are pattern-based and can miss paraphrases or produce false positives.
- Context engine considers only the immediately preceding customer message.
- A no-violation result means no implemented rule matched; it is not a safety guarantee.
- Audit duplicate protection is process-local; it is not distributed exactly-once processing.
- The included HTTP server is a development prototype, not production hardened.
- The benchmark is in-process and synthetic; it excludes network, API, persistent storage, audio transcription, and distributed deployment.
- No real customer data or production voice-agent integration is included.


## Enhanced assurance modules (development copy)

The evaluation orchestration is shared by the CLI and HTTP API through
`src/evaluation/service.py`. Each finding receives a source-grounded explanation
with the normalized source message, matched substring, offsets, policy version,
reason and recommended action.

Detection policies are configured in `src/policies/default_policies.json`.
The policy loader validates identifiers, severity values and regular-expression
syntax before evaluation. Contextual rules remain explicit Python heuristics in
`src/detection/context_engine.py`; they are not yet configured through the JSON
policy registry.

`src/quality/adversarial.py` runs deterministic, hand-authored paraphrase and
benign-counterexample tests. `src/quality/regression.py` evaluates a labelled
JSONL corpus against two policy files and reports metric changes and prediction
drift. Both use the same shared evaluation pipeline as normal transcript
evaluation. These quality tools are offline evaluation utilities, not live
production monitoring.

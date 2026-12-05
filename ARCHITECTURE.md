# Aegis — Initial Architecture

## Processing flow

```text
Structured transcript JSON
          |
          v
   Ingestion / Validation
          |
          v
   Normalized conversation
          |
          v
   [Future] Policy detection
          |
          v
   [Future] Invariant verification
          |
          v
   [Future] Risk classification
          |
          v
   [Future] Audit storage and reporting
```

## Day 1 component boundary

`src/ingestion/processor.py` owns input validation and normalization only.

It must not:
- infer policy violations
- assign risk scores
- call external AI services
- mutate source JSON objects

## Planned modules

- `ingestion`: parse, validate, normalize transcripts
- `detection`: deterministic policy checks and contextual checks
- `verification`: enforce non-negotiable invariants
- `risk`: combine findings into review severity
- `audit`: persist traceable evaluation records
- `api`: expose evaluation endpoints
- `dashboard`: display results and metrics

## Initial design decisions

- Start with structured transcripts, not raw audio, to focus effort on the assignment's safety-verification problem.
- Keep ingestion independent from detection so it can be tested in isolation.
- Use deterministic validation before introducing probabilistic AI components.
- Begin with a local prototype; add infrastructure only when measurements justify it.

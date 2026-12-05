# Aegis — Project Requirements (Initial)

## Objective
Build an independent framework to evaluate structured voice-agent conversation transcripts for policy violations and safety-invariant failures.

## MVP scope
1. Accept structured conversation transcripts in JSON.
2. Validate required conversation and message fields.
3. Normalize message text and speaker labels.
4. Reject malformed input with actionable errors.
5. Preserve conversation and message identifiers for traceability.
6. Provide automated tests for valid and invalid inputs.

## Out of scope for Day 1
- Audio capture and speech-to-text
- LLM-based evaluation
- Policy violation classification
- Dashboard
- Distributed deployment

## Initial non-functional requirements
- Deterministic ingestion for identical input.
- No silent acceptance of malformed records.
- Stable identifiers retained through processing.
- Clear errors for invalid input.
- No sensitive real customer data in development fixtures.

## Later measurable targets
Performance targets will be set after baseline measurements. The assignment mentions 100,000 daily calls; the project will simulate this workload and report measured throughput and latency rather than claim unmeasured capacity.

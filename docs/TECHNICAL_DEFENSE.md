# Aegis — Technical Defense Preparation

## 1. What problem does Aegis solve?
Aegis is an independent evaluation layer for structured AI voice-agent transcripts. It identifies potential policy violations and checks that evaluation results satisfy defined safety invariants.

## 2. Why not build another chatbot?
The goal is not to generate conversations. The goal is to evaluate the behaviour of an existing agent independently.

## 3. Why start with structured transcripts?
It isolates the safety-evaluation problem from speech recognition errors and reduces implementation scope. Audio transcription can be integrated later.

## 4. Why combine deterministic and contextual checks?
Deterministic rules are transparent and reproducible. Contextual heuristics add limited turn-to-turn context where isolated keyword matching is insufficient.

## 5. What is an invariant?
A property that must remain true for every valid evaluation, such as preserving conversation identity or never reporting findings as safe.

## 6. How do you prevent critical findings from being downgraded?
The result severity is derived from the findings using an explicit severity ordering, and the invariant verifier checks consistency.

## 7. Does NO_VIOLATION_DETECTED mean the conversation is safe?
No. It means none of the currently implemented rules matched. The system can miss paraphrases and subtle contextual violations.

## 8. How is auditability handled?
A JSONL audit summary stores identifiers, policy version, findings, status, severity and invariant verification. Raw transcript text is not stored by the audit logger.

## 9. Is audit logging exactly-once across multiple servers?
No. Duplicate protection is process-local and uses a thread lock. A distributed deployment would require transactional storage and a shared idempotency mechanism.

## 10. What does the 100,000 benchmark prove?
It demonstrates that the local synthetic in-process pipeline completed 100,000 generated conversations with zero reported task failures and 100,000 invariant verifications. It does not prove production API capacity.

## 11. Why is the API built with the Python standard library?
To keep the prototype dependency-light and reproducible. A production system would use a hardened application server and additional operational controls.

## 12. What are the main limitations?
Pattern-based detection, limited context window, no speech-to-text integration, process-local audit idempotency, development HTTP server, and in-process benchmark scope.

## 13. What would you improve next?
Use a larger labelled evaluation dataset, measure precision/recall and false-positive rates, strengthen contextual detection, move audit records to transactional storage, and run API-level load tests.

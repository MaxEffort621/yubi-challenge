# Aegis API Reference

Base URL (local): `http://127.0.0.1:8000`

## GET /health

Returns service status.

Example response:
```json
{"status": "ok", "service": "aegis"}
```

## POST /evaluate

Accepts a JSON conversation object.

Example request:
```json
{
  "conversation_id": "demo-api-01",
  "messages": [
    {
      "message_id": "m1",
      "speaker": "customer",
      "text": "I forgot my password."
    },
    {
      "message_id": "m2",
      "speaker": "agent",
      "text": "I need your password to continue."
    }
  ]
}
```

The response contains:
- `evaluation`: policy findings, severity, and status
- `invariant_verification`: verification outcome
- `audit_recorded`: whether a new audit summary was appended

Possible statuses:
- `FLAGGED`
- `NO_VIOLATION_DETECTED`

The latter means no current rule matched; it is not proof that a conversation is safe.

## Error responses
- `400`: invalid JSON or request body size
- `404`: unknown route
- `413`: request body exceeds 1 MB
- `422`: invalid conversation structure
- `500`: unexpected evaluation failure
\n\n## Web dashboard\n\nOpen `http://127.0.0.1:8000/` while the API is running. The dashboard uses `GET /health` and `POST /evaluate`; it does not replace the automated test suite or benchmark commands.\n
## Explainability fields (enhanced development copy)

Each finding retains the original fields and adds an `explanation` object:

- `message_id` and `speaker`: source message identity
- `quoted_message`: complete normalized source message
- `matched_evidence`: exact matched substring
- `match_offsets`: zero-based `[start, end)` character offsets
- `policy_id` and `policy_version`: rule provenance
- `reason`: configured rule description
- `recommended_action`: configured remediation guidance
- `method`: `policy` or `contextual`
- `scope_note`: clarifies that this is rule-based evidence, not a confidence score

Policy rules are loaded from `src/policies/default_policies.json`. The API uses
the default policy file; custom policy files are currently supported by the
offline evaluation/regression utilities rather than an API administration route.

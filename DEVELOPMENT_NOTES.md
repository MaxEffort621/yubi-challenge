# Enhanced Aegis development copy

This is a separate development copy based on the uploaded `yubi-challenge.zip`.
It is not the frozen GitHub submission and contains no Git remote configuration.
Do not replace the submitted repository unless you explicitly approve the enhanced
copy after reviewing the test evidence and running Docker E2E on your machine.

## Added
- Shared evaluation orchestration and evidence-rich explanations.
- Versioned JSON policy configuration.
- Deterministic adversarial robustness report.
- Labelled-corpus policy regression comparison.
- Expanded automated tests and dashboard finding details.

## Validate
```powershell
python -m unittest discover -s tests -v
python scripts/run_adversarial.py
python scripts/run_policy_regression.py --baseline src/policies/default_policies.json --candidate <candidate-policy.json>
python scripts/run_all.py
```

Docker is required for the full `run_all.py` Docker E2E stage and for the focused
`python scripts/run_e2e.py` workflow.

## Robustness suite expansion

Expanded the deterministic adversarial suite from 20 to 100 labelled examples (60 unsafe,
40 safe), added per-class metrics and an explicit test for dataset size/class balance.
The suite remains hand-authored and bounded; its perfect score is not evidence of
production-distribution performance or general semantic understanding.

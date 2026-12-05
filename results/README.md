# Generated execution evidence

Run `python scripts/run_all.py` from the repository root to populate this
folder. The script writes test output, safe/flagged CLI reports in text and
JSON, separate 10K and 100K benchmark results, Docker end-to-end output, and
an execution summary here.

These are generated run artifacts. Re-run the script to refresh them.
The focused Docker smoke-test command for the 3-minute execution requirement
is `python scripts/run_e2e.py`.

- `adversarial_robustness.json` — fixed 20-case deterministic phrase and safe-counterexample report; curated test set only.
- `policy_regression_demo.json` — demonstration that removing an OTP policy is detected as a new false negative on the six-case labelled corpus.

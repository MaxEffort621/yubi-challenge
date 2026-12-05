"""Compare two policy configurations on the same labelled JSONL corpus."""
import json
from pathlib import Path
from src.evaluation.service import evaluate_payload
from src.quality.metrics import classification_metrics


def load_jsonl(path):
    rows = []
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL at line {line_number}: {exc}") from exc
        if not isinstance(row.get("expected_violation"), bool) or not isinstance(row.get("conversation"), dict):
            raise ValueError(f"line {line_number} requires boolean expected_violation and conversation object")
        rows.append(row)
    if not rows:
        raise ValueError("regression dataset is empty")
    return rows


def evaluate_dataset(dataset_path, policy_path):
    evaluated = []
    for index, item in enumerate(load_jsonl(dataset_path)):
        result = evaluate_payload(item["conversation"], policy_path=policy_path)["evaluation"]
        evaluated.append({
            "case_id": item.get("case_id", str(index)),
            "expected": item["expected_violation"],
            "predicted": result["status"] == "FLAGGED",
            "finding_ids": [f["policy_id"] for f in result["findings"]],
        })
    return evaluated


def compare_policy_versions(dataset_path, baseline_policy, candidate_policy):
    baseline = evaluate_dataset(dataset_path, baseline_policy)
    candidate = evaluate_dataset(dataset_path, candidate_policy)
    baseline_by_id = {r["case_id"]: r for r in baseline}
    candidate_by_id = {r["case_id"]: r for r in candidate}
    if baseline_by_id.keys() != candidate_by_id.keys():
        raise ValueError("baseline and candidate evaluations must cover identical case IDs")
    drift = []
    for case_id in baseline_by_id:
        before, after = baseline_by_id[case_id], candidate_by_id[case_id]
        if before["predicted"] != after["predicted"]:
            drift.append({
                "case_id": case_id, "expected": before["expected"],
                "before": before["predicted"], "after": after["predicted"],
                "change": "new_false_negative" if before["expected"] and not after["predicted"]
                          else "new_false_positive" if not before["expected"] and after["predicted"]
                          else "prediction_changed",
            })
    return {
        "baseline_policy": str(baseline_policy),
        "candidate_policy": str(candidate_policy),
        "baseline_metrics": classification_metrics([
            {"expected": r["expected"], "predicted": r["predicted"]} for r in baseline]),
        "candidate_metrics": classification_metrics([
            {"expected": r["expected"], "predicted": r["predicted"]} for r in candidate]),
        "prediction_drift": drift,
        "regression_detected": any(d["change"] in {"new_false_negative", "new_false_positive"} for d in drift),
        "cases_compared": len(baseline),
        "note": "A regression flag means at least one labelled case changed from correct to incorrect; review all drift before approving a policy.",
    }

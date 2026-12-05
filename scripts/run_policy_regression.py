"""Compare policy versions on a labelled JSONL corpus."""
import argparse
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.quality.regression import compare_policy_versions

parser = argparse.ArgumentParser()
parser.add_argument("--dataset", default="data/policy_regression_dataset.jsonl")
parser.add_argument("--baseline", required=True, help="Baseline policy JSON")
parser.add_argument("--candidate", required=True, help="Candidate policy JSON")
args = parser.parse_args()
print(json.dumps(compare_policy_versions(args.dataset, args.baseline, args.candidate), indent=2))

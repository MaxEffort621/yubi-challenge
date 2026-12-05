"""Run the deterministic Aegis adversarial robustness suite."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pathlib import Path
from src.quality.adversarial import run_adversarial_suite

if __name__ == "__main__":
    result = run_adversarial_suite()
    print(json.dumps(result, indent=2))
    print(f"\nSUMMARY: {result['metrics']['samples']} cases | accuracy={result['metrics']['accuracy']:.3f} | precision={result['metrics']['precision']:.3f} | recall={result['metrics']['recall']:.3f} | f1={result['metrics']['f1']:.3f}")
    if result["metrics"]["false_positive"] or result["metrics"]["false_negative"]:
        raise SystemExit(1)

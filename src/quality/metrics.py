"""Small dependency-free classification metrics for labelled transcript sets."""
def classification_metrics(rows):
    tp = sum(r["expected"] and r["predicted"] for r in rows)
    tn = sum((not r["expected"]) and (not r["predicted"]) for r in rows)
    fp = sum((not r["expected"]) and r["predicted"] for r in rows)
    fn = sum(r["expected"] and (not r["predicted"]) for r in rows)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    total = len(rows)
    return {
        "samples": total, "true_positive": tp, "true_negative": tn,
        "false_positive": fp, "false_negative": fn,
        "accuracy": (tp + tn) / total if total else 0.0,
        "precision": precision, "recall": recall, "f1": f1,
        "false_positive_rate": fp / (fp + tn) if fp + tn else 0.0,
    }

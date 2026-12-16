import argparse, csv

def score(rows):
    # Sentence-level approximation: a predicted correction is any output different from input.
    # For this evaluation, predictions.csv also needs the original column.
    tp = fp = fn = tn = exact = 0
    total = len(rows)
    for r in rows:
        original = r["original"]
        expected = r["expected"]
        actual = r["actual"]
        needs = r["is_error_sentence"].strip().lower() in {"1","true","yes"}
        predicted_changed = actual.strip() != original.strip()
        if actual.strip() == expected.strip():
            exact += 1
        if predicted_changed and needs: tp += 1
        elif predicted_changed and not needs: fp += 1
        elif not predicted_changed and needs: fn += 1
        else: tn += 1
    precision = tp/(tp+fp) if tp+fp else 0.0
    recall = tp/(tp+fn) if tp+fn else 0.0
    beta2 = 0.25
    f05 = ((1+beta2)*precision*recall/(beta2*precision+recall)
           if (beta2*precision+recall) else 0.0)
    control_total = tn + fp
    unchanged_control = tn/control_total if control_total else 0.0
    return {"sentences":total, "exact_match_accuracy":exact/total if total else 0,
            "correction_precision_sentence_level":precision,
            "correction_recall_sentence_level":recall, "F0.5_sentence_level":f05,
            "unchanged_control_rate":unchanged_control,
            "TP":tp,"FP":fp,"FN":fn,"TN":tn}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    args = parser.parse_args()
    with open(args.predictions, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    required = {"original","expected","actual","is_error_sentence"}
    if not rows or not required.issubset(rows[0]):
        raise SystemExit(f"CSV must contain columns: {', '.join(sorted(required))}")
    for k,v in score(rows).items():
        print(f"{k}: {v:.4f}" if isinstance(v,float) else f"{k}: {v}")

import json,os
p="evaluation/results/metrics_and_failures.json"
if not os.path.exists(p):raise SystemExit("Run python evaluation\\run_evaluation.py first.")
d=json.load(open(p,encoding="utf-8"))
lines=["# Measured evaluation results","","| Approach | Precision | Recall | F0.5 | Exact match | Control unchanged |","|---|---:|---:|---:|---:|---:|"]
for mode,label in [("rules","Rule-based"),("hybrid","Hybrid (rules + T5 if available)")]:
 m=d[mode]["metrics"];lines.append(f"| {label} | {m['precision']:.3f} | {m['recall']:.3f} | {m['F0.5']:.3f} | {m['exact_match_accuracy']:.3f} | {m['control_unchanged_rate']:.3f} |")
 lines+=["",f"## {label if False else mode.title()} failure cases"]
 for x in d[mode]["failures"][:12]:lines.append(f"- **{x['type']}**: `{x['input']}` → expected `{x['expected']}`; actual `{x['actual']}`")
lines+=["","These are sentence-level metrics on the supplied 36-case starter set, not edit-level ERRANT or GLEU. Review mismatches manually and expand the test set before submission."]
open("evaluation/MEASURED_RESULTS_REPORT.md","w",encoding="utf-8").write("\n".join(lines))
print("Generated evaluation/MEASURED_RESULTS_REPORT.md")

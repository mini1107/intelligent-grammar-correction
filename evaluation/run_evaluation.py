"""Runs actual rule and hybrid predictions; outputs sentence-level metrics and mismatch cases."""
import os,sys,csv,json,argparse
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from correction_engine import GrammarCorrectionEngine
def score(rows):
    tp=fp=fn=tn=exact=0
    for r in rows:
        needs=r["is_error_sentence"]=="1"; changed=r["actual"].strip()!=r["input"].strip()
        exact+=r["actual"].strip()==r["expected"].strip()
        if changed and needs:tp+=1
        elif changed:fp+=1
        elif needs:fn+=1
        else:tn+=1
    p=tp/(tp+fp) if tp+fp else 0;rec=tp/(tp+fn) if tp+fn else 0
    f=.25*p+rec;f05=1.25*p*rec/f if f else 0
    return {"n":len(rows),"exact_match_accuracy":exact/len(rows),"precision":p,"recall":rec,"F0.5":f05,
            "control_unchanged_rate":tn/(tn+fp) if tn+fp else 0,"TP":tp,"FP":fp,"FN":fn,"TN":tn}
def main():
    p=argparse.ArgumentParser();p.add_argument("--input",default="evaluation/test_cases.csv");p.add_argument("--out",default="evaluation/results");a=p.parse_args()
    os.makedirs(a.out,exist_ok=True);tests=list(csv.DictReader(open(a.input,encoding="utf-8-sig",newline="")))
    engine=GrammarCorrectionEngine();summary={}
    for mode in ["rules","hybrid"]:
        rows=[]
        for t in tests:
            z=engine.correct_sentence(t["input"],mode)
            rows.append({**t,"actual":z["corrected"],"category":z["error_category"],"source":z["source"]})
        with open(os.path.join(a.out,mode+"_predictions.csv"),"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
        failures=[]
        for r in rows:
            if r["actual"].strip()!=r["expected"].strip():
                kind="unnecessary control change" if r["is_error_sentence"]=="0" and r["actual"]!=r["input"] else ("missed error" if r["actual"]==r["input"] else "incorrect correction")
                failures.append({"type":kind,"input":r["input"],"expected":r["expected"],"actual":r["actual"]})
        summary[mode]={"metrics":score(rows),"failures":failures}
        print("\n",mode.upper(),summary[mode]["metrics"])
    with open(os.path.join(a.out,"metrics_and_failures.json"),"w",encoding="utf-8") as f:json.dump(summary,f,indent=2)
    print("\nSaved outputs in",os.path.abspath(a.out))
    print("Metrics are sentence-level and must not be described as ERRANT/GLEU.")
if __name__=="__main__":main()

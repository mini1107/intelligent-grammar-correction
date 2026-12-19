"""CSV dataset preparation. Keeps grammatical features; normalizes whitespace only."""
import argparse,os,re,pandas as pd
CANDIDATES={"src":["incorrect","incorrect_sentence","input","source","original","erroneous"],
"tgt":["correct","correct_sentence","target","expected","reference","correction"]}
def pick(cols,names):
    for c in cols:
        if str(c).lower().strip() in names:return c
    for c in cols:
        if any(n in str(c).lower() for n in names):return c
    return None
def clean(x): return re.sub(r"\s+"," ",str(x)).strip()
def main():
    p=argparse.ArgumentParser();p.add_argument("csv");p.add_argument("--out",default="data/processed_gec.csv");a=p.parse_args()
    df=pd.read_csv(a.csv);src=pick(df.columns,CANDIDATES["src"]);tgt=pick(df.columns,CANDIDATES["tgt"])
    if src is None or tgt is None:raise SystemExit(f"Cannot infer columns. Actual columns: {list(df.columns)}. Edit CANDIDATES.")
    out=pd.DataFrame({"incorrect":df[src].dropna().map(clean),"correct":df[tgt].dropna().map(clean)})
    out=out[(out.incorrect!="")&(out.correct!="")]
    os.makedirs(os.path.dirname(a.out) or ".",exist_ok=True);out.to_csv(a.out,index=False)
    print("Mapped:",src,"->",tgt,"| usable pairs:",len(out),"| saved:",a.out);print(out.head().to_string(index=False))
if __name__=="__main__":main()

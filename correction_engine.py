import os,re
from difflib import SequenceMatcher
MODEL_NAME=os.getenv("GEC_MODEL","vennify/t5-base-grammar-correction")
RULES=[
("Subject-verb agreement",r"\b(she|he|it)\s+go\b",r"\1 goes"),
("Subject-verb agreement",r"\b(she|he|it)\s+have\b",r"\1 has"),
("Subject-verb agreement",r"\b(they|we)\s+was\b",r"\1 were"),
("Subject-verb agreement",r"\b(each student|each person)\s+have\b",r"\1 has"),
("Subject-verb agreement",r"\b(the results|results|students|people)\s+is\b",r"\1 are"),
("Subject-verb agreement",r"\b(my brother|she|he)\s+play\b",r"\1 plays"),
("Verb tense and aspect",r"\bi have seen him yesterday\b","I saw him yesterday"),
("Verb tense and aspect",r"\b(has|have) went\b",r"\1 gone"),
("Article and determiner errors",r"\ban university\b","a university"),
("Article and determiner errors",r"\ba apple\b","an apple"),
("Preposition errors",r"\binterested on\b","interested in"),
("Preposition errors",r"\bdepend of\b","depend on"),
("Preposition errors",r"\bgood in\b","good at"),
("Preposition errors",r"\bdiscussed about\b","discussed"),
("Pronoun agreement",r"\beveryone have\b","everyone has"),
("Singular/plural noun errors",r"\bmany student\b","many students"),
("Singular/plural noun errors",r"\bone students\b","one student"),
("Singular/plural noun errors",r"\bthree book\b","three books"),
("Incorrect word order",r"\bI only yesterday saw him\b","I saw him only yesterday")]
def norm(s): return re.sub(r"\s+"," ",s).strip()
def split_sentences(t): return [s.strip() for s in re.split(r'(?<=[.!?])\s+',t.strip()) if s.strip()]
def category_for(s):
    for c,p,r in RULES:
        if re.search(p,s,re.I): return c
    return "General grammatical error / model review"
def apply_rules(s):
    for c,p,r in RULES: s=re.sub(p,r,s,flags=re.I)
    return norm(s)
class GrammarCorrectionEngine:
    def __init__(self):
        self.tokenizer=self.model=None; self.model_loaded=False; self.model_name=MODEL_NAME
        if os.getenv("LOAD_T5","1")!="0": self._load_model()
    def _load_model(self):
        try:
            from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
            self.tokenizer=AutoTokenizer.from_pretrained(self.model_name)
            self.model=AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
            self.model.eval(); self.model_loaded=True
            print("[INFO] T5 model loaded:",self.model_name)
        except Exception as e: print("[WARN] T5 unavailable; using rules:",e)
    def model_correct(self,s):
        if not self.model_loaded: return s
        import torch
        x=self.tokenizer("grammar: "+s,return_tensors="pt",truncation=True,max_length=256)
        with torch.no_grad(): y=self.model.generate(**x,max_length=256,num_beams=4,early_stopping=True,no_repeat_ngram_size=3)
        return norm(self.tokenizer.decode(y[0],skip_special_tokens=True)) or s
    def guard(self,a,b):
        b=norm(b)
        if not b: return a,"Rejected empty model output"
        sim=SequenceMatcher(None,a.lower(),b.lower()).ratio()
        if sim<.55 or 1-sim>.45: return a,"Rejected large/low-similarity edit to reduce meaning drift"
        return b,None
    def correct_sentence(self,s,mode="hybrid"):
        original=norm(s); rule=apply_rules(original); rule_changed=rule!=original
        if mode=="rules": candidate,source=rule,"Rule-based"
        elif mode=="t5": candidate,source=self.model_correct(original),("T5" if self.model_loaded else "T5 unavailable")
        elif rule_changed: candidate,source=rule,"Rule-based high-confidence pattern"
        else: candidate,source=self.model_correct(original),("T5" if self.model_loaded else "T5 unavailable")
        rejected=None
        if mode in {"t5","hybrid"} and source=="T5" and candidate!=original: candidate,rejected=self.guard(original,candidate)
        changed=candidate!=original
        category=category_for(original) if changed else ("No change / no confident error")
        explanation=(f"Suggested by {source}; review meaning." if changed else (rejected+"; original retained." if rejected else "No confident correction; original retained."))
        return {"original":original,"detected_error":category if changed else None,"error_category":category,
                "corrected":candidate,"explanation":explanation,"changed":changed,"source":source,"guard_rejection":rejected}
    def correct_text(self,t,mode="hybrid"): return [self.correct_sentence(s,mode) for s in split_sentences(t)]

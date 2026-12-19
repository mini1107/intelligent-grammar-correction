# Grammar Error Correction – Upgraded V2

## Run (Windows 11, Python 3.13)
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. `use_reloader=False` avoids loading the NLP model twice. First T5 load may download weights. Rule-only/offline:
```powershell
$env:LOAD_T5="0"
python app.py
```

## Dataset preparation – Task 1
Download the assignment Kaggle dataset: https://www.kaggle.com/datasets/pranav082001/grammaratical-error-correction-dataset
Place CSV in `data/`, then run:
```powershell
python data_preprocessing.py data\YOUR_FILE.csv --out data\processed_gec.csv
```
The script heuristically maps source/target column names. If mapping fails, it prints actual column names; edit `CANDIDATES` in `data_preprocessing.py`. It only normalizes whitespace to preserve tense, number, articles and word order. This prepares data; it does not fine-tune T5.

## Evaluation
```powershell
python evaluation\run_evaluation.py
python generate_report.py
```
Creates predictions for rule-based and hybrid modes, sentence-level precision/recall/F0.5, exact match, unchanged-control rate, and observed mismatches in `evaluation/results/`. If T5 is unavailable, hybrid mode will use fallback behavior. Included 36 cases are a starter test set; verify and add unseen examples.

## Screenshots
Run the app and use Windows Snipping Tool (`Win+Shift+S`) to capture genuine browser screenshots. Save them in `screenshots/`. No fabricated screenshots are included.

## Limitations to disclose
Finite regex patterns are not a comprehensive grammar parser. The T5 guard uses edit distance and lexical similarity, not calibrated confidence or semantic entailment. Category labels can be approximate. T5 is used for pretrained inference only; no fine-tuning is performed. Evaluation metrics are sentence-level, not ERRANT/GLEU.

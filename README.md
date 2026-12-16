# Intelligent Grammar Error Detection and Correction

## 1. Features
- Flask REST API: `POST /correct`
- HTML/CSS/JavaScript frontend using `fetch()` and JSON
- Sentence segmentation and grammar-category labels
- Pretrained T5 inference when model weights are available
- Conservative rule-based fallback and known-correct controls
- JSON output includes original, detected error, category, correction, explanation and changed flag

## 2. Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

The first run may download the pretrained model from Hugging Face and can take time. Internet access is required for the first download. The model runs locally after it has been cached. For a quick rule-only run:
```powershell
$env:LOAD_T5="0"
python app.py
```

## 3. API example
Request:
```json
{"text":"She go to college every day. They was playing cricket."}
```
Call:
```bash
curl -X POST http://127.0.0.1:5000/correct -H "Content-Type: application/json" -d "{\"text\":\"She go to college every day. They was playing cricket.\"}"
```

## 4. Important implementation note
The T5 model is used for inference; this project does not train or fine-tune it. The category detector is a transparent set of patterns and is not a comprehensive grammatical parser. When T5 cannot load, the app falls back to a small set of high-confidence rules. Do not describe fallback mode as full Transformer performance.

## 5. Dataset
Download the dataset specified in the assignment from Kaggle:
https://www.kaggle.com/datasets/pranav082001/grammaratical-error-correction-dataset

Keep the downloaded dataset in `data/` (not committed here). Inspect its actual column names and map the incorrect/correct sentence columns before training or evaluation. The current inference app does not require the dataset at runtime.

## 6. Evaluation
Use `evaluation/test_cases.csv` as an initial 30-case test set. Run the app and record its actual outputs; do not treat expected outputs as measured predictions. Then run:
```bash
python evaluation/evaluate.py --predictions evaluation/predictions.csv
```
The predictions CSV must contain columns: `id,expected,actual,is_error_sentence`.
The script calculates exact-match accuracy, sentence-level correction precision/recall/F0.5 and the unchanged-control rate. These are simplified sentence-level metrics, not ERRANT edit-level metrics or GLEU.

## 7. Project structure
```
app.py
correction_engine.py
templates/index.html
static/style.css
static/app.js
evaluation/test_cases.csv
evaluation/evaluate.py
REPORT_TEMPLATE.md
requirements.txt
```

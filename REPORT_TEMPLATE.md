# Technical Report: Intelligent Grammar Error Detection and Correction

> Replace every bracketed instruction with your own implementation details and measured results. Do not invent evaluation scores.

## 1. Problem definition and objectives
The project detects grammatical errors in English sentences, classifies them, and generates corrections while preserving intended meaning. Objectives: [describe objectives].

## 2. Dataset description
Dataset: Kaggle Grammatical Error Correction dataset specified in the assignment.
- Download date: [date]
- Actual file format and columns: [inspect downloaded dataset]
- Number of sentence pairs used: [count]
- Train/validation/test split: [describe]
- Preprocessing: whitespace normalization and sentence segmentation. Avoid stemming/lemmatization because tense, number, articles and word order are important to correction.

## 3. System architecture
Describe the browser frontend, Flask REST API, and NLP engine. Include a labelled architecture diagram.

## 4. NLP model and preprocessing
The application uses [exact model identifier] for inference. Explain tokenization, encoder-decoder sequence generation and decoding. State clearly whether you trained/fine-tuned the model (the starter project does not).
Describe the seven target error categories and limitations of pattern-based category classification.

## 5. Flask API implementation
Endpoint: `POST /correct`.
Document input validation, sentence splitting, correction-engine invocation, JSON response and error handling. Include request/response examples.

## 6. Frontend implementation
Explain the textarea, Check Grammar and Clear buttons, fetch POST request, JSON parsing, dynamic result rendering and connection-error handling.

## 7. Sample input and output
Include screenshots and actual API output from your running application. Explain at least one incorrect sentence and one correct control sentence.

## 8. Evaluation results
Evaluate at least 30 sentences, including correct controls. Insert measured results:

| Approach | Precision | Recall | F0.5 | Exact match / GLEU | Control unchanged rate |
|---|---:|---:|---:|---:|---:|
| Rule-only fallback | [measure] | [measure] | [measure] | [measure] | [measure] |
| T5 inference | [measure] | [measure] | [measure] | [measure] | [measure] |

Explain that the included evaluation script reports simplified sentence-level metrics. For edit-level precision/recall and GLEU, use ERRANT or a validated GLEU implementation.

## 9. Failure-case analysis
Record at least three real observed cases:
1. Missed error: [input, expected, actual, reason]
2. Meaning-changing correction: [input, expected, actual, reason]
3. Unnecessary correction to a correct control: [input, actual, reason]

## 10. Limitations and future improvements
Discuss model hallucination/overcorrection, ambiguous context, category-label coverage, domain-specific language, latency and dataset limitations. Future work: fine-tune on the selected Kaggle dataset, use ERRANT-based edit evaluation, add confidence thresholds and expand human-reviewed controls.

## 11. Mandatory analytical questions
### Q1. How does Flask communicate with the NLP model?
The browser sends a JSON POST request to `/correct`. Flask validates the payload, splits it into sentences and calls the correction engine. The engine tokenizes each sentence and, when available, passes token IDs to the pretrained sequence-to-sequence model. The decoded correction and metadata are returned by Flask as JSON. The browser renders the response without reloading the page.

### Q2. What is the role of JavaScript fetch() and why JSON?
`fetch()` sends the asynchronous HTTP request and receives the response without a full page refresh. JSON is lightweight, language-independent and represents structured fields such as original sentence, category, correction and explanation.

### Q3. How does a pretrained Transformer perform correction?
A sequence-to-sequence Transformer encodes input tokens into contextual representations. Self-attention lets token representations incorporate surrounding words. The decoder generates a corrected token sequence conditioned on the encoded context. This allows context-dependent changes rather than isolated word replacement. This project uses a pretrained model for inference; it is not automatically fine-tuned by using it.

### Q4. How can the application avoid changing correct sentences?
Use correct control sentences, conservative confidence thresholds, compare candidate output with the original, and reject low-confidence or meaning-changing edits. The starter app includes a small explicit control list; this is only a demonstration and must be expanded and evaluated.

### Q5. Discuss three limitations and improvements.
1. Pattern-based categories cover only known patterns; improve with a trained error classifier or ERRANT.
2. The model may overcorrect or change meaning; improve with confidence thresholds, semantic similarity checks and human-reviewed controls.
3. Model performance depends on domain and training data; fine-tune on the selected dataset and evaluate on unseen examples.

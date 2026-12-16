from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from correction_engine import GrammarCorrectionEngine

app = Flask(__name__)
CORS(app)
engine = GrammarCorrectionEngine()

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"status": "ok", "model_loaded": engine.model_loaded})

@app.post("/correct")
def correct():
    if not request.is_json:
        return jsonify({"error": "Send Content-Type: application/json"}), 415
    payload = request.get_json(silent=True) or {}
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "The 'text' field must contain a non-empty string."}), 400
    if len(text) > 10000:
        return jsonify({"error": "Input is too long. Maximum length is 10,000 characters."}), 413
    try:
        results = engine.correct_text(text)
        return jsonify({"results": results, "model": engine.model_name,
                        "model_loaded": engine.model_loaded})
    except Exception as exc:
        app.logger.exception("Correction failed")
        return jsonify({"error": "Correction failed. Check server logs.", "detail": str(exc)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

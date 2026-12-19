from flask import Flask, request, jsonify, render_template
from correction_engine import GrammarCorrectionEngine
app=Flask(__name__)
engine=GrammarCorrectionEngine()
@app.get("/")
def home(): return render_template("index.html")
@app.get("/health")
def health(): return jsonify(status="ok", model_loaded=engine.model_loaded, model_name=engine.model_name)
@app.post("/correct")
def correct():
    if not request.is_json: return jsonify(error="Content-Type must be application/json"),415
    data=request.get_json(silent=True) or {}; text=data.get("text"); mode=data.get("mode","hybrid")
    if not isinstance(text,str) or not text.strip(): return jsonify(error="'text' must be non-empty"),400
    if len(text)>10000: return jsonify(error="Maximum input length is 10,000 characters"),413
    if mode not in {"hybrid","rules","t5"}: return jsonify(error="Invalid mode"),400
    try: return jsonify(results=engine.correct_text(text,mode),mode=mode,model_loaded=engine.model_loaded,model_name=engine.model_name)
    except Exception:
        app.logger.exception("Correction failed")
        return jsonify(error="Correction failed; see server terminal"),500
if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=True,use_reloader=False)

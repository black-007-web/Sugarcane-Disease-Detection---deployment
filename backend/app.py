# ============================================================
# app.py — Flask API for the static frontend
# ============================================================
import os
import time
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

import config
from model_loader import MODELS, CLASS_NAMES
from preprocess import allowed_file
from predict import predict_single, predict_all

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH
CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})


def _save_upload(file):
    """Shared upload-validation + save logic used by both predict routes."""
    if 'file' not in request.files:
        return None, ({"error": "No file part in the request."}, 400)

    if file.filename == '':
        return None, ({"error": "No file selected."}, 400)

    if not allowed_file(file.filename):
        return None, ({
            "error": f"Invalid file type. Allowed types: {sorted(config.ALLOWED_EXTENSIONS)}"
        }, 400)

    filename = f"{int(time.time() * 1000)}_{secure_filename(file.filename)}"
    save_path = os.path.join(config.UPLOAD_FOLDER, filename)
    file.save(save_path)
    return (save_path, filename), None


@app.route('/api/predict-all', methods=['POST'])
def api_predict_all():
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request."}), 400
    file = request.files['file']

    saved, error = _save_upload(file)
    if error:
        body, status = error
        return jsonify(body), status

    save_path, filename = saved

    try:
        result = predict_all(save_path, MODELS, CLASS_NAMES)
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    result["image_url"] = f"/api/uploads/{filename}"
    return jsonify(result), 200


@app.route('/api/predict-individual', methods=['POST'])
def api_predict_individual():
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request."}), 400
    file = request.files['file']

    model_key = request.form.get('model_key')
    if model_key not in config.MODEL_REGISTRY:
        return jsonify({
            "error": f"Invalid model_key. Must be one of: {list(config.MODEL_REGISTRY.keys())}"
        }), 400
    if model_key not in MODELS:
        return jsonify({"error": f"{config.MODEL_REGISTRY[model_key]['display_name']} is not loaded on the server."}), 503

    saved, error = _save_upload(file)
    if error:
        body, status = error
        return jsonify(body), status

    save_path, filename = saved

    try:
        result = predict_single(save_path, model_key, MODELS, CLASS_NAMES)
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    result["image_url"] = f"/api/uploads/{filename}"
    return jsonify(result), 200


@app.get('/api/health')
def api_health():
    return jsonify({"status": "ok", "loaded_models": list(MODELS.keys())})


@app.get('/api/metrics')
def api_metrics():
    if not os.path.exists(config.COMPARISON_METRICS_PATH):
        return jsonify({"error": "Comparison metrics are not available."}), 404

    with open(config.COMPARISON_METRICS_PATH, 'r', encoding='utf-8') as metrics_file:
        return jsonify(json.load(metrics_file))


@app.get('/api/uploads/<path:filename>')
def uploaded_image(filename):
    return send_from_directory(config.UPLOAD_FOLDER, filename)


@app.route('/api/benchmark', methods=['POST'])
def api_benchmark():
    """
    Live inference-speed benchmark: runs each loaded model N times on
    a throwaway random image and reports average ms/image. This is
    what powers the "Prediction Rate" chart on the Compare page —
    it measures YOUR actual machine's speed, not a claimed number.
    """
    import numpy as np
    from preprocess import preprocess_for_model

    N_RUNS = 5
    dummy_image = np.random.randint(0, 255, (1, 224, 224, 3), dtype=np.uint8).astype('float32')

    benchmark_results = {}
    for model_key in config.MODEL_ORDER:
        if model_key not in MODELS:
            continue
        preprocessed = preprocess_for_model(dummy_image, model_key)

        # One warmup run (first call is always slower — graph building, etc.)
        MODELS[model_key].predict(preprocessed, verbose=0)

        times = []
        for _ in range(N_RUNS):
            start = time.perf_counter()
            MODELS[model_key].predict(preprocessed, verbose=0)
            times.append((time.perf_counter() - start) * 1000)

        benchmark_results[model_key] = {
            "display_name": config.MODEL_REGISTRY[model_key]["display_name"],
            "avg_ms": round(sum(times) / len(times), 2),
            "min_ms": round(min(times), 2),
            "max_ms": round(max(times), 2),
        }

    return jsonify(benchmark_results), 200


@app.errorhandler(413)
def file_too_large(e):
    return jsonify({"error": "File too large. Maximum size is 5MB."}), 413


if __name__ == '__main__':
    print("\nStarting Sugarcane Disease Detection API")
    print(f"  Loaded models: {list(MODELS.keys())}")
    print(f"  Classes: {CLASS_NAMES}")
    print("  Starting Flask server at http://127.0.0.1:5000 ...\n")
    app.run(debug=True, host='0.0.0.0', port=5000)

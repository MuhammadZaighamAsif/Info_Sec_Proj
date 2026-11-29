import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

from src.explain import warning_signs
from src.features import extract_features, parse_url
from src.history import History

NOTE = ("This is an estimate based only on the link text. "
        "It is often wrong, especially on kinds of links it was not trained on. "
        "It cannot prove a site is safe or malicious.")


def create_app(bundle=None, history_path=None):
    """history_path=None turns scan history off."""
    app = Flask(__name__)
    # Rejects other Host headers, which blocks DNS-rebinding access to the local app.
    app.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
    history = History(history_path) if history_path else None
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    if bundle is None:
        # Only load a model file that your own team created.
        bundle = joblib.load("models/model.joblib")

    @app.after_request
    def secure_headers(response):
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.post("/api/scan")
    def scan():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Send a JSON object with a url field."), 400
        try:
            features = extract_features(data.get("url"))
        except ValueError as error:
            return jsonify(error=str(error)), 400

        row = pd.DataFrame([features])[bundle["features"]]
        score = float(bundle["model"].predict_proba(row)[0, 1])
        if score >= bundle["high"]:
            level = "High"
        elif score >= bundle["medium"]:
            level = "Medium"
        else:
            level = "Low"
        if history:
            history.add(parse_url(data["url"])[2], level, round(score, 2))
        return jsonify(risk_level=level, score=round(score, 2),
                       warnings=warning_signs(features), note=NOTE)

    @app.get("/api/history")
    def read_history():
        return jsonify(enabled=history is not None,
                       scans=history.recent() if history else [])

    @app.delete("/api/history")
    def clear_history():
        if history:
            history.clear()
        return "", 204

    return app


if __name__ == "__main__":
    create_app(history_path="data/history.db").run(host="127.0.0.1", port=5000, debug=False)

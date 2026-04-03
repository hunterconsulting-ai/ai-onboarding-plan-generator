import os
import requests
from flask import Flask, send_from_directory, request, jsonify

app = Flask(__name__, static_folder="public")

N8N_WEBHOOK_URL = os.environ.get("N8N_WEBHOOK_URL")


@app.route("/")
def index():
    return send_from_directory("public", "index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    if not N8N_WEBHOOK_URL:
        return jsonify({"error": True, "message": "Server misconfiguration: webhook URL not set."}), 500

    data = request.get_json()
    if not data:
        return jsonify({"error": True, "message": "Invalid request body."}), 400

    try:
        resp = requests.post(N8N_WEBHOOK_URL, json={"body": data}, timeout=45)
        resp.raise_for_status()
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.Timeout:
        return jsonify({"error": True, "message": "The request timed out. Please try again."}), 504
    except requests.exceptions.HTTPError as e:
        try:
            detail = resp.json()
        except Exception:
            detail = {"raw": resp.text[:300]}
        return jsonify({"error": True, "message": f"Automation service error ({resp.status_code})", "detail": detail}), 502
    except requests.exceptions.RequestException as e:
        return jsonify({"error": True, "message": "Could not connect to the automation service. Please try again."}), 502


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port)

"""Flask server for the beautiful Claude-like chat UI

Serves the modern_chat_ui.html and proxies requests to the FastAPI backend.
Run this on port 8502 to access at http://localhost:8502
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

app = Flask(__name__, static_folder=os.path.dirname(__file__))
CORS(app)

# Backend URL
BACKEND_URL = os.environ.get("PITCH_API_BASE", "http://127.0.0.1:8091")


@app.route("/")
def index():
    """Serve the main chat UI"""
    return open(os.path.join(os.path.dirname(__file__), "modern_chat_ui.html")).read()


@app.route("/api/health", methods=["GET"])
def health():
    """Health check"""
    return jsonify({"status": "ok", "backend": BACKEND_URL})


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Server error"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8502))
    print(f"🎨 Beautiful Pitch UI running at http://127.0.0.1:{port}")
    print(f"📡 Backend connected to: {BACKEND_URL}")
    print(f"💡 Make sure FastAPI backend is running on port 8091")
    app.run(debug=True, port=port, host="127.0.0.1")

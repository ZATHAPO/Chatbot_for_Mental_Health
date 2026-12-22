"""Thandizo - Flask backend for the mental health support chatbot."""
import hashlib
import secrets

from flask import Flask, jsonify, render_template, request

import db
from pipeline import process_message

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    text = (data.get("message") or "").strip()
    if not text:
        return jsonify({"error": "Empty message"}), 400
    # Anonymous session id: random token hashed, never linked to a person
    session_id = hashlib.sha256((data.get("session") or secrets.token_hex(8)).encode()).hexdigest()[:12]
    result = process_message(text[:1000], session_id)
    return jsonify(result)


@app.get("/stats")
def stats():
    return jsonify(db.summary())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

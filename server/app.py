import hashlib
import os
from typing import Dict

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from agent import MoveWiseAgent
from cache import CacheClient
from data_sources.geocode import geocode_location, suggest_locations
from vectorstore import MoveWiseVectorStore

load_dotenv()

app = Flask(__name__)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000")
CORS(
    app,
    resources={r"/api/*": {"origins": [origin.strip() for origin in allowed_origins.split(",")]}},
)

cache = CacheClient()
vectorstore = MoveWiseVectorStore()
agent = MoveWiseAgent(vectorstore=vectorstore)


def _cache_key(prefix: str, payload: Dict) -> str:
    encoded = str(payload).encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()
    return f"{prefix}:{digest}"


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "movewise-api"})


@app.get("/api/suggest")
def suggest():
    query = (request.args.get("q") or "").strip()
    if len(query) < 3:
        return jsonify({"suggestions": []})

    suggestions = suggest_locations(query, limit=6)
    return jsonify({"suggestions": suggestions})


@app.post("/api/search")
def search():
    body = request.get_json(silent=True) or {}
    address = (body.get("address") or "").strip()

    if not address:
        return jsonify({"error": "address is required"}), 400

    resolved = geocode_location(address)
    if not resolved:
        return (
            jsonify(
                {
                    "error": "Please select a valid address from suggestions before generating a report."
                }
            ),
            400,
        )

    canonical_address = resolved.get("display_name", address)

    key = _cache_key("search", {"address": canonical_address.lower()})
    cached = cache.get(key)
    if cached:
        return jsonify({"cached": True, "report": cached})

    report = agent.generate_report(canonical_address)
    cache.set(key, report)

    return jsonify({"cached": False, "report": report})


@app.post("/api/chat")
def chat():
    body = request.get_json(silent=True) or {}
    message = (body.get("message") or "").strip()
    context = body.get("context") or {}

    if not message:
        return jsonify({"error": "message is required"}), 400

    answer = agent.answer_followup(message=message, context=context)
    return jsonify(answer)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)

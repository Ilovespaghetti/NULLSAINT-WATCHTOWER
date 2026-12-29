import command_queue as queue
from flask import request
from flask import render_template
"""
NULLSAINT // THE OBSERVATORY
Local API v0.5.0
"""

import json
import logging
import time

from pathlib import Path
from flask import Flask, jsonify, send_file, render_template

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "runtime/state.json"

app = Flask(__name__)
logging.getLogger("werkzeug").setLevel(logging.WARNING)


def read_state():
    try:
        state = json.loads(STATE_FILE.read_text())

        age = time.time() - state["runtime"]["updated"]

        state["runtime"]["age_seconds"] = round(age, 1)
        state["runtime"]["stale"] = age > 120

        return state

    except (OSError, ValueError, KeyError, TypeError):
        return {
            "controller": "UNAVAILABLE",
            "runtime": {"stale": True}
        }


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/status")
def status():
    return jsonify(read_state())


@app.get("/api/telemetry")
def telemetry():
    return jsonify(read_state().get("sniffer", {}))


@app.get("/api/display")
def display():
    return jsonify(read_state().get("display", {}))


@app.get("/api/logs")
def logs():
    return jsonify(read_state().get("journal", []))


@app.get("/api/preview")
def preview():
    image = ROOT / "output/watchtower_live.png"

    if not image.exists():
        return jsonify({"error": "Preview unavailable"}), 404

    return send_file(image, max_age=0)


@app.get("/api/animation")
def animation():
    image = ROOT / "output/watchtower_animated.gif"

    if not image.exists():
        return jsonify({"error": "Animation unavailable"}), 404

    return send_file(image, max_age=0)



@app.get("/api/commands")
def commands():
    return jsonify(queue.recent())


@app.post("/api/commands")
def submit_command():
    if request.host not in (
        "127.0.0.1:5050", "localhost:5050"
    ):
        return jsonify({"error": "Invalid host"}), 403

    origin = request.headers.get("Origin")

    if origin and origin != request.host_url.rstrip("/"):
        return jsonify({"error": "Invalid origin"}), 403

    state = read_state()

    if (
        state.get("controller") != "RUNNING"
        or state.get("runtime", {}).get("stale", True)
    ):
        return jsonify({"error": "Controller unavailable"}), 503

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON required"}), 400

    try:
        command_id = queue.submit(
            data.get("action"),
            data.get("value")
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({
        "id": command_id,
        "status": "PENDING"
    }), 202


if __name__ == "__main__":
    from process_lock import acquire
    instance_lock = acquire("observatory")

    app.run(
        host="127.0.0.1",
        port=5050,
        debug=False
    )

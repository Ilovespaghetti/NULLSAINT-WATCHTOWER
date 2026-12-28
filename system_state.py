"""
NULLSAINT // THE OBSERVATORY
Shared system state
"""

import json
import os
import time
import threading

from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / "runtime"
RUNTIME.mkdir(exist_ok=True)

STATE_FILE = RUNTIME / "state.json"
LOCK = threading.RLock()

STATE = {
    "project": "NULLSAINT-WATCHTOWER",
    "version": "0.5.0-dev",
    "theme": "THE ALL-SEEING",
    "controller": "STARTING",
    "sniffer": {
        "online": False,
        "signatures": 0,
        "tiers": 0,
        "mode": "WIFI"
    },
    "display": {
        "status": "UNKNOWN",
        "last_transfer": None,
        "animation": True,
        "playback": None
    },
    "runtime": {
        "pid": os.getpid(),
        "started": time.time(),
        "updated": None
    },
    "journal": []
}


def publish():
    with LOCK:
        STATE["runtime"]["updated"] = time.time()

        temporary = STATE_FILE.with_suffix(".tmp")

        temporary.write_text(
            json.dumps(STATE, indent=2)
        )

        os.replace(temporary, STATE_FILE)


def set_controller(status):
    with LOCK:
        STATE["controller"] = status
        publish()


def set_telemetry(state, mode="WIFI"):
    with LOCK:
        STATE["sniffer"].update(state)
        STATE["sniffer"]["mode"] = mode
        publish()


def set_display(status, playback=None):

    with LOCK:
        STATE["display"]["status"] = status

        if playback is not None:
            STATE["display"]["playback"] = playback

        if status == "TRANSFERRED":
            STATE["display"]["last_transfer"] = (
                datetime.now(timezone.utc).isoformat()
            )

        publish()


def set_animation(enabled):
    with LOCK:
        STATE["display"]["animation"] = enabled
        publish()


def add_log(message):
    with LOCK:
        STATE["journal"].append({
            "time": datetime.now().astimezone().isoformat(),
            "message": str(message)
        })

        STATE["journal"] = STATE["journal"][-100:]
        publish()

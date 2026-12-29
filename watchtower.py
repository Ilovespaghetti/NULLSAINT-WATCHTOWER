"""
NULLSAINT // WATCHTOWER
M4 - AWAKENING
Version 0.5.0
"""

import json
import time
import serial
import termios
import subprocess
import sys

from pathlib import Path
from hardware_paths import MINITOO_REFERENCE
from renderer import render
from animator import animate
import system_state as shared
import command_queue as queue

ROOT = Path(__file__).resolve().parent

CONFIG = json.loads(
    (ROOT / "config/hardware.json").read_text()
)

MINITOO = MINITOO_REFERENCE

OUTPUT = ROOT / "output/watchtower_live.png"
OUTPUT.parent.mkdir(exist_ok=True)

REFRESH = CONFIG["runtime"]["refresh_seconds"]
DISPLAY_RETRY = 15
DISPLAY_RESTORE = 120
PREFERENCES = ROOT / "runtime/display_preferences.json"


LAST_HEARTBEAT = (None, 0)

def log(message):
    global LAST_HEARTBEAT

    if message.startswith("JSON ONLINE |"):
        now = time.monotonic()
        previous, timestamp = LAST_HEARTBEAT

        if message == previous and now - timestamp < 60:
            return

        LAST_HEARTBEAT = (message, now)

    elif message.startswith(("USB ERROR", "JSON HANDSHAKE TIMEOUT", "USB SERIAL OPEN")):
        LAST_HEARTBEAT = (None, 0)

    stamp = time.strftime("%H:%M:%S")
    print(f"[{stamp}] {message}", flush=True)
    shared.add_log(message)


def get_config(dev):
    dev.write(b'{"cmd":"get_config"}\n')
    dev.flush()

    deadline = time.monotonic() + 5

    while time.monotonic() < deadline:
        raw = dev.readline()

        if not raw:
            continue

        try:
            msg = json.loads(raw.decode())
        except (ValueError, UnicodeError):
            continue

        if isinstance(msg, dict):
            if msg.get("event") == "config":
                return msg

    return None


def update_display(state, animation_enabled=True):
    img = render(
        signatures=state["signatures"],
        tiers=state["tiers"],
        online=state["online"],
        mode=CONFIG["sniffer"]["mode"],
        preview=False
    )

    img.save(OUTPUT)

    log("Dashboard rendered")

    if state["online"] and animation_enabled:
        animation = animate(
            signatures=state["signatures"],
            tiers=state["tiers"],
            online=True,
            mode=CONFIG["sniffer"]["mode"],
            preview=False
        )

        command = [
            sys.executable,
            str(MINITOO.parents[2] / "scripts/sendgif.py"),
            str(animation)
        ]
    else:
        command = [
            sys.executable,
            str(MINITOO),
            "sendimage",
            str(OUTPUT),
            str(CONFIG["display"]["jpeg_quality"])
        ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=90
        )

        if result.returncode != 0:
            log("DISPLAY: TRANSMISSION FAILED")
            log(result.stderr[-500:])
            return False

        if "No response" in result.stdout:
            log("DISPLAY: ACK UNVERIFIED")
            return False

        log("DISPLAY: TRANSFER COMPLETED")
        return True

    except subprocess.TimeoutExpired:
        log("DISPLAY: TIMEOUT")
        return False



def process_commands(display, state):
    command = queue.claim()

    if command is None:
        return

    command_id = command["id"]
    level = command["value"]
    action = command["action"]

    if action in ("animation", "restore"):
        try:
            if action == "animation":
                display.set_animation(bool(level))

            log(f"COMMAND #{command_id}: {action.upper()}")

            success = display.tick(state, force=True)

            queue.finish(
                command_id,
                "SENT" if success else "FAILED",
                "Display transferred" if success
                else "Transfer failed; retry scheduled"
            )

        except Exception as error:
            queue.finish(command_id, "FAILED", str(error))

        return

    log(f"COMMAND #{command_id}: BRIGHTNESS {level}%")

    try:
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "minitoo_transport.py"),
                str(level)
            ],
            capture_output=True,
            text=True,
            timeout=20
        )

        output = result.stdout + result.stderr
        for line in output.splitlines():
            log(f"TRANSPORT | {line}")

        if result.returncode != 0:
            raise RuntimeError("Transport failed")

        if "no response" in output.lower():
            raise RuntimeError("Device response unavailable")

        queue.finish(
            command_id,
            "SENT",
            f"Brightness requested: {level}%"
        )

        log(f"COMMAND #{command_id}: SENT")

    except Exception as error:
        queue.finish(
            command_id,
            "FAILED",
            str(error)
        )

        log(f"COMMAND #{command_id}: FAILED")


class DisplayRecovery:
    def __init__(self):
        self.last_sent = None
        self.last_success = 0
        self.next_attempt = 0
        self.failed = False
        self.animation_enabled = True

        try:
            saved = json.loads(PREFERENCES.read_text())
            if isinstance(saved, dict):
                value = saved.get("animation")
                if type(value) is bool:
                    self.animation_enabled = value
        except (OSError, ValueError):
            pass

        shared.set_animation(self.animation_enabled)

    def set_animation(self, enabled):
        PREFERENCES.parent.mkdir(exist_ok=True)
        temporary = PREFERENCES.with_suffix(".tmp")

        temporary.write_text(json.dumps({
            "animation": enabled
        }, indent=2))

        temporary.replace(PREFERENCES)

        self.animation_enabled = enabled
        shared.set_animation(enabled)

    def tick(self, state, force=False):
        now = time.monotonic()

        changed = state != self.last_sent
        expired = now - self.last_success >= DISPLAY_RESTORE

        if not (force or changed or expired or self.failed):
            return

        if not force and now < self.next_attempt:
            return

        if self.failed:
            log("DISPLAY: RECOVERY ATTEMPT")
        elif not changed:
            log("DISPLAY: PERIODIC RESTORATION")

        try:
            shared.set_display("TRANSMITTING")
            success = update_display(state, self.animation_enabled)
        except Exception as e:
            log(f"DISPLAY ERROR: {type(e).__name__}")
            success = False

        now = time.monotonic()

        if success:
            shared.set_display(
                "TRANSFERRED",
                playback="ANIMATED"
                if state["online"] and self.animation_enabled
                else "STATIC"
            )
            if self.failed:
                log("DISPLAY: RECOVERED")

            self.last_sent = state.copy()
            self.last_success = now
            self.next_attempt = 0
            self.failed = False
        else:
            shared.set_display("RETRYING")
            self.failed = True
            self.next_attempt = now + DISPLAY_RETRY
            log("DISPLAY: RETRY SCHEDULED")

        return success


def main():
    queue.recover()
    shared.set_controller("RUNNING")
    log("NULLSAINT // WATCHTOWER")
    log("VERSION: 0.5.0")
    log("THEME: THE ALL-SEEING")
    log("ORDO AB CHAO")

    state = {
        "signatures": 0,
        "tiers": 0,
        "online": False
    }

    display = DisplayRecovery()

    while True:
        try:
            with serial.Serial(
                CONFIG["sniffer"]["port"],
                CONFIG["sniffer"]["baudrate"],
                timeout=1
            ) as dev:

                time.sleep(2)
                log("USB SERIAL OPEN")

                while True:
                    msg = get_config(dev)

                    if msg:
                        state = {
                            "signatures": int(
                                msg.get("oui_count", 0)
                            ),
                            "tiers": len(
                                msg.get("tiers", [])
                            ),
                            "online": True
                        }

                        log(
                            f"JSON ONLINE | "
                            f"SIG.DB {state['signatures']:03} | "
                            f"TIERS {state['tiers']:02}"
                        )

                    else:
                        state["online"] = False
                        log("JSON HANDSHAKE TIMEOUT")

                    shared.set_telemetry(
                        state, CONFIG["sniffer"]["mode"]
                    )
                    process_commands(display, state)
                    display.tick(state)

                    time.sleep(REFRESH)

        except (serial.SerialException, termios.error, OSError) as e:
            log(f"USB ERROR: {e}")
            state["online"] = False

            shared.set_telemetry(
                state, CONFIG["sniffer"]["mode"]
            )
            process_commands(display, state)
            display.tick(state)

            time.sleep(
                CONFIG["runtime"]["reconnect_seconds"]
            )


if __name__ == "__main__":
    from process_lock import acquire
    instance_lock = acquire("controller")

    try:
        main()
    except KeyboardInterrupt:
        log("WATCHTOWER SHUTDOWN")
        shared.set_controller("STOPPED")

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / "config/hardware.json").read_text())

mac = config["display"]["address"]
channel = str(config["display"]["channel"])
usb = Path(config["sniffer"]["port"])

if not re.fullmatch(r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", mac):
    sys.exit("Configure your MiniToo Bluetooth address first.")

def binding():
    result = subprocess.run(
        ["rfcomm", "show", "0"],
        capture_output=True, text=True
    )
    return result.stdout.strip()

def connect():
    current = binding()

    if current:
        if mac.lower() not in current.lower():
            sys.exit("RFCOMM 0 belongs to another device.")

        print("MINITOO // BINDING PRESENT")
    else:
        subprocess.run(
            ["sudo", "rfcomm", "bind", "0", mac, channel],
            check=True
        )
        print("MINITOO // BINDING CREATED")

def status():
    print("OUI-SPY //", "USB PRESENT" if usb.exists() else "DISCONNECTED")
    print("MINITOO //", binding() or "UNBOUND")

action = sys.argv[1] if len(sys.argv) > 1 else "status"

if action == "status":
    status()
elif action == "connect":
    connect()
    status()
elif action == "reset":
    current = binding()
    if current and mac.lower() not in current.lower():
        sys.exit("RFCOMM 0 belongs to another device.")
    if current:
        subprocess.run(["sudo", "rfcomm", "release", "0"], check=True)
    connect()
    status()
else:
    sys.exit("Usage: hardwarectl.py [status|connect|reset]")

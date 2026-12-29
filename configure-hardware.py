import json
import re
import sys
from pathlib import Path
from serial.tools import list_ports

root = Path(__file__).resolve().parent
path = root / "config/hardware.json"

ports = sorted(p for p in list_ports.comports() if p.vid is not None)

print("NULLSAINT // HARDWARE DISCOVERY")

for i, port in enumerate(ports, 1):
    print(f"{i}. {port.device} | {port.description}")

if "--list" in sys.argv:
    sys.exit()

if not ports:
    sys.exit("Connect the OUI-SPY first.")

config = json.loads(path.read_text())

choice = int(input("Select OUI-SPY port: "))
if not 1 <= choice <= len(ports):
    sys.exit("Invalid selection.")

device = Path(ports[choice - 1].device)

for link in Path("/dev/serial/by-id").glob("*"):
    if link.resolve() == device.resolve():
        device = link
        break

current = config["display"]["address"]
mac = input(f"MiniToo Bluetooth MAC [{current}]: ").strip() or current

if not re.fullmatch(r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", mac):
    sys.exit("Invalid Bluetooth address.")

config["sniffer"]["port"] = str(device)
config["display"]["address"] = mac.upper()

path.write_text(json.dumps(config, indent=4) + "\n")

print("HARDWARE CONFIGURATION SAVED")

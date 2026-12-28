"""
NULLSAINT // MINITOO TRANSPORT
Controlled RFCOMM hardware communication
"""

import os
import sys
import time
import importlib.util
from pathlib import Path

REFERENCE = (
    Path.home()
    / "Projects/NULLSAINT-MINITOO"
    / "reference/minitoo/minitoo.py"
)

spec = importlib.util.spec_from_file_location(
    "minitoo_reference", REFERENCE
)

mini = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mini)


def brightness(level):
    if type(level) is not int or not 0 <= level <= 100:
        raise ValueError("Invalid brightness level")

    fd = os.open(
        "/dev/rfcomm0",
        os.O_RDWR | os.O_NONBLOCK
    )

    with os.fdopen(fd, "r+b", buffering=0) as dev:
        print("TRANSPORT: CONNECTED", flush=True)

        time.sleep(3)

        packet = mini.build_packet(
            mini.CMD_SET_SYSTEM_BRIGHT,
            bytes([level])
        )

        response = mini.send_and_recv(
            dev,
            packet,
            f"Brightness {level}%",
            wait=2.0
        )

        print(
            f"TRANSPORT: RX {len(response or b'')} BYTES",
            flush=True
        )

        time.sleep(3)

        if not response:
            raise RuntimeError("No response from device")

        print("TRANSPORT: RESPONSE RECEIVED", flush=True)

    print("TRANSPORT: CLOSED", flush=True)


if __name__ == "__main__":
    brightness(int(sys.argv[1]))

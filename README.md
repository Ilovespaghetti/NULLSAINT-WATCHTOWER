# NULLSAINT // WATCHTOWER

A Linux-based hardware telemetry dashboard for OUI-SPY Unified Blue and the Divoom MiniToo.

## Features

- USB serial configuration telemetry
- Animated 160 x 128 hardware dashboard
- Local Flask web interface
- Remote brightness and animation controls
- Hardware health monitoring
- Bluetooth transfer retries and display restoration
- Portable Linux deployment

## Startup

Configure your USB serial device and Bluetooth hardware in config/hardware.json using the supplied configuration template.

Install Python dependencies and the MiniToo reference implementation before launching.

Run the controller and web interface:

    ./run.sh

Open http://127.0.0.1:5050.

## Related Project

[NULLSAINT-MINITOO](https://github.com/Ilovespaghetti/NULLSAINT-MINITOO)

## Roadmap

- Raspberry Pi standalone deployment
- Live detection event ingestion
- Persistent telemetry history

## Status

v0.5.0 — THE OBSERVATORY

Tested on Fedora Linux. Additional Linux platforms are pending validation. Original MiniToo firmware preserved.

**ORDO AB CHAO**

## Installation

Requirements: Linux, Python 3, Git, BlueZ with RFCOMM support,
and permission to access USB serial devices.

    git clone https://github.com/Ilovespaghetti/NULLSAINT-WATCHTOWER.git
    cd NULLSAINT-WATCHTOWER
    ./setup.sh
    .venv/bin/python configure-hardware.py

Pair the MiniToo through Bluetooth before starting WATCHTOWER.

## Command Reference

| Command | Function |
|---|---|
| ./run.sh | Start WATCHTOWER |
| ./run.sh status | Inspect hardware |
| ./run.sh recover | Reset Bluetooth and start |
| ./run.sh controller | Start controller |
| ./run.sh observatory | Start web interface |

Stop the running instance before using recovery.

## Background Operation

    ./install-service.sh
    python3 hardwarectl.py connect
    systemctl --user start watchtower

Stop the service with:

    systemctl --user stop watchtower

View logs with:

    journalctl --user -u watchtower -f

## Dedicated Deployment

The autonomous boot installer provides a preview:

    ./install-boot.sh

On a dedicated Linux host, the --enable option configures
boot-time startup and Bluetooth binding.

## Current Limitations

- Live configuration telemetry is supported; detection event ingestion is pending.
- Additional Linux hosts and autonomous boot require hardware validation.
- Display health reflects the most recent transfer attempt.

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

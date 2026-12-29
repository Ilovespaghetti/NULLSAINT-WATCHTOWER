#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"

mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/watchtower.service <<UNIT
[Unit]
Description=NULLSAINT WATCHTOWER

[Service]
Type=simple
ExecStart=/usr/bin/bash "$ROOT/run.sh" service
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
UNIT

systemctl --user daemon-reload
echo "WATCHTOWER SERVICE INSTALLED"

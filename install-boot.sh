#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

SETTINGS="$(python3 - <<'PY'
import json
import re

c = json.load(open("config/hardware.json"))["display"]
assert re.fullmatch(r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", c["address"])
assert type(c["channel"]) is int and 1 <= c["channel"] <= 30
assert c["port"] == "/dev/rfcomm0"
print(c["address"].upper(), c["channel"])
PY
)"

read -r MAC CHANNEL <<< "$SETTINGS"

RFCOMM=""

for candidate in /usr/bin/rfcomm /usr/sbin/rfcomm; do
    if [[ -x "$candidate" ]]; then
        RFCOMM="$candidate"
        break
    fi
done

[[ -n "$RFCOMM" ]] || { echo "RFCOMM unavailable"; exit 1; }

UNIT="[Unit]
Description=WATCHTOWER Bluetooth Binding
Wants=bluetooth.service
After=bluetooth.service

[Service]
Type=oneshot
ExecStart=$RFCOMM bind 0 $MAC $CHANNEL
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target"

if [[ "${1:-}" != "--enable" ]]; then
    printf '%s\n' "$UNIT"
    echo "PREVIEW ONLY // NO SYSTEM CHANGES"
    exit 0
fi

./install-service.sh

printf '%s\n' "$UNIT" | sudo tee \
    /etc/systemd/system/watchtower-rfcomm.service >/dev/null

sudo systemctl daemon-reload
sudo systemctl enable watchtower-rfcomm.service
systemctl --user enable watchtower.service
sudo loginctl enable-linger "$(id -un)"

echo "WATCHTOWER // AUTONOMOUS BOOT ENABLED"

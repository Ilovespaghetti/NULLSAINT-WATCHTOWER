#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

MINITOO="${WATCHTOWER_MINITOO_ROOT:-$HOME/Projects/NULLSAINT-MINITOO}"

mkdir -p "$(dirname "$MINITOO")"

if [[ ! -d "$MINITOO" ]]; then
    git clone https://github.com/Ilovespaghetti/NULLSAINT-MINITOO.git "$MINITOO"
fi

mkdir -p "$MINITOO/reference"

if [[ ! -f "$MINITOO/reference/minitoo/minitoo.py" ]]; then
    git clone https://gist.github.com/8d38848adf9be12d0f9dc7700dff5e21.git \
        "$MINITOO/reference/minitoo"
fi

[[ -x .venv/bin/python ]] || python3 -m venv .venv

.venv/bin/python -m pip install -r requirements.txt

[[ -f config/hardware.json ]] || \
    cp config/hardware.example.json config/hardware.json

echo "WATCHTOWER // INSTALLATION COMPLETE"
echo "Configure hardware.json, pair the MiniToo, then run ./run.sh"

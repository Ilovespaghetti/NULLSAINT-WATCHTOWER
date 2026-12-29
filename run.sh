#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
PY="$PWD/.venv/bin/python"



MODE="${1:-all}"

if [[ "$MODE" != "service" && "$MODE" != "status" ]] &&     systemctl --user is-active --quiet watchtower.service 2>/dev/null; then
    echo "WATCHTOWER // ALREADY RUNNING AS A SERVICE"
    exit 0
fi


if [[ "$MODE" == "service" ]]; then
    MODE=all
elif [[ "$MODE" == "recover" ]]; then
    "$PY" hardwarectl.py reset
    MODE=all
elif [[ "$MODE" == "all" || "$MODE" == "controller" ]]; then
    "$PY" hardwarectl.py connect
fi

case "$MODE" in
    status)
        exec "$PY" hardwarectl.py status
        ;;

    controller)
        exec "$PY" -u watchtower.py
        ;;
    observatory)
        exec "$PY" -u observatory.py
        ;;
    all)
        "$PY" -u watchtower.py &
        CORE=$!

        "$PY" -u observatory.py &
        WEB=$!

        cleanup() {
            kill "$CORE" "$WEB" 2>/dev/null || true
            wait "$CORE" "$WEB" 2>/dev/null || true
        }

        trap cleanup EXIT
        trap 'exit 130' INT
        trap 'exit 143' TERM

        wait -n "$CORE" "$WEB"
        ;;
    *)
        echo "Usage: $0 [all|controller|observatory|status|recover]"
        exit 1
        ;;
esac

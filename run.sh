#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
PY="$PWD/.venv/bin/python"

case "${1:-all}" in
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
        echo "Usage: $0 [all|controller|observatory]"
        exit 1
        ;;
esac

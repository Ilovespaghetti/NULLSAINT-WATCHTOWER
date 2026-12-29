#!/usr/bin/env bash
set -u

SESSION="$HOME/Diagnostics/sessions/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$SESSION"

OUT="$SESSION/session.jsonl"

echo "SESSION: $SESSION"

./startup-sentinel.sh > "$SESSION/startup.txt" 2>&1 || true

printf '{"type":"session_start","time":"%s"}\n' \
    "$(date -Is)" > "$OUT"

cleanup() {
    printf '{"type":"session_end","time":"%s"}\n' \
        "$(date -Is)" >> "$OUT"

    echo
    echo "Session saved: $SESSION"
    echo "Samples: $OUT"
    exit 0
}

trap cleanup INT TERM

while true; do
    sample="$(
        curl -fsS --max-time 5 \
            http://127.0.0.1:5050/api/status \
            2>/dev/null ||
        echo '{"error":"API unavailable"}'
    )"

    printf '{"type":"sample","time":"%s","state":%s}\n' \
        "$(date -Is)" "$sample" >> "$OUT"

    sleep 10
done

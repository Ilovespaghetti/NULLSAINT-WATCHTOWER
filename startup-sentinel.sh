#!/usr/bin/env bash
set -u

PASS=0
FAIL=0

check() {
    local label="$1"
    shift

    if "$@" >/dev/null 2>&1; then
        printf 'PASS  %s\n' "$label"
        PASS=$((PASS + 1))
    else
        printf 'FAIL  %s\n' "$label"
        FAIL=$((FAIL + 1))
    fi
}

echo "NULLSAINT // STARTUP SENTINEL"
echo "============================"

check "WATCHTOWER service" \
    systemctl --user is-active --quiet watchtower.service

check "Observatory API" \
    curl -fsS --max-time 5 http://127.0.0.1:5050/api/status

check "OUI-SPY USB" \
    test -e /dev/ttyACM0

check "MiniToo RFCOMM" \
    rfcomm show 0

echo
echo "DISPLAY STATE"

if display="$(curl -fsS --max-time 5 http://127.0.0.1:5050/api/display 2>/dev/null)"; then
    echo "$display"

    if grep -q '"status":"TRANSFERRED"' <<< "$display"; then
        echo "PASS  MiniToo display transfer"
        PASS=$((PASS + 1))
    else
        echo "FAIL  MiniToo display transfer"
        FAIL=$((FAIL + 1))
    fi
else
    echo "FAIL  Display API unavailable"
    FAIL=$((FAIL + 1))
fi

echo
echo "SUMMARY: $PASS passed / $FAIL failed"

if (( FAIL > 0 )); then
    exit 1
fi

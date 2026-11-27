#!/bin/sh
# Run with sudo on the Pi after plugging in the USB Companion.
set -eu

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

[ "$(id -u)" -eq 0 ] || fail "Run this script with sudo."
[ "$#" -le 1 ] || fail "Usage: sudo sh meshmonitor/setup.sh [serial-device]"
cd -- "$(dirname -- "$0")"
umask 077

if [ -f .env ]; then
    serial_device=$(sed -n 's/^HELTEC_DEVICE=//p' .env)
    [ "$#" -eq 0 ] || [ "$1" = "$serial_device" ] ||
        fail "The requested device differs from HELTEC_DEVICE in meshmonitor/.env. Review that file before changing radios."
elif [ "$#" -eq 1 ]; then
    serial_device=$1
else
    # Prefer stable USB IDs. Only fall back to tty names when no USB ID exists.
    set -- /dev/serial/by-id/*
    if [ ! -c "$1" ]; then
        set -- /dev/ttyUSB* /dev/ttyACM*
    fi
    serial_device=
    for device do
        [ -c "$device" ] || continue
        [ -z "$serial_device" ] || fail "Multiple USB serial devices found. Pass the Heltec path as the script argument."
        serial_device=$device
    done
fi

[ -n "$serial_device" ] || fail "No USB serial device found. Plug in the Heltec with a USB data cable and retry."
case "$serial_device" in
    /dev/serial/by-id/*|/dev/ttyUSB*|/dev/ttyACM*) ;;
    *) fail "Use a path under /dev/serial/by-id, /dev/ttyUSB or /dev/ttyACM." ;;
esac
[ -c "$serial_device" ] || fail "USB serial device is unavailable: $serial_device"
case "$serial_device" in
    *[!A-Za-z0-9_./:+-]*) fail "Unsupported characters in the USB device path." ;;
esac

set --
command -v docker >/dev/null 2>&1 || set -- "$@" docker.io
docker compose version >/dev/null 2>&1 || set -- "$@" docker-compose
if [ ! -f .env ]; then
    command -v openssl >/dev/null 2>&1 || set -- "$@" openssl
fi
if [ "$#" -gt 0 ]; then
    apt-get update
    apt-get install -y --no-install-recommends "$@"
fi

if [ ! -f .env ]; then
    secret=$(openssl rand -hex 32)
    # Keep an existing configuration intact, including on a concurrent retry.
    (set -C; printf 'HELTEC_DEVICE=%s\nSESSION_SECRET=%s\n' "$serial_device" "$secret" > .env) ||
        fail "Could not create meshmonitor/.env. Check whether it already exists."
fi

compose() {
    # Use the saved device and secret even if caller exports conflicting values.
    env -u HELTEC_DEVICE -u SESSION_SECRET docker compose --env-file .env "$@"
}
compose config -q
if ! docker info >/dev/null 2>&1; then
    systemctl start docker
fi

image=$(compose config --images)
if ! docker image inspect "$image" >/dev/null 2>&1; then
    compose pull
fi
compose up -d --pull never
compose ps
printf '\nMeshMonitor URL: http://127.0.0.1:8080/\n'
printf '%s\n' 'Once the page loads, create the local account and enable MeshCore Packet Monitor.'

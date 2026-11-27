"""Read dashboard telemetry without changing network or power settings."""

import os
from pathlib import Path
import subprocess


def read_text(path):
    try:
        return path.read_text().strip()
    except OSError:
        return None


def read_number(path):
    value = read_text(path)
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None


def battery_status(root=Path("/sys/class/power_supply")):
    for supply in sorted(root.glob("*")):
        if read_text(supply / "type") in {"Battery", "UPS"} and read_number(supply / "present") != 0:
            break
    else:
        return None

    capacity = read_number(supply / "capacity")
    metrics = {"voltage": "voltage_now", "current": "current_now", "power": "power_now"}
    readings = {}
    for name, attribute in metrics.items():
        value = read_number(supply / attribute)
        readings[name] = value / 1_000_000 if value is not None else None
    return {
        **readings,
        "percent": capacity if capacity is not None and 0 <= capacity <= 100 else None,
        "state": read_text(supply / "status"),
    }


def wifi_status():
    try:
        result = subprocess.run(
            ["nmcli", "-t", "--escape", "no", "-f", "ACTIVE,SIGNAL,SSID",
             "device", "wifi", "list", "--rescan", "no"],
            capture_output=True, text=True, timeout=1, check=False,
            env=dict(os.environ, LC_ALL="C"),
        )
    except (OSError, subprocess.TimeoutExpired):
        return {"state": "unavailable"}
    if result.returncode:
        return {"state": "unavailable"}
    for line in result.stdout.splitlines():
        fields = line.split(":", 2)
        if len(fields) == 3 and fields[0] == "yes":
            _, signal, ssid = fields
            return {"state": "connected", "ssid": ssid, "signal": int(signal) if signal.isdecimal() else None}
    return {"state": "disconnected"}

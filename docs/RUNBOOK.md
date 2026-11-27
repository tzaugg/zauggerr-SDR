# Pi SDR runbook

## Dashboard and first reception

1. Start from a terminal in the Pi desktop session with `sh dashboard/start.sh`.
2. Attach the antenna and USB receiver. Connect and select the speaker in the Pi desktop audio controls.
3. Tap **Open SDR++**, then **Play**. Try NOAA Hartford at 162.475 MHz in NFM, or WNPR at 90.5 MHz in WFM for an audio check. Use a strong station local to your own location.
4. Check the waterfall, confirm clear audio, save a short audio recording, and play it back. Close SDR++ to return to the dashboard.
5. Repeat with the Pi disconnected from the internet to verify the field workflow. Dashboard auto-start and full touchscreen operation are pending validation.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Dashboard fails to open | Run from the desktop and look at the terminal output. The service needs loopback port 8765 and Chromium needs the desktop display. |
| Radio app is behind the dashboard | Tap **Bring app forward**. If the compositor does not activate it, the dashboard tries to minimize. Use the desktop taskbar to switch windows. |
| Receiver missing or busy | Close other SDR apps and tests. Run `rtl_test -s 2048000` and press Ctrl+C to release the tuner before opening SDR++. |
| Waterfall works while audio is quiet | Verify the selected mode, squelch, Radio mute, and audio output. |
| Sample loss or stutter repeats | Test a lower sample rate, connect the SDR directly, and check CPU load. |
| UPS shows no readings | Confirm the exact HAT and I²C interface. The dashboard currently reads Linux power supply attributes. |
| MeshMonitor link fails | Check container status from `meshmonitor/` with `sudo docker compose ps`. Confirm the Heltec is attached with USB Companion firmware. |

## Optional MeshCore logging

Use the [MeshMonitor setup](../meshmonitor/README.md) when Docker and a USB companion are available. Test a packet and its export with the internet disconnected. Check load with SDR++ running before increasing retention. Stop the service from `meshmonitor/` with `sudo docker compose stop` when you are done logging.

## Checks from the repository root

There is no packaged test suite. The following check shell syntax plus Python and profile JSON parsing:

```sh
sh -n dashboard/start.sh
sh -n meshmonitor/setup.sh
python3 -B - <<'PY'
import ast
import json
from pathlib import Path

for path in Path("dashboard").glob("*.py"):
    ast.parse(path.read_text(), filename=str(path))
for path in Path("dashboard/sdrpp-defaults").glob("*.json"):
    json.loads(path.read_text())
PY
```

For a live bench check, launch the dashboard from the Pi desktop. Test app launch, return to the dashboard, stop/exit controls, NOAA audio, and optional MeshCore logging with the hardware attached.

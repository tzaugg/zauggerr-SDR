# @Zaugger SDR

@Zaugger SDR is a touch-first launcher for a Raspberry Pi 4 software-defined radio cyberdeck. It gives you one place to open your receiver and decoders, check station status, and start optional MeshCore packet logging. The launcher and local radio workflow are designed to work offline once the Pi's software is installed.

## What you can do

| Feature | What it opens or displays |
| --- | --- |
| Spectrum & Listen and Weather Radio | SDR++ with a dedicated starter profile, a spectrum and waterfall, and receive bookmarks. The starter profile tunes to NOAA Hartford at 162.475 MHz in narrow FM. |
| ADS-B and AIS | SDRangel. Select the appropriate decoder in the app. |
| Satellite decoding | SatDump. Select a pipeline in the app. |
| Window controls | Bring a managed app forward, minimize the dashboard, stop dashboard-launched radio apps, or exit to the desktop. |
| Station status | Local time, connected Wi-Fi and signal strength, USB receiver and audio detection, and battery or UPS readings when Linux exposes them. |
| MeshCore | An optional local MeshMonitor interface for packet capture and export through a USB Companion radio. |

Bundled receive bookmarks cover central Connecticut NOAA, FM broadcast, local amateur FM, and Bradley airband, plus FRS/GMRS, MURS, and marine channel 16. Pick presets that match your location and antenna.

## Requirements

- Raspberry Pi 4 with a 64-bit Debian Trixie-based desktop. A touchscreen is the intended interface. A monitor and mouse work for bench setup.
- Python 3 and Chromium. Window controls need `xprop`, `libX11.so.6`, and a working X11 or XWayland display.
- An RTL-SDR receiver such as the Nooelec NESDR SMArt v5, an antenna for the band, and a configured audio output.
- SDR++ for listening. Install SDRangel and SatDump if you use their tiles. The launcher expects the executable paths in [dashboard/launcher.py](dashboard/launcher.py).
- NetworkManager for Wi-Fi status. Battery and UPS readings come from Linux power supply attributes. A HAT that exposes raw I²C data needs a compatible driver or reader.
- For optional MeshMonitor, a Heltec running MeshCore USB Companion firmware and Docker Compose. MeshMonitor's initial package installation and image pull require internet access. See the [MeshMonitor setup](meshmonitor/README.md).

## Start the dashboard

From the repository root in a terminal on the Pi desktop, run:

```sh
sh dashboard/start.sh
```

The launcher opens Chromium at `http://127.0.0.1:8765/`. It uses the system tools above and ships with its HTML, CSS, and JavaScript ready to run. There is no application build or Python package installation step.

1. Attach the receiver and antenna, then select your speaker in the Pi desktop audio controls.
2. Tap **Open SDR++**. If needed, choose the RTL-SDR in **Source** and set **2.048 MS/s**. Tap **Play**.
3. Check the waterfall and listen for a local weather station. For a different NOAA channel, open **Frequency Manager** and double-tap the bookmark. Try a strong local FM broadcast station if you want a second audio check.
4. Save and play back a short recording. Close SDR++ to return to the dashboard, then repeat the workflow with the internet disconnected.

The launcher seeds missing files in `dashboard/sdrpp-profile/` from the bundled defaults. Tuning and settings you save in SDR++ stay in that local profile. The Pi desktop menu opens SDR++ with its regular settings. See the [dashboard guide](dashboard/README.md) and [bench runbook](docs/RUNBOOK.md).

## Project layout

| Path | Contents |
| --- | --- |
| `dashboard/*.py` and `dashboard/start.sh` | Local HTTP launcher, window controls, telemetry, and desktop entry point |
| `dashboard/dist/` | HTML, CSS, and JavaScript runtime assets |
| `dashboard/sdrpp-defaults/` | Starter SDR++ settings and receive bookmarks |
| `meshmonitor/` | Optional Docker Compose deployment and setup script |
| `docs/RUNBOOK.md` | Bench checks, offline operation, and troubleshooting |

The writable SDR++ profile, browser profile, MeshMonitor secrets, and personal vault are ignored by Git. MeshMonitor stores its packet history in a Docker volume.

## Development checks

There is no packaged test suite. From the repository root, check shell syntax and parse the Python and bundled JSON files:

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

Desktop window behavior, reception, speaker playback, and recording need a live Pi bench check. Test one receiver app at a time and confirm that closing it releases the USB tuner.

## Future scope

1. **Touch-only weather radio.** Verify the strongest local NOAA station, speaker playback, recording, and a reliable return to the dashboard on the final touchscreen. Confirm SSD boot and configure dashboard auto-start so the Pi can boot directly into this workflow.
2. **Portable power and hardware.** Confirm the exact 3S UPS HAT revision, integrate its readings, and measure battery runtime under receive load. Check USB port and power use with the SSD, SDR, speaker, and Heltec attached before finalizing the enclosure.
3. **Decoder workflows.** Bench-test ADS-B, AIS, and weather satellite reception with suitable antennas. Document the decoder or pipeline, verify tuner handoff between apps, and capture a known-good example for each workflow.
4. **Offline MeshCore.** Verify that the Heltec USB Companion can receive and export packets with internet disconnected. Measure CPU and memory use during SDR++ reception, then evaluate touch-friendly messaging.
5. **Field controls.** Add recordings playback, free-storage and device status, and an offline help screen for tuning, gain, squelch, and recording.

# @Zaugger SDR

An offline touchscreen launcher for a Raspberry Pi SDR cyberdeck. It opens installed radio apps from large touch controls, provides starter receive bookmarks, and shows local Wi-Fi, audio, and UPS status.

## Features

- **SDR++ listening** with a starter profile and Granby-area NOAA, FM broadcast, amateur, and airband presets. Additional lists cover shared FRS/GMRS, MURS, and marine channel 16.
- **Decoder shortcuts** for SDRangel ADS-B and AIS and SatDump satellite decoding. Choose the appropriate decoder or pipeline in the app.
- **Window controls** to raise an app, minimize the launcher, stop its managed radio processes, and exit to the desktop.
- **Station status** with local time, connected Wi-Fi and signal, USB receiver/audio detection, and voltage, current, power, and capacity when Linux exposes them.
- **Optional MeshMonitor** for a MeshCore USB Companion radio, with local packet logging and a resource-limited deployment.

## Requirements

The target is a Raspberry Pi 4 with a 64-bit Debian Trixie-based desktop, touchscreen, and supported SDR such as a Nooelec NESDR SMArt v5. Use an antenna for the band being received and a configured audio output.

The dashboard uses Python 3 and Chromium, with `xprop`, `libX11.so.6`, and a working X11 display or XWayland for window controls. Install SDR++, SDRangel, and SatDump at the paths in `dashboard/launcher.py` for their tiles. NetworkManager supplies Wi-Fi details. A UPS that provides raw I²C readings needs a compatible driver or reader before its data can appear. MeshMonitor additionally needs Docker Compose and a MeshCore USB Companion.

## Run from the Pi desktop

```sh
sh dashboard/start.sh
```

The launcher opens Chromium at `http://127.0.0.1:8765/`. There is no dashboard dependency installation or build step beyond the system requirements above. On a fresh checkout, the first SDR++ launch creates a writable profile from the bundled defaults. If needed, select the connected RTL-SDR in **Source** and set **2.048 MS/s**, then press **Play**. The bundled NOAA frequencies are for central Connecticut and can be changed in **Frequency Manager**.

## Repository layout

| Path | Contents |
| --- | --- |
| `dashboard/dist/` | Buildless HTML, CSS, and JavaScript |
| `dashboard/*.py` and `dashboard/start.sh` | Local launcher, window controls, telemetry, and entry point |
| `dashboard/sdrpp-defaults/` | Reusable SDR++ config and bookmarks |
| `meshmonitor/` | Optional Compose deployment and sudo setup script |
| `docs/RUNBOOK.md` | Bench checks, offline operation, and troubleshooting |

The writable SDR++ profile, recordings, Chromium profile, MeshMonitor secrets, and personal Obsidian vault are local data excluded from Git. Back them up separately if needed.

See the [runbook](docs/RUNBOOK.md), [dashboard details](dashboard/README.md), and [MeshMonitor setup](meshmonitor/README.md).

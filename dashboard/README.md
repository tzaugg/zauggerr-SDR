# Touchscreen SDR Dashboard

Run this from the Raspberry Pi desktop session. It uses the installed Python 3 and Chromium. The app tiles use the existing SDR++ and decoder installations. No dependency installation or build is required.

From the repository root, start the desktop dashboard with:

```sh
sh dashboard/start.sh
```

The dashboard is served at `http://127.0.0.1:8765/`. Close a launched SDR app to return to the tiles. **Bring app forward** activates the current managed radio window. **Minimize dashboard** sends the dashboard to the taskbar. **Stop managed apps** stops the dashboard-launched radio process group, including helpers that stay in that group. **Exit to desktop** closes the dashboard and its managed apps after confirmation. Window controls use the desktop’s X11 window manager interface via XWayland on Wayland desktops. The Pi needs `xprop`, `libX11.so.6`, and a working `DISPLAY`, in addition to Python and Chromium. The browser profile is stored locally under `dashboard/.chromium-profile/`.

The Weather Radio tile lists NOAA channels and opens the SDR++ starter profile. Verify the local channel after connecting the Nooelec and USB speaker. The MeshCore tile documents the pending Heltec USB bring-up.

The local HTTP launcher is in `launcher.py`; HTML, CSS and JavaScript runtime assets are in `dist/`. There is no standalone test suite. Syntax checks that can run from the repository root are:

```sh
sh -n dashboard/start.sh
python3 -B -c "import ast; from pathlib import Path; ast.parse(Path('dashboard/launcher.py').read_text())"
```

## Status readouts

The clock uses the Pi desktop's local time. Wi-Fi shows the connected SSID and NetworkManager signal strength when available. Battery and UPS readouts use a Battery or UPS device exposed under `/sys/class/power_supply/`. The dashboard displays reported capacity, charging status, voltage, current and power when the driver provides them. A HAT with only raw I²C access still needs a board-specific driver or telemetry reader. Confirm the exact HAT revision and monitoring interface before configuring it.

## SDR++ starter profile

Both receiver buttons open SDR++ with the separate settings in `sdrpp-profile/`. On a clean checkout, the launcher seeds missing files from `sdrpp-defaults/` and tunes to NOAA Hartford (162.475 MHz, NFM). If needed, select the connected RTL-SDR and set 2.048 MS/s in **Source**. Press **Play** to start receiving. In **Frequency Manager**, double-tap a bookmark to tune or use the list selector to show all seven NOAA channels. SDR++ saves changes to this dashboard profile as you use it. Opening SDR++ directly from the Pi menu uses the regular desktop settings.

[NOAA Connecticut transmitter list](https://www.weather.gov/nwr/county_coverage?State=CT)

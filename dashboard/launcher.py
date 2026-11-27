"""Serve the offline dashboard and launch its fixed list of desktop apps."""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import secrets
import signal
import shutil
import subprocess
import sys
import time

from telemetry import battery_status, wifi_status
from windows import change_window

ADDRESS = ("127.0.0.1", 8765)
ORIGIN = f"http://{ADDRESS[0]}:{ADDRESS[1]}"
ASSETS = Path(__file__).with_name("dist")
PROFILE = ASSETS.parent / "sdrpp-profile"
DEFAULTS = ASSETS.parent / "sdrpp-defaults"
TOKEN = secrets.token_urlsafe(32)
APPS = {
    "listen": ("SDR++", "/usr/bin/sdrpp"),
    "aircraft": ("ADS-B", "/opt/install/sdrangel/bin/sdrangel"),
    "ships": ("AIS", "/opt/install/sdrangel/bin/sdrangel"),
    "satellites": ("SatDump", "/usr/bin/satdump-ui"),
}
FILES = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
         "/app.js": ("app.js", "text/javascript")}
active = None
browser = None
exit_requested = False


def group_alive(process):
    process.poll()
    try:
        os.killpg(process.pid, 0)
    except ProcessLookupError:
        return False
    return True


def stop_group(process):
    for sig, grace in ((signal.SIGTERM, 1.5), (signal.SIGKILL, 0.5)):
        try:
            os.killpg(process.pid, sig)
        except ProcessLookupError:
            return True
        deadline = time.monotonic() + grace
        while time.monotonic() < deadline:
            if not group_alive(process):
                return True
            time.sleep(0.05)
    return not group_alive(process)


def prepare_profile():
    PROFILE.mkdir(exist_ok=True)
    for source in DEFAULTS.glob("*.json"):
        target = PROFILE / source.name
        try:
            with target.open("xb") as output, source.open("rb") as template:
                shutil.copyfileobj(template, output)
        except FileExistsError:
            continue


def launch(command):
    env = dict(os.environ, QT_QPA_PLATFORM="xcb", GDK_BACKEND="x11")
    env.pop("WAYLAND_DISPLAY", None)
    return subprocess.Popen(command, stdin=subprocess.DEVNULL, env=env, start_new_session=True)


def status():
    usb = Path("/sys/bus/usb/devices")
    devices = [file.read_text(errors="replace").strip() for file in usb.glob("*/product")
               if file.exists()]
    cards_file = Path("/proc/asound/cards")
    cards = cards_file.read_text(errors="replace") if cards_file.exists() else ""
    return {
        "active": active[0] if active and group_alive(active[1]) else None,
        "desktop": bool(os.environ.get("DISPLAY")),
        "devices": devices,
        "usbAudio": "usb" in cards.lower(),
    }


class Dashboard(BaseHTTPRequestHandler):
    def reply(self, code, body, content_type="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def json(self, code, **data):
        self.reply(code, json.dumps(data).encode())

    def valid_host(self):
        return self.headers.get("Host") == ORIGIN.removeprefix("http://")

    def do_GET(self):
        if not self.valid_host():
            return self.json(403, message="Open the dashboard from its local address.")
        if self.path == "/status":
            return self.json(200, **status(), battery=battery_status(), wifi=wifi_status())
        if self.path not in FILES:
            return self.json(404, message="Page unavailable.")
        filename, content_type = FILES[self.path]
        content = (ASSETS / filename).read_bytes()
        if self.path == "/":
            content = content.replace(b"__LAUNCH_TOKEN__", TOKEN.encode())
        self.reply(200, content, content_type)

    def do_POST(self):
        global active
        if (not self.valid_host() or self.headers.get("Origin") != ORIGIN
                or not secrets.compare_digest(self.headers.get("X-Launch-Token", ""), TOKEN)):
            return self.json(403, message="Reload the local dashboard and try again.")
        if self.path.startswith("/control/"):
            return self.control(self.path.removeprefix("/control/"))
        action = self.path.removeprefix("/launch/")
        if self.path != f"/launch/{action}" or action not in APPS:
            return self.json(404, message="This app is unavailable.")
        label, executable = APPS[action]
        current = status()
        if current["active"]:
            return self.json(409, message=f"Close {current['active']} to release the receiver.")
        if not current["desktop"]:
            return self.json(503, message="Start the launcher from the Pi desktop session.")
        try:
            command = [executable]
            if action == "listen":
                prepare_profile()
                command.extend(["--root", str(PROFILE)])
            process = launch(command)
        except OSError:
            return self.json(503, message=f"Could not start {label}. Check its installation.")
        active = (label, process)
        self.json(200, message=f"Starting {label}. Close its window to return to the dashboard.")


    def control(self, action):
        global active, exit_requested
        if action in {"stop", "exit"}:
            if active and group_alive(active[1]) and not stop_group(active[1]):
                return self.json(503, message="The managed app group is still present. Try Stop apps again.")
            active = None
            if action == "exit":
                exit_requested = browser is not None
                return self.json(200, message="Returning to desktop." if browser else "Close this browser window to exit.")
            return self.json(200, message="Managed apps stopped.")
        if action not in {"front", "minimize"}:
            return self.json(404, message="Control unavailable.")
        process = browser if action == "minimize" else active[1] if active else None
        if process is None or not group_alive(process):
            return self.json(409, message="No managed window is open for that action.")
        try:
            if change_window(process.pid, minimize=action == "minimize"):
                message = "App is in front." if action == "front" else "Dashboard sent to the taskbar."
                return self.json(200, message=message)
            if action == "front" and browser and group_alive(browser):
                if change_window(browser.pid, minimize=True):
                    return self.json(200, message="Focus was unavailable. Dashboard sent to the taskbar to uncover the app.")
        except (OSError, subprocess.SubprocessError):
            return self.json(503, message="Window controls unavailable. Use the desktop taskbar.")
        return self.json(503, message="Could not find or activate the window. Use the desktop taskbar.")


if __name__ == "__main__":
    with HTTPServer(ADDRESS, Dashboard) as server:
        print(f"Touchscreen SDR dashboard at {ORIGIN}", flush=True)
        server.timeout = 0.5
        if "--desktop" in sys.argv:
            browser = launch([
                "/usr/bin/chromium", "--ozone-platform=x11", "--no-first-run",
                f"--user-data-dir={ASSETS.parent / '.chromium-profile'}",
                f"--app={ORIGIN}/", "--start-maximized",
            ])
        try:
            while not exit_requested and (browser is None or browser.poll() is None):
                server.handle_request()
        except KeyboardInterrupt:
            pass
        finally:
            if active and group_alive(active[1]):
                stop_group(active[1])
            if browser and group_alive(browser):
                stop_group(browser)

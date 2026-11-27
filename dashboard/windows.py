"""Manage dashboard-owned X11 windows, including under XWayland."""

import ctypes as c
import os
import re
import subprocess
import time


class ClientMessage(c.Structure):
    _fields_ = [
        ("type", c.c_int), ("serial", c.c_ulong), ("send_event", c.c_int),
        ("display", c.c_void_p), ("window", c.c_ulong), ("message_type", c.c_ulong),
        ("format", c.c_int), ("data", c.c_long * 5),
    ]


class Event(c.Union):
    _fields_ = [("message", ClientMessage), ("padding", c.c_long * 24)]


def property_text(window, name):
    return subprocess.run(
        ["xprop", *window.split(), name], capture_output=True, text=True, timeout=1, check=False,
    ).stdout


def find_window(group):
    windows = re.findall(r"0x[0-9a-f]+", property_text("-root", "_NET_CLIENT_LIST_STACKING"))
    for window in reversed(windows):
        match = re.search(r"=\s*(\d+)", property_text("-id " + window, "_NET_WM_PID"))
        if match:
            try:
                if os.getpgid(int(match[1])) == group:
                    return int(window, 16)
            except ProcessLookupError:
                continue
    return None


def change_window(group, minimize=False):
    window = find_window(group)
    if window is None:
        return False
    x11 = c.CDLL("libX11.so.6")
    signatures = {
        "XOpenDisplay": (c.c_void_p, [c.c_char_p]),
        "XDefaultRootWindow": (c.c_ulong, [c.c_void_p]),
        "XDefaultScreen": (c.c_int, [c.c_void_p]),
        "XInternAtom": (c.c_ulong, [c.c_void_p, c.c_char_p, c.c_int]),
        "XIconifyWindow": (c.c_int, [c.c_void_p, c.c_ulong, c.c_int]),
        "XSendEvent": (c.c_int, [c.c_void_p, c.c_ulong, c.c_int, c.c_long, c.POINTER(Event)]),
        "XCloseDisplay": (c.c_int, [c.c_void_p]),
    }
    for name, (result, arguments) in signatures.items():
        function = getattr(x11, name)
        function.restype, function.argtypes = result, arguments
    display = x11.XOpenDisplay(None)
    if not display:
        return False
    try:
        if minimize:
            return bool(x11.XIconifyWindow(display, window, x11.XDefaultScreen(display)))
        event = Event()
        event.message = ClientMessage(
            type=33, display=display, window=window, format=32,
            message_type=x11.XInternAtom(display, b"_NET_ACTIVE_WINDOW", 0),
            data=(c.c_long * 5)(2, 0, 0, 0, 0),
        )
        root = x11.XDefaultRootWindow(display)
        requested = x11.XSendEvent(display, root, 0, (1 << 19) | (1 << 20), c.byref(event))
    finally:
        x11.XCloseDisplay(display)

    if not requested:
        return False
    for _ in range(5):
        active = re.search(r"0x[0-9a-f]+", property_text("-root", "_NET_ACTIVE_WINDOW"))
        if active and int(active[0], 16) == window:
            return True
        time.sleep(0.06)
    return False

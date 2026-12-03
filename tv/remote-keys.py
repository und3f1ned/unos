#!/usr/bin/env python3
"""Remaps keys of a remote in its evdev keymap (EVIOCSKEYCODE_V2), for a TV web app:
OK (KEY_SELECT) -> Enter, Back (KEY_BACK) -> Esc, the mic (KEY_VOICECOMMAND, which has no
keysym, so that WebKit gives it as Unidentified) -> KEY_SEARCH (BrowserSearch, yt-keys.js).
Without --apply it only prints the entries.
The kernel keeps the change until the device disconnects; nothing is written to disk.

    remote-keys.py [--apply] [name substring, default: "Remote"]
"""
import fcntl
import glob
import os
import struct
import sys

EVIOCGKEYCODE_V2 = 0x80284504
EVIOCSKEYCODE_V2 = 0x40284504
BY_INDEX = 1
REMAP = {353: 28, 158: 1, 582: 217}  # SELECT -> ENTER, BACK -> ESC, VOICECOMMAND -> SEARCH
WATCH = {353: "SELECT", 158: "BACK", 127: "COMPOSE", 102: "HOME", 172: "HOMEPAGE", 28: "ENTER", 1: "ESC",
         582: "VOICECOMMAND", 217: "SEARCH"}


def EVIOCGNAME(n):
    return 0x80004506 | (n << 16)


apply = "--apply" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
want = args[0] if args else "Remote"
fmt = "BBHI32s"
for path in sorted(glob.glob("/dev/input/event*")):
    fd = os.open(path, os.O_RDWR)
    try:
        name = fcntl.ioctl(fd, EVIOCGNAME(256), bytes(256)).split(b"\0")[0].decode(errors="replace")
        if want not in name:
            continue
        i = 0
        while True:
            try:
                buf = fcntl.ioctl(fd, EVIOCGKEYCODE_V2, struct.pack(fmt, BY_INDEX, 0, i, 0, bytes(32)))
            except OSError:
                break
            _, ln, _, code, sc = struct.unpack(fmt, buf)
            if code in WATCH:
                scan = sc[:ln]
                print(f"{path} {name}: index {i} scancode {scan.hex()} -> {code} {WATCH[code]}")
                if apply and code in REMAP:
                    fcntl.ioctl(fd, EVIOCSKEYCODE_V2, struct.pack(fmt, 0, ln, 0, REMAP[code], sc))
                    print(f"  remapped to {REMAP[code]} {WATCH[REMAP[code]]}")
            i += 1
    finally:
        os.close(fd)

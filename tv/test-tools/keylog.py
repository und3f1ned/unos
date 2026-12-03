#!/usr/bin/env python3
"""Logs what the input devices other than the board's own send, for N s: each key press with its
HID scancode (MSC_SCAN), mouse buttons, and bursts of movement (REL/ABS) as one line."""
import os
import select
import struct
import sys
import time

SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 600
SKIP = ("spacemit pwrkey", "Headset Jack")
EVENT = struct.Struct("llHHi")
devs = {}
with open("/proc/bus/input/devices") as f:
    blocks = f.read().strip().split("\n\n")
for b in blocks:
    name = next((line.split("=", 1)[1].strip('"') for line in b.splitlines() if line.startswith("N:")), "")
    h = next((line for line in b.splitlines() if line.startswith("H:")), "")
    ev = [x for x in h.split("=", 1)[1].split() if x.startswith("event")]
    if ev and not any(s in name for s in SKIP):
        devs[os.open("/dev/input/" + ev[0], os.O_RDONLY | os.O_NONBLOCK)] = f"{ev[0]} {name}"
        print("listening", ev[0], name, flush=True)
scan, moves, end = {}, {}, time.time() + SECONDS
def flush_moves(now):
    for fd, (n, t0, t1) in list(moves.items()):
        if now - t1 > 0.7:
            print(f"{time.strftime('%H:%M:%S', time.localtime(t0))} {devs[fd]}: movement, {n} events", flush=True)
            del moves[fd]
while time.time() < end:
    r = select.select(list(devs), [], [], 0.3)[0]
    now = time.time()
    for fd in r:
        data = os.read(fd, EVENT.size * 64)
        for off in range(0, len(data) - EVENT.size + 1, EVENT.size):
            _, _, typ, code, value = EVENT.unpack_from(data, off)
            if typ == 4 and code == 4:
                scan[fd] = value & 0xffffffff
            elif typ == 1:
                if value != 2:
                    print(f"{time.strftime('%H:%M:%S')} {devs[fd]}: key {code} {'down' if value else 'up'} scan {scan.get(fd, 0):#x}", flush=True)
                scan.pop(fd, None)
            elif typ in (2, 3):
                n, t0, _ = moves.get(fd, (0, now, now))
                moves[fd] = (n + 1, t0, now)
    flush_moves(now)
flush_moves(time.time() + 1)
print("done", flush=True)

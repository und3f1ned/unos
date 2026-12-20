#!/usr/bin/env python3
"""Test only: kioskkey.py DEVICE CODE[:HOLD_S] ... presses keys on an input device (writes events to it)."""
import struct
import sys
import time


def main():
    with open(sys.argv[1], "wb", buffering=0) as dev:
        def ev(t, c, v):
            dev.write(struct.pack("qqHHi", 0, 0, t, c, v))

        for a in sys.argv[2:]:
            if a.startswith("sleep"):
                time.sleep(float(a[5:]))
                continue
            if a.startswith("rel"):  # relX,Y
                x, y = map(int, a[3:].split(","))
                ev(2, 0, x)
                ev(2, 1, y)
                ev(0, 0, 0)
                time.sleep(0.02)
                continue
            code, _, hold = a.partition(":")
            ev(1, int(code), 1)
            ev(0, 0, 0)
            time.sleep(float(hold or 0.08))
            ev(1, int(code), 0)
            ev(0, 0, 0)
            time.sleep(0.6)


main()

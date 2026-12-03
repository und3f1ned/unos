#!/usr/bin/env python3
"""Test only: drm-shot.py OUT.ppm [SCALE] writes the primary plane's framebuffer (XR24/AR24) of
/dev/dri/card0 (the RK3588's plane Esmart0-win0), scaled down by SCALE (default 4), as a PPM. Needs root
(CAP_SYS_ADMIN)."""
import fcntl
import mmap
import os
import re
import struct
import sys


def iowr(nr, size):
    return (3 << 30) | (size << 16) | (ord("d") << 8) | nr


out, scale = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
with open("/sys/kernel/debug/dri/0/state") as f:
    state = f.read()
m = re.search(r"plane\[\d+\]: Esmart0-win0\n\tcrtc=\S+\n\tfb=(\d+)", state)
fb_id = int(m.group(1))
fd = os.open("/dev/dri/card0", os.O_RDWR)
fmt = "17I4x4Q"
buf = bytearray(struct.pack(fmt, fb_id, *([0] * 16), 0, 0, 0, 0))
fcntl.ioctl(fd, iowr(0xCE, struct.calcsize(fmt)), buf)
v = struct.unpack(fmt, buf)
w, h, handle, pitch, off = v[1], v[2], v[5], v[9], v[13]
pb = bytearray(struct.pack("IIi", handle, os.O_RDWR | os.O_CLOEXEC, -1))
fcntl.ioctl(fd, iowr(0x2D, 12), pb)
dfd = struct.unpack("IIi", pb)[2]
mm = mmap.mmap(dfd, off + pitch * h, mmap.MAP_SHARED, mmap.PROT_READ)
rows = []
for y in range(0, h, scale):
    line = mm[off + y * pitch: off + y * pitch + w * 4]
    px = line[0::4 * scale], line[1::4 * scale], line[2::4 * scale]  # B, G, R
    rows.append(bytes(b for t in zip(px[2], px[1], px[0]) for b in t))
with open(out, "wb") as f:
    f.write(b"P6 %d %d 255\n" % (len(rows[0]) // 3, len(rows)))
    f.writelines(rows)
print(out, w, h, "fb", fb_id)

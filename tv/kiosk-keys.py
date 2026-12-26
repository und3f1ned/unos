#!/usr/bin/env python3
"""The keys of unos-kiosk that are not the page's. Reads every input device without grabbing it, so
the page still gets every key, and acts on these:
  Home (KEY_HOME, KEY_HOMEPAGE), or Back held for a second: Cog ends, and unos-kiosk.sh starts it
      again at the menu;
  Power: the screen goes off. Cog ends, and unos-kiosk.sh runs kiosk-blank, which turns the display off,
      while /tmp/unos-kiosk/screen-off exists. Any key turns it on again, at the menu. With
      UNOS_KIOSK_POWER=host (the kitchen PC, unos-kiosk-host.sh) Power is the host's: its logind suspends it, and the
      kiosk is as it was when the host wakes. With it too, any key or move touches /data/input (at
      most every 10 s), the last input that the host's sleep timer counts from;
  VOL+ / VOL- / mute: the sound's level, 0 to MAX_LEVEL %: above 100 it amplifies, for a film's 5.1
      sound, quiet once mixed down to stereo (ADR-0532). It goes to /tmp/unos-kiosk/volume ("level
      muted"), which kioskaudiosink follows, and is kept in /data/volume;
  the air mouse (a remote's mouse mode): Cog's cursor, always on the screen, goes to its corner
      after 3 s without moving, and when Cog starts.
Messages for the screen (the level) go to /tmp/unos-kiosk/osd, which kioskext shows in the page.
The devices are read once: unos-kiosk restarts the container when they change."""
import fcntl
import glob
import json
import os
import select
import signal
import struct
import subprocess
import time

RUN, DATA = "/tmp/unos-kiosk", "/data"
EV_SYN, EV_KEY, EV_REL = 0, 1, 2
KEY_ESC, KEY_HOME, KEY_MUTE, KEY_VOLUMEDOWN, KEY_VOLUMEUP, KEY_POWER, KEY_BACK, KEY_HOMEPAGE = \
    1, 102, 113, 114, 115, 116, 158, 172
HOME, BACK = {KEY_HOME, KEY_HOMEPAGE}, {KEY_ESC, KEY_BACK}
BACK_HOLD, STEP, PARK_AFTER = 1.0, 5, 3.0
MAX_LEVEL = 150
POWER_IS_HOSTS = os.environ.get("UNOS_KIOSK_POWER") == "host"
SKIP = ("spacemit pwrkey", "Headset Jack", "rk805 pwrkey", "bt-powerkey", "rk-headset")  # the boards' own
EVENT = struct.Struct("llHHi")  # struct input_event on a 64-bit kernel
INJECT = struct.Struct("qqHHi")


def ioc_read(nr, size):
    return (2 << 30) | (size << 16) | (ord("E") << 8) | nr


def name_of(fd):
    return fcntl.ioctl(fd, ioc_read(0x06, 256), bytes(256)).split(b"\0")[0].decode(errors="replace")


def has_rel_xy(fd):
    bits = fcntl.ioctl(fd, ioc_read(0x20 + EV_REL, 8), bytes(8))
    return bits[0] & 3 == 3


def is_rc(path, sysfs="/sys/class/input"):
    """An rc-core device: an HDMI port's CEC (a Raspberry Pi's) or an IR receiver. It claims X and Y
    moves for a remote's mouse keys, and is no mouse."""
    return "/rc/rc" in os.path.realpath(f"{sysfs}/{os.path.basename(path)}/device")


def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def log(*a):
    print("kiosk-keys:", *a, flush=True)


class Keys:
    def __init__(self):
        os.makedirs(RUN, exist_ok=True)
        self.fds, self.mice = {}, []
        for path in sorted(glob.glob("/dev/input/event*")):
            try:
                fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
                name = name_of(fd)
            except OSError:
                continue
            if any(s in name for s in SKIP):
                os.close(fd)
                continue
            self.fds[fd] = name
            if has_rel_xy(fd) and not is_rc(path):
                try:
                    self.mice.append(os.open(path, os.O_WRONLY))
                except OSError:
                    pass
        self.level, self.muted = 100, False
        try:
            with open(f"{DATA}/volume") as f:
                level, muted = f.read().split()
            self.level, self.muted = max(0, min(MAX_LEVEL, int(level))), muted == "1"
        except (OSError, ValueError):
            pass
        self.save_volume()
        self.back_down = {}  # (fd, code) -> when it went down, None once it acted
        self.toggled = self.stepped = 0.0
        self.moved = self.ignore_moves = self.touched = 0.0
        self.parked, self.park_at, self.cog = True, [], None
        log("devices:", ", ".join(sorted(set(self.fds.values()))), "| mice:", len(self.mice))

    # the screen
    def off(self):
        return os.path.exists(f"{RUN}/screen-off")

    def to_menu(self):
        log("to the menu")
        subprocess.run(["pkill", "-x", "cog"], check=False)

    def screen(self, on):
        if on:
            log("screen on")
            try:
                os.unlink(f"{RUN}/screen-off")
            except FileNotFoundError:
                pass
            subprocess.run(["pkill", "-x", "kiosk-blank"], check=False)
        else:
            log("screen off")
            open(f"{RUN}/screen-off", "w").close()
            subprocess.run(["pkill", "-x", "cog"], check=False)

    # the sound
    def save_volume(self):
        text = f"{self.level} {int(self.muted)}\n"
        write_atomic(f"{RUN}/volume", text)
        try:
            write_atomic(f"{DATA}/volume", text)
        except OSError as e:
            log("cannot keep the level:", e)

    def volume(self, code):
        if code == KEY_MUTE:
            self.muted = not self.muted
        else:
            self.muted = False
            self.level = max(0, min(MAX_LEVEL, self.level + (STEP if code == KEY_VOLUMEUP else -STEP)))
        self.save_volume()
        msg = {"text": "Без звука", "bar": 0}
        if not self.muted:
            msg = {"text": f"Громкость {self.level}%", "bar": self.level * 100 // MAX_LEVEL}
        write_atomic(f"{RUN}/osd", json.dumps(msg, ensure_ascii=False))

    # Cog's cursor: as far right and down as it goes, the arrow's tip on the last pixel
    def park(self):
        self.ignore_moves = time.time() + 0.5
        for fd in self.mice[:1]:
            try:
                os.write(fd, INJECT.pack(0, 0, EV_REL, 0, 30000) + INJECT.pack(0, 0, EV_REL, 1, 30000) +
                         INJECT.pack(0, 0, EV_SYN, 0, 0))
            except OSError as e:
                log("cannot move the cursor:", e)
        self.parked = True

    def cog_pid(self):
        for p in os.listdir("/proc"):
            if p.isdigit():
                try:
                    with open(f"/proc/{p}/comm") as f:
                        if f.read().strip() == "cog":
                            return p
                except OSError:
                    pass
        return None

    def key(self, fd, code, value, now):
        if value == 1 and self.off():
            if now - self.toggled > 1.0:  # not the Power press that turned it off
                self.toggled = now
                self.screen(True)
            return
        if code in (KEY_VOLUMEUP, KEY_VOLUMEDOWN) and (value == 1 or (value == 2 and now - self.stepped >= 0.15)):
            self.stepped = now  # a held key: a step every 0.15 s, not at the repeat's 30 a second
            self.volume(code)
        elif code == KEY_MUTE and value == 1:
            self.volume(code)
        elif code == KEY_POWER and value == 1 and not POWER_IS_HOSTS and now - self.toggled > 1.0:
            self.toggled = now
            self.screen(False)
        elif code in HOME and value == 1:
            self.to_menu()
        elif code in BACK:
            if value == 1:
                self.back_down[(fd, code)] = now
            elif value == 0:
                self.back_down.pop((fd, code), None)

    def tick(self, now):
        for k, t in list(self.back_down.items()):
            if t is not None and now - t >= BACK_HOLD:
                self.back_down[k] = None
                if not self.off():
                    self.to_menu()
        if not self.mice:
            return
        pid = self.cog_pid()
        if pid != self.cog:
            self.cog = pid
            if pid:  # once Cog has its devices open, and again in case it was slow
                self.park_at = [now + 3, now + 8]
        if self.park_at and now >= self.park_at[0]:
            self.park_at.pop(0)
            self.park()
        elif not self.parked and now - self.moved >= PARK_AFTER:
            self.park()

    def run(self):
        while self.fds:
            ready = select.select(list(self.fds), [], [], 0.25)[0]
            now = time.time()
            for fd in ready:
                try:
                    data = os.read(fd, EVENT.size * 64)
                except OSError:
                    del self.fds[fd]
                    continue
                for off in range(0, len(data) - EVENT.size + 1, EVENT.size):
                    _, _, typ, code, value = EVENT.unpack_from(data, off)
                    if typ == EV_KEY:
                        self.key(fd, code, value, now)
                        self.input(now)
                    elif typ == EV_REL and now > self.ignore_moves:  # not the cursor's parking
                        self.moved, self.parked = now, False
                        self.input(now)
            self.tick(now)

    def input(self, now):
        if POWER_IS_HOSTS and now - self.touched >= 10:
            self.touched = now
            try:
                open(f"{DATA}/input", "a").close()
                os.utime(f"{DATA}/input")
            except OSError:
                pass


signal.signal(signal.SIGTERM, lambda *_: os._exit(0))
Keys().run()

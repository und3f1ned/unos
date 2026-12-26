"""The HDMI kiosk of tv/ (ADR-0510): what its files promise, checked on this machine.

- kiosk-media.py, the menu's and the player's web server, runs here against a folder of its own: it
  lists and serves only what is below its media root and its www folder (a path or a link that
  leaves them is a 404), hides the names it should, serves videos only, answers Range requests and
  turns a .srt into WebVTT; it listens on 127.0.0.1 only and answers only its own Host (ADR-0511).
  Its network shares (ADR-0512) run over a fake SMB layer: the hosts of the LAN that answer a
  unicast mDNS query for _smb._tcp, or whose port 445 accepts, by their name in DNS, with real UDP
  and TCP exchanges on the loopback, the shares that open as guest, their folders and videos under
  the same rules, case-insensitive, and Range requests. A film waits for a share that stops
  answering and goes on where it stood (ADR-0535).
  The SMB layer itself runs against a stand-in of python3-smbc.
- The player of www/videos.html runs with node, in a stand-in of its page: what it does when a film
  is over, and when the film's share does not answer (ADR-0535). Without node the tests skip.
- unos-kiosk-host.sh, the host's `/usr/local/sbin/unos-kiosk`, runs with a fake docker and ip: `start` with
  every argument of its `docker run` checked (the pools read-only with what the player hides
  covered, no port published, no privilege, the device nodes of the K1, the host's LAN), `stop`
  and the usage; the RK3588's and the PC's branches of `start` are read from the script, and the
  Raspberry Pi's runs against a fake of its device nodes and sysfs (ADR-0521). `watch` runs on a
  fake clock, for the PC's sleep timer (ADR-0513). The perl of `console`, which brings a console
  with its keyboard off to the front, runs with a spy for its ioctls.
- unos-kiosk.service, the udev rule 72-unos-kiosk-power.rules and the host files of the PC (tv/pc/) and of
  the Raspberry Pi (tv/pi/) are read as text.
- The four image recipes build from the same files and install the same SMB client, every file
  they copy is in tv/, and every source they fetch is pinned by its full commit (the base images'
  digests are test_deploy_scripts.py's, ADR-0305); the Raspberry Pi's takes Debian's packages
  alone, and its decoders' ranks and Cog's renderer are read as text.
- unos-kiosk.sh's loop runs in a shell whose cog and pkill only write down their calls, its choice of
  the sound card against a copy of asound.conf, its choice of Cog's cursor against copies of
  /proc/bus/input/devices, and its settings of an Intel GPU before Skylake against a fake
  /sys/class/drm (ADR-0525); kiosk-keys.py's is_rc runs against a fake sysfs.
- kioskaudiosink.c is read as text: the remote's level is on an element that playbin does not take
  for the page's volume, and a pause stops the sound card's stream (ADR-0530), with the headers for
  it in every image's build.
- kiosksubs.c is read as text: its tracer narrows the caps of uridecodebin alone to pictures and
  sound; unos-kiosk.sh loads it by the name it registers and turns WebKit's disk buffer of a film off,
  and every recipe builds the tracer into GST_PLUGIN_PATH (ADR-0531). Its hooks on a
  film's buffer (ADR-0534) run here, compiled with a stand-in of GStreamer's calls.
- The remote's highest level is the same in kiosk-keys.py and kioskaudiosink.c (ADR-0532).
- yt-keys.js's answers to YouTube's capability queries, HDR's refused, run with node, in a stand-in
  of the page's window: without node the tests skip. So does yt-seek.js, the Raspberry Pi's seek
  of YouTube to a keyframe (ADR-0522), in a stand-in of a media element and its MediaSource, fed
  fMP4 boxes made here; that only the Pi's image runs it is read from kioskext.c and the recipes.
- test-tools/make-edid.py's EDIDs, for a display that gives none (ADR-0521), are parsed here.

Nothing here runs a container, Cog or the boards' hardware: those are the device's (ADR-0018).
"""

from __future__ import annotations

import ast
import configparser
import errno
import http.client
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import socket
import stat
import struct
import subprocess
import sys
import threading
import time
import types
from collections.abc import Iterator
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
TV = REPO / "tv"
HOST_SCRIPT = TV / "unos-kiosk-host.sh"
MEDIA_SERVER = TV / "kiosk-media.py"


def _media_module():
    spec = importlib.util.spec_from_file_location("kiosk_media", MEDIA_SERVER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MEDIA = _media_module()


# kiosk-media.py

@pytest.fixture
def pools(tmp_path: Path) -> Path:
    """A media root with one pool, `data`, and a file and a folder outside it that links reach."""
    outside = tmp_path / "outside"
    (outside / "private").mkdir(parents=True)
    (outside / "secret.mp4").write_bytes(b"SECRET")
    (outside / "private" / "film.mp4").write_bytes(b"PRIVATE")
    root = tmp_path / "media"
    movies = root / "data" / "Movies"
    movies.mkdir(parents=True)
    (movies / "a.mkv").write_bytes(b"0123456789")
    (movies / "a.srt").write_bytes("1\r\n00:00:01,500 --> 00:00:02,000\r\nПривет\r\n".encode("cp1251"))
    (movies / "b 10.mp4").write_bytes(b"x")
    (movies / "b 9.mp4").write_bytes(b"x")
    (movies / "notes.txt").write_text("not a video")
    (movies / ".hidden.mp4").write_bytes(b"x")
    (root / "data" / "apps" / "photos").mkdir(parents=True)
    (root / "data" / "apps" / "photos" / "db.env").write_text("APP SECRET")
    (root / "data" / ".docker" / "volumes").mkdir(parents=True)
    (root / "data" / ".docker" / "volumes" / "secret").write_text("DOCKER SECRET")
    (root / "data" / "lost+found").mkdir()
    (root / "data" / "lost+found" / "f.mp4").write_bytes(b"LOST SECRET")
    (root / "data" / "Movies" / "apps").mkdir()  # hidden at any depth, as the container's view is
    (root / "data" / "Movies" / "apps" / "e.mp4").write_bytes(b"APP SECRET")
    # the copies of restores hold the pool's apps folder, an off-device one under its full path; a
    # volume holds UNOS's dot folders
    (root / "data" / "restore_1" / "apps" / "immich").mkdir(parents=True)
    (root / "data" / "restore_1" / "apps" / "immich" / "db.mp4").write_bytes(b"APP SECRET")
    (root / "data" / "restore_1" / "film.mp4").write_bytes(b"RESTORED SECRET")
    deep = root / "data" / "restored-20261203-101500" / "mnt" / "pools" / "data" / "apps" / "immich"
    deep.mkdir(parents=True)
    (deep / "db.mp4").write_bytes(b"APP SECRET")
    (root / "data" / "vol" / ".unos-iscsi").mkdir(parents=True)
    (root / "data" / "vol" / ".unos-iscsi" / "disk.mp4").write_bytes(b"DISK SECRET")
    (root / "data" / "vol" / "lost+found").mkdir()
    (root / "data" / "Series").mkdir()
    (root / "data" / "escape").symlink_to(outside / "private")
    (movies / "linked.mp4").symlink_to(outside / "secret.mp4")
    (movies / "docker.mp4").symlink_to(root / "data" / ".docker" / "volumes" / "secret")
    (movies / "c.mp4").write_bytes(b"x")
    (movies / "c.srt").symlink_to(outside / "secret.mp4")  # a subtitle that leads outside
    (movies / "d.mp4").write_bytes(b"x")
    (movies / "d.srt").symlink_to(root / "data" / ".docker" / "volumes" / "secret")
    return root


@pytest.fixture
def www(tmp_path: Path) -> Path:
    folder = tmp_path / "www"
    folder.mkdir()
    for page in ("menu.html", "videos.html", "tv.css"):
        shutil.copy(TV / "www" / page, folder / page)
    (tmp_path / "beside-www.txt").write_text("not served")
    return folder


class FakeSmb:
    """kiosk-media.py's SMB layer over a tree: {address: {share: folder}}, where a folder is a dict of
    names, a file is bytes and a share that needs a password is None; an address that is missing
    does not answer. It records each (address, share, path) it is asked for. The files of broken
    stop answering for good once their first bytes are read; those of gaps, {file: calls}, fail so
    many calls then, opens included, and answer again."""

    def __init__(self, hosts: dict) -> None:
        self.hosts, self.asked, self.broken, self.gaps = hosts, [], set(), {}

    def _node(self, host: str, share: str, rel: str):
        self.asked.append((host, share, rel))
        node = self.hosts.get(host, {}).get(share)
        if node is None:
            raise OSError(errno.EACCES, "access denied")
        for part in rel.split("/") if rel else []:
            if not isinstance(node, dict) or part not in node:
                raise OSError(errno.ENOENT, "no such file")
            node = node[part]
        return node

    def shares(self, host: str) -> list[str]:
        if host not in self.hosts:
            raise OSError("connection refused")
        return list(self.hosts[host])

    def opens(self, host: str, share: str) -> bool:
        try:
            return isinstance(self._node(host, share, ""), dict)
        except OSError:
            return False

    def listdir(self, host: str, share: str, rel: str) -> list[tuple[str, bool]]:
        node = self._node(host, share, rel)
        if not isinstance(node, dict):
            raise OSError("not a folder")
        return [(name, isinstance(child, dict)) for name, child in node.items()]

    def open(self, host: str, share: str, rel: str):
        node = self._node(host, share, rel)
        if not isinstance(node, bytes):
            raise OSError(errno.EISDIR, "not a file")
        file = (host, share, rel)
        if file in self.gaps:
            return _Gap(node, self.gaps, file), len(node)
        return (_Gone if file in self.broken else io.BytesIO)(node), len(node)


class _Gone(io.BytesIO):
    """A file of a host that stops answering once its first bytes are read."""

    def read(self, size=-1):
        if self.tell():
            raise OSError("the host does not answer")
        return super().read(min(size, 4))

    def close(self):
        raise OSError("the host does not answer")


class _Gap(io.BytesIO):
    """A file whose host stops answering once its first bytes are read, for gaps[file] calls."""

    def __init__(self, data, gaps, file):
        super().__init__(data)
        self.gaps, self.file, self.began = gaps, file, gaps.get("began", False)
        self.silent()

    def silent(self):
        if self.gaps.get("began") and self.gaps[self.file] > 0:
            self.gaps[self.file] -= 1
            raise TimeoutError(errno.ETIMEDOUT, "timed out")

    def read(self, size=-1):
        self.silent()
        self.gaps["began"] = True
        return super().read(min(size, 4))


SRT_CP1251 = "1\r\n00:00:01,500 --> 00:00:02,000\r\nПривет\r\n".encode("cp1251")


def _share_tree() -> dict:
    """Four hosts of the LAN: ZARYA with guest shares and what they hide, UGREEN-NAS with a share
    of Russian names, LOCKED whose only share needs a password, and GONE, which does not answer."""
    return {
        "192.0.2.10": {
            "Movies": {
                "a.mkv": b"0123456789", "a.srt": SRT_CP1251, "b 10.mp4": b"x", "b 9.mp4": b"x",
                "notes.txt": b"not a video", ".hidden.mp4": b"SECRET", "odd:name.mp4": b"STREAM SECRET",
                "Series": {"s01.mkv": b"x"},
                # hidden at any depth and in any case, as the pools' names are (ADR-0511, ADR-0512)
                "Apps": {"e.mp4": b"APP SECRET"}, ".snapshots": {"f.mp4": b"SNAPSHOT SECRET"},
                "LOST+FOUND": {"g.mp4": b"LOST SECRET"}, "Restore_1": {"h.mp4": b"RESTORED SECRET"},
                "restored-20261203": {"i.mp4": b"RESTORED SECRET"},
            },
            "Public": {},
            "Private": None,
            "IPC$": {}, "C$": {"x.mp4": b"ADMIN SECRET"},
            "apps": {"db.mp4": b"APP SECRET"}, ".hidden": {"y.mp4": b"SECRET"},
        },
        "192.0.2.20": {"Видео": {"фильм.mp4": b"x"}},
        "192.0.2.30": {"Home": None},
    }


FOUND = [("192.0.2.10", "ZARYA"), ("192.0.2.20", "UGREEN-NAS"), ("192.0.2.30", "LOCKED"), ("192.0.2.40", "GONE")]
LAN = "192.0.2.5/24"


@pytest.fixture
def smb() -> FakeSmb:
    return FakeSmb(_share_tree())


@pytest.fixture
def discovered() -> list[str]:
    """The LANs that discovery was asked to search, one per discovery."""
    return []


@pytest.fixture
def server(pools: Path, www: Path, smb: FakeSmb, discovered: list[str]) -> Iterator[tuple[str, int]]:
    def discover(lan):
        discovered.append(lan)
        return FOUND

    handler = type("Handler", (MEDIA.Handler,), {"root": os.path.realpath(pools), "www": os.path.realpath(www),
                                                 "net": MEDIA.Network(LAN, smb, discover=discover)})
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield httpd.server_address[:2]
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(5)


def _get(server: tuple[str, int], path: str, headers: dict[str, str] | None = None):
    """The status, headers and body of GET path, sent as written (no client-side normalisation)."""
    connection = http.client.HTTPConnection(*server, timeout=10)
    try:
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        return response.status, {k.lower(): v for k, v in response.getheaders()}, response.read()
    finally:
        connection.close()


def _names(server, path):
    status, _, body = _get(server, f"/api/list?path={path}")
    assert status == 200, body
    return [(entry["name"], entry["dir"]) for entry in json.loads(body)["entries"]]


def test_a_folder_lists_its_folders_and_videos_in_natural_order(server):
    assert _names(server, "") == [("data", True)]
    assert _names(server, "data") == [("escape", True), ("Movies", True), ("Series", True), ("vol", True)]
    assert _names(server, "data/vol") == []
    assert _names(server, "data/Movies") == [("a.mkv", False), ("b 9.mp4", False),
                                             ("b 10.mp4", False), ("c.mp4", False), ("d.mp4", False),
                                             ("docker.mp4", False), ("linked.mp4", False)]
    status, _, body = _get(server, "/api/list?path=data/Movies")
    a = json.loads(body)["entries"][0]
    assert status == 200 and a == {"name": "a.mkv", "dir": False, "size": 10, "subs": True}
    assert (json.loads(body)["path"], json.loads(body)["where"]) == ("data/Movies", ["data", "Movies"])
    assert json.loads(_get(server, "/api/list?path=")[2])["where"] == []


@pytest.mark.parametrize("path", ["..", "../outside", "data/../..", "data/escape", "%2e%2e", "/../outside",
                                  "data/Missing", "data/Movies/a.mkv", "data/.docker", "data/.docker/volumes",
                                  "data/apps", "data/apps/photos", "data/lost%2Bfound", "data/Movies/apps",
                                  "data/restore_1", "data/restore_1/apps", "data/restored-20261203-101500/mnt",
                                  "data/vol/.unos-iscsi", "data/vol/lost%2Bfound"])
def test_a_folder_outside_the_root_or_missing_is_not_listed(server, path):
    status, _, body = _get(server, f"/api/list?path={path}")

    assert status == 404 and json.loads(body) == {"error": "no such folder"}


def test_a_video_is_served_whole_and_by_ranges(server):
    status, headers, body = _get(server, "/media/data/Movies/a.mkv")
    assert (status, body, headers["content-type"], headers["accept-ranges"]) == (
        200, b"0123456789", "video/x-matroska", "bytes")

    assert _get(server, "/media/data/Movies/a.mkv", {"Range": "bytes=2-4"})[::2] == (206, b"234")
    assert _get(server, "/media/data/Movies/a.mkv", {"Range": "bytes=2-4"})[1]["content-range"] == "bytes 2-4/10"
    assert _get(server, "/media/data/Movies/a.mkv", {"Range": "bytes=7-"})[::2] == (206, b"789")
    assert _get(server, "/media/data/Movies/a.mkv", {"Range": "bytes=-3"})[::2] == (206, b"789")
    assert _get(server, "/media/data/Movies/a.mkv", {"Range": "bytes=8-99"})[::2] == (206, b"89")
    refused = _get(server, "/media/data/Movies/a.mkv", {"Range": "bytes=10-"})
    assert (refused[0], refused[1]["content-range"]) == (416, "bytes */10")


@pytest.mark.parametrize("path", ["/media/../outside/secret.mp4", "/media/%2e%2e/outside/secret.mp4",
                                  "/media/data/Movies/linked.mp4", "/media/data/escape/film.mp4",
                                  "/media/data/Movies", "/media/data/Movies/missing.mp4",
                                  "/media/data/.docker/volumes/secret", "/media/data/Movies/docker.mp4",
                                  "/media/data/apps/photos/db.env", "/media/data/Movies/.hidden.mp4", "/media/data/lost+found/f.mp4",
                                  "/media/data/Movies/apps/e.mp4", "/media/data/restore_1/apps/immich/db.mp4",
                                  "/media/data/restore_1/film.mp4",
                                  "/media/data/restored-20261203-101500/mnt/pools/data/apps/immich/db.mp4",
                                  "/media/data/vol/.unos-iscsi/disk.mp4", "/media/data/Movies/notes.txt",
                                  "/subs/data/Movies/c.mp4", "/subs/data/Movies/d.mp4",
                                  "/subs/data/.docker/volumes/secret", "/subs/data/Movies/missing.mkv"])
def test_nothing_outside_the_root_or_hidden_is_served(server, path):
    # What the lists hide is not served either: a dot name, apps, lost+found or a restored copy
    # anywhere in the real path, which covers Docker's data on the pool, the apps' folders, the
    # copies of restores that hold them deeper down, and UNOS's folders in a volume; nor is a file
    # that is no video (ADR-0511).
    status, _, body = _get(server, path)

    assert status == 404 and b"SECRET" not in body and b"PRIVATE" not in body and b"not a video" not in body


@pytest.mark.parametrize("host, status", [("127.0.0.1:{port}", 200), ("localhost:{port}", 200),
                                          ("attacker.example:{port}", 403), ("127.0.0.1", 403), ("", 403)])
def test_only_a_request_to_the_servers_own_host_is_answered(server, host, status):
    # A page of another site whose name leads to 127.0.0.1 sends its own name as Host: it reads
    # nothing, neither a list nor a video (ADR-0511).
    headers = {"Host": host.format(port=server[1])}
    for path in ("/api/list?path=data/Movies", "/media/data/Movies/a.mkv", "/", "/api/list?path=//",
                 "/media///192.0.2.10/Movies/a.mkv"):
        connection = http.client.HTTPConnection(*server, timeout=10)
        try:
            connection.putrequest("GET", path, skip_host=True)
            for name, value in headers.items():
                if value:
                    connection.putheader(name, value)
            connection.endheaders()
            response = connection.getresponse()
            assert response.status == status, path
            assert status == 200 or b"0123456789" not in response.read()
        finally:
            connection.close()


def test_a_name_with_a_digit_that_is_no_number_is_listed(server, pools):
    (pools / "data" / "Series" / "1\u00b22.mp4").write_bytes(b"x")
    (pools / "data" / "Series" / "1 2.mp4").write_bytes(b"x")

    assert _names(server, "data/Series") == [("1 2.mp4", False), ("1\u00b22.mp4", False)]


def test_subtitles_are_webvtt_from_utf8_or_cp1251(server, pools):
    status, headers, body = _get(server, "/subs/data/Movies/a.mkv")
    assert status == 200 and headers["content-type"] == "text/vtt; charset=utf-8"
    assert body.decode() == "WEBVTT\n\n1\n00:00:01.500 --> 00:00:02.000\nПривет\n"

    (pools / "data" / "Movies" / "a.srt").write_bytes("﻿1\n00:01:00,000 --> 00:01:01,250\nÉté\n".encode())
    assert _get(server, "/subs/data/Movies/a.mkv")[2].decode() == "WEBVTT\n\n1\n00:01:00.000 --> 00:01:01.250\nÉté\n"
    assert _get(server, "/subs/data/Movies/b%209.mp4")[0] == 404
    assert _get(server, "/subs/../outside/secret.mp4")[0] == 404


def test_the_pages_come_from_www_only(server, www):
    status, headers, body = _get(server, "/")
    assert status == 200 and body == (www / "menu.html").read_bytes() and headers["cache-control"] == "no-store"
    assert _get(server, "/tv.css")[1]["content-type"] == "text/css"
    for path in ("/../beside-www.txt", "/%2e%2e/beside-www.txt", "/missing.html", "/../media/data/Movies/a.mkv"):
        assert _get(server, path)[0] == 404, path


def test_the_server_listens_on_the_loopback_only():
    # The container publishes no port (unos-kiosk-host.sh), and the server binds 127.0.0.1 besides.
    binds = [node for node in ast.walk(ast.parse(MEDIA_SERVER.read_text()))
             if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "ThreadingHTTPServer"]
    assert len(binds) == 1
    address = binds[0].args[0]
    assert isinstance(address, ast.Tuple) and ast.literal_eval(address.elts[0]) == "127.0.0.1"


# kiosk-media.py's network shares (ADR-0512)

def _listing(server, path):
    status, _, body = _get(server, f"/api/list?path={path}")
    assert status == 200, body
    return json.loads(body)


def test_the_network_lists_the_hosts_that_have_a_share_open_to_guests(server, discovered):
    listing = _listing(server, "//")

    # LOCKED's only share needs a password and GONE does not answer: neither is listed
    assert listing == {"path": "//", "where": [], "entries": [
        {"name": "UGREEN-NAS", "dir": True, "host": True, "path": "//192.0.2.20"},
        {"name": "ZARYA", "dir": True, "host": True, "path": "//192.0.2.10"}]}
    assert discovered == [LAN]


def test_a_host_lists_its_shares_that_open_as_guest(server):
    listing = _listing(server, "//192.0.2.10")

    # not Private, which needs a password, nor the special shares (IPC$, C$), nor the hidden names
    assert listing == {"path": "//192.0.2.10", "where": ["ZARYA"], "entries": [
        {"name": "Movies", "dir": True}, {"name": "Public", "dir": True}]}


def test_a_share_lists_its_folders_and_videos_as_the_pools_do(server):
    listing = _listing(server, "//192.0.2.10/Movies")

    assert (listing["path"], listing["where"]) == ("//192.0.2.10/Movies", ["ZARYA", "Movies"])
    assert listing["entries"] == [
        {"name": "Series", "dir": True},
        {"name": "a.mkv", "dir": False, "subs": True},
        {"name": "b 9.mp4", "dir": False, "subs": False},
        {"name": "b 10.mp4", "dir": False, "subs": False}]
    assert _listing(server, "//192.0.2.10/Movies/Series")["where"] == ["ZARYA", "Movies", "Series"]
    assert _listing(server, "//192.0.2.20/%D0%92%D0%B8%D0%B4%D0%B5%D0%BE")["entries"] == [
        {"name": "фильм.mp4", "dir": False, "subs": False}]


@pytest.mark.parametrize("path", [
    "//192.0.2.99", "//192.0.2.30", "//192.0.2.40", "//ZARYA", "///192.0.2.10", "//192.0.2.10/",
    "//192.0.2.10/Private", "//192.0.2.10/IPC$", "//192.0.2.10/C$", "//192.0.2.10/apps", "//192.0.2.10/.hidden",
    "//192.0.2.10/movies", "//192.0.2.10//Movies", "//192.0.2.10/Movies/", "//192.0.2.10/Movies/Missing",
    "//192.0.2.10/Movies/a.mkv", "//192.0.2.10/Movies/Apps", "//192.0.2.10/Movies/apps",
    "//192.0.2.10/Movies/.snapshots", "//192.0.2.10/Movies/lost%2Bfound", "//192.0.2.10/Movies/restore_1",
    "//192.0.2.10/Movies/RESTORED-20261203", "//192.0.2.10/Movies/.", "//192.0.2.10/Movies/..",
    "//192.0.2.10/Movies/../C$", "//192.0.2.10/Movies/..%5CC$", "//192.0.2.10/Movies/x:y",
    "//192.0.2.10/Movies/a%00b"])
def test_nothing_the_network_does_not_list_is_listed(server, smb, path):
    # Only a host that discovery found, by its address, and only its shares that opened as guest;
    # below them nothing hidden, in any case, and no name that SMB would read as more than a name
    # (ADR-0512). What is refused by its name never reaches SMB.
    status, _, body = _get(server, f"/api/list?path={path}")

    assert status == 404 and json.loads(body) == {"error": "no such folder"}
    assert all(MEDIA.net_shown(name) for _, _, rel in smb.asked for name in rel.split("/") if rel)


def test_a_network_video_is_served_whole_and_by_ranges(server):
    video = "/media///192.0.2.10/Movies/a.mkv"
    status, headers, body = _get(server, video)
    assert (status, body, headers["content-type"], headers["accept-ranges"]) == (
        200, b"0123456789", "video/x-matroska", "bytes")

    assert _get(server, video, {"Range": "bytes=2-4"})[::2] == (206, b"234")
    assert _get(server, video, {"Range": "bytes=2-4"})[1]["content-range"] == "bytes 2-4/10"
    assert _get(server, video, {"Range": "bytes=7-"})[::2] == (206, b"789")
    assert _get(server, video, {"Range": "bytes=-3"})[::2] == (206, b"789")
    assert _get(server, video, {"Range": "bytes=8-99"})[::2] == (206, b"89")
    refused = _get(server, video, {"Range": "bytes=10-"})
    assert (refused[0], refused[1]["content-range"]) == (416, "bytes */10")
    assert _get(server, "/media///192.0.2.20/%D0%92%D0%B8%D0%B4%D0%B5%D0%BE/%D1%84%D0%B8%D0%BB%D1%8C%D0%BC.mp4")[::2] == (
        200, b"x")


@pytest.mark.parametrize("path", [
    "/media///192.0.2.10/Movies/.hidden.mp4", "/media///192.0.2.10/Movies/Apps/e.mp4",
    "/media///192.0.2.10/Movies/apps/e.mp4", "/media///192.0.2.10/Movies/.snapshots/f.mp4",
    "/media///192.0.2.10/Movies/LOST+FOUND/g.mp4", "/media///192.0.2.10/Movies/Restore_1/h.mp4",
    "/media///192.0.2.10/Movies/restored-20261203/i.mp4", "/media///192.0.2.10/Movies/odd:name.mp4",
    "/media///192.0.2.10/Movies/notes.txt", "/media///192.0.2.10/Movies/Series",
    "/media///192.0.2.10/Movies/missing.mp4", "/media///192.0.2.10/C$/x.mp4", "/media///192.0.2.10/apps/db.mp4",
    "/media///192.0.2.10/.hidden/y.mp4", "/media///192.0.2.10/Private/x.mp4", "/media///192.0.2.99/Movies/a.mkv",
    "/media///192.0.2.10/Movies/../C$/x.mp4", "/media///192.0.2.10/Movies/..%5CC$%5Cx.mp4",
    "/media///192.0.2.10/Movies", "/media///192.0.2.10", "/media///",
    "/subs///192.0.2.10/Movies/Apps/e.mp4", "/subs///192.0.2.10/C$/x.mp4", "/subs///192.0.2.10/Movies/b%209.mp4"])
def test_nothing_hidden_on_the_network_is_served(server, smb, path):
    status, _, body = _get(server, path)

    assert status == 404 and b"SECRET" not in body and b"not a video" not in body
    assert all(MEDIA.net_shown(name) for _, _, rel in smb.asked for name in rel.split("/") if rel)


@pytest.fixture
def quick(monkeypatch) -> None:
    """A film tries its share again at once, and gives it up after half a second."""
    monkeypatch.setattr(MEDIA, "NET_RETRY", 0.01, raising=False)
    monkeypatch.setattr(MEDIA, "NET_PATIENCE", 0.5, raising=False)


FILM = ("192.0.2.10", "Movies", "a.mkv")
FILM_URL = "/media///192.0.2.10/Movies/a.mkv"


def _share(server) -> str:
    """What the player's page is told of the share of the last film."""
    status, _, body = _get(server, "/api/film")
    assert status == 200, body
    return json.loads(body)["share"]


@pytest.mark.parametrize("calls", [1, 5])
@pytest.mark.parametrize("asked, status, body", [("", 200, b"0123456789"), ("bytes=2-", 206, b"23456789"),
                                                 ("bytes=1-7", 206, b"1234567")])
def test_a_film_goes_on_where_it_stood_when_its_share_answers_again(server, smb, quick, calls, asked, status, body):
    # WebKit takes an answer that breaks off for the film's end: a silent share must not break it (ADR-0535)
    smb.gaps[FILM] = calls

    assert _get(server, FILM_URL, {"Range": asked} if asked else {})[::2] == (status, body)
    assert smb.gaps[FILM] == 0 and _share(server) == "answers"


def test_a_film_starts_once_its_share_answers(server, smb, quick):
    # a jump asks for the film anew: while the share is silent, that request waits too
    smb.gaps.update({FILM: 5, "began": True})

    assert _get(server, FILM_URL, {"Range": "bytes=5-"})[::2] == (206, b"56789")


def test_the_page_is_told_that_a_films_share_is_waited_for_and_then_lost(server, smb, quick):
    smb.broken.add(FILM)
    assert _share(server) == "answers"  # no film yet

    connection = http.client.HTTPConnection(*server, timeout=10)
    try:
        connection.request("GET", FILM_URL)
        response = connection.getresponse()
        assert response.read(4) == b"0123" and _share(server) == "waiting"
        with pytest.raises(http.client.IncompleteRead):
            response.read()
    finally:
        connection.close()
    assert _share(server) == "lost"

    smb.broken.clear()
    assert _get(server, FILM_URL)[2] == b"0123456789" and _share(server) == "answers"


def test_a_jump_waits_for_a_share_that_is_back_before_its_files(server, smb, quick, monkeypatch):
    # a NAS that starts: its SMB server answers, and has no film yet that it had a moment ago
    assert _get(server, FILM_URL)[0] == 200
    movies = smb.hosts["192.0.2.10"]["Movies"]
    film, was, tries = movies.pop("a.mkv"), smb.open, []

    def starting(host, share, rel):
        tries.append(rel)
        if len(tries) == 4:
            movies["a.mkv"] = film
        return was(host, share, rel)

    monkeypatch.setattr(smb, "open", starting)
    assert _get(server, FILM_URL, {"Range": "bytes=5-"})[::2] == (206, b"56789") and len(tries) == 4


def test_a_film_of_a_share_that_does_not_come_back_does_not_start(server, smb, quick):
    smb.gaps.update({FILM: 10**9, "began": True})

    assert _get(server, FILM_URL)[0] == 503 and _share(server) == "lost"


def test_a_film_that_is_another_file_when_the_share_is_back_is_not_mixed_with_it(server, smb, quick, monkeypatch):
    smb.gaps[FILM] = 3
    was, films = smb.open, []

    def replaced(host, share, rel):
        smb.hosts["192.0.2.10"]["Movies"]["a.mkv"] = b"another film" if films else b"0123456789"
        films.append(rel)
        return was(host, share, rel)

    monkeypatch.setattr(smb, "open", replaced)
    with pytest.raises(http.client.IncompleteRead) as broken:
        _get(server, FILM_URL)
    assert broken.value.partial == b"0123" and _share(server) == "lost"


def test_nothing_is_asked_of_a_silent_share_once_the_player_left(server, smb, quick, monkeypatch):
    monkeypatch.setattr(MEDIA, "NET_PATIENCE", 60, raising=False)
    smb.broken.add(FILM)
    connection = http.client.HTTPConnection(*server, timeout=10)
    connection.request("GET", FILM_URL)
    response = connection.getresponse()
    assert response.read(4) == b"0123" and _share(server) == "waiting"
    response.close()
    connection.close()

    time.sleep(0.3)
    asked = len(smb.asked)
    time.sleep(0.3)
    assert len(smb.asked) == asked


def test_a_host_that_stops_answering_mid_video_ends_that_answer_only(server, smb, capsys, quick):
    smb.broken.add(("192.0.2.10", "Movies", "a.mkv"))

    connection = http.client.HTTPConnection(*server, timeout=10)
    try:
        connection.request("GET", "/media///192.0.2.10/Movies/a.mkv")
        response = connection.getresponse()
        assert response.status == 200
        with pytest.raises(http.client.IncompleteRead):
            response.read()
    finally:
        connection.close()

    assert _get(server, "/media///192.0.2.20/%D0%92%D0%B8%D0%B4%D0%B5%D0%BE/%D1%84%D0%B8%D0%BB%D1%8C%D0%BC.mp4")[0] == 200
    assert "Traceback" not in capsys.readouterr().err


def test_network_subtitles_are_webvtt(server):
    status, headers, body = _get(server, "/subs///192.0.2.10/Movies/a.mkv")

    assert status == 200 and headers["content-type"] == "text/vtt; charset=utf-8"
    assert body.decode() == "WEBVTT\n\n1\n00:00:01.500 --> 00:00:02.000\nПривет\n"


def test_a_network_subtitle_too_big_to_be_one_is_not_read(server, monkeypatch):
    monkeypatch.setattr(MEDIA, "NET_SUBS_MAX", len(SRT_CP1251) - 1)

    assert _get(server, "/subs///192.0.2.10/Movies/a.mkv")[0] == 404


def test_the_network_is_searched_again_only_for_its_list_and_after_a_while(smb):
    clock, searched = [1000.0], []
    net = MEDIA.Network(LAN, smb, discover=lambda lan: searched.append(lan) or FOUND, clock=lambda: clock[0])

    assert net.hosts() == net.hosts(MEDIA.DISCOVERY_TTL) == {
        "192.0.2.10": ("ZARYA", ["Movies", "Public"]), "192.0.2.20": ("UGREEN-NAS", ["Видео"])}
    clock[0] += MEDIA.DISCOVERY_TTL + 1
    net.hosts()  # a folder or a video of a share uses what the last search found
    assert searched == [LAN]
    net.hosts(MEDIA.DISCOVERY_TTL)  # the network's own list searches again once it is old
    assert searched == [LAN, LAN]


def test_without_a_lan_the_network_is_empty(smb):
    net = MEDIA.Network("", smb)

    assert net.hosts(MEDIA.DISCOVERY_TTL) == {}


# The search: unicast mDNS queries for _smb._tcp.local (RFC 6762 5.5, 6.7)

def _dns_name(*labels: bytes) -> bytes:
    return b"".join(bytes([len(label)]) + label for label in labels) + b"\0"


def _mdns_answer(ident: int, instance: bytes, service: tuple[bytes, ...] = (b"_smb", b"_tcp", b"local"),
                 flags: int = 0x8400) -> bytes:
    """A legacy unicast answer as avahi-daemon sends one: the question, then the PTR to the instance
    (compressed to the question's name), its TXT and SRV and the host's A record."""
    question = _dns_name(*service) + struct.pack(">HH", 12, 1)
    ptr_data = bytes([len(instance)]) + instance + b"\xc0\x0c"
    owner = bytes([len(instance)]) + instance + b"\xc0\x0c"
    records = [
        b"\xc0\x0c" + struct.pack(">HHIH", 12, 1, 10, len(ptr_data)) + ptr_data,
        owner + struct.pack(">HHIH", 16, 0x8001, 10, 1) + b"\0",
        owner + struct.pack(">HHIH", 33, 0x8001, 10, 14) + struct.pack(">HHH", 0, 0, 445) + b"\x05zarya\xc0\x16",
        b"\x05zarya\xc0\x16" + struct.pack(">HHIH", 1, 0x8001, 10, 4) + socket.inet_aton("192.0.2.10"),
    ]
    return struct.pack(">6H", ident, flags, 1, len(records), 0, 0) + question + b"".join(records)


# A DNS server's answer on port 5353 (a router's), as captured on the LAN: NXDOMAIN with the root's SOA.
ROUTER = (b"\x124\x80\x83\x00\x01\x00\x00\x00\x01\x00\x00\x04_smb\x04_tcp\x05local\x00\x00\x0c\x00\x01\x00\x00\x06"
          b"\x00\x01\x00\x01O\xef\x00@\x01a\x0croot-servers\x03net\x00\x05nstld\x0cverisign-grs\x03com\x00x\xc4$m"
          b"\x00\x00\x07\x08\x00\x00\x03\x84\x00\t:\x80\x00\x01Q\x80")


@pytest.mark.parametrize("packet, names", [
    (_mdns_answer(0x1234, b"ZARYA"), ["ZARYA"]),
    (_mdns_answer(0x1234, "Сервер у окна".encode()), ["Сервер у окна"]),
    (_mdns_answer(0x1234, b"bad\x00\x1b[2Jname"), ["bad[2Jname"]),
    (_mdns_answer(0x4321, b"ZARYA"), []),  # an answer to another query
    (_mdns_answer(0x1234, b"ZARYA", flags=0x0000), []),  # a query, not an answer
    (_mdns_answer(0x1234, b"ZARYA", flags=0x8403), []),  # an error
    (_mdns_answer(0x1234, b"PRINTER", service=(b"_ipp", b"_tcp", b"local")), []),
    (ROUTER, []),
    (_mdns_answer(0x1234, b"ZARYA")[:40], []),  # cut short
    (struct.pack(">6H", 0x1234, 0x8400, 0, 1, 0, 0) + b"\xc0\x0c" + struct.pack(">HHIH", 12, 1, 10, 2) + b"\xc0\x0c",
     []),  # a name that points at itself
])
def test_an_answer_names_the_smb_instances_it_holds(packet, names):
    assert MEDIA.smb_instances(packet, 0x1234) == names


@pytest.mark.parametrize("lan, count, first", [
    ("192.0.2.5/24", 253, "192.0.2.1"),
    ("192.0.2.130/25", 125, "192.0.2.129"),
    ("198.18.4.9/22", 253, "198.18.4.1"),  # a LAN bigger than a /24: only the /24 of the host's address,
    ("198.18.0.5/16", 253, "198.18.0.1"),  # so that the host's neighbour table holds every address asked
    ("192.0.2.5/32", 0, None), ("", 0, None), ("not a lan", 0, None), ("2001:db8::1/64", 0, None),
])
def test_the_search_asks_each_other_address_of_the_lan(lan, count, first):
    addresses = MEDIA.sweep(lan)

    assert len(addresses) == count and (addresses[0] if addresses else None) == first
    assert lan.split("/")[0] not in addresses


@pytest.fixture
def smb_port() -> Iterator[int]:
    """A TCP port of 127.0.0.1 that accepts, as a host's SMB port does."""
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen(8)
    try:
        yield listener.getsockname()[1]
    finally:
        listener.close()


@pytest.fixture
def closed_port() -> Iterator[int]:
    """A TCP and UDP port of 127.0.0.1 that refuses a connection and answers no query."""
    tcp, udp = socket.socket(socket.AF_INET, socket.SOCK_STREAM), socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    tcp.bind(("127.0.0.1", 0))  # bound and never listening: a connection is refused
    udp.bind(("127.0.0.1", tcp.getsockname()[1]))  # a query is received and never answered
    try:
        yield tcp.getsockname()[1]
    finally:
        tcp.close()
        udp.close()


def test_the_search_takes_the_answers_of_the_hosts_that_announce_smb(smb_port):
    responder = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    responder.bind(("127.0.0.1", 0))
    port = responder.getsockname()[1]
    queries = []

    def answer():
        data, client = responder.recvfrom(9000)
        queries.append(data)
        ident = struct.unpack(">H", data[:2])[0]
        responder.sendto(_mdns_answer(ident ^ 1, b"WRONG"), client)  # to another query: left out
        responder.sendto(_mdns_answer(ident, b"ZARYA"), client)

    thread = threading.Thread(target=answer, daemon=True)
    thread.start()
    try:
        # 127.0.0.2/30 holds 127.0.0.1 and 127.0.0.2, the host's own address, which is not asked
        found = MEDIA.discover("127.0.0.2/30", port=port, wait=1.0, smb_port=smb_port, name_of=lambda address: "from-dns")
    finally:
        thread.join(5)
        responder.close()

    assert found == [("127.0.0.1", "ZARYA")]  # its port accepts and DNS names it too: the name it announces
    assert len(queries) == 1 and queries[0][2:] == (
        b"\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00" + _dns_name(b"_smb", b"_tcp", b"local") + b"\x00\x0c\x00\x01")


def test_a_query_that_cannot_leave_does_not_hold_the_search_past_its_wait(monkeypatch):
    # A full send buffer, as a host outside a container fills it with the queries to addresses that
    # its neighbour table cannot resolve, blocks a send until the socket's timeout; an answer to a
    # query that left is still read.
    class Stuck:
        timeouts: list = []
        query = b""

        def __init__(self, *args):
            self.timeout, self.answered = None, False

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def settimeout(self, timeout):
            self.timeout = timeout
            Stuck.timeouts.append(timeout)

        def sendto(self, data, address):  # without a timeout, each send waits 0.1 s for room
            if not Stuck.query:
                Stuck.query = data  # the first query leaves
                return len(data)
            MEDIA.time.sleep(0.1 if self.timeout is None else self.timeout)
            raise BlockingIOError(35, "Resource temporarily unavailable") if self.timeout == 0 else TimeoutError()

        def recvfrom(self, size):
            if not self.answered:
                self.answered = True
                ident = struct.unpack(">H", Stuck.query[:2])[0]
                return _mdns_answer(ident, b"ZARYA"), ("192.0.2.1", 5353)
            MEDIA.time.sleep(self.timeout)
            raise TimeoutError()

    monkeypatch.setattr(MEDIA.socket, "socket", Stuck)
    started = MEDIA.time.monotonic()

    assert MEDIA.announced([f"192.0.2.{n}" for n in range(1, 254)], 5353, 0.4) == {"192.0.2.1": "ZARYA"}
    assert MEDIA.time.monotonic() - started < 0.4 + 0.3
    assert None not in Stuck.timeouts


def test_the_search_finds_the_hosts_whose_smb_port_accepts_by_their_name_in_dns(smb_port, closed_port):
    # A host whose port 5353 another responder holds (Home Assistant's), or one without avahi, such
    # as a Windows PC, answers no query; its SMB port accepts, and DNS names its address.
    looked_up = []

    found = MEDIA.discover("127.0.0.2/30", port=closed_port, wait=0.5, smb_port=smb_port,
                           name_of=lambda address: looked_up.append(address) or "bpi-f3")

    assert found == [("127.0.0.1", "bpi-f3")] and looked_up == ["127.0.0.1"]
    assert MEDIA.discover("127.0.0.2/30", port=closed_port, wait=0.5, smb_port=closed_port,
                          name_of=lambda address: "bpi-f3") == []  # neither answers nor accepts


def test_the_scan_and_the_lookups_run_while_the_search_waits_for_mdns(monkeypatch, closed_port):
    # A port that takes the whole scan's timeout to accept, and a DNS that takes most of the wait:
    # both within mDNS's wait, not after it.
    monkeypatch.setattr(MEDIA, "NAME_WAIT", 0)

    def accepts(address, port, timeout):
        MEDIA.time.sleep(timeout)
        return True

    def name_of(address):
        MEDIA.time.sleep(0.25)
        return "late-but-in-time"

    monkeypatch.setattr(MEDIA, "accepts", accepts)
    started = MEDIA.time.monotonic()

    found = MEDIA.discover("127.0.0.2/30", port=closed_port, wait=0.6, smb_port=445, name_of=name_of)

    assert found == [("127.0.0.1", "late-but-in-time")]  # the lookup started when the port accepted, at 0.3 s
    assert MEDIA.time.monotonic() - started < 0.6 + 0.2


def test_a_host_that_dns_does_not_name_in_time_is_listed_by_its_address(monkeypatch, smb_port, closed_port):
    monkeypatch.setattr(MEDIA, "NAME_WAIT", 0.2)
    late = threading.Event()

    def slow(address):
        late.wait(5)
        return "too-late"

    for name_of in (lambda address: None, slow):
        started = MEDIA.time.monotonic()
        found = MEDIA.discover("127.0.0.2/30", port=closed_port, wait=0.3, smb_port=smb_port, name_of=name_of)
        assert found == [("127.0.0.1", "127.0.0.1")]
        assert MEDIA.time.monotonic() - started < 0.3 + 0.2 + 0.4  # the wait, NAME_WAIT and some slack
    late.set()


@pytest.mark.parametrize("answer, name", [
    (("bpi-f3.lan", [], ["192.0.2.55"]), "bpi-f3"), (("DESKTOP-1A2B3C", [], []), "DESKTOP-1A2B3C"),
    (("bad\x1b[2J.lan", [], []), "bad[2J"), (("x" * 100 + ".lan", [], []), "x" * 64),
    ((".lan", [], []), None), (socket.herror(1, "Unknown host"), None), (socket.gaierror(-2, "Name unknown"), None),
])
def test_a_hosts_name_in_dns_is_the_first_label_of_its_address_s_name(monkeypatch, answer, name):
    def gethostbyaddr(address):
        assert address == "192.0.2.55"
        if isinstance(answer, OSError):
            raise answer
        return answer

    monkeypatch.setattr(MEDIA.socket, "gethostbyaddr", gethostbyaddr)

    assert MEDIA.dns_name("192.0.2.55") == name


def test_the_scan_tries_a_few_addresses_at_a_time_each_for_a_moment(monkeypatch):
    monkeypatch.setattr(MEDIA, "SCAN_PARALLEL", 3)
    lock, at_once, most, timeouts = threading.Lock(), [0], [0], []

    def accepts(address, port, timeout):
        with lock:
            at_once[0] += 1
            most[0] = max(most[0], at_once[0])
            timeouts.append((port, timeout))
        MEDIA.time.sleep(0.1)
        with lock:
            at_once[0] -= 1
        return address.endswith(("3", "7"))

    addresses = [f"192.0.2.{n}" for n in range(1, 11)]
    found = MEDIA.scan(addresses, 445, 2.0, accepts=accepts)

    assert found == ["192.0.2.3", "192.0.2.7"]  # in the order of the addresses
    assert most[0] == 3 and len(timeouts) == 10
    assert all(port == 445 and 0 < timeout <= MEDIA.SCAN_TIMEOUT for port, timeout in timeouts)


def test_the_scan_ends_within_its_wait_whatever_the_addresses_do(monkeypatch):
    monkeypatch.setattr(MEDIA, "SCAN_PARALLEL", 2)
    monkeypatch.setattr(MEDIA, "SCAN_TIMEOUT", 0.1)

    def hangs(address, port, timeout):
        MEDIA.time.sleep(timeout)  # an address where nothing answers: the connection's own timeout
        return False

    started = MEDIA.time.monotonic()
    assert MEDIA.scan([f"192.0.2.{n}" for n in range(1, 41)], 445, 0.25, accepts=hangs) == []
    assert MEDIA.time.monotonic() - started < 0.25 + 0.2


def test_a_whole_lan_is_scanned_while_the_search_waits_for_the_mdns_answers():
    # every address of the largest LAN searched, SCAN_PARALLEL at a time, each tried for SCAN_TIMEOUT
    rounds = -(-len(MEDIA.sweep("192.0.2.5/24")) // MEDIA.SCAN_PARALLEL)

    assert rounds * MEDIA.SCAN_TIMEOUT < MEDIA.MDNS_WAIT


def test_an_address_accepts_when_its_port_does(smb_port, closed_port):
    assert MEDIA.accepts("127.0.0.1", smb_port, 1) is True
    assert MEDIA.accepts("127.0.0.1", closed_port, 1) is False


@pytest.mark.skipif(sys.platform != "linux", reason="needs 127.0.0.3, which only Linux's loopback holds")
def test_an_answer_from_an_address_that_was_not_asked_is_left_out(closed_port):
    # 127.0.0.0/30 asks 127.0.0.1 only, not its own 127.0.0.2 nor 127.0.0.3, its broadcast address.
    asked, other = (socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(2))
    asked.bind(("127.0.0.1", 0))
    port = asked.getsockname()[1]
    other.bind(("127.0.0.3", port))

    def answer():
        data, client = asked.recvfrom(9000)
        ident = struct.unpack(">H", data[:2])[0]
        other.sendto(_mdns_answer(ident, b"INTRUDER"), client)

    thread = threading.Thread(target=answer, daemon=True)
    thread.start()
    try:
        found = MEDIA.discover("127.0.0.2/30", port=port, wait=1.0, smb_port=closed_port, name_of=lambda address: None)
    finally:
        thread.join(5)
        asked.close()
        other.close()

    assert found == []


# The SMB layer, against a stand-in of python3-smbc (pysmbc over libsmbclient)

class _Entry(types.SimpleNamespace):
    pass


@pytest.fixture
def fake_smbc(monkeypatch) -> types.SimpleNamespace:
    """A module `smbc` whose Context serves smb://192.0.2.10/ as libsmbclient lists it, and raises
    for anything else a RuntimeError, which pysmbc raises for an errno it has no class for. As
    libsmbclient 4.22 of Debian 13 does, it refuses every call with EINVAL, as a ValueError, while
    optionNoAutoAnonymousLogin is set: that option takes the guest's empty password for none."""
    class NoEntryError(RuntimeError):
        pass

    dirs = {
        "smb://192.0.2.10/": [_Entry(name="WORKGROUP", smbc_type=1), _Entry(name="Movies", smbc_type=3),
                              _Entry(name="Printer", smbc_type=4), _Entry(name="IPC$", smbc_type=6),
                              _Entry(name="My Films", smbc_type=3)],
        "smb://192.0.2.10/Movies": [_Entry(name=".", smbc_type=7), _Entry(name="a.mkv", smbc_type=8)],
        "smb://192.0.2.10/My%20Films/a%20b/c%23d": [_Entry(name=".", smbc_type=7), _Entry(name="..", smbc_type=7),
                                                    _Entry(name="Sub", smbc_type=7), _Entry(name="x.mkv", smbc_type=8),
                                                    _Entry(name="link", smbc_type=9)],
    }
    files = {"smb://192.0.2.10/Movies/a.mkv": (stat.S_IFREG | 0o644, b"0123456789"),
             "smb://192.0.2.10/Movies/Sub": (stat.S_IFDIR | 0o755, b"")}
    state = types.SimpleNamespace(contexts=[], opened=[], probed=[], NoEntryError=NoEntryError)

    class File:
        def __init__(self, mode, data):
            self.mode, self.data, self.at, self.closed = mode, data, 0, False

        def fstat(self):
            return (self.mode, 0, 0, 1, 0, 0, len(self.data), 0, 0, 0)

        def seek(self, offset, whence=0):
            self.at = offset
            return offset

        def read(self, size):
            chunk = self.data[self.at:self.at + size]
            self.at += len(chunk)
            return chunk

        def close(self):
            self.closed = True

    class Dir:
        def __init__(self, entries):
            self.entries = entries

        def getdents(self):
            return list(self.entries)

    class Context:
        def __init__(self, auth_fn=None):
            self.auth_fn, self.optionNoAutoAnonymousLogin, self.timeout, self.port = auth_fn, False, 20000, 0
            state.contexts.append(self)

        def refused(self):
            if self.optionNoAutoAnonymousLogin:
                raise ValueError(22, "Invalid argument")

        def opendir(self, url):
            state.opened.append(url)
            self.refused()
            if url not in dirs:
                raise NoEntryError(2, "No such file or directory")
            return Dir(dirs[url])

        def open(self, url, flags=os.O_RDONLY, mode=0):
            state.opened.append(url)
            self.refused()
            if url not in files or flags != os.O_RDONLY:
                raise NoEntryError(2, "No such file or directory")
            state.file = File(*files[url])
            return state.file

    def reachable(host):  # 192.0.2.10 accepts on port 445, 192.0.2.99 is gone
        state.probed.append(host)
        if host != "192.0.2.10":
            raise TimeoutError("timed out")

    monkeypatch.setitem(sys.modules, "smbc", types.SimpleNamespace(Context=Context, NoEntryError=NoEntryError))
    monkeypatch.setattr(MEDIA.Smb, "reachable", staticmethod(reachable))
    return state


def test_the_smb_layer_signs_in_as_guest_with_an_empty_password(fake_smbc):
    MEDIA.Smb()

    (context,) = fake_smbc.contexts
    assert context.auth_fn("192.0.2.10", "Movies", "WORKGROUP", "", "") == ("WORKGROUP", "guest", "")
    assert context.optionNoAutoAnonymousLogin is False  # libsmbclient 4.22 refuses the guest with it
    assert context.timeout == 5000  # milliseconds: a host that stops answering holds the server 5 s at most
    assert context.port == 445  # never NetBIOS's 139, which the UNOS boards drop


def test_the_smb_layer_lists_the_file_shares_and_the_folders_and_files(fake_smbc):
    smb = MEDIA.Smb()

    assert smb.shares("192.0.2.10") == ["Movies", "My Films"]
    assert smb.listdir("192.0.2.10", "My Films", "a b/c#d") == [("Sub", True), ("x.mkv", False)]
    assert smb.opens("192.0.2.10", "Movies") is True and smb.opens("192.0.2.10", "My Films") is False
    assert fake_smbc.opened[:2] == ["smb://192.0.2.10/", "smb://192.0.2.10/My%20Films/a%20b/c%23d"]


def test_the_smb_layer_opens_files_only_and_turns_its_errors_into_oserror(fake_smbc):
    smb = MEDIA.Smb()

    f, size = smb.open("192.0.2.10", "Movies", "a.mkv")
    f.seek(7)
    assert (size, f.read(10)) == (10, b"789")
    f.close()
    assert fake_smbc.file.closed
    with pytest.raises(OSError):
        smb.open("192.0.2.10", "Movies", "Sub")  # a folder
    assert fake_smbc.file.closed
    for call in (lambda: smb.open("192.0.2.10", "Movies", "missing.mkv"), lambda: smb.shares("192.0.2.99"),
                 lambda: smb.listdir("192.0.2.10", "Movies", "missing")):
        with pytest.raises(OSError):
            call()
    # what a film does not wait for, by its errno: libsmbclient's own errors are of other classes
    for name, number in (("missing.mkv", errno.ENOENT), ("Sub", errno.EISDIR)):
        with pytest.raises(OSError) as refused:
            smb.open("192.0.2.10", "Movies", name)
        assert refused.value.errno == number


def test_the_smb_layer_asks_libsmbclient_nothing_of_a_host_whose_port_does_not_accept(fake_smbc):
    smb = MEDIA.Smb()

    for call in (lambda: smb.shares("192.0.2.99"), lambda: smb.listdir("192.0.2.99", "Movies", ""),
                 lambda: smb.open("192.0.2.99", "Movies", "a.mkv")):
        with pytest.raises(OSError):
            call()
    assert fake_smbc.probed == ["192.0.2.99"] * 3 and fake_smbc.opened == []


def test_a_host_is_reachable_when_its_smb_port_accepts(monkeypatch):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    monkeypatch.setattr(MEDIA, "SMB_PORT", listener.getsockname()[1])
    try:
        MEDIA.Smb.reachable("127.0.0.1")
    finally:
        listener.close()
    with pytest.raises(OSError):
        MEDIA.Smb.reachable("127.0.0.1")  # nothing listens there any more


@pytest.mark.parametrize("lan, smbc, net", [("", "missing", None), ("192.0.2.5/24", "missing", None),
                                            ("192.0.2.5/24", "fake", "192.0.2.5/24")])
def test_the_server_starts_with_or_without_the_network(monkeypatch, request, capsys, lan, smbc, net):
    # Without a LAN, or without python3-smbc, the menu and the pools' videos are still served.
    if smbc == "fake":
        request.getfixturevalue("fake_smbc")
    else:
        monkeypatch.setitem(sys.modules, "smbc", None)  # import smbc raises ImportError
    started = []
    monkeypatch.setattr(MEDIA, "ThreadingHTTPServer", lambda address, handler: types.SimpleNamespace(
        serve_forever=lambda: started.append((address, handler.net))))
    for name in ("root", "www", "net"):
        monkeypatch.setattr(MEDIA.Handler, name, getattr(MEDIA.Handler, name))
    monkeypatch.setattr(sys, "argv", ["kiosk-media.py", "--lan", lan])

    MEDIA.main()

    ((address, network),) = started
    assert address == ("127.0.0.1", 8090) and (network and network.lan) == net
    assert ("no network shares" in capsys.readouterr().err) == (lan != "" and smbc == "missing")


# the player of www/videos.html, with node (ADR-0535)

# Runs the page's script in a stand-in of the page that shows a folder of two films, and the steps
# of argv[2]: a key, an event of the video, both at once, a change of the video's or the page's state, a tick of
# the page's timer, a second that passes; prints what the page shows and keeps after each look.
PLAYER_RUNNER = r"""
const vm = require('node:vm');
const [, script, stepsJson] = process.argv;
const { folder, kept, steps } = JSON.parse(stepsJson);
const element = () => {
  const names = new Set(), seen = {};
  return { textContent: '', className: '', style: {}, children: [], seen, names,
    get innerHTML() { return ''; }, set innerHTML(_) { this.children = []; },
    classList: { add: n => names.add(n), remove: n => names.delete(n), toggle: (n, on) => on ? names.add(n) : names.delete(n) },
    addEventListener(type, f) { (seen[type] ||= []).push(f); }, appendChild(e) { this.children.push(e); },
    querySelector: element, scrollIntoView() {}, removeAttribute(n) { delete this[n]; } };
};
const elements = {}, get = id => elements[id] ||= element(), page = element(), ticks = [], timers = [];
const store = new Map(Object.entries({ 'kiosk-path': folder, ...kept }).map(([k, v]) => [k, JSON.stringify(v)]));
const video = Object.assign(get('video'), { currentTime: 0, duration: NaN, paused: true, textTracks: [],
  async play() { this.paused = false; }, pause() { this.paused = true; }, load() { this.currentTime = 0; this.duration = NaN; } });
const server = { share: 'answers', asked: 0 };
const ctx = vm.createContext({ console: { log() {} }, location: {}, setTimeout: (f, ms, ...a) => timers.push([ms, () => f(...a)]), clearTimeout() {},
  setInterval: f => ticks.push(f),
  document: { getElementById: get, createElement: element, addEventListener: page.addEventListener },
  localStorage: { getItem: k => store.get(k) ?? null, setItem: (k, v) => store.set(k, v), removeItem: k => store.delete(k) },
  async fetch(url) {
    if (url.startsWith('/api/list')) return { ok: true, json: async () => ({ path: folder, where: [], entries: [{ name: 'a.mkv' }, { name: 'b.mkv' }] }) };
    server.asked += 1;
    if (server.share === null) throw new TypeError('Load failed');
    if (server.share === 'held') return new Promise(() => {});
    return { ok: true, json: async () => ({ share: server.share }) };
  } });
const settle = () => new Promise(done => setImmediate(done));
(async () => {
  vm.runInContext(script, ctx);
  await settle();
  const looks = [];
  for (const [kind, value] of steps) {
    if (kind === 'key') page.seen.keydown.forEach(f => f({ key: value, preventDefault() {} }));
    else if (kind === 'fire') video.seen[value].forEach(f => f({}));
    else if (kind === 'at once') { video.seen[value[0]].forEach(f => f({})); page.seen.keydown.forEach(f => f({ key: value[1], preventDefault() {} })); }
    else if (kind === 'video') Object.assign(video, value);
    else if (kind === 'share') server.share = value;
    else if (kind === 'tick') ticks.forEach(f => f());
    else if (kind === 'second') timers.splice(0).filter(([ms]) => ms <= 1000).forEach(([, f]) => f());
    else if (kind === 'look') looks.push({ film: video.src ?? null, on: get('player').names.has('on'), bar: !get('osd').names.has('hide'), says: get('msg').textContent,
      paused: video.paused, asked: server.asked, places: Object.fromEntries([...store].filter(([k]) => k.startsWith('kiosk-pos:'))
        .map(([k, v]) => [k.slice(10), JSON.parse(v)])) });
    await settle();
  }
  process.stdout.write(JSON.stringify(looks));
})();
"""
SHARE = "//192.0.2.10/Movies"
A, B = SHARE + "/a.mkv", SHARE + "/b.mkv"


def _player(steps: list, folder: str = SHARE, kept: dict | None = None) -> list[dict]:
    """What the page shows at each look; the first film of the folder is chosen with OK first."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    (script,) = re.findall(r"<script>(.*?)</script>", (TV / "www" / "videos.html").read_text(), re.S)
    todo = {"folder": folder, "kept": kept or {}, "steps": [["key", "Enter"], *steps]}
    done = subprocess.run([node, "-e", PLAYER_RUNNER, script, json.dumps(todo)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def _plays(at: float, duration: float = 6000) -> list:
    return [["video", {"currentTime": at, "duration": duration}], ["fire", "timeupdate"]]


def _breaks_off(at: float) -> list:
    """WebKit when a film's file breaks off: the film stands at its end, its whole length on the kitchen
    PC's TV, whatever was played."""
    return [["video", {"currentTime": at, "duration": at}], ["fire", "timeupdate"], ["video", {"paused": True}], ["fire", "ended"]]


@pytest.mark.parametrize("folder", [SHARE, "data/Movies"])
def test_a_film_that_is_over_loses_its_place_and_the_next_one_starts(folder):
    (during, over) = _player([*_plays(900), ["look"], *_breaks_off(6000), ["look"]], folder)

    assert during["places"] == {folder + "/a.mkv": 900}
    assert over["places"] == {} and over["film"].endswith("/b.mkv") and over["on"] and not over["paused"]


@pytest.mark.parametrize("share", ["lost", None])  # None: kiosk-media.py itself does not answer
@pytest.mark.parametrize("sign", [905, 6000, "error"])  # where the film ends, for WebKit
def test_a_film_whose_share_is_lost_keeps_its_place_and_no_other_starts(share, sign):
    end = [["fire", "error"]] if sign == "error" else _breaks_off(sign)
    lost, again, back = _player([*_plays(900), ["share", share], *end, ["fire", "pause"], ["look"], ["key", "ArrowRight"], ["key", "Enter"],
                                 ["look"], *end, ["key", "Escape"], ["look"]])

    assert lost["places"] == {A: 900} and lost["film"] is None and lost["on"]
    assert "Сетевая папка не отвечает" in lost["says"] and "OK" in lost["says"] and not lost["bar"]
    assert again["film"].endswith("/a.mkv") and again["says"] == "" and again["places"] == {A: 900}
    assert back["places"] == {A: 900} and not back["on"]


def test_a_film_that_was_resumed_and_lost_at_once_keeps_its_place():
    (lost,) = _player([["video", {"duration": 6000}], ["fire", "loadedmetadata"], ["share", "lost"],
                       *_breaks_off(905), ["look"]], kept={"kiosk-pos:" + A: 900})

    assert lost["places"] == {A: 900}


def test_a_film_lost_after_a_jump_keeps_the_place_it_jumped_to():
    (lost,) = _player([*_plays(900), ["key", "ArrowUp"], ["share", "lost"], ["fire", "error"], ["look"]])

    assert lost["places"] == {A: 960}


def test_a_film_lost_after_a_jump_to_its_start_begins_anew():
    (lost,) = _player([*_plays(60), ["key", "ArrowDown"], ["share", "lost"], ["fire", "error"], ["look"]])

    assert lost["places"] == {}


@pytest.mark.parametrize("key", ["Escape", "PageDown"])
def test_a_key_right_after_a_false_end_costs_the_film_no_place(key):
    # the page still waits for the answer about the share when the key comes
    (left,) = _player([*_plays(900), ["share", "lost"], *_breaks_off(905)[:-1], ["at once", ["ended", key]], ["look"]])

    assert left["places"] == {A: 900} and left["says"] == "" and left["on"] == (key == "PageDown")


def test_back_before_the_share_is_known_leaves_the_player():
    (left,) = _player([*_plays(900), ["share", "lost"], ["key", "Escape"], ["fire", "ended"], ["look"]])

    assert not left["on"] and left["says"] == "" and left["places"] == {A: 900}


def test_the_player_says_that_it_waits_for_the_share_until_the_film_goes_on():
    waits, goes_on = _player([*_plays(900), ["share", "waiting"], ["tick"], ["tick"], ["look"],
                              ["share", "answers"], *_plays(901), ["tick"], ["look"]])

    assert waits["says"].startswith("Сетевая папка не отвечает") and waits["film"].endswith("/a.mkv")
    assert waits["places"] == {A: 900} and goes_on["says"] == ""


def test_the_player_says_that_it_waits_while_the_share_holds_the_server():
    # an SMB call that waits holds kiosk-media.py, which then does not answer the page either
    early, waits = _player([*_plays(900), ["share", "held"], ["tick"], ["tick"], ["look"], ["second"], ["look"]])

    assert early["says"] == "" and waits["says"].startswith("Сетевая папка не отвечает, жду")


def test_the_player_asks_of_the_share_only_while_a_film_of_it_stands():
    for steps, folder in (([["tick"], *_plays(901), ["tick"], *_plays(902), ["tick"]], SHARE),
                          ([["key", "Enter"], ["tick"], ["tick"], ["tick"]], SHARE),  # paused by the viewer
                          ([["tick"], ["tick"], ["tick"]], "data/Movies")):
        (look,) = _player([*_plays(900), ["share", "waiting"], *steps, ["look"]], folder)
        assert look["asked"] == 0 and look["says"] == ""


# unos-kiosk-host.sh and the container it starts

RK3588 = Path("/dev/mpp_service").exists()
PC = any(Path("/dev/dri/by-path").glob("pci-*-card"))  # Intel graphics, as the kitchen PC's (Dockerfile.x86)
NOT_K1 = "the K1's branch runs only where /dev/mpp_service and a PCI graphics card are missing"


@pytest.fixture
def fake_host(tmp_path: Path) -> tuple[dict[str, str], Path]:
    """PATH with a docker that records each call's arguments, each ended by a NUL and `---` after
    them, so that a newline stays inside its argument, an ip that shows a host on Wi-Fi at
    192.0.2.5/24, and a readlink, seq and sleep that make start() take the K1's branch at once."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls = tmp_path / "docker-calls"
    fakes = {
        "docker": f'#!/bin/sh\nfor a in "$@"; do printf "%s\\000" "$a"; done >> "{calls}"\n'
                  f'printf -- "---\\000" >> "{calls}"\nexit "${{DOCKER_EXIT:-0}}"\n',
        "readlink": '#!/bin/sh\nfor a in "$@"; do last=$a; done\necho "$last"\n',  # the path as given
        "ip": '#!/bin/sh\ncase "$*" in\n'
              '  "-4 route show default") echo "default via 192.0.2.1 dev wlp2s0 proto dhcp src 192.0.2.5 metric 600" ;;\n'
              '  "-4 -o addr show dev wlp2s0 scope global") printf "%s\\\\       %s\\n" '
              '"3: wlp2s0    inet 192.0.2.5/24 brd 192.0.2.255 scope global dynamic noprefixroute wlp2s0" '
              '"valid_lft 23943sec preferred_lft 23943sec" ;;\n'
              '  *) exit 1 ;;\n'
              'esac\n',
        "seq": "#!/bin/sh\n",  # no wait for the K1's HDMI sound card
        "sleep": "#!/bin/sh\n",
    }
    for name, text in fakes.items():
        (bin_dir / name).write_text(text)
        (bin_dir / name).chmod(0o755)
    return {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "LC_ALL": "C"}, calls


def _calls(calls: Path) -> list[list[str]]:
    if not calls.exists():
        return []
    return [call.split("\0")[:-1] for call in calls.read_text().split("---\0") if call]


def _start(env: dict[str, str], media: Path | str, data: Path) -> subprocess.CompletedProcess:
    """start() of the sourced script, as watch runs it, with the media root and data folder given."""
    return subprocess.run(["bash", "-c", '. "$1" && start', "test", str(HOST_SCRIPT)],
                          env={**env, "UNOS_KIOSK_MEDIA": str(media), "UNOS_KIOSK_DATA": str(data)},
                          capture_output=True, text=True, timeout=30)


@pytest.fixture
def media_root(tmp_path: Path) -> Path:
    """Two pools with what the player hides and what it shows, a hidden folder at the top, a
    snapshot's and an off-device restored copy, a volume with UNOS's folders and a restore of its own,
    and a hidden folder deeper than HIDE_DEPTH."""
    root = tmp_path / "pools"
    for folder in ("data/.docker/volumes", "data/.containerd", "data/.unos-trash", "data/apps/unos-kiosk/data",
                   "data/lost+found", "data/..dots", "data/Movies/.thumbs", "data/Movies/apps",
                   "data/restore_1/apps/immich", "data/restore_1/.docker", "data/restored-1/mnt/pools/data/apps",
                   "data/vol/.unos-iscsi",
                   "data/vol/.snapshots/1", "data/vol/restore_2/apps", "data/vol/Films/2024/.deep",
                   "media2/apps", "media2/Series", ".cache"):
        (root / folder).mkdir(parents=True)
    (root / "data" / ".hidden-file").write_text("a file, which kiosk-media.py refuses")
    return root


@pytest.mark.skipif(RK3588 or PC, reason=NOT_K1)
@pytest.mark.parametrize("slash", ["", "/"])
def test_start_runs_the_container_with_exactly_these_arguments(fake_host, media_root, slash):
    env, calls = fake_host
    data = media_root / "data" / "apps" / "unos-kiosk" / "data"

    done = _start(env, f"{media_root}{slash}", data)

    assert done.returncode == 0, done.stdout + done.stderr
    by_path = "/dev/dri/by-path"
    # Every folder named .*, apps, lost+found, restore_* or restored-* down to four levels below the
    # pools, once: not one inside another, nor data/vol/Films/2024/.deep, five levels down
    # (ADR-0511). find's order.
    hidden = sorted(f"/media/{name}:ro,size=4k" for name in (
        ".cache", "data/..dots", "data/.containerd", "data/.docker", "data/.unos-trash", "data/apps",
        "data/lost+found", "data/Movies/.thumbs", "data/Movies/apps", "data/restore_1", "data/restored-1",
        "data/vol/.snapshots", "data/vol/.unos-iscsi", "data/vol/restore_2", "media2/apps"))
    run = _calls(calls)[1]
    first = run.index("--tmpfs")
    covered = run[first:first + 2 * len(hidden)]
    assert covered[::2] == ["--tmpfs"] * len(hidden) and sorted(covered[1::2]) == hidden
    run[first:first + 2 * len(hidden)] = ["<covered>"]
    assert [_calls(calls)[0], run] == [["rm", "-f", "unos-kiosk"], [
        "run", "-d", "--rm", "--name", "unos-kiosk", "--log-opt", "max-size=5m", "--log-opt", "max-file=2",
        "--ulimit", "core=0", "--shm-size", "256m",
        # the K1's display, the GPU's primary node read-only and its render node, the VPU, the DMA heaps
        "--device", f"{by_path}/platform-*display-subsystem-hdmi-card",
        "--device", f"{by_path}/platform-*imggpu-card:{by_path}/platform-*imggpu-card:r",
        "--device", f"{by_path}/platform-*imggpu-render", "--device", "/dev/video0",
        "--device", "/dev/dma_heap/linux,cma", "--device", "/dev/dma_heap/system",
        # what the player hides, under empty read-only tmpfs mounts (ADR-0511)
        "<covered>",
        "--device", "/dev/snd", "--device", "/dev/input",
        "-v", "/run/udev:/run/udev:ro", "-v", f"{data}:/data",
        # WebKit's, Mesa's and GStreamer's caches in RAM: only the sign-in, the cookies and the volume reach
        # the data folder, on the system disk of a host that installed UNOS (ADR-0527)
        "--tmpfs", "/cache:size=256m", "-v", f"{media_root}:/media:ro",
        # WebKit's sandbox is off, as Cog on DRM needs (ADR-0510); no port, no privilege
        "-e", "WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1",
        # the LAN whose shares kiosk-media.py searches (ADR-0512)
        "-e", "UNOS_KIOSK_LAN=192.0.2.5/24", "unos-kiosk:latest"]]


@pytest.mark.skipif(RK3588 or PC, reason=NOT_K1)
def test_a_hidden_folder_that_cannot_be_hidden_stops_the_start(fake_host, media_root):
    env, calls = fake_host
    (media_root / "data" / ".odd:name").mkdir()

    done = _start(env, media_root, media_root / "data")

    assert done.returncode == 1 and _calls(calls) == []
    assert done.stderr == f"unos-kiosk: cannot hide {media_root}/data/.odd:name\n"


@pytest.mark.skipif(RK3588 or PC, reason=NOT_K1)
def test_a_walk_of_the_pools_that_fails_stops_the_start(fake_host, tmp_path):
    env, calls = fake_host

    done = _start(env, tmp_path / "no-pools", tmp_path / "data")

    assert done.returncode == 1 and _calls(calls) == []
    assert done.stderr.endswith("unos-kiosk: cannot list the folders to hide\n")


@pytest.mark.skipif(RK3588 or PC, reason=NOT_K1)
def test_a_name_with_newlines_stays_one_argument(fake_host, media_root):
    # A pool's names come from whoever made its files, a foreign disk imported as a pool included:
    # none of them becomes an option of docker run.
    env, calls = fake_host
    (media_root / "data" / ".x\n--privileged=true\n--label=a").mkdir()

    done = _start(env, media_root, media_root / "data")

    assert done.returncode == 0, done.stdout + done.stderr
    run = _calls(calls)[1]
    assert "--privileged=true" not in run and "--label=a" not in run
    assert "/media/data/.x\n--privileged=true\n--label=a:ro,size=4k" in run


@pytest.mark.skipif(RK3588 or PC, reason=NOT_K1)
def test_a_host_without_a_default_route_passes_no_lan(fake_host, media_root, tmp_path):
    env, calls = fake_host
    (tmp_path / "bin" / "ip").write_text("#!/bin/sh\nexit 0\n")

    done = _start(env, media_root, media_root / "data")

    assert done.returncode == 0, done.stdout + done.stderr
    run = _calls(calls)[1]
    assert run[-3:] == ["-e", "UNOS_KIOSK_LAN=", "unos-kiosk:latest"]


def test_the_container_gives_the_lan_to_the_media_server():
    # unos-kiosk.sh, the container's loop, starts kiosk-media.py with the LAN that the host passed.
    loop = (TV / "unos-kiosk.sh").read_text()

    assert re.findall(r"^python3 /usr/local/bin/kiosk-media\.py .*$", loop, re.M) == [
        'python3 /usr/local/bin/kiosk-media.py --root /media --lan "${UNOS_KIOSK_LAN:-}" &']


@pytest.mark.parametrize("sound, expected", [
    (None, [("type", "hw"), ("card", "sndhdmi"), ("device", "0"), ("type", "hw"), ("card", "sndhdmi")]),  # the K1's
    ("rockchiphdmi1", [("type", "hw"), ("card", "rockchiphdmi1"), ("device", "0"), ("type", "hw"),
                       ("card", "rockchiphdmi1")]),
    ("PCH,3", [("type", "hw"), ("card", "PCH"), ("device", "3"), ("type", "hw"), ("card", "PCH")]),
    # a Raspberry Pi's HDMI takes IEC958 subframes only, which alsa-lib's hdmi PCM of the card makes
    ("vc4hdmi1", [("type", "plug"), ("slave.pcm", '"hdmi:CARD=vc4hdmi1,DEV=0"'), ("type", "hw"),
                  ("card", "vc4hdmi1")]),
])
def test_the_sound_goes_to_the_card_and_device_that_the_host_names(tmp_path, sound, expected):
    # unos-kiosk.sh's choice, run against a copy of the image's asound.conf
    choice = re.search(r'^if \[ -n "\$\{UNOS_KIOSK_SOUND:-\}" \]; then\n.*?^fi\n', (TV / "unos-kiosk.sh").read_text(), re.M | re.S)
    assert choice
    conf = tmp_path / "asound.conf"
    shutil.copy(TV / "asound.conf", conf)

    # -i with a suffix: GNU sed's in the image, and BSD sed's here on macOS
    choice_here = choice.group(0).replace("/etc/asound.conf", str(conf)).replace("sed -i ", "sed -i.orig ")
    subprocess.run(["sh", "-c", choice_here], check=True, timeout=10,
                   env={"PATH": os.environ["PATH"], **({"UNOS_KIOSK_SOUND": sound} if sound else {})})

    text = conf.read_text()
    assert re.findall(r"^\s*(pcm|ctl)\.!default \{$", text, re.M) == ["pcm", "ctl"]
    assert re.findall(r"^\s+(type|card|device|slave\.pcm) (\S+)$", text, re.M) == expected


_KEYBOARD = """I: Bus=0003 Vendor=04d9 Product=0007 Version=0111
N: Name="Raspberry Pi Internal Keyboard"
S: Sysfs=/devices/platform/scb/fd500000.pcie/pci0000:00/0000:00:00.0/0000:01:00.0/usb1/1-1/1-1.4/1-1.4:1.0/0003:04D9:0007.0001/input/input0
H: Handlers=sysrq kbd leds event0
B: EV=120013
B: MSC=10
B: LED=1f
"""
# a Raspberry Pi's HDMI CEC: rc-core, X and Y claimed for a remote's mouse keys
_CEC = """I: Bus=001e Vendor=0000 Product=0000 Version=0001
N: Name="vc4-hdmi-0"
S: Sysfs=/devices/platform/soc/fef00700.hdmi/rc/rc0/input2
H: Handlers=kbd event2
B: EV=100017
B: REL=3
B: MSC=10
"""
_AIR_MOUSE = """I: Bus=0005 Vendor=1d5a Product=c094 Version=0001
N: Name="Remote Mouse"
S: Sysfs=/devices/virtual/misc/uhid/0005:1D5A:C094.0002/input/input7
H: Handlers=mouse0 event7
B: EV=17
B: REL=1943
"""
_WHEEL_ONLY = """I: Bus=0003 Vendor=046d Product=c52b Version=0111
N: Name="Wheel"
S: Sysfs=/devices/pci0000:00/usb1/1-2/input/input9
B: EV=17
B: REL=1140
"""


@pytest.mark.parametrize("devices, cursor", [
    ([_KEYBOARD, _CEC], ""),  # the Pi with its keyboard alone: no cursor
    ([_KEYBOARD, _CEC, _AIR_MOUSE], "1"),
    ([_AIR_MOUSE.rstrip("\n")], "1"),  # REL the last line of the file
    ([_KEYBOARD, _WHEEL_ONLY], ""),
])
def test_cogs_cursor_is_on_with_a_mouse_and_an_hdmi_ports_cec_is_no_mouse(tmp_path, devices, cursor):
    # unos-kiosk.sh's choice of the cursor, against a copy of /proc/bus/input/devices (ADR-0521)
    choice = re.search(r"^if awk .*?/proc/bus/input/devices; then export COG_PLATFORM_DRM_CURSOR=1; fi\n",
                       (TV / "unos-kiosk.sh").read_text(), re.M | re.S)
    assert choice
    listing = tmp_path / "devices"
    listing.write_text("\n".join(devices))

    done = subprocess.run(["sh", "-c", choice.group(0).replace("/proc/bus/input/devices", str(listing))
                           + 'printf %s "${COG_PLATFORM_DRM_CURSOR:-}"'],
                          capture_output=True, text=True, timeout=10, env={"PATH": os.environ["PATH"]})

    assert (done.returncode, done.stdout, done.stderr) == (0, cursor, "")


_RANKS = "vah264dec:MAX,avdec_vp9:MARGINAL,vp9dec:MARGINAL"
_BEFORE_SKYLAKE = {
    "COG_PLATFORM_PARAMS": "renderer=gles",
    "allow_rgb10_configs": "false",
    "COG_PLATFORM_DRM_MODE_MAX": "1920x1080@60",
    "LIBVA_DRIVER_NAME": "i965",
    "GST_PLUGIN_FEATURE_RANK": _RANKS + ",avdec_vp9:NONE,vp9dec:NONE",
}


@pytest.mark.parametrize("gpus, chosen", [
    ([("0x8086", "0x22b1")], _BEFORE_SKYLAKE),  # a Celeron N3160's HD 400 (Braswell, Gen8)
    ([("0x8086", "0x1616")], _BEFORE_SKYLAKE),  # Broadwell's HD 5500
    ([("0x8086", "0x0412")], _BEFORE_SKYLAKE),  # Haswell's HD 4600
    ([("0x8086", "0x0a16")], _BEFORE_SKYLAKE),  # Haswell's ULT HD 4400
    ([("0x8086", "0x0166")], _BEFORE_SKYLAKE),  # Ivy Bridge's HD 4000
    ([("0x8086", "0x0f31")], _BEFORE_SKYLAKE),  # Bay Trail's
    ([("0x8086", "0x1912")], {}),  # Skylake's HD 530 (Gen9)
    ([("0x8086", "0x4e61")], {}),  # the kitchen PC's Jasper Lake (Gen11): as before
    ([("0x8086", "0x5a85")], {}),  # Apollo Lake's HD 500 (Gen9)
    ([("0x8086", "0x0a84")], {}),  # Broxton's (Gen9), whose ID looks like a Haswell ULT's
    ([("0x8086", "0x46a6")], {}),  # Alder Lake's Iris Xe
    ([("0x10de", "0x0a65")], {}),  # an NVIDIA GT 218, whose ID looks like a Haswell's
    ([None], {}),  # a board's display, a platform device: no PCI IDs
    ([("0x10de", "0x0a65"), ("0x8086", "0x22b1")], _BEFORE_SKYLAKE),
])
def test_an_intel_gpu_before_skylake_gets_the_gles_renderer_8_bit_frames_1080p_i965_and_no_vp9(
        tmp_path, gpus, chosen):
    # unos-kiosk.sh's choice, against a fake /sys/class/drm with its connectors (ADR-0525): such a GPU
    # cannot scan out the Y-tiled buffers that Cog's modeset renderer hands it, a 10-bit frame
    # underran its display, and Intel's media driver does not know it.
    loop = (TV / "unos-kiosk.sh").read_text()
    choice = re.search(r"^for gpu in /sys/class/drm/card\[0-9\]\*/device; do\n.*?^done\n", loop, re.M | re.S)
    assert choice
    assert choice.end() < loop.index("\nwhile :; do\n")  # before Cog starts
    drm = tmp_path / "drm"
    for n, ids in enumerate(gpus):
        device = tmp_path / "devices" / f"gpu{n}"
        device.mkdir(parents=True)
        if ids:
            (device / "vendor").write_text(ids[0] + "\n")
            (device / "device").write_text(ids[1] + "\n")
        (drm / f"card{n}").mkdir(parents=True)
        (drm / f"card{n}" / "device").symlink_to(device)
        (drm / f"card{n}-HDMI-A-1").mkdir()
        (drm / f"card{n}-HDMI-A-1" / "device").symlink_to(drm / f"card{n}")
    names = list(_BEFORE_SKYLAKE)

    done = subprocess.run(["sh", "-c", choice.group(0).replace("/sys/class/drm", str(drm))
                           + "".join(f'printf "%s\\n" "${{{name}-unset}}";' for name in names)],
                          capture_output=True, text=True, timeout=10,
                          env={"PATH": os.environ["PATH"], "GST_PLUGIN_FEATURE_RANK": _RANKS})

    assert (done.returncode, done.stderr) == (0, "")
    got = dict(zip(names, done.stdout.splitlines()))
    assert got == {name: chosen.get(name, _RANKS if name == "GST_PLUGIN_FEATURE_RANK" else "unset")
                   for name in names}


def test_the_pcs_image_has_intels_va_driver_of_gpus_before_skylake_too():
    # i965 for a GPU before Skylake (ADR-0525), Intel's media driver for the others (ADR-0513)
    packages = " ".join(step for step in _stages("Dockerfile.x86")[-1] if step.startswith("RUN "))

    assert {"intel-media-va-driver", "i965-va-driver"} <= set(packages.split())


def test_kiosk_keys_takes_no_rc_core_device_for_a_mouse(tmp_path):
    # An HDMI port's CEC (a Raspberry Pi's) or an IR receiver claims X and Y for a remote's mouse keys:
    # kiosk-keys.py would move Cog's cursor through it (ADR-0521). Its is_rc, run against a fake sysfs.
    tree = ast.parse((TV / "kiosk-keys.py").read_text())
    (function,) = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "is_rc"]
    scope: dict = {"os": os}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "kiosk-keys.py", "exec"), scope)
    sysfs = tmp_path / "class" / "input"
    for event, device in [("event2", "devices/platform/soc/fef00700.hdmi/rc/rc0/input2"),
                          ("event7", "devices/virtual/misc/uhid/0005:1D5A:C094.0002/input/input7")]:
        (tmp_path / device).mkdir(parents=True)
        (sysfs / event).mkdir(parents=True)
        (sysfs / event / "device").symlink_to(tmp_path / device)

    assert scope["is_rc"]("/dev/input/event2", str(sysfs))
    assert not scope["is_rc"]("/dev/input/event7", str(sysfs))
    assert not scope["is_rc"]("/dev/input/event9", str(sysfs))  # gone


def test_the_rk3588_gets_its_own_device_nodes():
    # start()'s other branch, which runs only where /dev/mpp_service is: read from the script.
    body = re.search(r"^start\(\) \{\n(.*?)^\}", HOST_SCRIPT.read_text(), re.M | re.S)
    assert body
    rk3588 = re.split(r"^\s*(?:elif|else)\b", body.group(1), maxsplit=1, flags=re.M)[0].replace("\\\n", " ")

    assert re.findall(r'--device ("[^"]*"|\S+)', rk3588) == [
        '"$(readlink -f $BY/platform-display-subsystem-card)"', '"$(readlink -f $BY/platform-display-subsystem-render)"',
        "/dev/mali0", "/dev/mpp_service", "/dev/rga", "/dev/dma_heap"]
    assert '-e UNOS_KIOSK_SOUND=rockchiphdmi$((${port:-1} - 1))' in rk3588


def test_a_pc_gets_its_gpus_nodes_and_its_sound_card_and_leaves_power_to_the_host_where_told():
    # start()'s branch for a PC with Intel graphics, which runs only where a PCI graphics card is
    body = re.search(r"^start\(\) \{\n(.*?)^\}", HOST_SCRIPT.read_text(), re.M | re.S)
    assert body
    pc = re.search(r'^\s*elif compgen -G "\$BY/pci-\*-card" >/dev/null; then\n(.*?)^\s*(?:elif|else)\b', body.group(1),
                   re.M | re.S)
    assert pc
    commands = [line.strip() for line in pc.group(1).splitlines() if line.strip() and not line.strip().startswith("#")]

    assert commands == [
        'for n in "$BY"/pci-*; do set -- "$@" --device "$(readlink -f "$n")"; done',  # the display and render nodes
        "sound=${UNOS_KIOSK_PC_SOUND:-}",  # the card the PC names while it is there, else the HDMI of Intel's HD Audio
        'grep -q "\\[${sound%%,*} *\\]" /proc/asound/cards 2>/dev/null || sound=PCH,3',
        'set -- "$@" -e UNOS_KIOSK_SOUND="$sound"',
        # The kitchen PC's settings: its logind suspends it. A PC with UNOS turns the screen off, as a board does
        # (ADR-0527).
        '[ "${UNOS_KIOSK_POWER:-}" != host ] || set -- "$@" -e UNOS_KIOSK_POWER=host']


@pytest.mark.skipif(RK3588, reason="the RK3588's branch comes first, where /dev/mpp_service is")
@pytest.mark.parametrize("port, card, forced, kept", [("1", "vc4hdmi0", "0", "1"), ("2", "vc4hdmi1", "1", "3")])
def test_a_raspberry_pi_gets_its_display_gpu_and_decoders_and_the_sound_of_its_port(fake_host, media_root, tmp_path,
                                                                                    port, card, forced, kept):
    # start() on a fake of a Pi 400's nodes (ADR-0521): the DRM nodes of vc4 and v3d, and of its video
    # devices the two decoders, not the codec's encoders and ISPs: the H.264 one (stateful) alone, the
    # HEVC one (stateless) with the media controller it takes its requests through. The port stays
    # connected until a boot, its hot plug ignored, beside a port kept so before, and is probed
    # again at once (ADR-0523).
    env, calls = fake_host
    by_path, v4l = tmp_path / "by-path", tmp_path / "video4linux"
    hotplug, status = tmp_path / "force_hotplug", tmp_path / f"card1-HDMI-A-{port}" / "status"
    hotplug.write_text(f"{forced}\n")
    status.parent.mkdir()
    status.write_text("connected\n")
    by_path.mkdir()
    for node in ("platform-fec00000.v3d-card", "platform-fec00000.v3d-render", "platform-gpu-card"):
        (by_path / node).write_text("")
    for video, name, media in (("video10", "bcm2835-codec-decode", "media3"), ("video11", "bcm2835-codec-encode", "media3"),
                               ("video12", "bcm2835-codec-isp", "media3"), ("video13", "bcm2835-isp-output0", "media1"),
                               ("video19", "rpi-hevc-dec", "media0"), ("video31", "bcm2835-codec-encode_image", "media3")):
        (v4l / video / "device" / media).mkdir(parents=True)
        (v4l / video / "name").write_text(f"{name}\n")
    script = (f'. "$1" && BY={shlex.quote(str(by_path))} V4L={shlex.quote(str(v4l))} '
              f'VC4_HOTPLUG={shlex.quote(str(hotplug))} && '
              f'connected() {{ echo {shlex.quote(str(status))}; }} && start')

    done = subprocess.run(["bash", "-c", script, "test", str(HOST_SCRIPT)],
                          env={**env, "UNOS_KIOSK_MEDIA": str(media_root), "UNOS_KIOSK_DATA": str(tmp_path / "data")},
                          capture_output=True, text=True, timeout=30)

    assert done.returncode == 0, done.stdout + done.stderr
    run = _calls(calls)[1]
    assert run[run.index("256m") + 1:run.index("--tmpfs")] == [
        "--device", f"{by_path}/platform-fec00000.v3d-card", "--device", f"{by_path}/platform-fec00000.v3d-render",
        "--device", f"{by_path}/platform-gpu-card",
        "--device", "/dev/video10", "--device", "/dev/video19", "--device", "/dev/media0",
        "-e", f"UNOS_KIOSK_SOUND={card}"]
    # Power turns the screen off, as on the boards: a Pi does not suspend.
    assert "UNOS_KIOSK_POWER=host" not in run
    assert hotplug.read_text() == f"{kept}\n"
    assert status.read_text() == "detect\n"
    assert done.stdout == ""


@pytest.mark.skipif(RK3588, reason="the RK3588's branch comes first, where /dev/mpp_service is")
@pytest.mark.parametrize("case", ["no port", "no parameter", "not root"])
def test_a_raspberry_pi_keeps_no_port_connected_that_it_cannot(fake_host, media_root, tmp_path, case):
    # No port found connected (the hot plug dropped since watch saw it) keeps none, rather than
    # HDMI-A-1 for good; a kernel without vc4's parameter is left alone; a write that fails is
    # logged, and the kiosk starts all the same (ADR-0523).
    if case == "not root" and os.geteuid() == 0:
        pytest.skip("root writes a read-only file")
    env, calls = fake_host
    by_path, hotplug = tmp_path / "by-path", tmp_path / "force_hotplug"
    by_path.mkdir()
    (by_path / "platform-fec00000.v3d-render").write_text("")
    status = tmp_path / "card1-HDMI-A-1" / "status"
    status.parent.mkdir()
    status.write_text("connected\n")
    if case != "no parameter":
        hotplug.write_text("0\n")
    if case == "not root":
        hotplug.chmod(0o444)
    found = "" if case == "no port" else shlex.quote(str(status))
    script = (f'. "$1" && BY={shlex.quote(str(by_path))} V4L={shlex.quote(str(tmp_path / "none"))} '
              f'VC4_HOTPLUG={shlex.quote(str(hotplug))} && connected() {{ echo {found}; }} && start')

    done = subprocess.run(["bash", "-c", script, "test", str(HOST_SCRIPT)],
                          env={**env, "UNOS_KIOSK_MEDIA": str(media_root), "UNOS_KIOSK_DATA": str(tmp_path / "data")},
                          capture_output=True, text=True, timeout=30)

    assert done.returncode == 0, done.stdout + done.stderr
    assert "UNOS_KIOSK_SOUND=vc4hdmi0" in _calls(calls)[1]
    assert done.stderr == ""
    assert status.read_text() == "connected\n"
    if case == "no parameter":
        assert not hotplug.exists() and done.stdout == ""
    else:
        assert hotplug.read_text() == "0\n"
        assert done.stdout == ("unos-kiosk: cannot keep HDMI-A-1 connected\n" if case == "not root" else "")


def _watch(tmp_path: Path, env: dict[str, str], overrides: str = "", sleeps: int = 60) -> tuple[str, list[str]]:
    """watch() of the sourced script on a fake clock that starts at 1000 and gains 2 s with each
    sleep, and `slept` more once, for that many sleeps: its log and what it did (starts and
    suspends, with the clock). By default no display is connected, nobody is logged in, nothing
    plays and no reboot is due."""
    clock, did = tmp_path / "clock", tmp_path / "did"
    clock.write_text("1000")
    script = f'''
. "$1"
date() {{ if [ "$1" = +%s ]; then cat "{clock}"; else command date "$@"; fi; }}
sleep() {{ echo $(($(cat "{clock}") + 2 + slept)) > "{clock}"; slept=0; sleeps=$((sleeps + 1)); [ "$sleeps" -lt {sleeps} ] || exit 0; }}
systemctl() {{ echo "systemctl $* at $(cat "{clock}")" >> "{did}"; }}
start() {{ echo "start at $(cat "{clock}")" >> "{did}"; }}
connected() {{ :; }}
running() {{ true; }}
inputs() {{ echo same; }}
who() {{ :; }}
playing() {{ false; }}
reboot_soon() {{ false; }}
stat() {{ return 1; }}
docker() {{ :; }}
CLOCK="{clock}" DID="{did}"
{overrides}
sleeps=0 slept=0
watch
'''
    done = subprocess.run(["bash", "-c", script, "test", str(HOST_SCRIPT)],
                          env={**env, "UNOS_KIOSK_DATA": str(tmp_path / "data")}, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout, did.read_text().splitlines() if did.exists() else []


SHOWN = 'connected() { echo /sys/class/drm/card1-HDMI-A-3/status; }'


@pytest.mark.parametrize("variables, overrides, sleeps, did", [
    # no display for UNOS_KIOSK_SLEEP_AFTER, but not before WAKE_GRACE after the start or a wake
    ({"UNOS_KIOSK_SLEEP_AFTER": "15"}, "", 70, ["systemctl suspend at 1060", "systemctl suspend at 1120"]),
    ({"UNOS_KIOSK_SLEEP_AFTER": "15"}, SHOWN, 70, ["start at 1000"]),  # a display: no sleep
    # nothing played and no key for UNOS_KIOSK_IDLE_SLEEP
    ({"UNOS_KIOSK_IDLE_SLEEP": "100"}, SHOWN, 60, ["start at 1000", "systemctl suspend at 1100"]),
    ({"UNOS_KIOSK_IDLE_SLEEP": "100"}, SHOWN + "\nplaying() { true; }", 90, ["start at 1000"]),
    # the last key or move of a remote (kiosk-keys.py touches /data/input), counted from its time
    ({"UNOS_KIOSK_IDLE_SLEEP": "100"}, SHOWN + "\nstat() { echo 1050; }", 90, ["start at 1000", "systemctl suspend at 1150"]),
    # someone logged in, or a reboot due within 10 minutes: no sleep
    ({"UNOS_KIOSK_SLEEP_AFTER": "15"}, 'who() { echo "xuser pts/0"; }', 70, []),
    ({"UNOS_KIOSK_SLEEP_AFTER": "15"}, "reboot_soon() { true; }", 70, []),
    # a wake 20 s later, told by the clock's jump: the next suspend no sooner than 60 s after it
    ({"UNOS_KIOSK_SLEEP_AFTER": "15"}, 'systemctl() { echo "systemctl $* at $(cat "$CLOCK")" >> "$DID"; slept=20; }', 80,
     ["systemctl suspend at 1060", "systemctl suspend at 1142"]),
    # the boards set neither: they never sleep
    ({}, "", 120, []),
])
def test_a_pc_sleeps_without_a_display_or_after_a_while_with_nothing_played(fake_host, tmp_path, variables,
                                                                            overrides, sleeps, did):
    env, _ = fake_host
    log, done = _watch(tmp_path, {**env, **variables}, overrides, sleeps)

    assert done == did
    assert log.count(", suspending") == sum("suspend" in line for line in did)


@pytest.mark.parametrize("exit_code", [0, 1])
def test_stop_stops_the_container_and_never_fails(fake_host, exit_code):
    env, calls = fake_host

    done = subprocess.run(["bash", str(HOST_SCRIPT), "stop"], env={**env, "DOCKER_EXIT": str(exit_code)},
                          capture_output=True, text=True, timeout=30)

    assert (done.returncode, _calls(calls)) == (0, [["stop", "-t", "5", "unos-kiosk"]])


@pytest.mark.parametrize("args", [[], ["start"], ["extra"]])
def test_an_unknown_command_prints_the_usage(fake_host, args):
    env, calls = fake_host

    done = subprocess.run(["bash", str(HOST_SCRIPT), *args], env=env, capture_output=True, text=True, timeout=30)

    assert done.returncode == 2 and done.stderr == "usage: unos-kiosk console-off|console-on|watch|stop\n"
    assert _calls(calls) == []


# unos-kiosk.service and 72-unos-kiosk-power.rules

@pytest.mark.skipif(not shutil.which("perl"), reason="no perl here")
@pytest.mark.parametrize("command, calls", [
    ("0", ["0x4b45 4", "0x5606 63"]),  # KDSKBMODE K_OFF, VT_ACTIVATE tty63
    ("1", ["0x4b45 3", "0x5606 1"]),  # KDSKBMODE K_UNICODE, VT_ACTIVATE tty1
])
def test_the_console_in_front_is_one_without_a_getty_and_its_keyboard_is_off_while_the_kiosk_shows(
        tmp_path, command, calls):
    # console 0 (console-off) brings tty63 to the front with its keyboard off, so that the keys that
    # Cog reads type nothing into a login nor reboot with Ctrl+Alt+Del; tty1's keyboard would come on
    # again with every restart of its getty (ADR-0521). console 1 (console-on) brings back tty1. Its
    # perl, run with a file for /dev/tty63 and an ioctl that prints its request and argument.
    body = re.search(r"^console\(\) \{.*?^\}", HOST_SCRIPT.read_text(), re.M | re.S)
    assert body
    (program,) = re.findall(r"^\s*perl -MFcntl -e '([^']*)' \\\n\s*\"\$1\" 2>/dev/null$", body.group(0), re.M)
    tty = tmp_path / "tty63"
    tty.write_text("")
    spy = 'BEGIN { *CORE::GLOBAL::ioctl = sub { printf "%#x %d\\n", $_[1], $_[2]; 1 } }'

    done = subprocess.run(["perl", "-MFcntl", "-e", spy, "-e", program.replace("/dev/tty63", str(tty)), command],
                          capture_output=True, text=True, timeout=10)
    missing = subprocess.run(["perl", "-MFcntl", "-e", spy, "-e", program.replace("/dev/tty63", str(tmp_path / "no")),
                              command], capture_output=True, text=True, timeout=10)

    assert (done.returncode, done.stdout.splitlines(), done.stderr) == (0, calls, "")
    assert (missing.returncode, missing.stdout) == (1, "")  # a host without consoles: nothing


def test_the_unit_runs_the_installed_script_while_docker_runs():
    unit = configparser.ConfigParser(interpolation=None, strict=False)
    unit.optionxform = str  # type: ignore[assignment,method-assign]
    unit.read_string((TV / "unos-kiosk.service").read_text())

    assert unit["Unit"]["Requires"] == "docker.service" and unit["Unit"]["After"] == "docker.service"
    service = unit["Service"]
    assert [service[key] for key in ("ExecStartPre", "ExecStart", "ExecStop", "ExecStopPost")] == [
        f"/usr/local/sbin/unos-kiosk {command}" for command in ("console-off", "watch", "stop", "console-on")]
    assert (service["Restart"], unit["Unit"]["StartLimitBurst"], unit["Install"]["WantedBy"]) == (
        "always", "5", "multi-user.target")
    commands = re.search(r"^case \$\{1:-\} in\n(.*?)^esac", HOST_SCRIPT.read_text(), re.M | re.S)
    assert commands and {"console-off", "watch", "stop", "console-on"} <= set(re.findall(r"^\s*([\w-]+)\)",
                                                                                          commands.group(1), re.M))


def test_the_power_rule_takes_the_power_switch_tag_from_usb_and_rc_core_input_devices_only():
    # A remote's or a keyboard's Power on USB, and one that comes through rc-core (an HDMI port's CEC,
    # a Raspberry Pi's, or an IR receiver), turns the screen off and never powers the host off
    # (ADR-0521); a board's own power button keeps the tag.
    rules = [line for line in (TV / "unos-kiosk-power.rules").read_text().splitlines()
             if line.strip() and not line.startswith("#")]

    assert rules == [
        'ACTION=="remove", GOTO="unos_kiosk_power_end"',
        'SUBSYSTEM=="input", KERNEL=="event*", ENV{ID_BUS}=="usb", TAG-="power-switch"',
        'SUBSYSTEM=="input", KERNEL=="event*", SUBSYSTEMS=="rc", TAG-="power-switch"',
        'LABEL="unos_kiosk_power_end"',
    ]
    # systemd's 70-power-switch.rules adds the tag, and udev reads the rules files in the order of
    # their names: the rule is installed under a name that sorts after it.
    installed = set(re.findall(r"/etc/udev/rules\.d/([\w.-]*power[\w.-]*\.rules)",  # not the PC's wake rule
                               (TV / "unos-kiosk-power.rules").read_text() + HOST_SCRIPT.read_text()
                               + (TV / "AGENTS.md").read_text()))
    assert installed == {"72-unos-kiosk-power.rules"} and sorted(["70-power-switch.rules", *installed])[0][:2] == "70"


# The host files of the PC (tv/pc/) and of the Raspberry Pi (tv/pi/)

@pytest.mark.parametrize("folder, names", [
    ("pc", ["20auto-upgrades", "52unos-kiosk-unattended-upgrades", "72-unos-kiosk-pc-wakeup.rules", "90-unos-kiosk-panic.conf",
            "unos-kiosk-grub.cfg", "unos-kiosk-local.conf", "unos-kiosk-pc-power.conf", "unos-kiosk-reboot-wake", "unos-kiosk-rtw88.conf",
            "unos-kiosk-watchdog", "unos-kiosk-watchdog.service"]),
    ("pi", ["unos-kiosk-local.conf"]),
])
def test_each_host_file_says_where_it_is_installed_as_tv_agents_md_does(folder, names):
    agents = (TV / "AGENTS.md").read_text()
    files = sorted((TV / folder).iterdir())

    assert [f.name for f in files] == names
    for f in files:
        installed = re.findall(r"Installed as (/[\w./-]+?)[.,]?(?:\s|$)", f.read_text())
        assert len(installed) == 1, f.name
        assert f"{folder}/{f.name} {installed[0]}" in " ".join(agents.split()), f.name
    for hook in ("unos-kiosk-reboot-wake", "unos-kiosk-watchdog") if folder == "pc" else ():  # systemd runs system-sleep's
        assert os.access(TV / folder / hook, os.X_OK), hook


def test_the_pi_keeps_its_kiosks_data_and_videos_on_its_disk_and_never_sleeps():
    # A Pi has no pools, and cannot suspend: the host script's sleep timer stays off (ADR-0521).
    unit = configparser.ConfigParser(strict=False, interpolation=None)
    unit.read_string((TV / "pi" / "unos-kiosk-local.conf").read_text())
    variables = dict(pair.split("=", 1) for line in unit["Service"]["Environment"].splitlines()
                     for pair in line.split())

    assert variables == {"UNOS_KIOSK_DATA": "/srv/unos-kiosk/data", "UNOS_KIOSK_MEDIA": "/srv/unos-kiosk/videos"}


def test_the_pc_keeps_out_of_the_power_states_that_may_freeze_it():
    # ADR-0516: no CPU idle state below C1, no ASPM, no deep power saving of the Wi-Fi card
    cmdline = re.findall(r'^GRUB_CMDLINE_LINUX_DEFAULT="(.*)"$', (TV / "pc" / "unos-kiosk-grub.cfg").read_text(), re.M)
    options = re.findall(r"^options (.+)$", (TV / "pc" / "unos-kiosk-rtw88.conf").read_text(), re.M)

    assert len(cmdline) == 1
    assert {"fbcon=map:9", "intel_idle.max_cstate=1", "processor.max_cstate=1", "pcie_aspm.policy=performance"} <= set(
        cmdline[0].split())
    assert options == ["rtw88_pci disable_aspm=y", "rtw88_core disable_lps_deep=y"]


SET_WATCHDOG = ("busctl set-property org.freedesktop.systemd1 /org/freedesktop/systemd1"
                " org.freedesktop.systemd1.Manager RuntimeWatchdogUSec t ")


@pytest.mark.parametrize("argument, identity, modprobe, ok, did", [
    # the boot: the module, then systemd's pings, of which the watchdog wants one a minute
    ("start", "IT87 WDT", 0, True, ["modprobe it87_wdt", SET_WATCHDOG + "60000000"]),
    # no such watchdog on this PC, or the chipset's, which never counts, came first: the service fails
    ("start", None, 1, False, ["modprobe it87_wdt"]),
    ("start", "iTCO_wdt", 0, False, ["modprobe it87_wdt"]),
    # the Super I/O may count on while the PC sleeps: off before a suspend, on again after the wake
    ("pre", "IT87 WDT", 0, True, [SET_WATCHDOG + "0"]),
    ("post", "IT87 WDT", 0, True, [SET_WATCHDOG + "60000000"]),
    ("post", None, 0, True, []),
])
def test_the_pcs_watchdog_is_on_from_the_boot_and_off_during_a_suspend(tmp_path, argument, identity, modprobe, ok, did):
    device, calls = tmp_path / "identity", tmp_path / "calls"
    if identity:
        device.write_text(identity + "\n")
    calls.touch()
    hook = (TV / "pc" / "unos-kiosk-watchdog").read_text()
    assert "/sys/class/watchdog/watchdog0/identity" in hook
    script = (f'modprobe() {{ echo "modprobe $*" >> "{calls}"; return {modprobe}; }}\n'
              f'busctl() {{ echo "busctl $*" >> "{calls}"; }}\n'
              + hook.replace("/sys/class/watchdog/watchdog0/identity", str(device)))

    done = subprocess.run(["sh", "-c", script, "unos-kiosk-watchdog", argument, "suspend"], capture_output=True, text=True, timeout=60)

    assert calls.read_text().splitlines() == did
    assert (done.returncode == 0) == ok, done.stderr


@pytest.mark.parametrize("argument, required, now, alarms, did", [
    # 03:58 is at 50000 today. logind has dropped the scheduled reboot by the time the hook runs, so
    # what counts is that Ubuntu wants one: the RTC's alarm for the next 03:58, after the old one is
    # cleared (an RTC refuses a second alarm)...
    ("pre", True, 40000, ["0", "50000"], []),
    ("pre", True, 60000, ["0", "136400"], []),
    ("pre", True, 49990, ["0", "136400"], []),  # too near: the PC may not be asleep yet when it rings
    # ...and the reboot scheduled anew after each wake
    ("post", True, 50002, [], ["shutdown -r 04:00"]),
    # no reboot wanted: no alarm left from before, and none scheduled
    ("pre", False, 40000, ["0"], []),
    ("post", False, 50002, [], []),
])
def test_a_reboot_that_updates_need_happens_at_four_though_a_suspend_drops_it(tmp_path, argument, required, now, alarms, did):
    flag, rtc, calls = tmp_path / "reboot-required", tmp_path / "wakealarm", tmp_path / "calls"
    if required:
        flag.touch()
    rtc.touch()
    calls.touch()
    hook = (TV / "pc" / "unos-kiosk-reboot-wake").read_text()
    assert "/run/reboot-required" in hook and "/sys/class/rtc/rtc0/wakealarm" in hook
    script = (f'shutdown() {{ echo "shutdown $*" >> "{calls}"; }}\n'
              f'date() {{ case "$*" in "+%s") echo {now} ;; "-d 03:58 +%s") echo 50000 ;;\n'
              '  "-d tomorrow 03:58 +%s") echo 136400 ;; "-d @"*) echo "some day" ;; *) return 1 ;; esac; }\n'
              + hook.replace("/run/reboot-required", str(flag)).replace("> /sys/class/rtc/rtc0/wakealarm", f">> {rtc}"))

    done = subprocess.run(["sh", "-c", script, "unos-kiosk-reboot-wake", argument, "suspend"], capture_output=True, text=True, timeout=60)

    assert done.returncode == 0 and not done.stderr, done.stderr
    assert rtc.read_text().split() == alarms
    assert calls.read_text().splitlines() == did
    assert 'Automatic-Reboot-Time "04:00"' in (TV / "pc" / "52unos-kiosk-unattended-upgrades").read_text()


def test_the_pcs_watchdog_starts_at_the_boot_and_a_panic_restarts_the_pc():
    unit = (TV / "pc" / "unos-kiosk-watchdog.service").read_text().splitlines()
    sysctl = (TV / "pc" / "90-unos-kiosk-panic.conf").read_text().splitlines()

    assert "ExecStart=/usr/lib/systemd/system-sleep/unos-kiosk-watchdog start" in unit
    assert "RemainAfterExit=yes" in unit and "WantedBy=multi-user.target" in unit
    assert [line for line in sysctl if not line.startswith("#")] == ["kernel.hardlockup_panic = 1", "kernel.panic = 10"]


def test_the_pc_sleeps_after_ten_idle_minutes():
    assert "UNOS_KIOSK_SLEEP_AFTER=15 UNOS_KIOSK_IDLE_SLEEP=600" in (TV / "pc" / "unos-kiosk-local.conf").read_text()


def test_the_kitchen_pc_leaves_power_to_its_logind():
    # Its logind suspends it (unos-kiosk-pc-power.conf), so the container leaves the key alone (ADR-0527).
    assert "Environment=UNOS_KIOSK_POWER=host" in (TV / "pc" / "unos-kiosk-local.conf").read_text().splitlines()


def test_the_data_folder_is_on_the_system_disk_and_only_roots():
    # A host that installed UNOS keeps the sign-in, the cookies and the volume in /var/lib/unos/kiosk, pool or
    # none (ADR-0527); the boards' and the PCs' own settings name another folder (local.conf).
    script = HOST_SCRIPT.read_text()

    assert "DATA=${UNOS_KIOSK_DATA:-/var/lib/unos/kiosk}" in script.splitlines()
    assert re.search(r"^watch\(\) \{\n(?:.*\n)*?  mkdir -p -m 0700 \"\$DATA\"\n", script, re.M)


def test_what_no_image_sees_is_named_as_kiosk_sh_reads_it_and_no_recipe_copies_it():
    # deploy/kiosk.sh image_key leaves these out of the image's name (ADR-0527): a name of tv/ itself per line,
    # no pattern, which it compares with the first component of each path; Docker leaves them out of the build,
    # so that a recipe that copies one fails instead of naming no new image for its change.
    lines = [line for line in (TV / ".dockerignore").read_text().splitlines() if line and not line.startswith("#")]
    assert lines and len(set(lines)) == len(lines)
    for name in lines:
        assert re.fullmatch(r"[A-Za-z0-9._-]+", name) and (TV / name).exists(), name
    assert {"AGENTS.md", "pc", "pi", "unos-kiosk-host.sh"} <= set(lines)
    for recipe in TV.glob("Dockerfile*"):
        for match in re.finditer(r"^COPY (?!--from)(.+) \S+$", recipe.read_text(), re.M):
            for source in match.group(1).split():
                assert source.split("/")[0] not in lines, (recipe.name, source)


def test_the_caches_are_in_the_containers_tmpfs():
    loop = (TV / "unos-kiosk.sh").read_text()

    assert "export XDG_DATA_HOME=/data/share XDG_CACHE_HOME=/cache" in loop.splitlines()
    assert "/data/cache" not in loop


def test_the_pcs_remote_keeps_its_power_key_for_logind_which_suspends_the_pc():
    logind = configparser.ConfigParser(interpolation=None)
    logind.optionxform = str  # type: ignore[assignment,method-assign]
    logind.read_string((TV / "pc" / "unos-kiosk-pc-power.conf").read_text())
    rules = [line for line in (TV / "pc" / "72-unos-kiosk-pc-wakeup.rules").read_text().splitlines()
             if line.strip() and not line.startswith("#")]

    assert dict(logind["Login"]) == {"HandlePowerKey": "suspend", "HandleSuspendKey": "suspend"}
    assert rules[0] == 'ACTION!="add", GOTO="unos_kiosk_wakeup_end"' and rules[-1] == 'LABEL="unos_kiosk_wakeup_end"'
    assert all(rule.endswith('TEST=="power/wakeup", ATTR{power/wakeup}="enabled"') for rule in rules[1:-1])


# The image recipes

RECIPES = ("Dockerfile", "Dockerfile.rk3588", "Dockerfile.x86", "Dockerfile.bcm2711")


def _stages(name: str) -> list[list[str]]:
    """The instructions of each stage of a recipe, continuation lines joined, comments left out."""
    stages: list[list[str]] = []
    for line in (TV / name).read_text().replace("\\\n", " ").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("FROM "):
            stages.append([])
        if stages:
            stages[-1].append(" ".join(line.split()))
    return stages


def test_every_image_copies_and_builds_the_same_kiosk_files():
    def kiosk(stage):
        return [step for step in stage if step.startswith(("COPY ", "CMD ")) and "--from=bianbu" not in step
                and "--from=rockchip" not in step and "--from=cog" not in step and "pick-deps" not in step]

    def native(name):
        stage = next(stage for stage in _stages(name) if stage[0].endswith(" AS native"))
        return [step for step in stage if step.startswith(("COPY ", "RUN pc="))]

    finals = {name: kiosk(_stages(name)[-1]) for name in RECIPES}
    assert all(final == finals["Dockerfile"] for final in finals.values()), finals
    assert all(native(name) == native("Dockerfile") for name in RECIPES)
    assert finals["Dockerfile"][-1] == 'CMD ["sh", "/usr/local/bin/unos-kiosk.sh"]'


def test_every_image_installs_the_smb_client_of_the_network_shares():
    # kiosk-media.py reads the network's shares through Debian's python3-smbc (ADR-0512).
    for name in RECIPES:
        installs = [step for step in _stages(name)[-1] if step.startswith("RUN apt-get update")]
        assert any(re.search(r"--no-install-recommends\b.* python3-smbc\b", step) for step in installs), name


def test_every_file_the_recipes_copy_is_in_their_folder():
    # the images' recipes build from tv/, the PC's screenshot tool from tv/test-tools/
    for name in (*RECIPES, "test-tools/Dockerfile.shot-x86"):
        folder = (TV / name).parent
        for stage in _stages(name):
            for step in stage:
                if step.startswith("COPY ") and "--from=" not in step:
                    sources = step.split()[1:-1]
                    assert sources and all((folder / source).exists() for source in sources), (name, step)


def test_no_recipe_fetches_its_own_syntax():
    # A `# syntax=docker/dockerfile:1` line fetches a moving tag from Docker Hub at every build, also one that
    # takes every layer from the cache (ADR-0520).
    for name in RECIPES:
        assert not re.match(r"#\s*syntax\s*=", (TV / name).read_text()), name


COG = ("https://github.com/Igalia/cog", "COG_COMMIT")


@pytest.mark.parametrize("name, pinned, fetched, patches", [
    ("Dockerfile.rk3588", {"MPP_COMMIT", "GST_RK_COMMIT", "LIBMALI_COMMIT", "COG_COMMIT"},
     [COG, ("https://github.com/nyanmisaka/rk-mirrors", "GST_RK_COMMIT"), ("https://github.com/rockchip-linux/mpp", "MPP_COMMIT")],
     ["cog-drm-rk3588.patch", "cog-drm-buffers.patch", "cog-drm-gles-flips.patch"]),
    # the PC's Cog: the RK3588's patch for connectors without modes, i915's cursor size, the
    # frames' buffers, its cursor on the display's CRTC (a Braswell's HDMI is on pipe C), and the GLES
    # renderer's page flips, for the GPUs drawn with it (ADR-0525, ADR-0533)
    ("Dockerfile.x86", {"COG_COMMIT"}, [COG],
     ["cog-drm-rk3588.patch", "cog-drm-x86-cursor.patch", "cog-drm-buffers.patch", "cog-drm-pi-cursor.patch",
      "cog-drm-gles-flips.patch"]),
    # the Raspberry Pi's Cog: the PC's patches but i915's cursor size, and its cursor on the display's
    # CRTC, not on the first one (its Writeback's)
    ("Dockerfile.bcm2711", {"COG_COMMIT"}, [COG],
     ["cog-drm-rk3588.patch", "cog-drm-buffers.patch", "cog-drm-pi-cursor.patch", "cog-drm-gles-flips.patch"]),
])
def test_every_fetched_source_is_pinned_by_its_full_commit(name, pinned, fetched, patches):
    text = (TV / name).read_text()
    pins = dict(re.findall(r"^ARG (\w+_COMMIT)=(\S+)$", text, re.M))

    assert set(pins) == pinned
    assert all(re.fullmatch(r"[0-9a-f]{40}", commit) for commit in pins.values()), pins
    assert sorted(re.findall(r"git fetch -q --depth 1 (\S+) \"\$(\w+)\"", text)) == fetched
    if "LIBMALI_COMMIT" in pinned:
        assert "https://raw.githubusercontent.com/JeffyCN/mirrors/$LIBMALI_COMMIT" in text
        # Arm's licence of libmali allows the published image only with a copy of the licence (ADR-0527), from
        # the same commit, which the final stage copies with the library.
        assert ('curl -fsSL -o /opt/mali/END_USER_LICENCE_AGREEMENT.txt "$base/END_USER_LICENCE_AGREEMENT.txt"'
                in text)
        assert "COPY --from=rockchip /opt/mali /opt/mali" in text
    assert re.findall(r"git apply /src/(\S+)", text) == patches
    for patch in patches:  # the DRM platform only, the one library rebuilt from Cog's tree
        touched = re.findall(r"^diff --git a/(\S+) b/", (TV / patch).read_text(), re.M)
        assert touched and all(path.startswith("platform/drm/") for path in touched), patch
    # the patches are made against the same commit of Cog: the RK3588's
    assert pins["COG_COMMIT"] == dict(re.findall(r"^ARG (COG_COMMIT)=(\S+)$", (TV / "Dockerfile.rk3588").read_text(), re.M))[
        "COG_COMMIT"]


@pytest.mark.parametrize("patch", ["cog-drm-rk3588.patch", "cog-drm-x86-cursor.patch", "cog-drm-buffers.patch",
                                   "cog-drm-pi-cursor.patch", "cog-drm-gles-flips.patch"])
def test_each_patch_of_cog_applies_to_the_lines_it_names(tmp_path, patch):
    # git apply against a stand-in of the files it changes, with its old lines where its hunks put
    # them: a hunk whose counts or lines do not add up fails the image's build only on its host.
    for chunk in re.split(r"^diff --git ", (TV / patch).read_text(), flags=re.M)[1:]:
        path = re.search(r"^--- a/(\S+)$", chunk, re.M)
        assert path, chunk[:80]
        lines: dict[int, str] = {}
        for hunk in re.finditer(r"^@@ -(\d+),\d+ \+\d+,\d+ @@.*\n((?:[ +-].*\n?)*)", chunk, re.M):
            at = int(hunk.group(1))
            for line in hunk.group(2).splitlines():
                if not line.startswith("+"):
                    lines[at], at = line[1:], at + 1
        target = tmp_path / path.group(1)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("".join(lines.get(n, f"/* line {n} */") + "\n" for n in range(1, max(lines) + 10)))
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)

    done = subprocess.run(["git", "apply", "--check", str(TV / patch)], cwd=tmp_path, capture_output=True, text=True)

    assert done.returncode == 0, done.stderr


def test_the_pis_image_takes_debians_packages_alone():
    # Debian's Mesa and GStreamer draw on the Pi and decode H.264 and HEVC with its decoders: no
    # second archive, as Raspberry Pi OS has (ADR-0521)
    text = (TV / "Dockerfile.bcm2711").read_text()

    assert {stage[0].split(" AS ")[0] for stage in _stages("Dockerfile.bcm2711")} == {
        "FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0"}
    assert not re.search(r"sources\.list|\.sources\b|keyrings|raspberrypi\.com", text)


def test_the_pi_decodes_h264_and_hevc_itself_and_has_no_decoder_of_vp9_or_av1():
    # The Pi decodes neither VP9 nor AV1: WebKit, finding no decoder of them, reports neither, and
    # YouTube serves H.264, which the Pi's decoder takes. WebKit's DMA-BUF sink off: it garbles the
    # HEVC decoder's tiled frames, which GStreamer's GL upload shows (ADR-0521).
    env = next(step for step in _stages("Dockerfile.bcm2711")[-1] if step.startswith("ENV GST_PLUGIN_PATH="))
    ranks = dict(item.split(":") for item in re.search(r"GST_PLUGIN_FEATURE_RANK=(\S+)", env).group(1).split(","))

    assert ranks["v4l2h264dec"] == ranks["v4l2slh265dec"] == "MAX"
    assert ranks["avdec_h264"] == ranks["avdec_h265"] == "MARGINAL"
    assert {name for name, rank in ranks.items() if rank == "NONE"} == {
        "avdec_vp9", "vp9dec", "avdec_av1", "dav1ddec", "av1dec"}
    assert "WEBKIT_GST_DMABUF_SINK_DISABLED=1" in env.split()


def test_the_pi_draws_with_cogs_gles_renderer_at_1080p_at_most():
    # Cog's modeset renderer cannot make a frame buffer of v3d's buffers on vc4, and the screen stays
    # black; the GLES one draws. 1080p at most: the Pi's GPU draws a 4K page too slowly (ADR-0521).
    env = next(step for step in _stages("Dockerfile.bcm2711")[-1] if step.startswith("ENV GST_PLUGIN_PATH="))

    assert "COG_PLATFORM_PARAMS=renderer=gles " in env
    assert "COG_PLATFORM_DRM_MODE_MAX=1920x1080@60" in env.split()


def _run_commands(name: str) -> list[list[list[str]]]:
    """The commands of each RUN step of a recipe, split at && and parsed as the shell would."""
    return [[shlex.split(part) for part in step[len("RUN "):].split(" && ")]
            for stage in _stages(name) for step in stage if step.startswith("RUN ")]


@pytest.mark.parametrize("name, edited", [
    ("Dockerfile", {"/opt/bianbu/gst/libgstspacemitcodec.so": "!"}),
    ("Dockerfile.rk3588", {"osal/mpp_soc.c": "", "gst/rockchipmpp/gstmppvideodec.c": ""}),
    ("Dockerfile.x86", {}),
    ("Dockerfile.bcm2711", {}),
])
def test_each_edit_of_a_fetched_file_is_checked_in_the_same_step(name, edited):
    # A sed whose line has moved upstream changes nothing: the grep after it fails the build
    # (the K1's checks that the old caps name is gone, the RK3588's that the new text is there).
    found = {}
    for commands in _run_commands(name):
        for i, command in enumerate(commands):
            if command[:2] != ["sed", "-i"]:
                continue
            checks = [later for later in commands[i + 1:]
                      if later[-1] == command[-1] and later[-4:-2] == ["grep", "-q"] and len(later) in (4, 5)]
            assert len(checks) == 1, (name, command)
            found[command[-1]] = "!" if checks[0][0] == "!" else ""
    assert found == edited


# unos-kiosk.sh, the container's loop

def test_the_loop_ends_a_page_process_that_outlived_cog_before_it_starts_the_next(tmp_path):
    # A page's process that outlives a Cog that crashed holds the sound card, and once held the
    # display, so the next Cog drew nothing (ADR-0518). And a Cog whose page's process died ends
    # too, or the screen would keep WebKit's error page.
    bin_, calls = tmp_path / "bin", tmp_path / "calls"
    bin_.mkdir()
    for name, body in {"cog": f'echo "cog $*" >> "{calls}"',
                       # the second time, the container stops
                       "pkill": f'echo "pkill $*" >> "{calls}"; [ "$(grep -c pkill "{calls}")" -lt 2 ] || kill -TERM $PPID',
                       "python3": "exit 0", "sleep": "exit 0"}.items():
        (bin_ / name).write_text(f"#!/bin/sh\n{body}\n")
        (bin_ / name).chmod(0o755)
    loop = (TV / "unos-kiosk.sh").read_text().replace("/tmp/unos-kiosk", str(tmp_path / "run")).replace("=/data/", f"={tmp_path}/data/")

    # kill 0 of the script's trap ends its process group: one of its own
    subprocess.run(["sh", "-c", loop], env={"PATH": f"{bin_}:{os.environ['PATH']}"}, capture_output=True,
                   timeout=60, start_new_session=True)

    did = calls.read_text().splitlines()
    assert [call.split()[0] for call in did] == ["cog", "pkill", "cog", "pkill"]
    assert did[1] == "pkill -KILL -x WPEWebProcess"
    assert "--webprocess-failure=exit" in did[0].split() and did[0].endswith(" http://127.0.0.1:8090/")


def _starts_cog(tmp_path: Path, says: str) -> list[str]:
    """What unos-kiosk.sh's Cog says, a shell's words that print lines, when the loop starts it once."""
    bin_, seen = tmp_path / "bin", tmp_path / "seen"
    bin_.mkdir()
    for name, body in {"cog": f'{says} >> "{seen}"; kill -TERM $PPID',
                       "pkill": "exit 1", "python3": "exit 0", "sleep": "exit 0"}.items():
        (bin_ / name).write_text(f"#!/bin/sh\n{body}\n")
        (bin_ / name).chmod(0o755)
    loop = (TV / "unos-kiosk.sh").read_text().replace("/tmp/unos-kiosk", str(tmp_path / "run")) \
        .replace("=/data/", f"={tmp_path}/data/").replace("=/cache", f"={tmp_path}/cache")
    subprocess.run(["sh", "-c", loop], env={"PATH": f"{bin_}:{os.environ['PATH']}"}, capture_output=True,
                   timeout=60, start_new_session=True)
    return seen.read_text().splitlines()


def test_cog_runs_with_the_subtitle_tracer_and_without_webkits_disk_buffer(tmp_path):
    # WebKit joins a file's subtitle streams in a concat element, and a Matroska film whose first
    # subtitle stream starts late never starts: GStreamer loads kiosksubs.c's tracer by its name in
    # GST_TRACERS. And WebKit, buffering a film on the disk, can leave it paused for good (ADR-0531).
    seen = _starts_cog(tmp_path, r'printf "%s\n" "$GST_TRACERS" "$WPE_SHELL_DISABLE_MEDIA_DISK_CACHE"')

    source = (TV / "kiosksubs.c").read_text()
    registered = re.findall(r'gst_tracer_register \(plugin, "([^"]+)"', source)
    assert registered == ["kiosksubs"] and seen == [*registered, "1"]
    # GStreamer takes the plugin of libgst<name>.so only under that name.
    assert re.findall(r"GST_PLUGIN_DEFINE \(GST_VERSION_MAJOR, GST_VERSION_MINOR, (\w+),", source) == registered


def test_a_video_may_start_with_sound_however_long_after_the_key_that_chose_it(tmp_path):
    # WebKit's autoplay policy, which Cog 0.18.4 cannot set, pauses a video with sound that the page
    # loads more than 5 s after a key: on a slow network YouTube's stood paused until the next key
    # (ADR-0536). The feature counts any earlier key in the page instead. Cog exits at once with a feature
    # that WebKit does not know, so each image's build looks for it.
    arguments = _starts_cog(tmp_path, r'printf "%s\n" "$@"')

    features = [argument for argument in arguments if argument.startswith("--features")]
    assert features == ["--features=MediaUserGestureInheritsFromDocument"]
    for name in RECIPES:
        assert "RUN cog --features=help | grep -q MediaUserGestureInheritsFromDocument" in _stages(name)[-1], name


def test_every_image_installs_the_subtitle_tracer_where_gstreamer_looks_for_plugins():
    for name in RECIPES:
        stages = _stages(name)
        native = next(stage for stage in stages if stage[0].endswith(" AS native"))
        assert any(step.startswith("COPY ") and "kiosksubs.c" in step.split() for step in native), name
        built = [step for step in native if "-o /src/libgstkiosksubs.so /src/kiosksubs.c" in step]
        assert len(built) == 1 and "$(pkg-config --cflags --libs gstreamer-1.0)" in built[0], name
        paths = re.search(r"\bGST_PLUGIN_PATH=(\S+)", " ".join(step for step in stages[-1] if step.startswith("ENV ")))
        assert paths, name
        copied = [step.split()[-1] for step in stages[-1] if step.startswith("COPY --from=native /src/libgstkiosksubs.so ")]
        assert len(copied) == 1 and copied[0].rstrip("/") in paths.group(1).split(":"), name


def test_the_tracer_hides_the_subtitle_streams_of_uridecodebin_alone():
    # playbin's uridecodebin, for a file: decodebin exposes the streams whose caps are uridecodebin's
    # caps, by default text and subpictures too. uridecodebin3 (playbin3, YouTube's MSE) is left as it is.
    source = re.sub(r"/\*.*?\*/", "", (TV / "kiosksubs.c").read_text(), flags=re.DOTALL)
    hook = source[source.index("\nelement_new ("):source.index("\nqueue_fed (")]
    assert '"element-new", G_CALLBACK (element_new)' in source
    assert hook.index('if (!made_by (element, "uridecodebin"))\n        return;') < hook.index("gst_caps_from_string")
    assert re.findall(r'gst_caps_from_string \("([^"]+)"\)', source) == ["video/x-raw(ANY); audio/x-raw(ANY)"]
    assert re.findall(r'g_object_set \(element, "([^"]+)"', hook) == ["caps"]


@pytest.fixture(scope="module")
def tracer(tmp_path_factory):
    """Runs what happens to a film's player through kiosksubs.c's hooks, compiled with a stand-in of
    GStreamer's few calls, and returns what WebKit hears: the levels, and "done" after a preroll."""
    compiler = shutil.which("cc")
    if not compiler:
        pytest.skip("no C compiler")
    here = tmp_path_factory.mktemp("kiosksubs")
    (here / "gst").mkdir()
    (here / "gst" / "gst.h").write_text(GST_STAND_IN)
    (here / "main.c").write_text((TV / "kiosksubs.c").read_text() + GST_STAND_IN_MAIN)
    subprocess.run([compiler, f"-I{here}", "-o", here / "main", here / "main.c"], check=True, capture_output=True, text=True)

    def run(*steps, player="playbin", decoder="uridecodebin", queue="queue2"):
        out = subprocess.run([here / "main", player, decoder, queue, *map(str, steps)], check=True,
                             capture_output=True, text=True, timeout=20).stdout.split()
        return [int(word) if word.isdigit() else word for word in out]
    run.estimates = lambda: subprocess.run([here / "main", "playbin", "uridecodebin", "queue2", "estimates"], check=False,
                                           capture_output=True, timeout=20).returncode
    return run


# playbin's queue holds 2 MB. A number is how full it is, in percent, when the next data comes; "flush"
# a jump's flush, and "done" the end of a preroll: the picture and the sound are there. The first 100 is
# the queue's own: it says so when its reports go off while it is low, as an empty one is.
def test_a_films_empty_queue_after_a_jump_pauses_nothing_until_it_has_been_full(tracer):
    # WebKit pauses at a level below 20 % and plays from 80 % on. After a jump the queue is empty again
    # and again until the decoder has its share: tens of pauses, and one of them could last (ADR-0534).
    assert tracer(0, 30, 0, 5, 60, 0) == [100]
    assert tracer("done", 0, 40, 0) == [100, 100, "done"]
    # Full once, it reports: the network that stops pauses the film, and full again plays it.
    assert tracer("done", 0, 50, 90) == [100, 100, "done", 90]
    assert tracer("done", 0, 90, 100, 0, 100) == [100, 100, "done", 90, 100, 0, 100]
    # The next jump silences it again.
    assert tracer("done", 100, "flush", 0, 50, 0, "done", 0, 40) == [100, 100, "done", 100, 100, "done"]


def test_a_films_queue_is_full_at_its_bytes_alone(tracer):
    # queue2 also counts as full at 2 s of the film by its own estimate, 0.75 MB at 3 Mbit/s: it would
    # never come to 80 % of its 2 MB, and the network that stops would pause no such film (ADR-0534).
    assert tracer.estimates() == 0


def test_a_film_that_waited_for_the_network_is_played_again(tracer):
    # WebKit forgets that it waits while the pause for the network is still being made: once that is
    # done it hears 0 % again, and the full queue after it, or before it, plays the film.
    assert tracer("done", 100, 0, "done", 100) == [100, 100, "done", 100, 0, 0, "done", 100]
    assert tracer("done", 100, 0, 100, "done") == [100, 100, "done", 100, 0, 100, 0, 100, "done"]
    # Only once: a preroll after that, such as a jump's, tells the full buffer alone.
    assert tracer("done", 100, 0, 100, "done", "done")[-3:] == ["done", 100, "done"]
    # A level at which WebKit did not wait asks for no 0 %.
    assert tracer("done", 100, 40, 100, "done") == [100, 100, "done", 100, 40, 100, 100, "done"]
    # A jump while the film waits: the queue says 100 % as its reports go off, and playbin at the preroll.
    assert tracer("done", 100, 0, "flush", 0, "done") == [100, 100, "done", 100, 0, 100, 0, 100, "done"]


def test_only_the_player_of_a_file_is_told_of_its_buffer(tracer):
    # YouTube's MSE plays in playbin3, with uridecodebin3; other bins' queues keep their reports.
    assert tracer("done", 0, 100, player="playbin3", decoder="uridecodebin3") == ["done", 0, 100]
    assert tracer(0, 100, decoder="playsink") == [0, 100]
    assert tracer(0, 100, queue="downloadbuffer") == [0, 100]


# What kiosksubs.c calls of GStreamer and GLib, enough to run its hooks: a player with a bin and a queue
# in it, which reports its level as queue2 does, and what the player's bus gets, printed.
GST_STAND_IN = r"""
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define FALSE 0
#define TRUE 1
typedef int gboolean, gint, GQuark; typedef unsigned guint; typedef void *gpointer; typedef unsigned long long GstClockTime;
typedef struct { int x; } GstTracer, GstCaps, GstPlugin, GstTracerClass;
typedef struct { const char *name; } GstElementFactory;
typedef struct { GstElementFactory factory; void *qdata; gboolean reports, low, estimates; int bytes; } GstElement;
typedef GstElement GstBin, GObject;
typedef enum { GST_MESSAGE_BUFFERING, GST_MESSAGE_ASYNC_DONE } GstMessageType;
typedef struct { GstMessageType type; GstElement *src; int level; } GstMessage;
typedef struct { int x; } GstPad;
typedef struct { int type; } GstPadProbeInfo;
typedef enum { GST_PAD_PROBE_OK } GstPadProbeReturn;
enum { GST_PAD_PROBE_TYPE_BUFFER = 1, GST_PAD_PROBE_TYPE_BUFFER_LIST = 2, GST_PAD_PROBE_TYPE_EVENT_FLUSH = 4 };
#define G_DEFINE_TYPE(T, t, P) static void t##_init (T *); static int t##_get_type (void) { return 0; }
#define G_CALLBACK(f) ((void *) (f))
#define G_OBJECT(o) (o)
#define GST_OBJECT(o) (o)
#define GST_ELEMENT(o) (o)
#define GST_TRACER(o) (o)
#define GST_OBJECT_NAME(f) ((f)->name)
#define GST_MESSAGE_TYPE(m) ((m)->type)
#define GST_MESSAGE_SRC(m) ((m)->src)
#define GST_PAD_PROBE_INFO_TYPE(i) ((i)->type)
#define GST_PLUGIN_DEFINE(...)
#define g_strcmp0 strcmp
#define g_free free
#define g_new0(T, n) calloc (n, sizeof (T))
#define g_quark_from_static_string(s) 1
#define g_object_set_qdata_full(o, q, d, f) ((o)->qdata = (d))
#define g_object_get_qdata(o, q) ((o)->qdata)
#define g_atomic_int_set(p, v) (*(p) = (v))
#define g_atomic_int_get(p) (*(p))
#define g_atomic_int_compare_and_exchange(p, a, b) (*(p) == (a) ? (*(p) = (b), TRUE) : FALSE)
#define gst_caps_from_string(s) NULL
#define gst_caps_unref(c) ((void) (c))
#define gst_element_get_factory(e) (&(e)->factory)
#define gst_object_unref(o) ((void) (o))
#define gst_tracer_register(p, n, t) ((void) (t), 1)
#define gst_message_parse_buffering(m, l) (*(l) = (m)->level)
static void (*born) (GObject *, GstClockTime, GstElement *);
static void (*added) (GObject *, GstClockTime, GstBin *, GstElement *, gboolean);
static void (*posting) (GObject *, GstClockTime, GstElement *, GstMessage *);
static GstPadProbeReturn (*probe) (GstPad *, GstPadProbeInfo *, gpointer);
static void gst_tracing_register_hook (void *tracer, const char *name, void *hook) {
    if (!strcmp (name, "element-new")) born = hook;
    if (!strcmp (name, "bin-add-post")) added = hook;
    if (!strcmp (name, "element-post-message-pre")) posting = hook;
}
static GstPad *gst_element_get_static_pad (GstElement *e, const char *name) { static GstPad p; return strcmp (name, "sink") ? NULL : &p; }
static void gst_pad_add_probe (GstPad *pad, int mask, void *f, gpointer data, void *notify) { if (pad && mask == 7) probe = f; }
static void g_object_get (gpointer o, const char *a, gboolean *reports, const char *b, guint *bytes, const char *c, guint *max, void *end) {
    if (strcmp (a, "use-buffering") || strcmp (b, "current-level-bytes") || strcmp (c, "max-size-bytes")) abort ();
    *reports = ((GstElement *) o)->reports; *bytes = ((GstElement *) o)->bytes; *max = 2097152;
}
static GstMessage *gst_message_new_buffering (GstElement *src, int level) {
    GstMessage *m = calloc (1, sizeof *m); m->type = GST_MESSAGE_BUFFERING; m->src = src; m->level = level; return m;
}
static void gst_element_post_message (GstElement *e, GstMessage *m) {
    posting (NULL, 0, e, m);  /* as GStreamer calls a tracer, before the bus gets the message */
    if (m->type == GST_MESSAGE_BUFFERING) printf ("%d\n", m->level); else puts ("done");
}
static GstElement *player;
static void g_object_set (gpointer o, const char *name, ...) {
    GstElement *e = o; va_list v; va_start (v, name);
    for (; name; name = va_arg (v, const char *)) {
        if (!strcmp (name, "caps")) { va_arg (v, void *); continue; }
        gboolean on = va_arg (v, int);
        if (!strcmp (name, "use-rate-estimate")) e->estimates = on;
        if (strcmp (name, "use-buffering")) continue;
        e->reports = on;
        if (!on && e->low) { e->low = FALSE; gst_element_post_message (player, gst_message_new_buffering (e, 100)); }
    }
    va_end (v);
}
"""
GST_STAND_IN_MAIN = r"""
int main (int argc, char **argv) {
    GstElement top = { { argv[1] } }, bin = { { argv[2] } }, queue = { { argv[3] }, NULL, TRUE, TRUE, TRUE, 0 };
    player = &top;
    kiosk_subs_init (NULL);
    born (NULL, 0, &top); born (NULL, 0, &bin); born (NULL, 0, &queue);
    added (NULL, 0, &bin, &queue, TRUE);
    for (int i = 4; i < argc; i++) {
        GstPadProbeInfo data = { GST_PAD_PROBE_TYPE_BUFFER }, flush = { GST_PAD_PROBE_TYPE_EVENT_FLUSH };
        GstMessage done = { GST_MESSAGE_ASYNC_DONE, &top, 0 };
        if (!strcmp (argv[i], "estimates")) return queue.estimates;
        if (!strcmp (argv[i], "done")) { gst_element_post_message (&top, &done); continue; }
        if (!strcmp (argv[i], "flush")) { if (probe) probe (NULL, &flush, &queue); continue; }
        queue.bytes = atoi (argv[i]) * 20972;
        if (probe) probe (NULL, &data, &queue);
        if (!queue.reports) continue;
        queue.low = atoi (argv[i]) < 100;
        gst_element_post_message (&top, gst_message_new_buffering (&queue, atoi (argv[i])));
    }
    return 0;
}
"""


# kioskaudiosink.c, the audio sink of WebKit's player

def test_the_pages_volume_leaves_the_remotes_level_alone():
    # playbin takes an element with GstStreamVolume in its audio sink (volume, pulsesink...) as its
    # own volume, and sets it to the page's video.volume: full loudness at the first video, whatever
    # the remote's level. alsasink and audioamplify have no such interface.
    source = re.sub(r"/\*.*?\*/", "", (TV / "kioskaudiosink.c").read_text(), flags=re.DOTALL)
    made = re.findall(r'gst_element_factory_make(?:_full)?\s*\(\s*([^,)]+)', source)
    assert sorted(made) == ['"alsasink"', '"audioamplify"']
    assert re.search(r'g_object_set \(self->gain, "amplification", muted \? 0\.0 : v \* v \* v, NULL\);', source)


def test_the_remote_turns_the_sound_up_past_its_own_level_as_far_as_the_sink_follows():
    # A film's 5.1 sound, mixed down to stereo, is quieter than a stereo one: above 100 the remote
    # amplifies. kiosk-keys.py and kioskaudiosink.c cut the level at the same top (ADR-0532).
    sink = re.sub(r"/\*.*?\*/", "", (TV / "kioskaudiosink.c").read_text(), flags=re.DOTALL)
    keys = (TV / "kiosk-keys.py").read_text()
    top = re.findall(r"^#define MAX_LEVEL (\d+)$", sink, flags=re.MULTILINE)
    assert top == re.findall(r"^MAX_LEVEL = (\d+)$", keys, flags=re.MULTILINE) == ["150"]
    assert re.findall(r"CLAMP \(level, 0, (\w+)\)", sink) == ["MAX_LEVEL"]
    assert re.findall(r"min\((\w+), ", keys) == ["MAX_LEVEL", "MAX_LEVEL"]


def test_the_volume_stops_at_its_top_where_the_bar_on_the_screen_is_full():
    # kiosk-keys.py's Keys.volume, with what it writes kept here (its fcntl and devices are the board's).
    tree = ast.parse((TV / "kiosk-keys.py").read_text())
    keys = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Keys")
    volume = next(node for node in keys.body if isinstance(node, ast.FunctionDef) and node.name == "volume")
    shown: list[dict] = []
    scope: dict = {"KEY_MUTE": 113, "KEY_VOLUMEUP": 115, "STEP": 5, "MAX_LEVEL": 150, "RUN": "/run", "json": json,
                   "write_atomic": lambda path, text: shown.append(json.loads(text))}
    exec(compile(ast.Module(body=[volume], type_ignores=[]), "kiosk-keys.py", "exec"), scope)
    me = types.SimpleNamespace(level=140, muted=False, save_volume=lambda: None)

    for code in (115, 115, 115, 113, 114):  # up to the top and once more, mute, down
        scope["volume"](me, code)

    assert [msg["bar"] for msg in shown] == [96, 100, 100, 0, 96]
    assert (me.level, me.muted) == (145, False)


def test_a_pause_stops_the_sound_cards_stream():
    # A stream paused in the card does not outlive a suspend: the video never went on, and the page
    # hung when its player closed (ADR-0530). alsasink pauses in the card where the card can.
    source = re.sub(r"/\*.*?\*/|//[^\n]*", "", (TV / "kioskaudiosink.c").read_text(), flags=re.DOTALL)
    stop_on_pause = re.search(r"^stop_on_pause \(GstElement \*alsasink\)\n\{(.*?)^\}", source, re.DOTALL | re.MULTILINE)
    assert stop_on_pause, "no stop_on_pause"
    assert "klass->pause = klass->stop;" in stop_on_pause[1]
    assert "klass->resume = NULL;" in stop_on_pause[1]
    init = re.search(r"^kiosk_audio_sink_init \(KioskAudioSink \*self\)\n\{(.*?)^\}", source, re.DOTALL | re.MULTILINE)
    # After the early return for a missing element, so that it runs for the alsasink in use.
    assert init and "stop_on_pause (sink);" in init[1].rpartition("return;")[2]


def test_every_image_builds_the_sound_element_with_the_headers_it_includes():
    # <gst/audio/gstaudiosink.h> is in libgstreamer-plugins-base1.0-dev, which WebKit's own
    # development package does not bring.
    assert "#include <gst/audio/gstaudiosink.h>" in (TV / "kioskaudiosink.c").read_text()
    for name in RECIPES:
        stage = next(stage for stage in _stages(name) if stage[0].endswith(" AS native"))
        installs = " ".join(step for step in stage if "apt-get install" in step)
        assert "libgstreamer-plugins-base1.0-dev" in installs.split(), name


# yt-keys.js, with node

# Runs yt-keys.js in a stand-in of the page's window with a 3840x2160 screen, whose own
# MediaSource.isTypeSupported says yes to any type but video/x-unknown (WebKit ignores the
# parameters), and prints the answers to the queries of argv[3].
YT_RUNNER = r"""
const vm = require('node:vm');
const fs = require('node:fs');
const [, script, withCaps, queriesJson] = process.argv;
class Navigator {}
const navigator = new Navigator();
if (withCaps === 'yes') navigator.mediaCapabilities = { own: true };
const window = {
  MediaSource: { isTypeSupported: (type) => !String(type).startsWith('video/x-unknown') },
  screen: { width: 3840, height: 2160 }, navigator, Navigator,
  location: { hash: '', search: '', href: '' }, document: { querySelector: () => null, querySelectorAll: () => [] },
  addEventListener() {}, console, setTimeout, setInterval, clearInterval, Promise,
};
window.window = window;
vm.runInNewContext(fs.readFileSync(script, 'utf8'), window);
(async () => {
  const out = [];
  for (const [kind, arg] of JSON.parse(queriesJson)) {
    if (kind === 'type') out.push(window.MediaSource.isTypeSupported(arg));
    else if (kind === 'own') out.push(window.navigator.mediaCapabilities.own === true);
    else out.push(await window.navigator.mediaCapabilities.decodingInfo(arg));
  }
  process.stdout.write(JSON.stringify(out));
})();
"""


def _yt(queries: list, with_caps: bool = False) -> list:
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    done = subprocess.run([node, "-e", YT_RUNNER, str(TV / "yt-keys.js"), "yes" if with_caps else "no",
                           json.dumps(queries)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


AV1_4K60 = 'video/webm; codecs="av01.0.12M.08"; width=3840; height=2160; framerate=60'


@pytest.mark.parametrize("parameters, supported", [
    ("", True),
    ("; width=3840; height=2160; framerate=60", True),
    ("; width=99999", False),
    ("; height=4320", False),
    ("; framerate=9999", False),
    ("; framerate=61", False),
    ("; bitrate=100000000", True),
    ("; bitrate=100000001", False),
    ("; width=abc", False),
    ('; cryptoblockformat="subsample"', True),
    ("; cryptoblockformat=invalidformat", False),
    ("; decode-to-texture=true", True),
    ("; decode-to-texture=maybe", False),
    ("; experimental=invalid", False),
    ("; tunnelmode=true", False),
    ("; eotf=bt709", True),
])
def test_isTypeSupported_checks_the_parameters_that_youtube_probes(parameters, supported):
    assert _yt([["type", f'video/webm; codecs="vp09.00.51.08"{parameters}']]) == [supported]


@pytest.mark.parametrize("codecs, supported", [
    ("vp09.00.51.08", True), ("vp09.02.51.10.01.09.01.09.00", True),  # SDR: BT.709's transfer
    ("vp09.02.51.10.01.09.16.09.00", False), ("vp09.02.51.10.01.09.18.09.00", False),  # HDR: PQ, HLG
    ("av01.0.12M.08", True), ("av01.0.12M.10.0.110.09.01.09.0", True),
    ("av01.0.12M.10.0.110.09.16.09.0", False), ("av01.0.12M.10.0.110.09.18.09.0", False),
    ("vp09.00.51.08, vp09.02.51.10.01.09.16.09.00", False),
])
def test_no_hdr_stream_is_supported_which_the_display_would_show_washed_out(codecs, supported):
    assert _yt([["type", f'video/webm; codecs="{codecs}"']]) == [supported]
    assert _yt([["type", 'video/webm; codecs="vp09.00.51.08"; eotf=smpte2084']]) == [False]


def test_a_type_that_webkit_refuses_stays_refused():
    assert _yt([["type", "video/x-unknown; width=1920"], ["type", AV1_4K60]]) == [False, True]


def test_mediaCapabilities_answers_like_isTypeSupported():
    video = {"contentType": 'video/webm; codecs="av01.0.12M.08"', "width": 3840, "height": 2160, "framerate": 60,
             "bitrate": 20_000_000}
    yes = {"supported": True, "smooth": True, "powerEfficient": True}
    no = {"supported": False, "smooth": False, "powerEfficient": False}

    assert _yt([
        ["info", {"type": "media-source", "video": video}],
        ["info", {"type": "media-source", "video": {**video, "width": 7680, "height": 4320}}],
        ["info", {"type": "media-source", "video": {**video, "framerate": 120}}],
        ["info", {"type": "media-source", "video": {**video, "contentType": "video/x-unknown"}}],
        ["info", {"type": "media-source", "audio": {"contentType": 'audio/webm; codecs="opus"'}}],
        ["info", {"type": "media-source"}],
        ["info", {"type": "media-source", "video": {**video, "hdrMetadataType": "smpteSt2086"}}],
        ["info", {"type": "media-source", "video": {**video, "transferFunction": "pq"}}],
        ["info", {"type": "media-source", "video": {**video, "transferFunction": "srgb"}}],
    ]) == [yes, no, no, no, yes, no, no, no, yes]


def test_a_browser_with_mediaCapabilities_keeps_its_own():
    assert _yt([["own", None], ["type", "video/webm; width=99999"]], with_caps=True) == [True, False]


# yt-seek.js, with node (ADR-0522)

# Runs yt-seek.js in a stand-in of the page: one media element, MediaSources made into blob: URLs,
# whose SourceBuffers only count their appends, and the steps of argv[3]; prints each time set on
# the element, by the page or by the script. A set starts a seek, which ends with a seeked event.
SEEK_RUNNER = r"""
const vm = require('node:vm');
const fs = require('node:fs');
const [, script, stepsJson] = process.argv;
const ctx = vm.createContext({ console });
vm.runInContext(`
  globalThis.window = globalThis;
  const seen = {};
  globalThis.document = { addEventListener(type, f) { (seen[type] ||= []).push(f); } };
  globalThis.fire = (type, target) => (seen[type] || []).forEach(f => f({ target }));
  globalThis.URL = { made: 0, createObjectURL(object) { return 'blob:https://www.youtube.com/' + ++this.made; } };
  globalThis.HTMLMediaElement = class {
    constructor(src) { this.now = 0; this.sets = []; this.currentSrc = src; this.ranges = []; this.readyState = 1; this.seeking = false; }
    get buffered() { const r = this.ranges; return { length: r.length, start: i => r[i][0], end: i => r[i][1] }; }
  };
  Object.defineProperty(HTMLMediaElement.prototype, 'currentTime', { configurable: true,
    get() { return this.now; }, set(v) { this.now = Number(v); this.sets.push(this.now); this.seeking = true; } });
  globalThis.SourceBuffer = class {
    constructor() { this.timestampOffset = 0; this.ends = []; this.appends = 0; }
    appendBuffer(data) { this.appends += 1; }
    addEventListener(type, f) { if (type === 'updateend') this.ends.push(f); }
  };
  globalThis.MediaSource = class {
    constructor() { this.seen = {}; this.readyState = 'open'; }
    addSourceBuffer(type) { return new SourceBuffer(); }
    addEventListener(type, f) { (this.seen[type] ||= []).push(f); }
    fire(type, state) { this.readyState = state; (this.seen[type] || []).forEach(f => f()); }
  };
`, ctx);
vm.runInContext(fs.readFileSync(script, 'utf8'), ctx);
ctx.steps = JSON.parse(stepsJson);
vm.runInContext(`
  let el = null;
  const sources = [], buffers = [];
  for (const [kind, a, b] of steps) {
    if (kind === 'element') el = new HTMLMediaElement(a);
    else if (kind === 'source') sources.push(new MediaSource());
    else if (kind === 'attach') el.currentSrc = URL.createObjectURL(sources[a]);
    else if (kind === 'buffer') buffers.push(sources[a].addSourceBuffer(b));
    else if (kind === 'offset') buffers[a].timestampOffset = b;
    else if (kind === 'append') buffers[a].appendBuffer(Uint8Array.from(b.match(/../g) || [], h => parseInt(h, 16)));
    else if (kind === 'buffered') el.ranges = a;
    else if (kind === 'updateend') buffers[a].ends.forEach(f => f());
    else if (kind === 'end') sources[a].fire('sourceended', 'ended');
    else if (kind === 'close') sources[a].fire('sourceclose', 'closed');
    else if (kind === 'play') el.now = a;
    else if (kind === 'seek') el.currentTime = a;
    else if (kind === 'seeked') { if (a !== 'stale') el.seeking = false; if (a !== 'missed') fire('seeked', el); }
  }
  globalThis.out = JSON.stringify({ sets: el.sets, appends: buffers.map(sb => sb.appends) });
`, ctx);
process.stdout.write(ctx.out);
"""

VIDEO = 'video/mp4; codecs="avc1.64002A"'
AUDIO = 'audio/mp4; codecs="mp4a.40.2"'
NON_SYNC = 0x10000  # sample_is_non_sync_sample


def _box(kind: str, *parts: bytes) -> bytes:
    body = b"".join(parts)
    return struct.pack(">I", 8 + len(body)) + kind.encode() + body


def _init(timescale: int, version: int = 0) -> str:
    """An fMP4 init segment of one track: ftyp, then moov with its trak's mdhd."""
    if version:
        mdhd = _box("mdhd", bytes([1, 0, 0, 0]), struct.pack(">QQIQ", 0, 0, timescale, 0), bytes(4))
    else:
        mdhd = _box("mdhd", bytes(4), struct.pack(">IIII", 0, 0, timescale, 0), bytes(4))
    moov = _box("moov", _box("mvhd", bytes(100)), _box("trak", _box("tkhd", bytes(84)), _box("mdia", mdhd)))
    return (_box("ftyp", b"iso5", bytes(4)) + moov).hex()


def _fragment(start: float, timescale: int, offset: int = 0, version: int = 1, layout: str = "each",
              sync: bool = True) -> bytes:
    """A media fragment of three samples whose decode starts at `start` and whose first sample
    shows `offset` ticks later (trun's composition offset), as YouTube's H.264 fragments do. The
    samples' flags are each sample's own (`each`), or the first sample's in trun over tfhd's
    default of a non-sync sample (`first`)."""
    base = round(start * timescale)
    first = 0 if sync else NON_SYNC
    if version:
        tfdt = _box("tfdt", bytes([1, 0, 0, 0]), struct.pack(">Q", base))
    else:
        tfdt = _box("tfdt", bytes(4), struct.pack(">I", base))
    if layout == "each":  # data offset; each sample's duration, size, flags and offset
        tfhd = _box("tfhd", struct.pack(">II", 0x020000, 1))
        samples = b"".join(struct.pack(">IIII", 512, 300, flags, offset) for flags in (first, NON_SYNC, NON_SYNC))
        trun = _box("trun", struct.pack(">III", version << 24 | 0x1 | 0x100 | 0x200 | 0x400 | 0x800, 3, 0), samples)
    else:  # data offset and the first sample's flags; each sample's duration, size and offset
        tfhd = _box("tfhd", struct.pack(">III", 0x020020, 1, NON_SYNC))
        samples = b"".join(struct.pack(">III", 512, 300, offset) for _ in range(3))
        trun = _box("trun", struct.pack(">IIII", version << 24 | 0x1 | 0x4 | 0x100 | 0x200 | 0x800, 3, 0, first), samples)
    moof = _box("moof", _box("mfhd", bytes(8)), _box("traf", tfhd, tfdt, trun))
    return moof + _box("mdat", bytes(900))


def _seek(steps: list) -> dict:
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    done = subprocess.run([node, "-e", SEEK_RUNNER, str(TV / "yt-seek.js"), json.dumps(steps)],
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def _youtube(version: int = 0) -> list:
    """A YouTube player's start: its MediaSource with a video and a sound SourceBuffer, and their
    init segments, the video's in a timescale of 12800, the sound's of 44100."""
    return [["element", ""], ["source"], ["attach", 0], ["buffer", 0, VIDEO], ["buffer", 0, AUDIO],
            ["append", 0, _init(12800, version)], ["append", 1, _init(44100)]]


def _appends(*starts: float, buffer: int = 0) -> list:
    return [["append", buffer, _fragment(start, 12800, 256).hex()] for start in starts]


def test_a_resume_between_two_keyframes_goes_on_to_the_next_once_it_is_buffered():
    # The owner's video resumed at 2974 s, 5.7 s into the fragment of 2968.32 s (ADR-0522).
    first, second = _fragment(2968.32, 12800, 256), _fragment(2975.32, 12800, 256)
    done = _seek([*_youtube(), ["seek", 2974],
                  ["append", 0, first[:200].hex()], ["append", 0, first[200:].hex()],
                  ["buffered", [[2968.34, 2975.34]]], ["updateend", 0],
                  ["append", 0, second.hex()], ["updateend", 0],
                  ["buffered", [[2968.34, 2981.5]]], ["updateend", 1]])

    assert done["sets"] == pytest.approx([2974, 2975.34])
    assert done["appends"] == [4, 1]  # every append still reaches the SourceBuffer


@pytest.mark.parametrize("version", [0, 1])
@pytest.mark.parametrize("layout", ["each", "first"])
def test_the_keyframes_are_read_from_either_version_and_layout_of_the_boxes(version, layout):
    fragments = [_fragment(start, 12800, 256, version=version, layout=layout) for start in (2968.32, 2975.32)]
    done = _seek([*_youtube(version=version), *(["append", 0, f.hex()] for f in fragments),
                  ["buffered", [[2968.34, 2981.5]]], ["seek", 2974]])

    assert done["sets"] == pytest.approx([2974, 2975.34])


def test_each_fragment_of_one_append_is_a_keyframe():
    joined = b"".join(_fragment(start, 12800, 256) for start in (10, 15, 20))
    done = _seek([*_youtube(), ["append", 0, joined.hex()], ["buffered", [[10.02, 25]]], ["seek", 13]])

    assert done["sets"] == pytest.approx([13, 15.02])


@pytest.mark.parametrize("cut", [60, 98])  # in tfdt; in trun, before the first sample's offset
def test_a_fragment_cut_off_inside_its_moof_adds_no_keyframe(cut):
    # Read cut in trun, it would give 15.00 for the keyframe at 15.02, a frame before it.
    fragment = _fragment(15, 12800, 256)
    assert fragment[4:8] == b"moof" and cut < struct.unpack(">I", fragment[:4])[0]
    done = _seek([*_youtube(), *_appends(10), ["append", 0, fragment[:cut].hex()], ["append", 0, fragment[cut:].hex()],
                  ["append", 0, fragment.hex()], *_appends(20), ["buffered", [[10.02, 25]]], ["seek", 13]])

    assert done["sets"] == pytest.approx([13, 15.02])


def test_a_fragment_that_starts_with_no_sync_sample_is_no_keyframe():
    done = _seek([*_youtube(), *_appends(2968.32), ["append", 0, _fragment(2975.32, 12800, 256, sync=False).hex()],
                  *_appends(2981.5), ["buffered", [[2968.34, 2986]]], ["seek", 2974]])

    assert done["sets"] == pytest.approx([2974, 2981.52])


def test_a_seek_back_goes_to_the_keyframe_before():
    done = _seek([*_youtube(), *_appends(2994.44, 3001.48, 3005.04), ["buffered", [[2969.99, 3078.34]]],
                  ["play", 3043.6], ["seek", 3003.507]])

    assert done["sets"] == pytest.approx([3003.507, 3001.5])


@pytest.mark.parametrize("to", [3020.64, 3020.898, 3021.12])
def test_a_seek_close_after_a_keyframe_stays_where_it_is(to):
    done = _seek([*_youtube(), *_appends(3016.6, 3020.6, 3024.6), ["buffered", [[2969.99, 3078.34]]],
                  ["play", 3001.18], ["seek", to]])

    assert done["sets"] == pytest.approx([to])


@pytest.mark.parametrize("to", [13, 13.1, 13.9, 12.2])
def test_the_pages_small_change_of_the_time_is_no_seek(to):
    # YouTube's own nudges over a gap or a stall, and a write of the time it is at.
    done = _seek([*_youtube(), *_appends(10, 15, 20), ["buffered", [[10.02, 25]]], ["play", 13], ["seek", to]])

    assert done["sets"] == pytest.approx([to])


def test_the_pages_seek_back_to_the_time_moved_away_from_is_left_alone():
    # Were it moved again, a page that holds on to its time would seek back and forth.
    done = _seek([*_youtube(), *_appends(2968.32, 2975.32), ["buffered", [[2968.34, 2981.5]]],
                  ["seek", 2974], ["seek", 2974], ["seek", 2990]])

    assert done["sets"] == pytest.approx([2974, 2975.34, 2974, 2990])


def test_a_resume_in_the_last_fragment_goes_back_to_its_keyframe_once_the_stream_ends():
    done = _seek([*_youtube(), *_appends(3515.32), ["buffered", [[3515.34, 3522.5]]], ["seek", 3521],
                  ["updateend", 0], ["end", 0]])

    assert done["sets"] == pytest.approx([3521, 3515.34])


def test_the_sounds_fragments_are_no_keyframes():
    # The sound's fragment of 2973.9 s would put 2974 within reach of a keyframe.
    done = _seek([*_youtube(), ["append", 1, _fragment(2973.9, 44100).hex()], *_appends(2968.32, 2975.32),
                  ["buffered", [[2968.34, 2981.5]]], ["seek", 2974]])

    assert done["sets"] == pytest.approx([2974, 2975.34])


def test_the_keyframes_follow_the_sourcebuffers_timestamp_offset():
    done = _seek([*_youtube(), ["offset", 0, 100], ["append", 0, _fragment(0, 12800).hex()],
                  ["append", 0, _fragment(5, 12800).hex()], ["buffered", [[100, 110]]], ["seek", 102]])

    assert done["sets"] == pytest.approx([102, 105])


@pytest.mark.parametrize("missed", [False, True])
def test_a_seek_that_ends_before_its_keyframe_is_buffered_is_left_alone(missed):
    done = _seek([*_youtube(), ["seek", 2974], *_appends(2968.32, 2975.32), ["buffered", [[2968.34, 2975.34]]],
                  ["updateend", 0], ["seeked", "missed" if missed else None], ["buffered", [[2968.34, 2981.5]]],
                  ["updateend", 0]])

    assert done["sets"] == pytest.approx([2974])


def test_the_seeked_of_a_seek_before_leaves_the_pending_one():
    done = _seek([*_youtube(), ["play", 100], ["seek", 50], ["seek", 2974], ["seeked", "stale"],
                  *_appends(2968.32, 2975.32), ["buffered", [[2968.34, 2981.5]]], ["updateend", 0]])

    assert done["sets"] == pytest.approx([50, 2974, 2975.34])


def test_an_elements_keyframes_are_its_own_mediasources():
    # Another MediaSource of the page, made before the element's own, has keyframes of another video.
    other = [["source"], ["buffer", 0, VIDEO], ["append", 0, _init(12800)], *_appends(2972, 2980)]
    own = [["source"], ["attach", 1], ["buffer", 1, VIDEO], ["buffer", 1, AUDIO], ["append", 1, _init(12800)],
           ["append", 2, _init(44100)], *_appends(2968.32, 2975.32, buffer=1)]
    done = _seek([["element", ""], *other, *own, ["buffered", [[2968.34, 2981.5]]], ["seek", 2974]])

    assert done["sets"] == pytest.approx([2974, 2975.34])


def test_a_video_that_is_no_media_source_is_left_alone():
    # The kiosk's own player plays the pools' files from kiosk-media.py, not through a MediaSource.
    steps = [["element", "http://127.0.0.1:8090/v/a.mp4"], *_youtube()[1:2], *_youtube()[3:]]
    done = _seek([*steps, *_appends(2968.32, 2975.32), ["buffered", [[2968.34, 2981.5]]], ["seek", 2974]])

    assert done["sets"] == pytest.approx([2974])


def test_only_the_raspberry_pis_image_seeks_youtube_to_keyframes():
    # Only the Pi's H.264 decoder is too slow to decode a fragment's frames up to a seek's time
    # while YouTube appends the fragment again (ADR-0522): kioskext.c runs yt-seek.js in YouTube's main
    # frame when UNOS_KIOSK_KEYFRAME_SEEK is 1, which Dockerfile.bcm2711 alone sets.
    for name in RECIPES:
        envs = [word for step in _stages(name)[-1] if step.startswith("ENV ") for word in step.split()[1:]]
        assert ("UNOS_KIOSK_KEYFRAME_SEEK=1" in envs) == (name == "Dockerfile.bcm2711"), name
    source = (TV / "kioskext.c").read_text()
    assert re.search(r'if \(g_strcmp0 \(g_getenv \("UNOS_KIOSK_KEYFRAME_SEEK"\), "1"\) == 0\)\s*'
                     r'seek_js = load \("yt-seek\.js"\);', source)
    main = re.search(r"if \(youtube && main\) \{(.*?)\}", source, flags=re.DOTALL)
    assert main and 'run (ctx, seek_js, "unos-kiosk:yt-seek.js", uri);' in main.group(1)
    assert source.count("seek_js") == 3  # declared, loaded, run


# test-tools/make-edid.py


def _data_blocks(cea):
    """The CEA-861 extension's data blocks, as (tag, payload)."""
    blocks, at = [], 4
    while at < cea[2]:
        tag, size = cea[at] >> 5, cea[at] & 0x1F
        blocks.append((tag, cea[at + 1:at + 1 + size]))
        at += 1 + size
    return blocks


@pytest.mark.parametrize("mode", ["1920x1080", "1024x768"])
def test_the_made_up_edid_is_an_hdmi_sink_of_its_mode_that_takes_stereo_sound(mode):
    # vc4 sends sound only to a sink whose EDID says HDMI (ADR-0521): HDMI's vendor block, and an
    # audio block for LPCM, or the kernel's ELD names no format.
    made = subprocess.run([sys.executable, str(TV / "test-tools" / "make-edid.py"), mode],
                          capture_output=True, check=True).stdout
    base, cea = made[:128], made[128:]

    assert len(made) == 256 and base[:8] == bytes([0, 255, 255, 255, 255, 255, 255, 0]) and base[126] == 1
    assert sum(base) % 256 == 0 and sum(cea) % 256 == 0
    dtd = base[54:72]
    assert (dtd[2] | (dtd[4] >> 4) << 8, dtd[5] | (dtd[7] >> 4) << 8) == tuple(map(int, mode.split("x")))
    clock_khz = (dtd[0] | dtd[1] << 8) * 10
    total = ((dtd[2] | (dtd[4] >> 4) << 8) + (dtd[3] | (dtd[4] & 0xF) << 8)) * \
        ((dtd[5] | (dtd[7] >> 4) << 8) + (dtd[6] | (dtd[7] & 0xF) << 8))
    assert round(clock_khz * 1000 / total) == 60
    assert cea[:2] == bytes([0x02, 0x03]) and cea[3] & 0x40  # CEA-861 rev 3 with basic audio
    blocks = dict(_data_blocks(cea))
    audio = blocks[1]
    assert (audio[0] >> 3) & 0xF == 1 and (audio[0] & 7) + 1 == 2  # LPCM, two channels
    assert blocks[3][:3] == bytes([0x03, 0x0C, 0x00])  # HDMI's IEEE OUI, 00-0C-03


def test_make_edid_takes_one_of_its_modes_only():
    run = subprocess.run([sys.executable, str(TV / "test-tools" / "make-edid.py"), "3840x2160"],
                         capture_output=True, text=True)

    assert run.returncode != 0 and not run.stdout and "1920x1080|1024x768" in run.stderr

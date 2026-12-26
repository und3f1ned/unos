#!/usr/bin/env python3
"""The unos-kiosk player's local web server, on 127.0.0.1 only:
    /                 the menu (www/menu.html); other paths under / are files of www/
    /api/list?path=P  JSON of folder P: its folders and video files
    /api/film         JSON of how the share of the last network video stands: answers, waiting, lost
    /media/P          a video file, with Range requests, so that WebKit can seek
    /subs/P           the .srt next to video P as WebVTT (UTF-8, else CP1251)
P is a path below the media root, read-only (the host's pools), or a path of the network's shares
(ADR-0512): // lists the hosts of the LAN that announce SMB, or whose SMB port accepts, and have
a share that opens as guest, //HOST their shares, //HOST/SHARE/... their folders and videos, HOST
the address that the search found. Dot names, apps, lost+found and the copies of restores (restore_*, restored-*), at any
depth, are neither listed nor served, on the network in any case, nor is anything a link reaches
outside the root, nor a file that is no video, nor a request whose Host is not this server's own:
a page of another site that a name of its own leads here reads nothing (ADR-0511). A network video
waits for a share that stops answering, and goes on where it stood (ADR-0535).

    kiosk-media.py [--root /media] [--www /usr/local/share/unos-kiosk/www] [--port 8090] [--lan ADDRESS/PREFIX]
"""
import argparse
import contextlib
import errno
import ipaddress
import json
import math
import mimetypes
import os
import re
import secrets
import select
import shutil
import socket
import stat
import struct
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlsplit

VIDEO = {".mp4": "video/mp4", ".m4v": "video/mp4", ".mkv": "video/x-matroska", ".webm": "video/webm",
         ".mov": "video/quicktime", ".avi": "video/x-msvideo", ".ts": "video/mp2t", ".m2ts": "video/mp2t",
         ".mpg": "video/mpeg", ".mpeg": "video/mpeg", ".wmv": "video/x-ms-wmv", ".flv": "video/x-flv",
         ".3gp": "video/3gpp"}
HIDDEN = {"apps", "lost+found"}  # with the dot names and the restored copies: what unos-kiosk-host.sh covers
HIDDEN_PREFIXES = (".", "restore_", "restored-")
CHUNK = 1 << 20
NET = "//"  # the network's shares in a path P
NET_CHUNK = 256 << 10  # one SMB read, during which no other request reads SMB
NET_SUBS_MAX = 4 << 20  # the largest .srt read from a share
NET_UNSAFE = re.compile(r'[\\/:*?"<>|\x00-\x1f\x7f]')  # what SMB reads as more than a name, and control characters
DISCOVERY_TTL = 30  # seconds: the network's list searches again when the last search is older
MDNS_PORT = 5353
MDNS_WAIT = 1.5  # seconds for the answers, and for the scan of the SMB port
SMB_SERVICE = [b"_smb", b"_tcp", b"local"]
SWEEP_MAX = 256  # a larger LAN is searched in the /24 of the host's address only
SMB_PORT = 445  # never NetBIOS's 139, which the UNOS boards drop
SCAN_PARALLEL = 64  # addresses whose SMB port the scan tries at once
SCAN_TIMEOUT = 0.3  # seconds for an address's SMB port to accept in the scan: a /24 takes 1.2 s at most
NAME_WAIT = 0.5  # seconds for DNS to name the hosts that the scan alone found, after the search's wait
NAME_MAX = 64  # characters of a host's name
SMB_TIMEOUT_MS = 5000  # libsmbclient's wait for an answer, 20 s by its default
PROBE_TIMEOUT = 1  # seconds for a host's SMB port to accept, before libsmbclient connects
NET_PATIENCE = 300  # seconds that a film waits for a share that stopped answering
NET_RETRY = 1  # seconds between two tries of a share that does not answer
NET_NO_FILE = {errno.ENOENT, errno.EACCES, errno.EPERM, errno.ENOTDIR, errno.EISDIR}  # an answer: no such video


def hidden(name):
    return name.startswith(HIDDEN_PREFIXES) or name in HIDDEN


def net_shown(name):
    """Whether a name of a share, folder or file on the network is listed and served: as the pools'
    names, in any case, since SMB finds a name in any case, and no name SMB reads as more."""
    return bool(name) and not NET_UNSAFE.search(name) and not hidden(name.casefold())


def natural(name):
    # isdecimal, not isdigit: a digit such as "²" is no number for int()
    return [int(p) if p.isdecimal() else p.lower() for p in re.split(r"(\d+)", name)]


def vtt(raw):
    """A .srt's bytes as WebVTT."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1251", errors="replace")
    text = re.sub(r"(\d\d:\d\d:\d\d),(\d\d\d)", r"\1.\2", text.replace("\r\n", "\n"))
    return ("WEBVTT\n\n" + text).encode()


# The search: the hosts of the LAN that announce SMB through mDNS (avahi-daemon's _smb._tcp). The
# container is on Docker's bridge, which multicast does not leave, so each address of the LAN gets
# a unicast query (RFC 6762 5.5) from a port other than 5353, which avahi answers by unicast (6.7):
# through the host's NAT it comes from the host's own address on the LAN, which avahi takes as one
# of the link's. A host whose port 5353 another responder holds (Home Assistant's python-zeroconf
# on the host's network) or that runs no avahi (a Windows PC) does not answer, so the same addresses
# are scanned meanwhile for an SMB port that accepts, and DNS names what the scan alone finds.

def sweep(lan):
    """The addresses that a search of the LAN ADDRESS/PREFIX asks: all but the host's own."""
    try:
        own = ipaddress.IPv4Interface(lan)
    except ValueError:
        return []
    net = own.network
    if net.num_addresses > SWEEP_MAX:
        net = ipaddress.IPv4Interface(f"{own.ip}/24").network
    return [str(a) for a in net.hosts() if a != own.ip]


def clean(name):
    """A name from the network as the list shows it: no control characters, NAME_MAX at most."""
    return re.sub(r"[\x00-\x1f\x7f]", "", name)[:NAME_MAX]


def mdns_query(ident):
    return struct.pack(">6H", ident, 0, 1, 0, 0, 0) + _name(SMB_SERVICE) + struct.pack(">HH", 12, 1)


def _name(labels):
    return b"".join(bytes([len(label)]) + label for label in labels) + b"\0"


def _read_name(packet, at):
    """The labels of the DNS name at offset at, with its pointers (RFC 1035 4.1.4), and the offset after it."""
    labels, after, jumps = [], None, 0
    while True:
        length = packet[at]
        if length >= 0xC0:
            jumps += 1
            if jumps > 32:
                raise ValueError("a name that points in a loop")
            if after is None:
                after = at + 2
            at = (length & 0x3F) << 8 | packet[at + 1]
            continue
        at += 1
        if not length:
            return labels, at if after is None else after
        labels.append(packet[at:at + length])
        at += length


def smb_instances(packet, ident):
    """The names of the _smb._tcp.local instances in an mDNS answer to query ident, or [] for any
    other packet."""
    try:
        got, flags, questions, answers = struct.unpack_from(">4H", packet)
        if got != ident or not flags & 0x8000 or flags & 0x000F:
            return []
        at = 12
        for _ in range(questions):
            at = _read_name(packet, at)[1] + 4
        names = []
        for _ in range(answers):
            owner, at = _read_name(packet, at)
            kind, _, _, size = struct.unpack_from(">HHIH", packet, at)
            at += 10
            if kind == 12 and [label.lower() for label in owner] == SMB_SERVICE:
                target = _read_name(packet, at)[0]
                if len(target) == 4 and [label.lower() for label in target[1:]] == SMB_SERVICE:
                    names.append(clean(target[0].decode("utf-8", "replace")))
            at += size
        return names
    except (IndexError, struct.error, ValueError):
        return []


def announced(addresses, port, wait):
    """{address: name} of the addresses that answer a unicast mDNS query for _smb._tcp within wait.
    The sends wait for room in the socket's buffer within the first half of wait only, so that the
    answers are read: outside a container, the queries to the addresses that the host's neighbour
    table cannot resolve fill it until they fail."""
    ident = secrets.randbelow(1 << 16)
    query, asked, found = mdns_query(ident), set(addresses), {}
    start = time.monotonic()
    sent, end = start + wait / 2, start + wait
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        for address in addresses:
            s.settimeout(max(0, sent - time.monotonic()))
            with contextlib.suppress(OSError):
                s.sendto(query, (address, port))
        while (left := end - time.monotonic()) > 0:
            s.settimeout(left)
            try:
                packet, (address, source) = s.recvfrom(9000)
            except TimeoutError:
                break
            except OSError:
                continue
            names = smb_instances(packet, ident) if source == port and address in asked else []
            if names:
                found.setdefault(address, names[0] or address)
    return found


def accepts(address, port, timeout):
    """Whether the address's TCP port accepts a connection within timeout seconds."""
    try:
        socket.create_connection((address, port), timeout=timeout).close()
    except OSError:
        return False
    return True


def scan(addresses, port, wait, accepts=accepts):
    """The addresses whose TCP port accepts, in their order: SCAN_PARALLEL tried at once, each for
    SCAN_TIMEOUT at most, all within wait seconds; an address left when the wait ends is not tried."""
    end, todo, found, lock = time.monotonic() + wait, iter(addresses), set(), threading.Lock()

    def work():
        while (left := end - time.monotonic()) > 0:
            with lock:
                address = next(todo, None)
            if address is None:
                return
            if accepts(address, port, min(SCAN_TIMEOUT, left)):
                with lock:
                    found.add(address)

    workers = [threading.Thread(target=work, daemon=True) for _ in range(min(SCAN_PARALLEL, len(addresses)))]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(max(0, end - time.monotonic()) + SCAN_TIMEOUT)
    with lock:
        return [address for address in addresses if address in found]


def dns_name(address):
    """The first label of the address's name in DNS, or None."""
    try:
        name = socket.gethostbyaddr(address)[0]
    except OSError:
        return None
    return clean(name.split(".")[0]) or None


def discover(lan, port=MDNS_PORT, wait=MDNS_WAIT, smb_port=SMB_PORT, name_of=dns_name):
    """[(address, name)] of the hosts of the LAN that answer for _smb._tcp, by the name they announce,
    or whose SMB port accepts, by their name in DNS, else their address; sorted by name. DNS is
    asked as soon as an address's port accepts, so that it answers while the search waits for
    mDNS's answers, and gets NAME_WAIT more."""
    addresses = sweep(lan)
    if not addresses:
        return []
    names, lookups = {}, {}

    def accepted(address, port, timeout):
        if not accepts(address, port, timeout):
            return False
        lookups[address] = threading.Thread(target=lambda: names.update({address: name_of(address)}), daemon=True)
        lookups[address].start()
        return True

    scanned = []
    scanner = threading.Thread(target=lambda: scanned.extend(scan(addresses, smb_port, wait, accepts=accepted)),
                               daemon=True)
    scanner.start()
    found = announced(addresses, port, wait)
    scanner.join(wait + SCAN_TIMEOUT)
    unnamed = [address for address in list(scanned) if address not in found]
    end = time.monotonic() + NAME_WAIT
    for address in unnamed:
        lookups[address].join(max(0, end - time.monotonic()))
    named = dict(names)  # a lookup that ends later changes nothing
    found.update((address, named.get(address) or address) for address in unnamed)
    return sorted(found.items(), key=lambda item: natural(item[1]))


class Smb:
    """The shares of the LAN through libsmbclient (Debian's python3-smbc): as the user guest with an
    empty password, and no secret stored, on port 445 only. libsmbclient tries an anonymous
    session, which has no password either, when a server refuses the guest; its option against
    that, optionNoAutoAnonymousLogin, refuses the guest's empty password too (EINVAL). pysmbc
    keeps Python's lock through each call, so one context serves every request, one call at a
    time. So that a host that is gone does not hold the server for libsmbclient's 20 s wait for a
    connection, each list and file first checks, without the lock, that the host's port accepts
    within PROBE_TIMEOUT; an answer that stops comes within SMB_TIMEOUT_MS. Every error of smbc is
    an OSError."""

    FILE_SHARE, DIR, FILE = 3, 7, 8  # libsmbclient's SMBC_FILE_SHARE, SMBC_DIR, SMBC_FILE

    def __init__(self):
        import smbc  # python3-smbc, in the image

        self.ctx = smbc.Context(auth_fn=lambda server, share, workgroup, user, password: ("WORKGROUP", "guest", ""))
        self.ctx.timeout = SMB_TIMEOUT_MS
        self.ctx.port = SMB_PORT
        self.lock = threading.Lock()

    @staticmethod
    def url(host, share="", rel=""):
        return f"smb://{host}/" + "/".join(quote(part, safe="") for part in [share, *rel.split("/")] if part)

    def call(self, fn, *args):
        with self.lock:
            try:
                return fn(*args)
            except OSError:
                raise
            except Exception as e:  # an errno that smbc has no class for comes as a RuntimeError of it
                raise OSError(*e.args) from e

    @staticmethod
    def reachable(host):
        """Raise an OSError unless the host's SMB port accepts a connection within PROBE_TIMEOUT."""
        socket.create_connection((host, SMB_PORT), timeout=PROBE_TIMEOUT).close()

    def entries(self, url):
        return self.call(lambda: self.ctx.opendir(url).getdents())

    def shares(self, host):
        """The disk shares that the host lists to a guest."""
        self.reachable(host)
        return [e.name for e in self.entries(self.url(host)) if e.smbc_type == self.FILE_SHARE]

    def opens(self, host, share):
        try:
            self.entries(self.url(host, share))
        except OSError:
            return False
        return True

    def listdir(self, host, share, rel):
        """[(name, is_folder)] of a folder's folders and files."""
        self.reachable(host)
        return [(e.name, e.smbc_type == self.DIR) for e in self.entries(self.url(host, share, rel))
                if e.name not in (".", "..") and e.smbc_type in (self.DIR, self.FILE)]

    def open(self, host, share, rel):
        """(a file of seek, read and close, its size): a file only."""
        self.reachable(host)
        f = self.call(self.ctx.open, self.url(host, share, rel), os.O_RDONLY)
        info = self.call(f.fstat)
        if not stat.S_ISREG(info[0]):
            self.call(f.close)
            raise OSError(errno.EISDIR, "not a file")
        return SmbFile(self, f), info[6]


class SmbFile:
    def __init__(self, smb, f):
        self.smb, self.f = smb, f

    def seek(self, offset):
        return self.smb.call(self.f.seek, offset)

    def read(self, size):
        return self.smb.call(self.f.read, size)

    def close(self):
        self.smb.call(self.f.close)


class Film:
    """A video of a share that outlives the share's silence (ADR-0535). WebKit takes an answer that
    breaks off for the end of the film, so a call that fails does not end it: the file is closed, and
    opened again where the film stood, every NET_RETRY seconds, until the share answers, the player
    leaves or NET_PATIENCE seconds are over. share says how it stands, for the page: "answers",
    "waiting" or "lost". A share that has no such file is waited for only when the film was there
    before (known): a NAS that starts has its shares before their files."""

    def __init__(self, smb, where, left, known=False):
        self.smb, self.where, self.known = smb, where, known
        self.left = left  # left(seconds): whether the player leaves within them
        self.f, self.size, self.at, self.share = None, None, 0, "answers"

    def open(self):
        """The film's size, or at once an OSError of NET_NO_FILE for a film that is not known."""
        return self.patiently(lambda: self.size)

    def seek(self, offset):
        self.at = offset
        self.patiently(lambda: self.f.seek(offset))

    def read(self, size):
        def read():
            data = self.f.read(size)
            if not data:
                raise OSError("the file ends before its size")
            return data

        data = self.patiently(read)
        self.at += len(data)
        return data

    def close(self):
        f, self.f = self.f, None
        if f:
            with contextlib.suppress(OSError):
                f.close()

    def patiently(self, call):
        end = None
        while True:
            try:
                if self.f is None:
                    self.f, size = self.smb.open(*self.where)
                    if self.size not in (None, size):
                        raise OSError("another file has the film's name now")
                    self.size, self.known = size, True
                    self.f.seek(self.at)
                result = call()
                self.share = "answers"
                return result
            except OSError as e:
                if not self.known and e.errno in NET_NO_FILE:
                    self.share = "answers"
                    raise
                end = end or time.monotonic() + NET_PATIENCE
                self.share = "waiting" if time.monotonic() < end else "lost"
                self.close()
                if self.share == "lost" or self.left(NET_RETRY):
                    raise


class Network:
    """The hosts that the last search found with their shares that open as guest:
    {address: (name, [shares])}. The network's own list searches again when the last search is
    older than DISCOVERY_TTL; its folders and videos use what the last search found."""

    def __init__(self, lan, smb, discover=discover, clock=time.monotonic):
        self.lan, self.smb, self.discover, self.clock = lan, smb, discover, clock
        self.found, self.when, self.lock = {}, None, threading.Lock()

    def hosts(self, max_age=math.inf):
        with self.lock:
            if self.when is None or self.clock() - self.when > max_age:
                self.found, self.when = self.search(), self.clock()
            return self.found

    def search(self):
        found = {}
        for address, name in self.discover(self.lan) if self.lan else []:
            try:
                names = self.smb.shares(address)
            except OSError:
                continue
            shares = sorted((s for s in names if not s.endswith("$") and net_shown(s) and self.smb.opens(address, s)),
                            key=natural)
            if shares:
                found[address] = (name, shares)
        return found


class Handler(BaseHTTPRequestHandler):
    root = www = ""
    net = None  # a Network, or no network shares
    film = None  # the Film of the last answer with a network video

    def log_message(self, fmt, *args):
        pass

    def shown(self, path):
        """Whether a real path is the media root, or below it and outside what the lists hide."""
        if path == self.root:
            return True
        if not path.startswith(self.root + os.sep):
            return False
        return not any(hidden(n) for n in os.path.relpath(path, self.root).split(os.sep))

    def inside(self, rel):
        """The real path of rel under the media root, or None when it leaves the root or is hidden."""
        path = os.path.realpath(os.path.join(self.root, rel.lstrip("/")))
        return path if self.shown(path) else None

    def on_net(self, rel):
        """([address, share, *names], (the host's name, its shares)) of a path //..., from one
        reading of the last search, or None when it names what the network does not list: a host
        that the last search did not find, a share that did not open as guest, a name hidden or one
        SMB reads as more than a name."""
        parts = rel[len(NET):].split("/")
        host = (self.net.hosts() if self.net else {}).get(parts[0])
        if not host or (len(parts) > 1 and parts[1] not in host[1]) or not all(map(net_shown, parts[2:])):
            return None
        return parts, host

    def send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        path = unquote(url.path)
        port = self.server.server_address[1]
        if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return self.send_error(403)
        try:
            if path == "/api/film":
                return self.send_json({"share": self.film.share if self.film else "answers"})
            if path == "/api/list":
                rel = parse_qs(url.query).get("path", [""])[0]
                return self.net_list(rel) if rel.startswith(NET) else self.list(rel)
            for prefix, local, network in (("/media/", self.video, self.net_video), ("/subs/", self.subs, self.net_subs)):
                if path.startswith(prefix):
                    rel = path[len(prefix):]
                    return network(rel) if rel.startswith(NET) else local(rel)
            return self.static(path)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def list(self, rel):
        folder = self.inside(rel)
        if folder is None or not os.path.isdir(folder):
            return self.send_json({"error": "no such folder"}, 404)
        dirs, files = [], []
        for entry in os.scandir(folder):
            name = entry.name
            if hidden(name):
                continue
            try:
                if entry.is_dir():
                    dirs.append({"name": name, "dir": True})
                elif os.path.splitext(name)[1].lower() in VIDEO:
                    base = os.path.splitext(entry.path)[0]
                    files.append({"name": name, "dir": False, "size": entry.stat().st_size,
                                  "subs": os.path.exists(base + ".srt")})
            except OSError:
                continue
        dirs.sort(key=lambda e: natural(e["name"]))
        files.sort(key=lambda e: natural(e["name"]))
        rel = os.path.relpath(folder, self.root)
        where = [] if rel == "." else rel.split(os.sep)
        self.send_json({"path": "/".join(where), "where": where, "entries": dirs + files})

    def net_list(self, rel):
        if rel == NET:
            hosts = self.net.hosts(DISCOVERY_TTL) if self.net else {}
            entries = [{"name": name, "dir": True, "host": True, "path": NET + address}
                       for address, (name, _) in hosts.items()]
            return self.send_json({"path": NET, "where": [], "entries": sorted(entries, key=lambda e: natural(e["name"]))})
        found = self.on_net(rel)
        if found is None:
            return self.send_json({"error": "no such folder"}, 404)
        parts, (name, shares) = found
        if len(parts) == 1:
            entries = [{"name": share, "dir": True} for share in shares]
        else:
            try:
                items = self.net.smb.listdir(parts[0], parts[1], "/".join(parts[2:]))
            except OSError:
                return self.send_json({"error": "no such folder"}, 404)
            names = {item for item, _ in items}
            dirs = [{"name": item, "dir": True} for item, folder in items if folder and net_shown(item)]
            files = [{"name": item, "dir": False, "subs": os.path.splitext(item)[0] + ".srt" in names}
                     for item, folder in items
                     if not folder and net_shown(item) and os.path.splitext(item)[1].lower() in VIDEO]
            entries = sorted(dirs, key=lambda e: natural(e["name"])) + sorted(files, key=lambda e: natural(e["name"]))
        self.send_json({"path": rel, "where": [name, *parts[1:]], "entries": entries})

    def send_ranged(self, f, size, kind, chunk):
        """The bytes of file f that the Range header asks for, all of them without one."""
        start, end = 0, size - 1
        ranged = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if ranged:
            a, b = ranged.groups()
            if a:
                start = int(a)
                end = min(int(b), size - 1) if b else size - 1
            elif b:
                start = max(size - int(b), 0)
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
        self.send_response(206 if ranged else 200)
        self.send_header("Content-Type", VIDEO[kind])
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if ranged:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        f.seek(start)
        left = end - start + 1
        while left > 0:
            data = f.read(min(chunk, left))
            if not data:
                break
            self.wfile.write(data)
            left -= len(data)

    def video(self, rel):
        path = self.inside(rel)
        kind = os.path.splitext(path or "")[1].lower()
        if path is None or kind not in VIDEO or not os.path.isfile(path):
            return self.send_error(404)
        with open(path, "rb") as f:
            self.send_ranged(f, os.path.getsize(path), kind, CHUNK)

    def net_file(self, rel):
        """[address, share, *names] of a file's path //ADDRESS/SHARE/.../NAME that the network
        lists, or None."""
        found = self.on_net(rel)
        return found[0] if found and len(found[0]) > 2 else None

    def net_video(self, rel):
        parts = self.net_file(rel)
        kind = os.path.splitext(parts[-1])[1].lower() if parts else ""
        if kind not in VIDEO:
            return self.send_error(404)
        where, last = (parts[0], parts[1], "/".join(parts[2:])), self.film
        film = type(self).film = Film(self.net.smb, where, self.left, bool(last and last.known and last.where == where))
        try:
            size = film.open()
        except OSError:
            return self.send_error(404 if film.share == "answers" else 503)
        try:
            with contextlib.closing(film):
                self.send_ranged(film, size, kind, NET_CHUNK)
        except OSError:  # the player left, or the share did not come back
            self.close_connection = True

    def left(self, seconds):
        """Whether the player closes its connection within seconds."""
        if not select.select([self.connection], [], [], seconds)[0]:
            return False
        if not self.connection.recv(1, socket.MSG_PEEK):
            return True
        time.sleep(seconds)  # it sent more than its request, which nothing reads
        return False

    def subs(self, rel):
        path = self.inside(rel)
        srt = path and os.path.realpath(os.path.splitext(path)[0] + ".srt")
        if not srt or not self.shown(srt) or not os.path.isfile(srt):
            return self.send_error(404)
        with open(srt, "rb") as f:
            self.send_vtt(vtt(f.read()))

    def net_subs(self, rel):
        parts = self.net_file(rel)
        srt = os.path.splitext(parts[-1])[0] + ".srt" if parts else ""
        if not net_shown(srt):
            return self.send_error(404)
        try:
            f, size = self.net.smb.open(parts[0], parts[1], "/".join([*parts[2:-1], srt]))
            with contextlib.closing(f):
                raw = f.read(size) if size <= NET_SUBS_MAX else None
        except OSError:
            raw = None
        if raw is None:
            return self.send_error(404)
        self.send_vtt(vtt(raw))

    def send_vtt(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "text/vtt; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def static(self, path):
        rel = "menu.html" if path in ("", "/") else path.lstrip("/")
        full = os.path.realpath(os.path.join(self.www, rel))
        if not full.startswith(self.www + os.sep) or not os.path.isfile(full):
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(full)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(os.path.getsize(full)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with open(full, "rb") as f:
            shutil.copyfileobj(f, self.wfile)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", default="/media")
    p.add_argument("--www", default="/usr/local/share/unos-kiosk/www")
    p.add_argument("--port", type=int, default=8090)
    p.add_argument("--lan", default="", help="the host's address and prefix on the LAN, whose SMB shares are listed")
    a = p.parse_args()
    Handler.root, Handler.www = os.path.realpath(a.root), os.path.realpath(a.www)
    if a.lan:
        try:
            Handler.net = Network(a.lan, Smb())
        except (ImportError, OSError, RuntimeError) as e:  # the pools' videos and the menu go on without
            print(f"kiosk-media: no network shares: {e}", file=sys.stderr, flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()

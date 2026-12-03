#!/usr/bin/env python3
"""The k1-tv player's local web server, on 127.0.0.1 only:
    /                 the menu (www/menu.html); other paths under / are files of www/
    /api/list?path=P  JSON of folder P under the media root: its folders and video files
    /media/P          a video file, with Range requests, so that WebKit can seek
    /subs/P           the .srt next to video P as WebVTT (UTF-8, else CP1251)
The media root is read-only (the host's pools). Dot names, apps, lost+found and the copies of
restores (restore_*, restored-*), at any depth, are neither listed nor served, nor is anything a link reaches outside the root, nor a file that is no
video, nor a request whose Host is not this server's own: a page of another site that a name of its
own leads here reads nothing (ADR-0511).

    k1-media.py [--root /media] [--www /usr/local/share/k1-tv/www] [--port 8090]
"""
import argparse
import json
import mimetypes
import os
import re
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

VIDEO = {".mp4": "video/mp4", ".m4v": "video/mp4", ".mkv": "video/x-matroska", ".webm": "video/webm",
         ".mov": "video/quicktime", ".avi": "video/x-msvideo", ".ts": "video/mp2t", ".m2ts": "video/mp2t",
         ".mpg": "video/mpeg", ".mpeg": "video/mpeg", ".wmv": "video/x-ms-wmv", ".flv": "video/x-flv",
         ".3gp": "video/3gpp"}
HIDDEN = {"apps", "lost+found"}  # with the dot names and the restored copies: what k1-tv-host.sh covers
HIDDEN_PREFIXES = (".", "restore_", "restored-")
CHUNK = 1 << 20


def hidden(name):
    return name.startswith(HIDDEN_PREFIXES) or name in HIDDEN


def natural(name):
    # isdecimal, not isdigit: a digit such as "²" is no number for int()
    return [int(p) if p.isdecimal() else p.lower() for p in re.split(r"(\d+)", name)]


class Handler(BaseHTTPRequestHandler):
    root = www = ""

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
            if path == "/api/list":
                return self.list(parse_qs(url.query).get("path", [""])[0])
            if path.startswith("/media/"):
                return self.video(path[len("/media/"):])
            if path.startswith("/subs/"):
                return self.subs(path[len("/subs/"):])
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
        self.send_json({"path": "" if rel == "." else rel, "entries": dirs + files})

    def video(self, rel):
        path = self.inside(rel)
        if path is None or os.path.splitext(path)[1].lower() not in VIDEO or not os.path.isfile(path):
            return self.send_error(404)
        size = os.path.getsize(path)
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
        self.send_header("Content-Type", VIDEO[os.path.splitext(path)[1].lower()])
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if ranged:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                data = f.read(min(CHUNK, left))
                if not data:
                    break
                self.wfile.write(data)
                left -= len(data)

    def subs(self, rel):
        path = self.inside(rel)
        srt = path and os.path.realpath(os.path.splitext(path)[0] + ".srt")
        if not srt or not self.shown(srt) or not os.path.isfile(srt):
            return self.send_error(404)
        with open(srt, "rb") as f:
            raw = f.read()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1251", errors="replace")
        text = re.sub(r"(\d\d:\d\d:\d\d),(\d\d\d)", r"\1.\2", text.replace("\r\n", "\n"))
        body = ("WEBVTT\n\n" + text).encode()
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
    p.add_argument("--www", default="/usr/local/share/k1-tv/www")
    p.add_argument("--port", type=int, default=8090)
    a = p.parse_args()
    Handler.root, Handler.www = os.path.realpath(a.root), os.path.realpath(a.www)
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()

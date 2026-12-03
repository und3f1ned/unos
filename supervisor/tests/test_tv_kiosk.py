"""The HDMI kiosk of tv/ (ADR-0510): what its files promise, checked on this machine.

- k1-media.py, the menu's and the player's web server, runs here against a folder of its own: it
  lists and serves only what is below its media root and its www folder (a path or a link that
  leaves them is a 404), hides the names it should, serves videos only, answers Range requests and
  turns a .srt into WebVTT; it listens on 127.0.0.1 only and answers only its own Host (ADR-0511).
- k1-tv-host.sh, the host's `/usr/local/sbin/k1-tv`, runs with a fake docker: `start` with every
  argument of its `docker run` checked (the pools read-only with what the player hides covered, no
  port published, no privilege, the device nodes of the K1), `stop` and the usage.
- k1-tv.service and the udev rule 72-k1-tv-power.rules are read as text.
- The two image recipes build from the same files, every file they copy is in tv/, and every
  source they fetch is pinned by its full commit (the base images' digests are
  test_deploy_scripts.py's, ADR-0305).
- yt-keys.js's answers to YouTube's capability queries run with node, in a stand-in of the page's
  window: without node the tests skip.

Nothing here runs a container, Cog or the boards' hardware: those are the device's (ADR-0018).
"""

from __future__ import annotations

import ast
import configparser
import http.client
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import threading
from collections.abc import Iterator
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
TV = REPO / "tv"
HOST_SCRIPT = TV / "k1-tv-host.sh"
MEDIA_SERVER = TV / "k1-media.py"


def _media_module():
    spec = importlib.util.spec_from_file_location("k1_media", MEDIA_SERVER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MEDIA = _media_module()


# k1-media.py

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


@pytest.fixture
def server(pools: Path, www: Path) -> Iterator[tuple[str, int]]:
    handler = type("Handler", (MEDIA.Handler,), {"root": os.path.realpath(pools), "www": os.path.realpath(www)})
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
    assert json.loads(body)["path"] == "data/Movies"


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
    for path in ("/api/list?path=data/Movies", "/media/data/Movies/a.mkv", "/"):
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
    # The container publishes no port (k1-tv-host.sh), and the server binds 127.0.0.1 besides.
    binds = [node for node in ast.walk(ast.parse(MEDIA_SERVER.read_text()))
             if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "ThreadingHTTPServer"]
    assert len(binds) == 1
    address = binds[0].args[0]
    assert isinstance(address, ast.Tuple) and ast.literal_eval(address.elts[0]) == "127.0.0.1"


# k1-tv-host.sh and the container it starts

RK3588 = Path("/dev/mpp_service").exists()


@pytest.fixture
def fake_host(tmp_path: Path) -> tuple[dict[str, str], Path]:
    """PATH with a docker that records each call's arguments, each ended by a NUL and `---` after
    them, so that a newline stays inside its argument, and a readlink, seq and sleep that make
    start() take the K1's branch at once."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls = tmp_path / "docker-calls"
    fakes = {
        "docker": f'#!/bin/sh\nfor a in "$@"; do printf "%s\\000" "$a"; done >> "{calls}"\n'
                  f'printf -- "---\\000" >> "{calls}"\nexit "${{DOCKER_EXIT:-0}}"\n',
        "readlink": '#!/bin/sh\nfor a in "$@"; do last=$a; done\necho "$last"\n',  # the path as given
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
                          env={**env, "K1_TV_MEDIA": str(media), "K1_TV_DATA": str(data)},
                          capture_output=True, text=True, timeout=30)


@pytest.fixture
def media_root(tmp_path: Path) -> Path:
    """Two pools with what the player hides and what it shows, a hidden folder at the top, a
    snapshot's and an off-device restored copy, a volume with UNOS's folders and a restore of its own,
    and a hidden folder deeper than HIDE_DEPTH."""
    root = tmp_path / "pools"
    for folder in ("data/.docker/volumes", "data/.containerd", "data/.unos-trash", "data/apps/k1-cog/data",
                   "data/lost+found", "data/..dots", "data/Movies/.thumbs", "data/Movies/apps",
                   "data/restore_1/apps/immich", "data/restore_1/.docker", "data/restored-1/mnt/pools/data/apps",
                   "data/vol/.unos-iscsi",
                   "data/vol/.snapshots/1", "data/vol/restore_2/apps", "data/vol/Films/2024/.deep",
                   "media2/apps", "media2/Series", ".cache"):
        (root / folder).mkdir(parents=True)
    (root / "data" / ".hidden-file").write_text("a file, which k1-media.py refuses")
    return root


@pytest.mark.skipif(RK3588, reason="the K1's branch runs only where /dev/mpp_service is missing")
@pytest.mark.parametrize("slash", ["", "/"])
def test_start_runs_the_container_with_exactly_these_arguments(fake_host, media_root, slash):
    env, calls = fake_host
    data = media_root / "data" / "apps" / "k1-cog" / "data"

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
    assert [_calls(calls)[0], run] == [["rm", "-f", "k1-tv"], [
        "run", "-d", "--rm", "--name", "k1-tv", "--log-opt", "max-size=5m", "--log-opt", "max-file=2",
        "--ulimit", "core=0", "--shm-size", "256m",
        # the K1's display, the GPU's primary node read-only and its render node, the VPU, the DMA heaps
        "--device", f"{by_path}/platform-*display-subsystem-hdmi-card",
        "--device", f"{by_path}/platform-*imggpu-card:{by_path}/platform-*imggpu-card:r",
        "--device", f"{by_path}/platform-*imggpu-render", "--device", "/dev/video0",
        "--device", "/dev/dma_heap/linux,cma", "--device", "/dev/dma_heap/system",
        # what the player hides, under empty read-only tmpfs mounts (ADR-0511)
        "<covered>",
        "--device", "/dev/snd", "--device", "/dev/input",
        "-v", "/run/udev:/run/udev:ro", "-v", f"{data}:/data", "-v", f"{media_root}:/media:ro",
        # WebKit's sandbox is off, as Cog on DRM needs (ADR-0510); no port, no privilege
        "-e", "WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1", "k1/cog:latest"]]


@pytest.mark.skipif(RK3588, reason="the K1's branch runs only where /dev/mpp_service is missing")
def test_a_hidden_folder_that_cannot_be_hidden_stops_the_start(fake_host, media_root):
    env, calls = fake_host
    (media_root / "data" / ".odd:name").mkdir()

    done = _start(env, media_root, media_root / "data")

    assert done.returncode == 1 and _calls(calls) == []
    assert done.stderr == f"k1-tv: cannot hide {media_root}/data/.odd:name\n"


@pytest.mark.skipif(RK3588, reason="the K1's branch runs only where /dev/mpp_service is missing")
def test_a_walk_of_the_pools_that_fails_stops_the_start(fake_host, tmp_path):
    env, calls = fake_host

    done = _start(env, tmp_path / "no-pools", tmp_path / "data")

    assert done.returncode == 1 and _calls(calls) == []
    assert done.stderr.endswith("k1-tv: cannot list the folders to hide\n")


@pytest.mark.skipif(RK3588, reason="the K1's branch runs only where /dev/mpp_service is missing")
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


def test_the_rk3588_gets_its_own_device_nodes():
    # start()'s other branch, which runs only where /dev/mpp_service is: read from the script.
    body = re.search(r"^start\(\) \{\n(.*?)^\}", HOST_SCRIPT.read_text(), re.M | re.S)
    assert body
    rk3588 = re.split(r"^\s*else\b", body.group(1), maxsplit=1, flags=re.M)[0].replace("\\\n", " ")

    assert re.findall(r'--device ("[^"]*"|\S+)', rk3588) == [
        '"$(readlink -f $BY/platform-display-subsystem-card)"', '"$(readlink -f $BY/platform-display-subsystem-render)"',
        "/dev/mali0", "/dev/mpp_service", "/dev/rga", "/dev/dma_heap"]
    assert '-e K1_TV_SOUND=rockchiphdmi$((${port:-1} - 1))' in rk3588


@pytest.mark.parametrize("exit_code", [0, 1])
def test_stop_stops_the_container_and_never_fails(fake_host, exit_code):
    env, calls = fake_host

    done = subprocess.run(["bash", str(HOST_SCRIPT), "stop"], env={**env, "DOCKER_EXIT": str(exit_code)},
                          capture_output=True, text=True, timeout=30)

    assert (done.returncode, _calls(calls)) == (0, [["stop", "-t", "5", "k1-tv"]])


@pytest.mark.parametrize("args", [[], ["start"], ["extra"]])
def test_an_unknown_command_prints_the_usage(fake_host, args):
    env, calls = fake_host

    done = subprocess.run(["bash", str(HOST_SCRIPT), *args], env=env, capture_output=True, text=True, timeout=30)

    assert done.returncode == 2 and done.stderr == "usage: k1-tv console-off|console-on|watch|stop\n"
    assert _calls(calls) == []


# k1-tv.service and 72-k1-tv-power.rules

def test_the_unit_runs_the_installed_script_while_docker_runs():
    unit = configparser.ConfigParser(interpolation=None, strict=False)
    unit.optionxform = str  # type: ignore[assignment,method-assign]
    unit.read_string((TV / "k1-tv.service").read_text())

    assert unit["Unit"]["Requires"] == "docker.service" and unit["Unit"]["After"] == "docker.service"
    service = unit["Service"]
    assert [service[key] for key in ("ExecStartPre", "ExecStart", "ExecStop", "ExecStopPost")] == [
        f"/usr/local/sbin/k1-tv {command}" for command in ("console-off", "watch", "stop", "console-on")]
    assert (service["Restart"], unit["Unit"]["StartLimitBurst"], unit["Install"]["WantedBy"]) == (
        "always", "5", "multi-user.target")
    commands = re.search(r"^case \$\{1:-\} in\n(.*?)^esac", HOST_SCRIPT.read_text(), re.M | re.S)
    assert commands and {"console-off", "watch", "stop", "console-on"} <= set(re.findall(r"^\s*([\w-]+)\)",
                                                                                          commands.group(1), re.M))


def test_the_power_rule_takes_the_power_switch_tag_from_usb_input_devices_only():
    rules = [line for line in (TV / "k1-tv-power.rules").read_text().splitlines()
             if line.strip() and not line.startswith("#")]

    assert rules == [
        'ACTION=="remove", GOTO="k1_tv_power_end"',
        'SUBSYSTEM=="input", KERNEL=="event*", ENV{ID_BUS}=="usb", TAG-="power-switch"',
        'LABEL="k1_tv_power_end"',
    ]
    # systemd's 70-power-switch.rules adds the tag, and udev reads the rules files in the order of
    # their names: the rule is installed under a name that sorts after it.
    installed = set(re.findall(r"/etc/udev/rules\.d/([\w.-]+\.rules)",
                               (TV / "k1-tv-power.rules").read_text() + HOST_SCRIPT.read_text()
                               + (TV / "AGENTS.md").read_text()))
    assert installed == {"72-k1-tv-power.rules"} and sorted(["70-power-switch.rules", *installed])[0][:2] == "70"


# The image recipes

RECIPES = ("Dockerfile", "Dockerfile.rk3588")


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


def test_both_images_copy_and_build_the_same_kiosk_files():
    def kiosk(stage):
        return [step for step in stage if step.startswith(("COPY ", "CMD ")) and "--from=bianbu" not in step
                and "--from=rockchip" not in step and "--from=cog" not in step and "pick-deps" not in step]

    def native(name):
        stage = next(stage for stage in _stages(name) if stage[0].endswith(" AS native"))
        return [step for step in stage if step.startswith(("COPY ", "RUN pc="))]

    finals = {name: kiosk(_stages(name)[-1]) for name in RECIPES}
    assert finals["Dockerfile"] == finals["Dockerfile.rk3588"]
    assert native("Dockerfile") == native("Dockerfile.rk3588")
    assert finals["Dockerfile"][-1] == 'CMD ["sh", "/usr/local/bin/k1-tv.sh"]'


def test_every_file_the_recipes_copy_is_in_tv():
    for name in RECIPES:
        for stage in _stages(name):
            for step in stage:
                if step.startswith("COPY ") and "--from=" not in step:
                    sources = step.split()[1:-1]
                    assert sources and all((TV / source).exists() for source in sources), (name, step)


def test_every_fetched_source_is_pinned_by_its_full_commit():
    text = (TV / "Dockerfile.rk3588").read_text()
    pins = dict(re.findall(r"^ARG (\w+_COMMIT)=(\S+)$", text, re.M))

    assert set(pins) == {"MPP_COMMIT", "GST_RK_COMMIT", "LIBMALI_COMMIT", "COG_COMMIT"}
    assert all(re.fullmatch(r"[0-9a-f]{40}", commit) for commit in pins.values()), pins
    fetched = re.findall(r"git fetch -q --depth 1 (\S+) \"\$(\w+)\"", text)
    assert sorted(fetched) == [("https://github.com/Igalia/cog", "COG_COMMIT"),
                               ("https://github.com/nyanmisaka/rk-mirrors", "GST_RK_COMMIT"),
                               ("https://github.com/rockchip-linux/mpp", "MPP_COMMIT")]
    assert "https://raw.githubusercontent.com/JeffyCN/mirrors/$LIBMALI_COMMIT" in text
    assert "git apply /src/cog-drm-rk3588.patch" in text
    touched = re.findall(r"^diff --git a/(\S+) b/", (TV / "cog-drm-rk3588.patch").read_text(), re.M)
    assert touched and all(path.startswith("platform/drm/") for path in touched)


def _run_commands(name: str) -> list[list[list[str]]]:
    """The commands of each RUN step of a recipe, split at && and parsed as the shell would."""
    return [[shlex.split(part) for part in step[len("RUN "):].split(" && ")]
            for stage in _stages(name) for step in stage if step.startswith("RUN ")]


@pytest.mark.parametrize("name, edited", [
    ("Dockerfile", {"/opt/bianbu/gst/libgstspacemitcodec.so": "!"}),
    ("Dockerfile.rk3588", {"osal/mpp_soc.c": "", "gst/rockchipmpp/gstmppvideodec.c": ""}),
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
    ]) == [yes, no, no, no, yes, no]


def test_a_browser_with_mediaCapabilities_keeps_its_own():
    assert _yt([["own", None], ["type", "video/webm; width=99999"]], with_caps=True) == [True, False]

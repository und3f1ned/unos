---
status: accepted
date: 2026-12-03
area: security
decided-by: agent
---

# ADR-0511: The kiosk's container sees the pools without what its player hides, and its media server serves only what it lists

## Context

The HDMI kiosk (ADR-0510) runs WebKit without its sandbox, so its pages run with the container's rights. As built on the boards, the container mounted the whole of `/mnt/pools` read-only at `/media`. That mount includes several kinds of private data:

- Docker's data root on the first pool (ADR-0486), with UNOS's data volume;
- each app's folder under `apps/`, which holds UNOS's and the apps' secrets;
- the copies of both that a restore makes at the top of a pool or of a volume: a snapshot's (`restore_*`), or the off-device copy's (`restored-*`), which keeps each file's full path, so `apps` lands six levels down;
- the volumes' own UNOS folders, such as the iSCSI disks in `.unos-iscsi`.

The container runs as root, so a folder's mode does not stop it. `k1-media.py` hid dot names, `apps` and `lost+found` from its lists but still served them. It served any file, and a `.srt` that a link led out of the media root. It also answered any `Host`, so a page of another site that a name of its own led to 127.0.0.1 could read its answers. Three reviews in a fresh context on 2026-12-03 found this (ADR-0017). The owner delegates security trade-offs to the agent, with safety as the criterion (ADR-0013).

## Decision

- **The container sees only what the player shows.** `start()` of `tv/k1-tv-host.sh` lists, with `find`, every folder named `.*`, `apps`, `lost+found`, `restore_*` or `restored-*` down to four levels below the pools, without descending into one. Restored copies are covered whole, because they hold the same names deeper down. It covers each with an empty, read-only tmpfs of 4 KiB inside the read-only bind of the pools at `/media`. The names go from `find` into an array, separated by NULs, never through text, so no name becomes an option of `docker run`. Two cases stop the start, rather than leaving a folder visible:
  - a folder whose name `--tmpfs` cannot carry, one with a `:`;
  - a walk that fails.

  The unit's log says which. The kiosk's own data folder, below `apps/`, stays mounted read-write at `/data` on its own.
- **`k1-media.py` serves only what it lists**, and answers with 404 otherwise. It refuses a path whose real path, after links, leaves the media root, or that holds, at any depth, a name starting with a dot, `restore_` or `restored-`, or the name `apps` or `lost+found`. It also refuses a file whose extension is no video's. These rules hold for the lists, the videos and the subtitles alike, and a `.srt` is checked after its own links too. It answers only a `Host` of `127.0.0.1:<port>` or `localhost:<port>`, and refuses any other with 403.
- `supervisor/tests/test_tv_kiosk.py` runs `start()` with a fake docker and checks every argument of its `docker run`, among them the folders covered, a name with newlines and a walk that fails. It also runs `k1-media.py`'s refusals and its `Host` check. Each of these tests failed on the handoff's files, and each fails on a mutation of what it checks.

## Consequences

- This changes the host's `/usr/local/sbin/k1-tv` and the image's `k1-media.py`. The boards keep running the earlier files until the owner installs the script and rebuilds the image from `tv/`. Docker mounts the tmpfs over a read-only bind as an ordinary nested mount, but this has not run on a board yet.
- A folder named `apps` in a user's own folders is hidden from the kiosk too, and so are a video kept in a hidden folder and every restored copy, all of which stay reachable through the shares.
- What lies more than four levels below the pools stays in the container's view whatever its name, and only `k1-media.py` refuses it there. What a page can read without the sandbox is the users' folders of every pool, read-only. Each start walks the pools' first four levels of folders. A folder removed during the walk makes `find` fail and stops that start; `watch` starts it again within 10 s.
- A pool or folder made while the container runs is covered from its next start on. A display that comes back, a restart or a new input device starts it again.
- The pools are read-only also below each pool's own mount only because Docker makes a `:ro` bind recursive. It does so from Docker 25 on, with kernels from 5.12. An older Docker would leave the pools writable to the pages.

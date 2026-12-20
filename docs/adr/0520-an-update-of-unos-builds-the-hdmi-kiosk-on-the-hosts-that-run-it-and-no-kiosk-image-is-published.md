---
status: superseded
date: 2026-12-13
area: deploy
decided-by: owner
superseded-by: ADR-0527
---

# ADR-0520: An update of UNOS builds the HDMI kiosk on the hosts that run it, and no kiosk image is published

## Context

Superseded by ADR-0527: a release publishes the kiosk images of the PC, the BPI-W3 and the Raspberry Pi 4, which `kiosk.sh apply` pulls, and install.sh installs the kiosk on a host with UNOS.

The HDMI kiosk is no part of a release (ADR-0510): each host builds its image and gets its host pieces by hand. On 2026-12-13 the fix of ADR-0518 so reached the kitchen PC only, and the owner asked why such small fixes get no patch release. A release publishes `unos-supervisor` and `unos-webui` alone (ADR-0458), so it would bring the boards nothing. The sources do arrive with it: a board's `/opt/unos` is a git checkout at the release's tag (ADR-0508), `tv/` included.

Shown the options below, the owner chose the build on the host that same day: "Yes, do it" (in translation).

## Decision

- **No kiosk image goes to GHCR, because of the K1's GPU libraries.** What the licences say, read on 2026-12-13:
  - `tv/Dockerfile`, PowerVR (`img-gpu-powervr` 24.2, binaries only): SpacemiT contradicts itself. Its buildroot recipe (spacemit-com/buildroot-ext, for version 23.2) says `IMG_GPU_POWERVR_LICENSE = Strictly Confidential` and `IMG_GPU_POWERVR_REDISTRIBUTE = NO`, the `LICENSE` of the package's repository says BSD-3-Clause, and its `debian/copyright` is an unfilled template that names GPL-3.0+. Nothing from Imagination, whose code it is, allows a copy. It is treated as not redistributable.
  - `tv/Dockerfile`, the rest: SpacemiT's MPP with its VPU backend is open source (BSD-3-Clause, MIT on GitHub). The licence of Bianbu's `spacemitcodec` plugin was not found.
  - `tv/Dockerfile.rk3588` could be published: Rockchip's MPP is Apache-2.0 and MIT, gstreamer-rockchip LGPL-2.1, and Arm's licence of libmali (LES-PRE-20769) allows its redistribution with applications for Mali hardware, with its notices and a copy of the licence. Arm may end that licence on 30 days' notice.
- **The host builds the image, as today, but from the release's checkout and started by the update.** A new `deploy/kiosk.sh apply`, run as root:
  1. unpacks `tv/` of the checked-out commit into a folder in RAM and picks the recipe by the devices that `tv/k1-tv-host.sh` tells the hosts apart by;
  2. builds the image beside the running one, which plays on, and names it after the git tree of that `tv/` (`k1/cog:<tree>`). When an image of that name is here, it builds nothing. A build that fails changes nothing;
  3. ends there when neither the image nor a host piece changed: no write, no restart. A change of `tv/` that is not in the image, such as its `AGENTS.md`, builds from the cache to the same image;
  4. otherwise keeps the old image as `k1/cog:previous`, installs the host pieces that differ (`/usr/local/sbin/k1-tv`, `k1-tv.service` and, on a board, `72-k1-tv-power.rules`), reloads systemd and udev and restarts `k1-tv.service`, unless the owner had stopped it;
  5. puts the old images and host pieces back when the service and, with a display connected, its container do not run for 60 s without a break within 3 minutes, and after an error or a signal on the way. Until a kiosk was seen to stay up, `k1/cog:unchecked` names the image to go back to: when the power or Docker goes before that, the next run finds the name, restarts the kiosk, looks, and goes back if it must. The old host pieces are kept in RAM only, so after such a cut the old image comes back without them.

  It removes only images of its own: the `k1/cog:<tree>` names but the current one and that of `k1/cog:previous`, so that the way back one release builds nothing, and the image that `k1/cog:previous` named before once nothing names it. It never runs `docker image prune`, which would take the untagged images of everything else on the host.
- **`deploy/update.sh` starts it last**, once the new UNOS is healthy, from the new checkout and in a systemd unit of its own (`unos-kiosk-<time>`, ordered after `docker.service`, so that a shutdown stops it before Docker), only where `/etc/systemd/system/k1-tv.service` exists. The in-app updater runs update.sh, so the supervisor needs no change.

  | Host or case | What happens to the kiosk |
  | --- | --- |
  | No kiosk | One check for the unit's file, nothing else; nothing installs a kiosk |
  | Kiosk, `tv/` unchanged | Nothing is built, no restart, also once Docker has dropped the build's cache |
  | Kiosk, `tv/` changed | The new image and host pieces, one restart |
  | The kiosk's build or start fails | The old kiosk stays; UNOS stays on the new release, its update a success |
  | The update of UNOS fails and rolls back | Untouched: its step had not started |
  | Rollback by hand to an older release | The same step from the older checkout; a release without `kiosk.sh` leaves the kiosk as it is |

- **The kitchen PC gets the same script, not the same trigger.** It has no UNOS, so nothing runs update.sh there. A checkout of the release's tag replaces its copied build folder, and `kiosk.sh update`, run by hand, moves it to the newest tag and runs that release's `kiosk.sh apply`. It refuses UNOS's own checkout and a host with the `unos` unit, whose checkout is update.sh's, local changes, and a release without the script. The script only names the files of `tv/pc/` that differ from the installed ones: they change the PC's boot, power and updates, and stay by hand (ADR-0513, ADR-0516).
- **Never on a board's system disk.** `kiosk.sh` refuses to build on a board whose images (Docker's data root or, with the containerd image store, containerd's) are on its root filesystem, such as one that runs from its SD standby (ADR-0486).
- The first line of the three recipes, `# syntax=docker/dockerfile:1`, goes: it fetches a moving tag from Docker Hub at every build, and no recipe uses what it adds.
- This replaces only the updates by hand of ADR-0510 and ADR-0513: a host's first kiosk is still installed by hand (`tv/AGENTS.md`). It adds `tv/` to the monthly pass of the base images (`docs/maintenance.md`). Its ledger entry is `deploy.kiosk-updates`.

## Consequences

- **The first release with it does not update the kiosk.** An update runs the update.sh of the version before, which does not know the step. `kiosk.sh apply` is run once by hand on each board after that release, and later ones need nothing.
- **Time.** Full builds measured so far: under 6 minutes on the BPI-F3 (2026-11-28), 12 on the BPI-W3 and under 6 on the PC (2026-12-03). With the layers cached, a change of scripts alone took under 20 s on the F3. A fix such as ADR-0518's reruns only the compile steps and the last copies, no package install.
- **Space, on the pool.** The image is 900 MB on the F3 and 1.43 GB on the PC; the W3's is about 1 GiB by Debian's package index. The build stages stay in Docker's cache: by that index about 1 GiB of packages on the F3, beside Bianbu's, and 2.5 GiB on the W3. Docker may evict them, and the next build is then a full one.
- **The eMMC.** Docker's data is on the pool on both boards (ADR-0372, ADR-0486), so builds, images and cache write nothing to it. That is why ADR-0050's and ADR-0214's rule against builds on the device does not stand in the way. What is written there is the 11 KiB of host pieces, when they change; buildx's records (`BUILDX_CONFIG`) and the build's output go to RAM too: the journal gets a few lines, and the last 40 of a build that fails. `scripts/dev/sd.sh measure` is to confirm it.
- **Bianbu's files do not come from a board**, so CI could have them too: the recipe takes them from SpacemiT's public registry (the pinned digest answers without a login) and its apt archive. Only the licence keeps them out of a published image. A full build needs those servers, Debian's and GitHub; while one is down, the old kiosk stays.
- The same image from the cache was seen on Docker 29's classic image store (an image from scratch, on 2026-12-13), with buildx's attestation off, whose time would change it. The BPI-W3 has the containerd image store, where it is not checked; if it does not hold there, a change of `tv/` outside the image restarts the kiosk once more than needed.
- Packages are not pinned by version, so a full build may bring a PowerVR library that does not fit the board's kernel driver. No check of `kiosk.sh` sees the picture: a change is still looked at on each host's display, with a reboot check for the host pieces (ADR-0018), before its tag.
- WebKit's fixes still arrive only with a full build, that is, when the Debian digest in `tv/` moves.
- A kiosk step that fails shows only in the host's journal (`journalctl -u 'unos-kiosk-*'`), not in System > Updates. One that a reboot cuts off goes on at the next update, or by hand.
- A changed kiosk restarts once during the update, and what plays stops.
- A tag now also ships what runs on the display: a kiosk fix is a patch release.

## Considered options

- **Publish the W3's and the PC's images, and build only on the K1.** Allowed, and it spares two hosts their builds and brings WebKit's fixes with every release. But the K1 needs all of the above anyway, each image has one host, and each release would pull the whole image again (about 240 MiB of packages, compressed), also when the kiosk did not change.
- **Only `kiosk.sh`, run by hand on each host**, without the call in update.sh: the smallest step, and the first half of this one. A kiosk fix still needs someone to run it on every host.
- Publish all three images: the PowerVR libraries, above.
- A public K1 image without the PowerVR libraries, which the board adds: a riscv64 build under QEMU at every release, to save one board a build of minutes.
- A private package on GHCR for the K1: still a copy handed to a third party, and a registry credential on the board (ADR-0024).
- Mount the kiosk's scripts from the checkout over the image's: ADR-0518's fix is in C code and in Cog's patch, which need a build, and the image and the scripts could be of two releases.

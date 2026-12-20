---
status: accepted
date: 2026-12-20
area: deploy
decided-by: owner
supersedes: [ADR-0520]
---

# ADR-0527: The HDMI kiosk ships with UNOS: install.sh installs it, a release publishes its images but the K1's, and its data is on the system disk

## Context

The HDMI kiosk was no part of an installation: each host got its first kiosk by hand, and each built its image from `tv/` of the release at every update (ADR-0520). On 2026-12-20, after the kiosk ran on a Celeron N3160 with UNOS (ADR-0525), the owner said the kiosk "must be built into UNOS's delivery, this part needs refactoring" (in translation), and chose, of the options shown that day:

- "install.sh itself": install.sh installs it on any host with an HDMI output, uninstall.sh removes it, update.sh updates it, and `UNOS_KIOSK=0` opts out;
- "Publish, the K1 builds": a release publishes the images of the PC, the BPI-W3 and the Raspberry Pi 4 on GHCR, and only the BPI-F3 builds its own, whose PowerVR libraries may not be published (ADR-0520). A build takes a weak PC 15 to 30 minutes;
- "Always the system disk": the kiosk keeps its data in `/var/lib/unos/kiosk`, WebKit's cache in RAM, and nothing moves to a pool later. The W3 and the F3 keep their data on the pool through a `local.conf` of their own.

The kiosk was renamed first, so that its names are UNOS's (ADR-0526).

## Decision

- **`deploy/kiosk.sh install`, which install.sh runs** as its last step, once UNOS runs (`install_kiosk`), unless `UNOS_KIOSK=0`:
  - It acts only on a host with UNOS (`/etc/systemd/system/unos.service`). The kitchen PC and the Raspberry Pi 400 get their first kiosk by hand, as before (`tv/AGENTS.md`).
  - It gives no kiosk, with exit status 3 and the reason, to a host it is not made for: one without an HDMI connector (`/sys/class/drm/card*-HDMI-A-*`), or without the hardware of its recipe's image. That hardware is a SpacemiT K1 (`spacemit,k1-x` in the device tree), an RK3588 or RK3588S whose kernel has Mali's kbase driver (`/dev/mali0`, which libmali needs), a Raspberry Pi 4 (`brcm,bcm2711`), or a PC with an Intel graphics card (PCI vendor 0x8086), with a Docker of the image's architecture (`docker version`): a Pi 4 with a 32-bit system has none.
  - Otherwise it runs `apply`, which installs the host pieces and the image, and then `systemctl enable --now unos-kiosk.service`. The service starts the container once a display is connected.
  - install.sh warns when it fails and goes on: UNOS stays installed, and the warning names the command that tries again. On a board whose Docker keeps its images on the system disk, such as one without a pool yet, that command is to run once Docker's data is on a pool (ADR-0486). A release from before `kiosk.sh` gives no kiosk and no warning: the newest one is such until the next.
  - Run again on a host that has the kiosk, it applies the checkout's kiosk and enables it for the boot, with `systemctl enable` alone: `apply` restarted it with the wait for it to stay up, or left it stopped as the owner did.
  - The end of the installation says what a remote needs. Its USB dongle is to be plugged in after the install, or plugged in again: a device that was there before the power rule keeps its Power for logind, which would power off the host. The rule is never applied with `udevadm trigger` (`tv/AGENTS.md`).
- **A release publishes three kiosk images.** The job `kiosk` of `.github/workflows/release.yml` builds `tv/Dockerfile.x86` (linux/amd64, on `ubuntu-latest`), `tv/Dockerfile.rk3588` and `tv/Dockerfile.bcm2711` (linux/arm64, on GitHub's `ubuntu-24.04-arm`). Each is built natively, with no QEMU, and pushed as `ghcr.io/<owner>/unos-kiosk-<recipe>:<key>`.
  - The key names a kiosk image, on GHCR and on every host (`image_key`, printed by `deploy/kiosk.sh key`): the hash of the listing of `tv/` (`git ls-tree -r`) without the files and folders of `tv/.dockerignore`, which keeps them out of every image's build too. They are the docs (`AGENTS.md`, `CLAUDE.md`), the hosts' own files (`pc/`, `pi/`), `test-tools/` and the host pieces, which `kiosk.sh` installs apart. A change of those names no new image: no host pulls 1.4 GB and restarts for it. A recipe that copies one of them fails to build (`supervisor/tests/test_tv_kiosk.py`).
  - A key whose image is on GHCR is not built again, so a release that changes nothing an image sees builds and pushes nothing.
  - The GitHub release waits for the job, as it waits for the images of UNOS.
  - The K1's image is never published (ADR-0520).
  - The RK3588's image carries a copy of Arm's licence of libmali (LES-PRE-20769), from the same commit as the library, as clause 1.2 of that licence asks of a redistribution.
  - The owner makes the three packages public at the first release that has them (`docs/maintenance.md`).
- **`deploy/kiosk.sh apply` pulls on a release.** On a checkout at a release tag, a PC, a BPI-W3 and a Raspberry Pi pull `$UNOS_REGISTRY/unos-kiosk-<recipe>:<key>` and name it `unos-kiosk:<key>`, as a build's image is named. `update.sh` passes its `UNOS_REGISTRY` to the unit. The registry's name of the image is removed.
  - A pull that fails leaves the old kiosk, as a failed build does. It does not fall back to a build, which takes a PC half an hour.
  - The K1 builds, from a release too. Every host builds on a checkout between two releases: a branch that a host tries before its tag has no published image.
  - What ADR-0520 decided for `apply` stays:
    - the image beside the running one, under its name, and nothing built, pulled or restarted while neither the image nor a host piece changed; the name is the key of `tv/` instead of its tree;
    - one restart, with the old image and host pieces put back when the kiosk does not stay up;
    - `unos-kiosk:previous` and `unos-kiosk:unchecked`, and no `docker image prune`;
    - `update.sh` starts it last, in the unit `unos-kiosk-update-<time>`, where the kiosk's unit exists;
    - `kiosk.sh update` on the kitchen PC and the Raspberry Pi 400.
  - A board, by its recipe (the K1's or the RK3588's), takes no image onto its system disk, built or pulled: a gigabyte written to its eMMC (ADR-0214). A board whose system disk is an NVMe drive is judged the same.
- **The data folder is `/var/lib/unos/kiosk`**, the host script's default, on the system disk of a host with UNOS, pool or none. It holds YouTube's sign-in, the cookies and the volume, and is made with mode 0700.
  - The caches go to a tmpfs of the container, `/cache` (256 MiB): WebKit's, Mesa's shader cache and GStreamer's registry (`XDG_CACHE_HOME`). A visit so writes only the cookies and the volume to the host's disk.
  - The W3 and the F3 keep `UNOS_KIOSK_DATA=/mnt/pools/data/apps/unos-kiosk/data` in a `unos-kiosk.service.d/local.conf` of their own, written when they move to the new names (ADR-0526).
  - `deploy/uninstall.sh` removes `/var/lib/unos/kiosk` with the kiosk. A data folder on a pool stays, as the apps' data does.
- **Power on a host with UNOS turns the screen off**, as on a board. Such a host gets the boards' power rule, so that a remote's Power neither powers off nor suspends the NAS, and none of the kitchen PC's own files (`tv/pc/`), which suspend it and change its boot.
  - The host script passes `UNOS_KIOSK_POWER=host`, which leaves Power to logind, only where the unit's settings name it. The kitchen PC's `tv/pc/unos-kiosk-local.conf` does, and its own copy gets the line when it moves to the new names.
  - `kiosk.sh` tells the two kinds of host apart by the unit of UNOS: no rule and the files of `tv/pc/` only on a PC without UNOS.
- Its ledger entry is `deploy.kiosk-ship`.

## Consequences

- **A first install pulls about 1.4 GB on a PC** (the image of 2026-12-03), several minutes on a slow line, after UNOS already runs. A BPI-F3 builds for under 6 minutes. A board, a BPI-F3 or an RK3588 board, takes its image only once Docker is on a pool: a fresh one with Docker on its system disk gets no kiosk from install.sh, and `kiosk.sh install` is run by hand later.
- **A host that installed UNOS before this release gets no kiosk** from an update: nothing installs a kiosk where its unit is missing (ADR-0207). `sudo /opt/unos/deploy/kiosk.sh install` gives it one.
- **A release takes longer** when `tv/` changed. The job runs beside the images of UNOS, so the release waits for whichever ends last; a full build of the W3's image took 12 minutes on the board. Three new public packages on GHCR hold an image for each key of `tv/` that a release had.
- **A release's kiosk was not built on the host.** The image of a tag is the one built on GitHub, and a fix of `tv/` is still looked at on each host's display before its tag, from an image built from the branch there (`tv/AGENTS.md`). The two are built from the same recipes and pinned bases, but not byte for byte the same.
- **The images carry the libraries that their recipes install.** These are Debian's packages, with their copyright files; Rockchip's MPP (Apache-2.0, MIT) and gstreamer-rockchip (LGPL-2.1); libmali under Arm's licence, which Arm may end on 30 days' notice. If Arm does, the RK3588's image goes back to a build on the W3.
- **Each start of the container has empty caches.** GStreamer scans its plugins again and Mesa compiles its shaders again, so the first page after a display comes on takes a moment longer. WebKit's cache of YouTube starts empty too.
- **What the kiosk remembers on a host with UNOS** is on the system disk. It is backed up neither by UNOS's backups nor with a pool.
- A PC with UNOS and Intel graphics no longer leaves a remote's Power to logind, which powers a PC off by default: it turns the screen off.
- uninstall.sh removes YouTube's sign-in of the system disk with the kiosk.

## Considered options

- **A switch in the web UI** (System, HDMI screen), which installs the kiosk on the host from the supervisor in a unit of its own, or install.sh with such a switch beside it. Both are more work, and the owner chose install.sh alone.
- **Build on every host, as ADR-0520 did.** No package to publish, but 15 to 30 minutes on a weak PC, at the install and whenever `tv/` changes.
- **The data on a pool**: the kiosk waits for a pool, as an app does, or moves its data there once one exists. A NAS without a pool would have no kiosk, and a move needs the host to know UNOS's pool of apps.
- **Tag the images with the release's version, or with the tree of `tv/`.** Every release, or every change of `tv/` (its docs too), would publish and every host pull an image again, which a build without GitHub's cache makes another image; a name by the key does neither.
- **A key per recipe**, of the files its build copies. A change of one recipe would not name new images of the others, but a key of `tv/` minus a list needs no parse of the recipes.
- **Build when a pull fails.** Half an hour on a PC, for a fault, such as packages that are not public yet, that the next update would not have.
- **Tell a missing image on GHCR from an error of GHCR**, in the job: a failed `imagetools inspect` builds the image again and pushes it under the same key, as the job wheels does. A host that has that key's image keeps it.

---
status: accepted
date: 2026-12-20
area: device
decided-by: owner
---

# ADR-0526: The HDMI kiosk is named unos-kiosk in the code and on the hosts

## Context

The HDMI kiosk (ADR-0510) was named after its first board, the BPI-F3 with its SpacemiT K1:
- the container and the host's service were `k1-tv`;
- the image was `k1/cog`;
- the host script was `/usr/local/sbin/k1-tv`;
- its settings were `K1_TV_*`;
- its files in `tv/` were `k1-*`, `k1audiosink` and `k1ext`.

It now runs on the BPI-W3, on PCs with Intel graphics and on a Raspberry Pi (ADR-0513, ADR-0521,
ADR-0525), and on 2026-12-20 the owner asked for it to ship with UNOS: "tv has to be built into what
UNOS ships; this part needs refactoring" (in translation). Asked whether to rename `k1-tv` to
`unos-kiosk` first, the owner chose "Yes, unos-kiosk" (in translation).

## Decision

The kiosk's names in the code and on the hosts change as follows:

| Before | After |
| --- | --- |
| the container `k1-tv`, `k1-tv.service`, `/usr/local/sbin/k1-tv` | `unos-kiosk`, `unos-kiosk.service`, `/usr/local/sbin/unos-kiosk` |
| `tv/k1-tv.sh`, `tv/k1-tv-host.sh`, `tv/k1-tv.service`, `tv/k1-tv-power.rules` | `tv/unos-kiosk.sh`, `tv/unos-kiosk-host.sh`, `tv/unos-kiosk.service`, `tv/unos-kiosk-power.rules` |
| `/etc/udev/rules.d/72-k1-tv-power.rules` | `/etc/udev/rules.d/72-unos-kiosk-power.rules` |
| the images `k1/cog` and `k1/shot` | `unos-kiosk` and `unos-kiosk-shot` |
| the settings `K1_TV_*` | `UNOS_KIOSK_*` |
| the kiosk's files `k1-*.{py,c,js,sh}`, `k1audiosink.c`, `k1ext.c`, `test-tools/k1key.py` | `kiosk-*`, `kioskaudiosink.c`, `kioskext.c`, `test-tools/kioskkey.py` |
| the PC's and the Pi's host files `tv/pc/*k1-tv*`, `tv/pi/k1-tv-local.conf`, and the paths they are installed as | the same with `unos-kiosk` |
| a board's data `/mnt/pools/data/apps/k1-cog/data`; a PC's or Pi's `/srv/k1-tv` | `/mnt/pools/data/apps/unos-kiosk/data`; `/srv/unos-kiosk` |
| the unit of a kiosk update, `unos-kiosk-<time>` | `unos-kiosk-update-<time>`, apart from the service |
| the EDID of `test-tools/make-edid.py`, named `K1-TV` | named `UNOS-KIOSK` |

- The SpacemiT K1 keeps its name where the code means the chip: its NVMe rule, its reboot hook and
  the BPI-F3's image recipe.
- The ADRs before this one and the Log of PROGRESS.md keep the old names, as records of their time, and so do the notes of the ledger's entries and the
  descriptions and steps of those that pass. The open entries of the kiosk name the kiosk by its new
  names: `device.hdmi-kiosk`, `device.kiosk-shares`, `device.kiosk-pc`, `device.kiosk-pi400` and
  `device.kiosk-pi400-resume`.
- As a container whose name starts with `unos-`, the kiosk is one of UNOS's own
  (`is_system_container`, `supervisor/src/containers/docker.py`): the Containers page no longer lists
  it, and the supervisor refuses to stop, restart or remove it.

## Consequences

- `deploy/kiosk.sh` and `deploy/update.sh` look for `/etc/systemd/system/unos-kiosk.service`. On a
  host that still runs `k1-tv`, an update of UNOS leaves the kiosk as it is (`update.sh`), and a
  `kiosk.sh apply` stops with "this host has no HDMI kiosk".
- Each host that runs the kiosk moves to the new names once, by hand, as root (ADR-0207: no code of
  the repository moves old names). With the checkout of a commit that has this ADR:
  1. `systemctl disable --now k1-tv`, then `docker rm -f k1-tv`; on a PC also
     `systemctl disable --now k1-tv-watchdog`;
  2. remove `/etc/systemd/system/k1-tv.service`, `/usr/local/sbin/k1-tv`,
     `/etc/udev/rules.d/72-k1-tv-power.rules` and, on a PC, the old paths of the files of `tv/pc/`;
  3. move the data: a board's `/mnt/pools/data/apps/k1-cog` to `apps/unos-kiosk`, a PC's or Pi's
     `/srv/k1-tv` to `/srv/unos-kiosk`;
  4. move `/etc/systemd/system/k1-tv.service.d` to `unos-kiosk.service.d`, with `K1_TV_` turned into
     `UNOS_KIOSK_` and `/srv/k1-tv` into `/srv/unos-kiosk` in its `local.conf`;
  5. install the host pieces as a first kiosk is installed (`tv/AGENTS.md`), with the files of
     `tv/pc/` or `tv/pi/` on a PC or Pi, then `deploy/kiosk.sh apply` and
     `systemctl enable --now unos-kiosk`, and on a PC `systemctl enable --now unos-kiosk-watchdog`;
  6. remove the images `k1/cog` and `k1/shot`.
- The menu and the player keep what they remember in the page's local storage under new keys
  (`kiosk-menu`, `kiosk-path`, `kiosk-sel:`, `kiosk-pos:`): after the move, the last tile and folder
  and the positions of half-watched videos start afresh. YouTube's sign-in and the volume, in the
  data folder, stay.
- `deploy/uninstall.sh` now removes the kiosk: its service with its settings, its host script and its
  power rule, before the containers, and its container and images with UNOS's own. Its data on a
  pool stays.
- The smart check of `scripts/dev/scenario.sh` takes the kiosk's reads and writes on a pool's disk as
  an app's (ADR-0394): it reads the videos while someone watches.
- `journalctl -u 'unos-kiosk-update-*'` shows the kiosk's updates; `journalctl -u unos-kiosk` shows the
  kiosk.
- The kiosk can no longer be stopped from the Containers page: Power on the remote turns its screen
  off, and `systemctl stop unos-kiosk` stops it.

---
status: accepted
date: 2026-12-04
area: device
decided-by: agent
---

# ADR-0513: The kiosk also runs on a PC with Intel graphics, from Dockerfile.x86, and the PC suspends itself while nothing plays

## Context

On 2026-12-03 the HDMI kiosk of ADR-0510 was set up on the kitchen's mini PC: Ubuntu 24.04 without a desktop, a Celeron N5095 (Jasper Lake, i915) on a TV over HDMI, a USB sound adapter and the same BLE remote. The PC has no pools, and its videos come from the LAN's shares (ADR-0512). Unlike a NAS it may sleep, but it cannot see the TV go to standby: the TV keeps HDMI's hot plug, EDID, HDCP and ELD as when on, and the remote's Power for the TV is learned IR, which the PC does not get. On 2026-12-04 the owner asked for the PC's parts to come into `tv/`.

## Decision

- **The image.** `tv/Dockerfile.x86` uses Debian 13's cog 0.18, WPE WebKit 2.48, GStreamer 1.26 and Mesa (iris). It decodes through VA-API, with GStreamer's va plugin on Intel's media driver (`intel-media-va-driver`, `LIBVA_DRIVER_NAME=iHD`).
  - **Decoder ranks.** The va decoders of H.264, H.265 and VP9 take the top rank, and the software ones rank below them. No AV1 decoder is listed. Jasper Lake has none, so WebKit reports none, and YouTube serves VP9, which the GPU decodes.
  - **Cog's DRM platform** is rebuilt from the same commit as the RK3588's, with two patches:
    - `cog-drm-rk3588.patch`, because the PC's unplugged connectors have no modes either;
    - `cog-drm-x86-cursor.patch`, because i915's cursor planes take only 64, 128 or 256 pixels square: the arrow sits in the corner of the smallest of them that holds it at the display's scale, the rest transparent.
  - **The final stage** copies the same kiosk files as the boards' recipes and installs `python3-smbc`.
- **The PC's branch of the host script.** `start()` of `tv/k1-tv-host.sh` takes it where `/dev/dri/by-path/pci-*-card` exists and `/dev/mpp_service` does not. It passes:
  - every node of `/dev/dri/by-path/pci-*`;
  - the sound card `K1_TV_PC_SOUND` (`card,device`) while `/proc/asound/cards` lists it, else `PCH,3`, the first HDMI PCM of Intel's HD Audio;
  - `K1_TV_POWER=host`.

  `tv/k1-tv.sh` writes the card and the device into `/etc/asound.conf`. On every host, `console-off` also clears the framebuffers. The display then shows black, not the console's last text, between two containers and after a wake.
- **Power is the host's.** With `K1_TV_POWER=host`, `tv/k1-keys.py` leaves the remote's Power to logind, which suspends the PC (`tv/pc/k1-tv-pc-power.conf`). The PC has no `72-k1-tv-power.rules` of the boards, so the remote keeps its power-switch tag. On a key or a move, `k1-keys.py` touches `/data/input`, at most every 10 s. `tv/pc/72-k1-tv-pc-wakeup.rules` lets the remote's dongle and the USB controllers wake the PC, so any key of the remote wakes it.
- **The sleep timer.** `watch` of `k1-tv-host.sh` suspends the host (`systemctl suspend`) in either of two cases:
  - `K1_TV_SLEEP_AFTER` seconds pass with no display connected;
  - `K1_TV_IDLE_SLEEP` seconds pass with no sound card's PCM running and no key or move of the remote, which `k1-keys.py` records as the time of `/data/input`.

  It never does so within 60 s of the start or of a wake, while anyone is logged in (`who`), or within 10 minutes of a scheduled reboot. A wake is told by the clock: a turn of the loop takes about 2 s, so a jump of more than 10 s between two turns is a suspend that ended, and the 60 s count from there. `systemctl suspend` returns before the host sleeps, so the grace cannot count from its return. The PC sets 15 s and 30 minutes in `tv/pc/k1-tv-local.conf`, the unit's drop-in. The boards set neither and never sleep.
- **Updates.** unattended-upgrades installs Ubuntu's security and regular updates every day (`tv/pc/20auto-upgrades`, `tv/pc/52k1-tv-unattended-upgrades`). It reboots at 04:00 when an update needs it. `tv/pc/k1-tv-reboot-wake`, a hook of systemd's system-sleep, clears the RTC's alarm at every suspend and sets it to wake the PC 2 minutes before a scheduled reboot, so the alarm of a reboot cancelled since an earlier suspend wakes nothing. `tv/pc/k1-tv-grub.cfg` puts the console on no framebuffer from the boot on.
- **No HDR, on every display.** Cog sends a display no HDR metadata, so HDR streams look washed out. The boards' images carry the same answers. `tv/yt-keys.js` says no to:
  - a type whose codec's transfer characteristics are PQ or HLG (16 or 18 in `vp09` and `av01` codec strings);
  - a type whose `eotf` is other than `bt709`;
  - a `mediaCapabilities` query for a video with HDR metadata, or with a transfer function other than sRGB.
- **Screenshots.** `tv/test-tools/Dockerfile.shot-x86` and `drm-shot-egl.c` save what an i915 display shows, read through the GPU, because its framebuffers are tiled and compressed. They are never deployed.
- **Tests.** `supervisor/tests/test_tv_kiosk.py` checks:
  - the three recipes against one another, and the x86 one's pins and patches;
  - the PC's branch of `start()`, read as text;
  - `watch`'s sleep timer on a fake clock;
  - the install paths of `tv/pc/` against `tv/AGENTS.md`, logind's keys and the wake rules;
  - the HDR answers, run with node.

## Consequences

- The kiosk runs on three kinds of host from one set of files. A change to a kiosk file is checked on three displays, and no test sees them.
- The PC's host files are a host-level change. It is done only after a reboot check on the PC (ADR-0018).
  - Checked on 2026-12-03: a boot to multi-user with no failed unit and no console on the TV; VA-API decoding; YouTube 1080p60 VP9 with no dropped frame; sound on the USB adapter; a suspend by the timer (set to 90 s for the check), with a wake by the RTC; a wake by the remote's OK; and a dry run of unattended-upgrades.
  - Not checked yet: a real 04:00 wake; the 30-minute timer in use; a wake by the remote's Power, which logind may also take as a request to suspend again; and the changes of the review of 2026-12-04, which the PC has not run: the wake told by the clock's jump, the alarm cleared at each suspend and the cursor's size fitted to the scale.
- A TV left on with nothing played puts the PC to sleep after 30 minutes, and so does a video without sound. The next key of the remote wakes the PC, and the kiosk is as it was.
- The PC's own power button suspends it too.
- The PC is outside UNOS: no script of `scripts/dev/` reaches it. Building its image and installing its host files are the owner's actions (ADR-0211).

## Considered options

- Telling the TV's standby from HDMI (hot plug, EDID, HDCP, ELD): the kitchen's TV changes none of them in standby, and drops the hot plug for a few seconds only now and then.

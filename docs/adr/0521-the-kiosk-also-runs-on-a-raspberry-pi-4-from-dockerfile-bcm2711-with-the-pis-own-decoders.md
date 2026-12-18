---
status: accepted
date: 2026-12-18
area: device
decided-by: agent
---

# ADR-0521: The kiosk also runs on a Raspberry Pi 4, from Dockerfile.bcm2711, with the Pi's own decoders

## Context

On 2026-12-18 the owner asked for the HDMI kiosk (ADR-0510) on a Raspberry Pi 400. The Pi 400 is a Raspberry Pi 4 built into a keyboard:
- BCM2711, four Cortex-A72 cores, arm64, 4 GB;
- VideoCore VI, with vc4 for the display and v3d for GL;
- two micro-HDMI ports.

Like the kitchen PC (ADR-0513), it has no UNOS and no pools. The owner also said that its keyboard is to drive the kiosk.

It runs Raspberry Pi OS Lite (64-bit) on Debian 13, chosen for its kernel (6.18), which has the Pi's two decoders:
- `bcm2835-codec` for H.264, a stateful V4L2 decoder;
- `rpi-hevc-dec` for HEVC, a stateless one.

The Pi decodes neither VP9 nor AV1.

What the Pi showed while this was built:
- **Its display gave no EDID**, on either port. The kernel offered 1024x768 at most, and vc4 drove the port as DVI, which carries no sound: ALSA's open of the HDMI card failed (ENOTSUPP, 524).
- **Cog's renderers.** Cog's modeset renderer cannot make a frame buffer of v3d's buffers on vc4 (EINVAL), and the screen stays black. Cog's GLES renderer draws.
- **Cog's cursor.** Cog put its cursor on the first CRTC's cursor plane, which on the Pi is its Writeback's. The display then showed the first frame only. The cursor was on because the HDMI ports' CEC devices claim X and Y moves.
- **HEVC through `rpi-hevc-dec`.** The decoder gives frames tiled in columns of 128 bytes (SAND128). WebKit 2.48's DMA-BUF video sink shows them as if they were not tiled, with all but the first column garbled. Without that sink, WebKit takes the frames through GStreamer's GL upload, which gives Mesa their tiling, and the picture is right: 1080p30 at about a fifth of one core. GStreamer 1.26 has no format for the decoder's 10-bit frames, so `v4l2slh265dec` fails on a 10-bit stream (`Unsupported pixel format`).
- **HEVC in software.** libav decodes HEVC faster than the video in `gst-launch-1.0`: 1080p30 at 2.5 times the video's speed in 8 bit, 1.8 times in 10 bit. In WebKit, with the page drawn too, the owner saw every HEVC video stutter, and a 10-bit one stopped at its first frames.
- **Power.** The Pi 400's keyboard is a USB device, and the boards' `k1-tv-power.rules` takes its `power-switch` tag, so that logind leaves its Power key (Fn+F10) alone. But logind also watched the HDMI ports' CEC devices, rc-core devices that claim a TV remote's Power. And after `udevadm trigger` of the input devices, logind watched the keyboard again, until the next boot: a test press of Power powered the Pi off.
- **The text console.** The keys that Cog reads also went to the hidden console's login. Turning tty1's keyboard off did not last: systemd turns it on again whenever tty1's getty restarts, after a login's timeout for one.

## Decision

- **The image.** `tv/Dockerfile.bcm2711` uses Debian's packages alone: Cog 0.18.4, WPE WebKit 2.48, GStreamer 1.26, and Mesa's vc4 and v3d.
  - **Decoding.** The Pi's decoders, `v4l2h264dec` and `v4l2slh265dec`, take the top rank, with the software ones (`avdec_h264`, `avdec_h265`) below them. `WEBKIT_GST_DMABUF_SINK_DISABLED=1` turns WebKit's DMA-BUF video sink off, so that the HEVC decoder's tiled frames go through GStreamer's GL upload. No decoder of VP9 or AV1 is listed, so WebKit reports neither, and YouTube serves H.264, up to 1080p.
  - **Drawing.** `COG_PLATFORM_PARAMS=renderer=gles`, as on the RK3588.
  - **1080p.** `COG_PLATFORM_DRM_MODE_MAX=1920x1080@60` caps the display's mode. This departs from ADR-0510, where the owner chose a board's own mode, 4K included. On the Pi, the GPU draws a 4K page too slowly, and the H.264 decoder gives no more than 1080p.
  - **Cog's DRM platform** is rebuilt with three patches:
    - `cog-drm-rk3588.patch`: the Pi's other HDMI port and its Writeback connector have no modes;
    - `cog-drm-buffers.patch` (ADR-0518);
    - `cog-drm-pi-cursor.patch`, new: the cursor goes on a cursor plane of the display's CRTC. It is the Pi's alone, so no other host's image changes.

    Cog 0.18.4 already has its own fix for the Pi 4 (#614): it takes the CRTC that the display's encoder is on.
- **The Pi's branch of the host script.** `start()` of `tv/k1-tv-host.sh` takes this branch where `/dev/dri/by-path/platform-*v3d-render` exists, after the RK3588's and the PC's branches. It passes:
  - every node of `/dev/dri/by-path/platform-*`: vc4's display node and v3d's nodes;
  - the video devices named `bcm2835-codec-decode` and `rpi-hevc-dec` in `/sys/class/video4linux`, and the HEVC decoder's media controller, through which a stateless decoder takes its requests; none of the codec's other nodes, its encoders and ISPs;
  - `K1_TV_SOUND=vc4hdmiN`, the sound card of the HDMI port that the display is on (`HDMI-A-N+1`).

  `tv/k1-tv.sh` sends the sound of a `vc4hdmi*` card through alsa-lib's `hdmi` PCM of the card, behind `plug`. vc4's HDMI takes IEC958 subframes only, and that PCM makes them (alsa-lib's `cards/vc4-hdmi.conf`).
- **The keyboard drives the kiosk; the console gets no key.** Cog reads the keyboard as it reads a remote, and `k1-keys.py` takes Home, and Esc held for 1 s, to the menu.
  - On every host, `k1-tv console-off` brings tty63 to the front with its keyboard off (K_OFF). No getty runs on tty63, and no key there types into a login, switches consoles or reboots (Ctrl+Alt+Del).
  - `console-on` brings back tty1.
  - The two ioctls (`KDSKBMODE`, `VT_ACTIVATE`) go through perl, which every Debian and Ubuntu has.
- **An rc-core device is no mouse.** An HDMI port's CEC device or an IR receiver claims X and Y moves for a remote's mouse keys. `k1-tv.sh` and `k1-keys.py` no longer count it as a mouse, so Cog's cursor shows only with a mouse.
- **Power is the screen's, as on the boards.** A Pi does not suspend. It gets the boards' `k1-tv-power.rules`, so that a remote's Power, and the Pi 400's own (Fn+F10), turns the screen off, and it has no sleep timer.
  - The rule now also takes the `power-switch` tag from rc-core input devices (`SUBSYSTEMS=="rc"`): an HDMI port's CEC, an IR receiver. This holds on the boards too, whose IR receivers it reaches.
  - The rule is installed, then the host reboots. `kiosk.sh` reloads udev's rules and triggers nothing; `udevadm trigger` of the input devices makes logind watch them again.
- **Its own file.** `tv/pi/k1-tv-local.conf`, installed by hand as the unit's drop-in, puts the data in `/srv/k1-tv/data` and the videos in `/srv/k1-tv/videos`, on its SD card.
- **Updates as on the PC.** `deploy/kiosk.sh` takes `Dockerfile.bcm2711` where v3d's render node is. It builds on the Pi's one disk (its SD card) as on a PC, installs the boards' host pieces, and names the files of `tv/pi/` that differ. The Pi has no UNOS: `kiosk.sh update` moves its checkout `/srv/k1-tv/unos` to the newest release (ADR-0520).
- **Tests.**
  - `supervisor/tests/test_tv_kiosk.py` checks:
    - the recipe with the other three, its decoders' ranks and its renderer;
    - the Pi's branch of `start()`, against a fake of its nodes;
    - the sound's choice, against a copy of `asound.conf`;
    - the cursor's choice, against copies of `/proc/bus/input/devices`;
    - `console`'s perl, with a spy for its ioctls.
  - `supervisor/tests/test_deploy_scripts.py` runs `kiosk.sh` on a fake Pi.

## Consequences

- The kiosk runs on four kinds of host from one set of files: a change to a kiosk file is checked on four displays.
- The console change reaches the boards and the PC, and the rc-core rule the boards, with the release that has them. Their host script brings tty63 to the front too, which shows nothing on their displays: the framebuffer console is unbound while the kiosk runs. The rule takes effect at a board's next boot.
- The host pieces and the Pi's file are a host-level change (ADR-0018): done on the Pi after its reboot check, and on each board and the PC only after a look at its display and a reboot check with the release that brings them there (`tv/AGENTS.md`, PROGRESS.md's Open owner actions).
- On the Pi, YouTube plays at most 1080p, and only H.264: a video that YouTube has in VP9 or AV1 only does not play, and neither does a local VP9 or AV1 file. A local 8-bit HEVC file plays with the Pi's decoder; a 10-bit one does not play, and the player stays black.
- WebKit's DMA-BUF video sink is off for H.264 too: its frames also go through GL upload, at about 15% of one core for 1080p30.
- A display or cable without an EDID gets 1024x768 and no sound. The kiosk does not make one up: on the owner's Pi 400, whose display gives none, the kernel loads one of 1080p at boot (`drm.edid_firmware`), made by `tv/test-tools/make-edid.py`, a setting of that host alone (PROGRESS.md).
- The SD card holds the image's builds: the whole image once, then the layers that a release changes. The Pi has no other disk.
- The Pi is outside UNOS: no script of `scripts/dev/` reaches it. Building its image and installing its host files are the owner's actions (ADR-0211).

## Considered options

- **Raspberry Pi's archive** for GStreamer, Mesa and libdrm, as Raspberry Pi OS runs them. Its GStreamer handles the HEVC decoder's tiled frames, but WebKit does not show them, so the archive brought nothing that the kiosk uses. It would also have added a second archive and its key.
- **The HEVC decoder with the CPU untiling its frames:** slower than the video (78 s for 60 s of 1080p30).
- **HEVC in software, the Pi's HEVC decoder ranked NONE:** every HEVC video stuttered in WebKit.
- **VP9 decoded in software** on the four A72 cores: it does not keep up with YouTube's 1080p.
- **tty1's keyboard off:** systemd turns it on again with every restart of tty1's getty.
- **Stopping tty1's getty while the kiosk shows:** a change to a unit that the kiosk does not own, and at boot the getty may start after the kiosk.

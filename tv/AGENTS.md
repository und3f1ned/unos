# tv/: the HDMI kiosk of the boards

The kiosk shows a menu on a board's HDMI display while one is connected, and never the OS console:
YouTube TV, and a player of the videos on the pools. Cog (WPE WebKit) runs straight on DRM, with no
compositor, in one container per board, and a BLE air-mouse remote drives it (ADR-0510). It is no
part of UNOS's release: `deploy/install.sh` does not install it, and neither the supervisor nor the
web UI knows it. Its names in the code and on the hosts are `k1-tv`, after its first board, the
BPI-F3 (SpacemiT K1).

## Files

This folder is the build context of both images, flat, as the boards' build folders are.

- Image recipes. `Dockerfile` is the BPI-F3's (K1): Debian 13 with Bianbu 2.3.5's VPU plugin,
  MPP and PowerVR userspace, which `collect-bianbu.sh` and `pick-deps.sh` copy out of Bianbu.
  `Dockerfile.rk3588` is the BPI-W3's (RK3588): Rockchip MPP, gstreamer-rockchip and libmali,
  each pinned by its commit, and Cog's DRM platform rebuilt with `cog-drm-rk3588.patch`. Both
  final stages copy the same kiosk files, and the base images are pinned by tag and digest
  (ADR-0305). Neither takes a build argument.
- In the container:
  - `k1-tv.sh`, the loop: Cog at the menu, or `k1-blank` while the screen is off;
  - `remote-keys.py`, the remote's keymap (OK to Enter, Back to Esc, the mic to Search);
  - `k1-keys.py`, the keys that are not the page's: Home, Back held for 1 s, Power, the volume,
    the air mouse's cursor;
  - `k1-blank.c`, every CRTC off while the screen is off;
  - `k1ext.c`, the web process extension that runs `k1-page.js` in every page and, in YouTube,
    `yt-noads.js` (no ads, SponsorBlock) and `yt-keys.js` (the remote's keys, and the answers to
    YouTube's capability queries that let it serve more than 1080p30);
  - `k1audiosink.c`, alsasink with the sound's delay (100 ms, `/data/audio-delay-ms`) and the
    remote's volume;
  - `k1-media.py` and `www/`, the menu, the video list and the player, on 127.0.0.1:8090: it
    serves only the videos it lists, nothing hidden and nothing a link leads out of the pools,
    and answers only its own Host (ADR-0511);
  - `asound.conf`, sound to the HDMI card by its name; `k1-check.sh` prints what the container
    sees of the board's decoder, GPU and display.
- On the host: `k1-tv-host.sh` is installed as `/usr/local/sbin/k1-tv`, run by `k1-tv.service`,
  and `k1-tv-power.rules` as `/etc/udev/rules.d/72-k1-tv-power.rules`. They unbind the
  framebuffer console, start and stop the container as a display comes and goes, pass each
  board's device nodes, mount the pools with every folder named `.*`, `apps`, `lost+found`,
  `restore_*` or `restored-*` down to four levels covered by an empty tmpfs (ADR-0511), and keep
  a remote's Power from powering off the NAS.
- `test-tools/`, never deployed: `k1key.py` presses keys on an input device, `keylog.py` logs
  what the input devices send, `drm-shot.py` saves the RK3588's primary plane as a PPM.

## On the boards

- Each board builds `k1/cog:latest` in `/mnt/pools/data/apps/k1-cog/build`, a copy of this
  folder: the BPI-F3 from `Dockerfile`, the BPI-W3 from `Dockerfile.rk3588`. The container
  `k1-tv` keeps YouTube's sign-in, the cookies and the volume in
  `/mnt/pools/data/apps/k1-cog/data`, and mounts the pools read-only.
- The host pieces are installed with their modes:
  `install -m 0755 k1-tv-host.sh /usr/local/sbin/k1-tv`,
  `install -m 0644 k1-tv.service /etc/systemd/system/k1-tv.service`,
  `install -m 0644 k1-tv-power.rules /etc/udev/rules.d/72-k1-tv-power.rules`, then
  `systemctl daemon-reload`, `udevadm control --reload` and `systemctl enable --now k1-tv`.
- On 2026-12-03 both boards run the files of the handoff this folder came from: the host script
  and `k1-media.py` of ADR-0511 reach a board when the owner installs the one and rebuilds the
  image.
- No script of `scripts/dev/` builds, installs or starts the kiosk. Building its images, running
  its container and installing its host pieces on a board are the owner's actions (ADR-0211),
  and so is running a test tool there.
- The host pieces are a host-level change: a change to them is done only after a reboot check
  on each board (ADR-0018). A change to an image is checked on the board's display, which no test
  here sees.

## Rules

- Both recipes build from the same files: a kiosk file goes into both final stages
  (`supervisor/tests/test_tv_kiosk.py`).
- The kiosk's on-screen texts are Russian (ADR-0510), as the web UI's Russian texts are
  (ADR-0287); its code and comments are English (ADR-0200).
- `make lint` checks this folder with ruff and shellcheck. After an edit here, run
  `supervisor/tests/test_tv_kiosk.py` and `supervisor/tests/test_deploy_scripts.py` (the
  Dockerfiles' base images).

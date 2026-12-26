# tv/: the HDMI kiosk of the boards, the kitchen PC and the Raspberry Pi

The kiosk shows a menu on a board's HDMI display while one is connected, and never the OS console:
YouTube TV, and a player of the videos on the pools and on the LAN's shares that open as guest
(ADR-0512). Cog (WPE WebKit) runs straight on DRM, with no compositor, in one container per board,
and a BLE air-mouse remote drives it (ADR-0510). The kitchen's mini PC, Ubuntu with Intel graphics
and no pools, runs it too, and suspends itself while nothing plays (ADR-0513). A Raspberry Pi 400
runs it as well, on Raspberry Pi OS without a desktop, driven by its own keyboard too, and never
suspends (ADR-0521). `deploy/install.sh` installs it on a host with UNOS and an HDMI output that it is
made for, unless `UNOS_KIOSK=0`, and `deploy/uninstall.sh` removes it; the supervisor knows its container
only as one of UNOS's own, which the Containers page does not list (ADR-0526); an update of UNOS brings a
host that runs it the release's `tv/` (`deploy/kiosk.sh`, ADR-0527). Its
names in the code and on the hosts are `unos-kiosk` (ADR-0526); the ADRs before ADR-0526 call it
`k1-tv`, after its first board, the BPI-F3 (SpacemiT K1).

## Files

This folder is the build context of the four images, flat.

- Image recipes. `Dockerfile` is the BPI-F3's (K1): Debian 13 with Bianbu 2.3.5's VPU plugin,
  MPP and PowerVR userspace, which `collect-bianbu.sh` and `pick-deps.sh` copy out of Bianbu.
  `Dockerfile.rk3588` is the BPI-W3's (RK3588): Rockchip MPP, gstreamer-rockchip and libmali,
  each pinned by its commit, and Cog's DRM platform rebuilt with `cog-drm-rk3588.patch`,
  `cog-drm-buffers.patch` (ADR-0518) and `cog-drm-gles-flips.patch` (ADR-0533).
  `Dockerfile.x86` is the PC's (Intel graphics): VA-API on Intel's media driver, no AV1 decoder,
  and Cog's DRM platform rebuilt with `cog-drm-rk3588.patch`, `cog-drm-x86-cursor.patch`,
  `cog-drm-buffers.patch`, `cog-drm-pi-cursor.patch` (the cursor on the display's CRTC) and
  `cog-drm-gles-flips.patch` (ADR-0513, ADR-0525, ADR-0533); for a GPU before Skylake (Gen6 to Gen8, a Celeron N3160's HD 400), `unos-kiosk.sh` picks
  VA-API on i965, Cog's GLES renderer in 8-bit colour, the display's mode up to 1080p60 and no
  VP9 decoder, so that YouTube serves H.264 (ADR-0525). `Dockerfile.bcm2711` is the Raspberry Pi 4's (the Pi 400): Debian's packages alone,
  H.264 and HEVC decoded by the Pi's V4L2 decoders, WebKit's DMA-BUF video sink off (it garbles
  the HEVC decoder's tiled frames), no decoder of VP9 or AV1, Cog's GLES renderer, the
  display's mode up to 1080p60, YouTube's seeks to a keyframe (`UNOS_KIOSK_KEYFRAME_SEEK`, ADR-0522),
  and Cog's DRM platform rebuilt with
  `cog-drm-rk3588.patch`, `cog-drm-buffers.patch`, `cog-drm-pi-cursor.patch` (the cursor on the
  display's CRTC) and `cog-drm-gles-flips.patch` (a frame that comes during a page flip waits, or the
  screen goes black for good; ADR-0533) (ADR-0521). The four final stages copy the same kiosk files, and the base images are pinned
  by tag and digest (ADR-0305). None takes a build argument. A release publishes the images of
  `Dockerfile.x86`, `Dockerfile.rk3588` (with Arm's licence of libmali, which allows it only so) and
  `Dockerfile.bcm2711` on GHCR as `unos-kiosk-<recipe>:<key>`, the key of what of this folder the build
  sees: all but what `.dockerignore` names, which no recipe may copy (`.github/workflows/release.yml`,
  ADR-0527); never `Dockerfile`'s, whose PowerVR libraries may not be published (ADR-0520).
- In the container:
  - `unos-kiosk.sh`, the loop: Cog at the menu, or `kiosk-blank` while the screen is off, with the
    settings of an Intel GPU before Skylake when the host has one (ADR-0525); the data in `/data`, the
    caches in the tmpfs `/cache` (ADR-0527), no film buffered on the disk (ADR-0531), and a video that may
    start with sound however long after the key that chose it (ADR-0536);
  - `remote-keys.py`, the remote's keymap (OK to Enter, Back to Esc, the mic to Search);
  - `kiosk-keys.py`, the keys that are not the page's: Home, Back held for 1 s, Power (the host's
    with `UNOS_KIOSK_POWER=host`, the kitchen PC's), the volume, the air mouse's cursor; an rc-core device (an
    HDMI port's CEC, a Raspberry Pi's) is no mouse, here and for `unos-kiosk.sh`'s cursor (ADR-0521);
  - `kiosk-blank.c`, every CRTC off while the screen is off;
  - `kioskext.c`, the web process extension that runs `kiosk-page.js` in every page and, in YouTube,
    `yt-noads.js` (no ads, SponsorBlock), `yt-seek.js` on a Raspberry Pi (`UNOS_KIOSK_KEYFRAME_SEEK`:
    a seek lands on a keyframe, ADR-0522) and `yt-keys.js` (the remote's keys, and the answers to
    YouTube's capability queries that let it serve more than 1080p30, and no HDR, ADR-0513);
  - `kioskaudiosink.c`, alsasink with the sound's delay (100 ms, `/data/audio-delay-ms`) and the
    remote's volume, on an element without GstStreamVolume, which playbin would set to the page's
    volume (ADR-0518), which goes up to 150 % for a film's quiet 5.1 sound (ADR-0532); a pause stops
    the card's stream, which would not outlive a suspend (ADR-0530);
  - `kiosksubs.c`, a GStreamer tracer that `unos-kiosk.sh` loads (`GST_TRACERS`): playbin's
    `uridecodebin` exposes no subtitle stream of a file, which WebKit would join in a `concat`
    that holds a film whose first one starts late at 0:00 (ADR-0531); and from a jump
    on, WebKit hears nothing of the level of `playbin`'s 2 MB buffer until it has been full once: by
    it WebKit paused and played a film tens of times after a jump, and now and then left it paused
    (ADR-0534);
  - `kiosk-media.py` and `www/`, the menu, the video list and the player, on 127.0.0.1:8090: it
    serves only the videos it lists, nothing hidden and nothing a link leads out of the pools,
    and answers only its own Host (ADR-0511). Under its network entry it lists the hosts of the LAN
    `UNOS_KIOSK_LAN` that answer a unicast mDNS query for `_smb._tcp`, or whose port 445 accepts,
    named by DNS, and their shares that open as the user `guest` with an empty password, read
    through libsmbclient (`python3-smbc`) under the same rules, names hidden in any case
    (ADR-0512). A film of a share that stops answering waits for up to 5 minutes and goes on where it
    stood. WebKit takes an answer that breaks off for the film's end, so the page asks `/api/film`
    before it drops a film's place and starts the next one (ADR-0535);
  - `asound.conf`, sound to the HDMI card by its name, or to the card and device of
    `UNOS_KIOSK_SOUND` (`unos-kiosk.sh`), through alsa-lib's `hdmi` PCM on a Raspberry Pi's card (`vc4hdmi*`),
    which takes IEC958 subframes only; `kiosk-check.sh` prints what the container sees of the board's
    decoder, GPU and display.
- On the host: `unos-kiosk-host.sh` is installed as `/usr/local/sbin/unos-kiosk`, run by `unos-kiosk.service`,
  and `unos-kiosk-power.rules` as `/etc/udev/rules.d/72-unos-kiosk-power.rules`. They unbind the
  framebuffer console, start and stop the container as a display comes and goes, pass each
  board's device nodes, mount the pools with every folder named `.*`, `apps`, `lost+found`,
  `restore_*` or `restored-*` down to four levels covered by an empty tmpfs (ADR-0511), pass the
  host's address and prefix on its default route's interface as `UNOS_KIOSK_LAN` (ADR-0512), and keep
  a remote's Power from powering off the NAS. While the kiosk runs, the console in front is tty63,
  with its keyboard off, so that no key types into a login or reboots with Ctrl+Alt+Del
  (ADR-0521). It keeps the kiosk's data in `UNOS_KIOSK_DATA`, by default `/var/lib/unos/kiosk` (mode
  0700), and gives the container a tmpfs for its caches (ADR-0527). On a PC (`/dev/dri/by-path/pci-*-card`), the host
  script passes the GPU's nodes, the sound card of `UNOS_KIOSK_PC_SOUND` and, where the unit's settings
  name it (the kitchen PC's), `UNOS_KIOSK_POWER=host`, and
  suspends the host after `UNOS_KIOSK_SLEEP_AFTER` seconds without a display or `UNOS_KIOSK_IDLE_SLEEP`
  seconds with nothing played and no key (ADR-0513). On a Raspberry Pi
  (`/dev/dri/by-path/platform-*v3d-render`), it passes the nodes of vc4 and v3d, the H.264
  decoder, the HEVC decoder with its media controller, and the sound of the HDMI port the
  display is on (ADR-0521), and has vc4 keep that port connected until a boot, its hot plug
  ignored (`force_hotplug`): a modeset while a TV had dropped the hot plug for a moment went to
  DVI mode, without sound (ADR-0523).
- `pc/`, the PC's host files (ADR-0513), each with the path it is installed as:
  - `pc/unos-kiosk-local.conf /etc/systemd/system/unos-kiosk.service.d/local.conf`: the data and videos
    folders, Power to logind (`UNOS_KIOSK_POWER=host`), the sound card and the sleep timer's two delays
    (the kitchen PC's own copy names its user's Videos folder);
  - `pc/unos-kiosk-pc-power.conf /etc/systemd/logind.conf.d/unos-kiosk-power.conf`: Power suspends the PC;
  - `pc/72-unos-kiosk-pc-wakeup.rules /etc/udev/rules.d/72-unos-kiosk-pc-wakeup.rules`: the remote and the
    USB controllers wake it;
  - `pc/unos-kiosk-reboot-wake /usr/lib/systemd/system-sleep/unos-kiosk-reboot-wake` (mode 0755): the RTC
    wakes it for a reboot that an update needs, which a suspend would drop (ADR-0519);
  - `pc/20auto-upgrades /etc/apt/apt.conf.d/20auto-upgrades` and
    `pc/52unos-kiosk-unattended-upgrades /etc/apt/apt.conf.d/52unos-kiosk-unattended-upgrades`: Ubuntu's
    updates every day, a reboot at 04:00 when one needs it;
  - `pc/unos-kiosk-grub.cfg /etc/default/grub.d/90-unos-kiosk.cfg`, then `update-grub`: no console on the
    TV from the boot on, and, against the kitchen PC's freezes (ADR-0516), no CPU idle state
    below C1 and no PCIe ASPM;
  - `pc/unos-kiosk-rtw88.conf /etc/modprobe.d/unos-kiosk-rtw88.conf`: its Wi-Fi card without ASPM and deep
    power saving (ADR-0516);
  - `pc/unos-kiosk-watchdog /usr/lib/systemd/system-sleep/unos-kiosk-watchdog` (mode 0755) and
    `pc/unos-kiosk-watchdog.service /etc/systemd/system/unos-kiosk-watchdog.service`, enabled: systemd pings
    the board's watchdog (`it87_wdt`), off during a suspend, so a frozen PC resets itself
    (ADR-0516);
  - `pc/90-unos-kiosk-panic.conf /etc/sysctl.d/90-unos-kiosk-panic.conf`: a CPU's hard lockup panics, and a
    panic restarts the PC after 10 s (ADR-0516).
- `pi/`, the Raspberry Pi's host file (ADR-0521), with the path it is installed as:
  `pi/unos-kiosk-local.conf /etc/systemd/system/unos-kiosk.service.d/local.conf`: the data and videos
  folders on its own disk. It sets no sleep timer: a Pi does not suspend, and its remote's Power,
  and the Pi 400's own (Fn+F10), turns the screen off, as a board's does, with `unos-kiosk-power.rules`.
  A display or cable that gives no EDID gets 1024x768 and no sound; the owner's Pi loads one made
  by `test-tools/make-edid.py` at boot (`drm.edid_firmware`, its docstring).
- `test-tools/`, never deployed: `kioskkey.py` presses keys on an input device, `keylog.py` logs
  what the input devices send, `drm-shot.py` saves the RK3588's primary plane as a PPM, and
  `Dockerfile.shot-x86` builds `unos-kiosk-shot` from `drm-shot-egl.c`, which saves an i915 display's
  plane, read through the GPU; `make-edid.py` writes an EDID of an HDMI sink with stereo sound,
  for a display that gives none (ADR-0521); `early-frame.c`, preloaded into Cog, asks for frames out
  of turn and refuses page flips, the check of `cog-drm-gles-flips.patch` on a host (ADR-0533).

## On the hosts

- A host with UNOS gets its first kiosk from `deploy/install.sh` (`deploy/kiosk.sh install`, ADR-0527): the
  host pieces, the image and `systemctl enable --now unos-kiosk`. It is a host with an HDMI connector and a
  SpacemiT K1, an RK3588 whose kernel has Mali's kbase driver (`/dev/mali0`), a Raspberry Pi 4 or Intel
  graphics, with a Docker of its image's architecture; any other gets none (exit status 3). A board (a BPI-F3
  or an RK3588 board) whose Docker keeps its images on its system disk
  gets none until Docker is on a pool: then `sudo /opt/unos/deploy/kiosk.sh install`. Such a host
  gets the boards' power rule, and none of the files of `pc/` or `pi/`: Power turns the screen off.
- At the end of every update of UNOS, `deploy/kiosk.sh apply` of the new checkout `/opt/unos` brings the
  release's kiosk and installs the host pieces that changed; the image before stays as
  `unos-kiosk:previous`. On a release, a PC, the BPI-W3 and a Raspberry Pi pull the image that the release
  published for that key; the BPI-F3 builds `unos-kiosk:<key>` from `Dockerfile`, and every host
  builds on a checkout between two releases (ADR-0527). The container `unos-kiosk` keeps YouTube's sign-in,
  the cookies and the volume in `/var/lib/unos/kiosk`, and mounts the pools read-only. The BPI-W3 and the
  BPI-F3 keep them on the pool instead, `UNOS_KIOSK_DATA=/mnt/pools/data/apps/unos-kiosk/data` in a
  `/etc/systemd/system/unos-kiosk.service.d/local.conf` of their own, written when they move to the names
  of ADR-0526.
- A kiosk fix so ships with a release. Before its tag it is looked at on the display of each kind of
  host it changes: on that host, `deploy/kiosk.sh apply` of a clone of the branch on the pool (the
  PC's disk) builds and installs the kiosk of the clone's commit. Then the owner tags, and the release
  publishes its images. A failed kiosk step shows only in the host's journal
  (`journalctl -u 'unos-kiosk-update-*'`); `sudo /opt/unos/deploy/kiosk.sh apply` runs it again.
- The first kiosk of a host without UNOS (the kitchen PC, the Pi 400) is installed by hand, with the modes
  of the host pieces:
  `install -m 0755 unos-kiosk-host.sh /usr/local/sbin/unos-kiosk`,
  `install -m 0644 unos-kiosk.service /etc/systemd/system/unos-kiosk.service`,
  `install -m 0644 unos-kiosk-power.rules /etc/udev/rules.d/72-unos-kiosk-power.rules`, then
  `systemctl daemon-reload`, `udevadm control --reload`, `deploy/kiosk.sh apply`, which builds the
  image, `systemctl enable --now unos-kiosk`, and a reboot, after which logind no longer watches the
  Power of a USB or rc-core input device. Never `udevadm trigger` the input devices: on the Pi,
  logind then watched them again, and a Power press powered it off (ADR-0521).
- On 2026-12-03 both boards run the files of the handoff this folder came from: the host script
  and `kiosk-media.py` of ADR-0511 and ADR-0512 (`UNOS_KIOSK_LAN`, `python3-smbc`) reach a board with its
  first `kiosk.sh apply`.
- The kitchen PC has no UNOS and so no trigger: `sudo /srv/unos-kiosk/unos/deploy/kiosk.sh update` moves
  its checkout there, a `git clone` of the repository by root, to the newest release and applies it,
  from `Dockerfile.x86`. It runs under the names of ADR-0526 since 2026-12-26, from a commit of main after
  v0.1.5, so `update` changes nothing until a newer release is out. It keeps its data in `/srv/unos-kiosk/data` and has the boards' host script and unit, with the
  files of `pc/` instead of `unos-kiosk-power.rules`. Those are installed by hand: `kiosk.sh` names the
  ones that differ, its own `local.conf` always among them. Its own `local.conf` needs
  `UNOS_KIOSK_POWER=host` too, so that the container leaves Power to logind (ADR-0527).
- The Raspberry Pi 400 has no UNOS either, and is updated the same way, from
  `Dockerfile.bcm2711`: `sudo /srv/unos-kiosk/unos/deploy/kiosk.sh update`. It keeps its data in
  `/srv/unos-kiosk/data`, its videos in `/srv/unos-kiosk/videos`, and its images on its SD card, its one
  disk. It has the boards' host script, unit and `unos-kiosk-power.rules`, and the file of `pi/`,
  installed by hand; its first kiosk needs Docker (`docker.io`, `docker-cli`, `docker-buildx`).
- No script of `scripts/dev/` builds, installs or starts the kiosk. Building its images, running
  its container and installing its host pieces on a board are the owner's actions (ADR-0211),
  and so is running a test tool there.
- The host pieces are a host-level change: a change to them is done only after a reboot check
  on each board, on the PC and on the Pi (ADR-0018). A change to an image is checked on the board's display, which no test
  here sees.

## Rules

- The four recipes build from the same files: a kiosk file goes into every final stage, and so
  does a package that a kiosk file needs, such as `python3-smbc`
  (`supervisor/tests/test_tv_kiosk.py`).
- The container stays on Docker's bridge network: the kiosk finds the LAN's shares by unicast
  queries, never through `--network host`, which would open the host's loopback to WebKit
  (ADR-0512).
- The kiosk's on-screen texts are Russian (ADR-0510), as the web UI's Russian texts are
  (ADR-0287); its code and comments are English (ADR-0200).
- `make lint` checks this folder with ruff and shellcheck. After an edit here, run
  `supervisor/tests/test_tv_kiosk.py` and `supervisor/tests/test_deploy_scripts.py` (the
  Dockerfiles' base images).

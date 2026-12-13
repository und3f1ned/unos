# tv/: the HDMI kiosk of the boards and of the kitchen PC

The kiosk shows a menu on a board's HDMI display while one is connected, and never the OS console:
YouTube TV, and a player of the videos on the pools and on the LAN's shares that open as guest
(ADR-0512). Cog (WPE WebKit) runs straight on DRM, with no compositor, in one container per board,
and a BLE air-mouse remote drives it (ADR-0510). The kitchen's mini PC, Ubuntu with Intel graphics
and no pools, runs it too, and suspends itself while nothing plays (ADR-0513). `deploy/install.sh`
does not install it, and neither the supervisor nor the web UI knows it; an update of UNOS brings a
host that runs it the release's `tv/` (`deploy/kiosk.sh`, ADR-0520). Its
names in the code and on the hosts are `k1-tv`, after its first board, the BPI-F3 (SpacemiT K1).

## Files

This folder is the build context of the three images, flat.

- Image recipes. `Dockerfile` is the BPI-F3's (K1): Debian 13 with Bianbu 2.3.5's VPU plugin,
  MPP and PowerVR userspace, which `collect-bianbu.sh` and `pick-deps.sh` copy out of Bianbu.
  `Dockerfile.rk3588` is the BPI-W3's (RK3588): Rockchip MPP, gstreamer-rockchip and libmali,
  each pinned by its commit, and Cog's DRM platform rebuilt with `cog-drm-rk3588.patch` and
  `cog-drm-buffers.patch` (ADR-0518).
  `Dockerfile.x86` is the PC's (Intel graphics): VA-API on Intel's media driver, no AV1 decoder,
  and Cog's DRM platform rebuilt with `cog-drm-rk3588.patch`, `cog-drm-x86-cursor.patch` and
  `cog-drm-buffers.patch`
  (ADR-0513). The three final stages copy the same kiosk files, and the base images are pinned
  by tag and digest (ADR-0305). None takes a build argument.
- In the container:
  - `k1-tv.sh`, the loop: Cog at the menu, or `k1-blank` while the screen is off;
  - `remote-keys.py`, the remote's keymap (OK to Enter, Back to Esc, the mic to Search);
  - `k1-keys.py`, the keys that are not the page's: Home, Back held for 1 s, Power (the host's
    with `K1_TV_POWER=host`, a PC's), the volume, the air mouse's cursor;
  - `k1-blank.c`, every CRTC off while the screen is off;
  - `k1ext.c`, the web process extension that runs `k1-page.js` in every page and, in YouTube,
    `yt-noads.js` (no ads, SponsorBlock) and `yt-keys.js` (the remote's keys, and the answers to
    YouTube's capability queries that let it serve more than 1080p30, and no HDR, ADR-0513);
  - `k1audiosink.c`, alsasink with the sound's delay (100 ms, `/data/audio-delay-ms`) and the
    remote's volume, on an element without GstStreamVolume, which playbin would set to the page's
    volume (ADR-0518);
  - `k1-media.py` and `www/`, the menu, the video list and the player, on 127.0.0.1:8090: it
    serves only the videos it lists, nothing hidden and nothing a link leads out of the pools,
    and answers only its own Host (ADR-0511). Under its network entry it lists the hosts of the LAN
    `K1_TV_LAN` that answer a unicast mDNS query for `_smb._tcp`, or whose port 445 accepts,
    named by DNS, and their shares that open as the user `guest` with an empty password, read
    through libsmbclient (`python3-smbc`) under the same rules, names hidden in any case
    (ADR-0512);
  - `asound.conf`, sound to the HDMI card by its name, or to the card and device of
    `K1_TV_SOUND` (`k1-tv.sh`); `k1-check.sh` prints what the container sees of the board's
    decoder, GPU and display.
- On the host: `k1-tv-host.sh` is installed as `/usr/local/sbin/k1-tv`, run by `k1-tv.service`,
  and `k1-tv-power.rules` as `/etc/udev/rules.d/72-k1-tv-power.rules`. They unbind the
  framebuffer console, start and stop the container as a display comes and goes, pass each
  board's device nodes, mount the pools with every folder named `.*`, `apps`, `lost+found`,
  `restore_*` or `restored-*` down to four levels covered by an empty tmpfs (ADR-0511), pass the
  host's address and prefix on its default route's interface as `K1_TV_LAN` (ADR-0512), and keep
  a remote's Power from powering off the NAS. On a PC (`/dev/dri/by-path/pci-*-card`), the host
  script passes the GPU's nodes, the sound card of `K1_TV_PC_SOUND` and `K1_TV_POWER=host`, and
  suspends the host after `K1_TV_SLEEP_AFTER` seconds without a display or `K1_TV_IDLE_SLEEP`
  seconds with nothing played and no key (ADR-0513).
- `pc/`, the PC's host files (ADR-0513), each with the path it is installed as:
  - `pc/k1-tv-local.conf /etc/systemd/system/k1-tv.service.d/local.conf`: the data and videos
    folders, the sound card and the sleep timer's two delays (the kitchen PC's own copy names
    its user's Videos folder);
  - `pc/k1-tv-pc-power.conf /etc/systemd/logind.conf.d/k1-tv-power.conf`: Power suspends the PC;
  - `pc/72-k1-tv-pc-wakeup.rules /etc/udev/rules.d/72-k1-tv-pc-wakeup.rules`: the remote and the
    USB controllers wake it;
  - `pc/k1-tv-reboot-wake /usr/lib/systemd/system-sleep/k1-tv-reboot-wake` (mode 0755): the RTC
    wakes it for a reboot that an update needs, which a suspend would drop (ADR-0519);
  - `pc/20auto-upgrades /etc/apt/apt.conf.d/20auto-upgrades` and
    `pc/52k1-tv-unattended-upgrades /etc/apt/apt.conf.d/52k1-tv-unattended-upgrades`: Ubuntu's
    updates every day, a reboot at 04:00 when one needs it;
  - `pc/k1-tv-grub.cfg /etc/default/grub.d/90-k1-tv.cfg`, then `update-grub`: no console on the
    TV from the boot on, and, against the kitchen PC's freezes (ADR-0516), no CPU idle state
    below C1 and no PCIe ASPM;
  - `pc/k1-tv-rtw88.conf /etc/modprobe.d/k1-tv-rtw88.conf`: its Wi-Fi card without ASPM and deep
    power saving (ADR-0516);
  - `pc/k1-tv-watchdog /usr/lib/systemd/system-sleep/k1-tv-watchdog` (mode 0755) and
    `pc/k1-tv-watchdog.service /etc/systemd/system/k1-tv-watchdog.service`, enabled: systemd pings
    the board's watchdog (`it87_wdt`), off during a suspend, so a frozen PC resets itself
    (ADR-0516);
  - `pc/90-k1-tv-panic.conf /etc/sysctl.d/90-k1-tv-panic.conf`: a CPU's hard lockup panics, and a
    panic restarts the PC after 10 s (ADR-0516).
- `test-tools/`, never deployed: `k1key.py` presses keys on an input device, `keylog.py` logs
  what the input devices send, `drm-shot.py` saves the RK3588's primary plane as a PPM, and
  `Dockerfile.shot-x86` builds `k1/shot` from `drm-shot-egl.c`, which saves an i915 display's
  plane, read through the GPU.

## On the boards

- Each board builds `k1/cog:latest` from this folder of its checkout `/opt/unos`: the BPI-F3 from
  `Dockerfile`, the BPI-W3 from `Dockerfile.rk3588`. At the end of every update of UNOS,
  `deploy/kiosk.sh apply` does it and installs the host pieces that changed; the image before stays
  as `k1/cog:previous` (ADR-0520). The container `k1-tv` keeps YouTube's sign-in, the cookies and the
  volume in `/mnt/pools/data/apps/k1-cog/data`, and mounts the pools read-only.
- A kiosk fix so ships with a release. Before its tag it is looked at on the display of each kind of
  host it changes: on that host, `deploy/kiosk.sh apply` of a clone of the branch on the pool (the
  PC's disk) installs the kiosk of the clone's commit. Then the owner tags. A failed kiosk step shows only in the host's journal
  (`journalctl -u 'unos-kiosk-*'`); `sudo /opt/unos/deploy/kiosk.sh apply` runs it again.
- A host's first kiosk is installed by hand, with the modes of the host pieces:
  `install -m 0755 k1-tv-host.sh /usr/local/sbin/k1-tv`,
  `install -m 0644 k1-tv.service /etc/systemd/system/k1-tv.service`,
  `install -m 0644 k1-tv-power.rules /etc/udev/rules.d/72-k1-tv-power.rules`, then
  `systemctl daemon-reload`, `udevadm control --reload`, `deploy/kiosk.sh apply`, which builds the
  image, and `systemctl enable --now k1-tv`.
- On 2026-12-03 both boards run the files of the handoff this folder came from: the host script
  and `k1-media.py` of ADR-0511 and ADR-0512 (`K1_TV_LAN`, `python3-smbc`) reach a board with its
  first `kiosk.sh apply`.
- The kitchen PC has no UNOS and so no trigger: `sudo /srv/k1-tv/unos/deploy/kiosk.sh update` moves
  its checkout there, a `git clone` of the repository by root, to the newest release and applies it,
  from `Dockerfile.x86` (until that checkout exists, it builds in `/srv/k1-tv/build`, a copy of this
  folder). It keeps its data in `/srv/k1-tv/data` and has the boards' host script and unit, with the
  files of `pc/` instead of `k1-tv-power.rules`. Those are installed by hand: `kiosk.sh` names the
  ones that differ, its own `local.conf` always among them.
- No script of `scripts/dev/` builds, installs or starts the kiosk. Building its images, running
  its container and installing its host pieces on a board are the owner's actions (ADR-0211),
  and so is running a test tool there.
- The host pieces are a host-level change: a change to them is done only after a reboot check
  on each board and on the PC (ADR-0018). A change to an image is checked on the board's display, which no test
  here sees.

## Rules

- The three recipes build from the same files: a kiosk file goes into every final stage, and so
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

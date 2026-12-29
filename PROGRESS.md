# Progress journal

Where the work stands, what runs on the dev device, and a dated log, newest first (ADR-0204). At
the start of a session read it together with `git log --oneline -10`; update it after each
significant step. Features and their state live in `feature-list.json`, decisions in `docs/adr/`.

## Now

- On 2026-12-28 (Log): v0.1.6 is released from `main` 271003a6, the first release with the kiosk's images. The VM
  `unos-host` runs it. The boards are powered off: `update.sh`, or System > Updates, brings them v0.1.6.
- On 2026-12-29 (Log): FastAPI is at 0.168.4 on `main`, after v0.1.6, with ADR-0539: its hang at the shutdown was a
  loop of UNOS that lost its stop, fixed in v0.1.6 (ADR-0538).
- On 2026-12-28 (Log): the web UI's image builds Caddy itself with the current Go and modules,
  `ci.container-image-scanning` with ADR-0537, for the fix of CVE-2026-97044 among others. Hosts get it
  with v0.1.6. Traefik's catalog pin follows its tag again.
- On 2026-12-26 (Log): a YouTube video in the kiosk starts by itself on a slow network too,
  `device.kiosk-youtube-late-start` with ADR-0536: about half of its starts on the kitchen PC had no sound for up to a
  minute. The rest of that wait is the network's: a new TCP connection took 2 to 5.5 s there. The PC runs it, the
  boards and the Raspberry Pi get it with their next kiosk image.
- On 2026-12-26 (Log): a film in the kiosk outlives a network share that stops answering, `device.kiosk-share-gap` with
  ADR-0535: it waits for up to 5 minutes and goes on where it stood. Checked on the kitchen PC's TV; the PC runs
  it, the boards and the Raspberry Pi get it with their next kiosk image.
- On 2026-12-26 (Log): a film in the kiosk goes on by itself, and at once, after a jump, `device.kiosk-jump-hang` with
  ADR-0534. The kitchen PC runs it, the boards and the Raspberry Pi get it with their next kiosk image.
- On 2026-12-26 (Log): the kitchen PC runs the kiosk of main e6870b7c. It moved to the names of ADR-0526 that day,
  with a reboot check.
- On 2026-12-26 (Log): YouTube on the Raspberry Pi 400 no longer goes black for good in the middle of a video,
  `device.kiosk-pi400-black` with ADR-0533: a frame that comes during a page flip waits in Cog's GLES renderer.
  The Pi runs it as a layer on its `k1/cog` image; the W3 and the N3160 get it with their next image.
- On 2026-12-26 (Log): films with many tracks play in the kiosk and are not buffered on the disk,
  `device.kiosk-mkv-subtitles` with ADR-0531, and the remote's volume goes up to 150 %, `device.kiosk-louder`
  with ADR-0532.
- On 2026-12-26 (Log): a YouTube video left on pause plays and closes after the kitchen PC slept,
  `device.kiosk-sleep-hang` with ADR-0530: a pause stops the sound card's stream. The boards get it with their
  next kiosk image.
- On 2026-12-20 (Log): the temperature API lists no ACPI zone that its firmware leaves at 0 °C and no
  threshold above 200 °C, `system.temperature-stub-values` with ADR-0529, found by the thermal test of the
  owner's Qotom Q20321G9 (Atom C3558R). The web UI's list of every sensor is open: `system.temperatures-page`.
  The same test found the SoC cool with its heatsink and fan, and the NVMe drive 5 °C short of its warning;
  with a heatsink of its own (2026-12-21) the drive stays 28 °C below it.
- On 2026-12-20 (Log): the HDMI kiosk ships with UNOS, `deploy.kiosk-ship` with ADR-0527: install.sh
  installs it, a release publishes its images but the K1's, its data is in `/var/lib/unos/kiosk`. v0.1.6
  published the images; an update of a PC that pulls its image is still to be checked.
- On 2026-12-20 (Log): the HDMI kiosk is named `unos-kiosk`, `device.kiosk-rename` with ADR-0526. The
  N3160 and, since 2026-12-26, the kitchen PC run it; the W3, the F3 and the Pi 400 still run `k1-tv` until they
  are moved by hand.
- On 2026-12-20 (Log): the HDMI kiosk shows and plays on a PC with an Intel GPU before Skylake,
  `device.kiosk-old-intel` with ADR-0525, checked on the owner's spare Celeron N3160 board.
- On 2026-12-19 (Log): `install.sh` installs the driver of a Coral Edge TPU on PCIe where it finds one
  without a driver, `deploy.coral-pcie-driver` with ADR-0524, checked on the owner's GA-N3160TN with a
  second run and a reboot. Secure Boot on is checked by the tests only.
- On 2026-12-19 (Log): the Raspberry Pi's kiosk no longer loses its sound when the TV comes on,
  `device.kiosk-pi400-hotplug` with ADR-0523: vc4 keeps the display's port connected until a boot.
- On 2026-12-19 (Log): YouTube on the Raspberry Pi 400 plays a video resumed where another device left
  it, `device.kiosk-pi400-resume` with ADR-0522: a seek lands on a keyframe, in the Pi's image only.
- On 2026-12-18 (Log): the HDMI kiosk runs on the owner's Raspberry Pi 400 too, `device.kiosk-pi400`
  with ADR-0521, from `tv/Dockerfile.bcm2711`. Installed and checked on the Pi by hand, reboots
  included; its display gives no EDID, so the Pi loads a 1080p one at boot. The shared host pieces'
  checks on the boards and the PC wait for the release (Open owner actions, 22).
- On 2026-12-13 (Log): an update of UNOS brings the HDMI kiosk with it, `deploy.kiosk-updates` with
  ADR-0520: built and tested here, on no host yet. It starts working with the release after the first
  one that has it (Open owner actions, 22).
- On 2026-12-13 (Log): the kiosk's loudness jumps and black screens in YouTube,
  `device.kiosk-youtube-faults` with ADR-0518, and the kitchen PC's missed reboots, ADR-0519. All of it is
  installed on the PC; both boards have the loudness jumps until their images are built again (step 22).
- On 2026-12-12 (Log): v0.1.5 is released from `main` ec3294ec. Both boards were powered off on
  2026-12-04 and still hold v0.1.4: `update.sh`, or System > Updates, brings them v0.1.5.
- On 2026-12-12 (Log): the kitchen PC's freezes, `device.kiosk-pc-freezes` with ADR-0516: the
  suspects are off, and the board's watchdog is to reset a frozen PC. It is installed there; two weeks
  without a freeze are still to be seen.
- On 2026-12-04 (Log): the kiosk's video menu lists the LAN's SMB shares that open as guest,
  `device.kiosk-shares` with ADR-0512, found by unicast mDNS and by a scan of port 445, and the
  kitchen PC's kiosk came into `tv/`, `device.kiosk-pc` with ADR-0513, through the branch
  `device.kiosk-shares`. The shares were checked on the PC's display with the image of 2026-12-03,
  which searched by mDNS only; the scan has run only from the workstation. The UNOS boards serve
  no guest share, so none is listed yet (Open owner actions, 22).
- On 2026-12-03 (Log): the HDMI kiosk of both boards, `device.hdmi-kiosk`, came into the
  repository as `tv/` with ADR-0510 and ADR-0511, at the owner's word, through the branch
  `tv.hdmi-kiosk`. Both boards run it as the handoff had it, built by hand; `tv/` hides more of the
  pools from it (ADR-0511), which reaches a board when the owner installs the host script and
  rebuilds the image. Then a reboot check on each board (Next, 3) and a look at the current
  `yt-keys.js` on the BPI-F3's display.
- `main` holds the first and second feature batches (#32 to #51) and the Wake-on-LAN statement
  (#42, ADR-0247). The second batch: the trash, notification channels with TLS for SMTP, the logs
  of the host, the Images view, the scheduler's command output and the host's time zone, smb.conf
  re-applied when a pool goes, sign-in with a full system disk and API token fixes, and tests that
  prove the first-run setup, two-factor sign-in, the disk list, mounts, forget and scrub.
- Done in the night of 2026-11-08 (#32 to #73): three feature batches, the fix of unmounting, NFS
  exports, the command timeouts and the whole web UI in Russian (Language on the Account page).
  That morning: the dev device's inbound IPv6 filter (#75, ADR-0301), the web UI on a phone
  (#76, ADR-0302), and the device's NFS server with the device check of `shares.nfs-exports`
  (ADR-0303). That evening: the scenario checks of the dev device (#79, ADR-0304), the base
  images pinned by digest (#80, ADR-0305) and the database's write-ahead log (ADR-0306); on
  2026-11-09 the web UI that waits for the API also at boot (ADR-0307), and the write-ahead
  log's device check, after which a sign-in writes at most 0.1 MiB (ADR-0308), the steps of
  two SMB entries that the scenario check leaves out, checked by hand before and after a
  reboot, and the scenario check `smbconf` that runs those checks since (ADR-0309); that evening
  the scrub's start through one helper (ADR-0311) and the device checks that pass it and
  `shares.samba-runtime-writes` before and after a reboot; later that night the WebSocket's
  re-check that runs to its end (ADR-0312), the scrub's status from its start (ADR-0313), the
  scenario check `scrub` (ADR-0314), passwords checked as given (ADR-0315) and three cleanups of
  legacy code, and `storage.scrub` passing again on the scenario check scrub before and after a
  reboot.
- On 2026-11-11 (Log): Telegram alerts through the host's network (ADR-0336), off-device copies
  with restic (ADR-0337), the access log of refused and failed requests only (ADR-0338), and the
  scenario checks `shares` (ADR-0340; ADR-0339 supersedes ADR-0098) and `restore` (ADR-0341), so
  that `scenario.sh all` runs 10 areas, 147 steps. `main` is d6e98c0; the dev device runs 96db310,
  whose runtime differs from it only in a docstring (Dev device).
- In the night of 2026-11-11 to 12 (Log): a batch of six MVP fixes, ADR-0342 to ADR-0349: Samba
  refuses password changes over SAMR, a user's own sign-out, password and 2FA changes are audited,
  an unmount without Docker is refused, backups hold no fstab and a gzip `.enc` upload is refused,
  the dashboard shows the CPU's temperature, a stalled upload is cut off after 120 seconds, and the
  file manager refuses bind mounts before a move. `main` is 405d318 and runs on the dev device;
  `scenario.sh all` runs 148 steps.
- On 2026-11-12 in the morning (Log): a second batch, ADR-0350 to ADR-0355: the audit log
  records storage, snapshots, containers and apps, backups, power, scheduled tasks and the
  host's settings; the rest of `storage.edge-cases`; recorded SMB uids for restores; leftovers
  of interrupted uploads found and removed on request; and the backup API without its unused
  options. `main` is 641f2a5 and runs on the dev device.
- On 2026-11-12 in the afternoon (Log): a third batch, ADR-0356 to ADR-0359: the NUT password
  write-only and upsc on the host, the certificates' honest status, restored copies listed and
  deleted on the Snapshots page, and the audit log's action filter. `main` is b01cf92 and its
  tree runs on the dev device.
- Later that afternoon (Log): a fourth batch, ADR-0360 to ADR-0362: the Storage page lists disks
  attached while it is open, open dialogs form a stack, and every replaced smb.conf is kept in a
  dated copy. `main` is a9adcb1 and its tree runs on the dev device.
- That evening (Log): a fifth batch, ADR-0363 to ADR-0368: Repair permissions as a background
  job, a restore in one streaming pass, no page polling the API, and renaming a user with its SMB
  account. `main` is 7827340 and its tree runs on the dev device.
- On 2026-11-13 (Log), merged by the owner on 2026-11-15 as #81 (e80e2d5): UNOS for the Banana Pi
  BPI-F3 (SpacemiT K1, riscv64), ADR-0370, ADR-0372 and ADR-0373. The owner's BPI-F3
  runs the release v0.1.4 since 2026-11-28 (ADR-0508), and since 2026-12-02 also the shutdown hook
  of ADR-0514, written by `configure_spacemit_k1` of the branch `storage.nvme-power-cycle-on-k1`
  (SD MiB 0.129, then 0.082 for the reviewed hook; its `/opt/unos` stays the release's), so each
  reboot through systemd powers it off and on (Log): its checkout made a clean git checkout of
  8038359d (SD MiB 41.656), then `deploy/update.sh v0.1.4` pulled its riscv64 images and built
  nothing (7.223); check: OK, also after a reboot. Before it `main` 8038359d (the dashboard's scroll
  bar room, ADR-0506) since 2026-11-25 (SD MiB 3.746 in all; check: OK); b7effb45 (3.945), 53d5dd65 (3.426) and 568bd9c5 (3.883) before it that day.
  Before them the tree of `mvp.batch-24`
  8df52c5d (v0.1.2's tree with the way back from the standby) since 2026-11-24 (SD MiB 3.898 in all;
  check: OK). Before that a234cfce (SD MiB 7.250 in all). Before
  that `main` 29ccd7e2 (`mvp.batch-23` with the fix of Remove's wipe) since 2026-11-24 (SD MiB, its
  eMMC: 2.180 in all; check: OK), the standby removed and set up again, its NVMe once lost at a warm
  reboot and back at the next (Log). Before it `main` 20e6754f (`mvp.batch-22` with
  `system.sd-standby-bpi-f3`, ADR-0489) since 2026-11-24,
  deployed with `scripts/dev/deploy.sh all` at the owner's standing permission (SD MiB, its eMMC: sync
  1.617, build-supervisor 0.219, build-webui 0.145, up 0.398, check 0.000; check: OK), with the SD
  standby set up on its card SC64G, every condition met, every boot through its chooser (Log);
  `scenario.sh all` passed there after it. Before it the branch `system.sd-standby-bpi-f3` the same
  day (SD MiB: 0.855, 0.230, 0.219; check: OK).
  Before it `main` 0b7ba73e since the evening of 2026-11-22, deployed at the owner's word ("yes,
  deploy"; SD MiB, its eMMC: sync 2.555, build-supervisor 0.457, build-webui 0.148, up 0.336, check
  0.000; check: OK). Before it f8a8ed58 of `mvp.batch-21` the same day (sync 6.023,
  build-supervisor 0.230, build-webui 0.148, up 0.328, check 0.016; check: OK), and 202403f9 of `mvp.batch-20` the same day, deployed at the owner's word
  ("merge everything and deploy it to the devices", in translation; SD MiB, its eMMC: sync
  6.023, build-supervisor 0.238, build-webui 0.156, up 0.344, check 0.000; check: OK; both
  images built that day). Before it 0c7b84b9 of `mvp.batch-19` since 2026-11-21, deployed at the
  owner's word ("yes, all"), after the pull of the pinned `caddy:2-alpine@sha256:003a9780…` (0.773; SD MiB, its eMMC:
  sync 10.531, build-supervisor 0.445, build-webui 0.148, up 0.359, check 0.000; check: OK); its
  unos.db was brought to the baseline 0001 with no warning. Before it a64f891e of `mvp.batch-18`
  (sync 5.309, build-supervisor 0.246, build-webui 0.156, up 0.344, check 0.000), and the same
  day 8297e142, deployed at the owner's request
  with `UNOS_DEV_HOST` set to its address, an empty `UNOS_DEV_SYSTEM_DISK` and its own
  `UNOS_DEV_STATE_DIR=tmp/dev-f3`, after the owner allowed the pull of the pinned
  `caddy:2-alpine` base (MiB written to its eMMC: sync 18.793, build-supervisor 2.051, pull
  0.762, build-webui 0.149, up 0.344, check 0.000). Both containers healthy; The first check.sh
  showed only the missing inbound IPv6 filter, and its install refused: the board had no `nft`.
  At the owner's word ("install it yourself") nftables 1.1.3 was installed there
  (50.523 MiB; `nftables.service` stays disabled) and `ipv6-filter.sh install` loaded the filter
  (0.117 MiB); check.sh: OK (0.016). Its pool is now one M.2 NVMe drive (Log, 2026-11-20).
  Before the merge it ran UNOS from the branch, with the pool `data` (btrfs RAID1 on two SATA SSDs),
  Docker's data root on the pool, and Home Assistant and Frigate beside UNOS, their data in
  `apps/` of the pool, and the supervisor at 3.5% of a core with no dashboard open (ADR-0374,
  ADR-0375). Its administrator account of UNOS, a dev.env for it and the scenario checks before
  and after a reboot wait until it is on again.
- On 2026-11-15 (Log): notes, a ledger entry (`deploy.arm64-bpi-w3`) and guard tests for the dev
  device's board, the Banana Pi BPI-W3 (ArmSoM W3, Rockchip RK3588), which needs no code of its
  own (ADR-0376, proposed); `scenario.sh all` passed on the device before and after a reboot,
  and the checks by hand of the entry's notes before and after a second one. Merged as main
  dfe81f5; the device runs e80e2d5, whose code is the same. Open: a fresh
  `install.sh` on a second microSD card and an NVMe pool (Open owner actions, 6 and 7). That
  afternoon the device's Armbian was upgraded to 26.11.0-trunk (kernel 6.1.172), and hdparm,
  nvme-cli and acl installed (Log).
- On 2026-11-16 (Log): a sixth batch on the branch `mvp.batch-6`, merged into `main` as ce5f86c,
  four entries with ADR-0377 to ADR-0380: Jellyfin with the RK3588's video hardware
  (`apps.rk3588-hardware-acceleration`), idle timeouts of data disks (`storage.disk-spindown`),
  a pool's balance (`storage.pool-balance`) and per-share encryption, Time Machine and Previous
  Versions (`shares.per-share-protocol-options`). Checked on the dev device across four reboots,
  with fixes from what the device showed; the device ran cc9482e, whose runtime differs from the
  branch's head only in a comment of `deploy/uninstall.sh`, until the deploy of the next bullet's
  branch at 21:38 UTC. Passing now: `storage.disk-spindown`,
  on two judgements the owner may overrule (Open owner actions, 10). Open, each waiting on the
  owner (Open owner actions, 8, 9 and 11): `storage.pool-balance` step 1 on the Storage page in a
  browser; `shares.per-share-protocol-options` with a Mac (a Time Machine backup) and a Windows
  computer (Previous Versions); `apps.rk3588-hardware-acceleration` step 1's load on the RKMPP
  cores and its look in a browser, with Jellyfin installed again, and step 2, Immich's NPU, whose
  open parts the next bullet names.
- That evening (Log): `apps.compose-stacks` (ADR-0381, ADR-0382), merged into `main` by #86 with
  the record of its device check: an app of several containers, Immich's server, database, Redis and
  machine learning, its images pinned by tag and digest and its database's password generated on
  its pool, and Immich's machine learning on the RK3588's NPU (step 2 of
  `apps.rk3588-hardware-acceleration`). The branch merged with main ce5f86c (41ad495) runs on the
  dev device, Immich installed. Its device check passed: before a reboot the install (3661.938 MiB
  on the SD card with the images' pull), the containers, mounts, password file and network, stop,
  start and restart in order, an uninstall that keeps the data and a reinstall that uses the same
  database, 0.547 MiB in 30 idle minutes, the six models of Immich's machine learning on the NPU
  and RKMPP in Immich's server; after a reboot from the API the containers with those checks, the
  models on the NPU again, then the pool's disk awake while Immich runs (ADR-0381's cost), and at
  23:55 GET /apps/installed with one Immich and its three companions running. `apps.compose-stacks`
  passes. The owner registered Immich's administrator and chose RKMPP in Immich by 2026-11-17;
  open: photos and Immich's jobs (Open owner actions, 13) and a look at the App Store's hint (14),
  for `apps.rk3588-hardware-acceleration` step 2, which stays false with step 1's open parts (11).
- On 2026-11-17 (Log): Immich searches with the CLIP model nllb-clip-base-siglip__v1, which
  understands Russian, and the seventh batch on the branch `mvp.batch-7`, merged into `main` with
  its record: an install as a background job whose progress the App Store shows
  (`apps.install-progress`, ADR-0384), groups of users with share access (`shares.group-access`,
  ADR-0385), two-factor authentication required after a grace period
  (`auth.mandatory-two-factor`, ADR-0386), each volume's use against its quota with alerts and a
  history (`storage.volume-quota-usage`, ADR-0387), and backend tests in parallel workers with a
  commit that reuses a green run (`testing.per-test-temp-paths`, `ci.pre-commit-reuses-green-run`,
  ADR-0383): `make check` takes about 2 minutes instead of 12. Checked on the dev device across a
  reboot; the check found that deleted volumes kept their quota groups, which the monitor now
  destroys, checked again across a second reboot. All pass but `apps.install-progress`, whose
  install with Immich's pulls and App Store card wait for the owner (Open owner actions, 15).
- On 2026-11-17 that evening (Log): the eighth batch on the branch `mvp.batch-8`, merged into `main`
  with its record: a command palette on Ctrl+K (`webui.command-palette`, ADR-0393), several
  containers or shares at once (`webui.bulk-actions`, ADR-0389), memory and CPU limits per
  container of an app (`apps.container-resource-limits`, ADR-0390), SMB bound to chosen
  interfaces (`shares.smb-bind-interfaces`, ADR-0391), API tokens limited to reading or to areas
  (`auth.api-token-scopes`, ADR-0392), and the dashboard's host network and disk I/O
  (`system.dashboard`, ADR-0388). All pass, with `auth.api-token-last-used-throttle`'s device step.
- In the night of 2026-11-17 to 18 (Log): the ninth batch on the branch `mvp.batch-9`, merged
  into `main` with its record: the web UI's session in an HttpOnly cookie that counts only from
  its own origin and with the tab's session key (`auth.token-storage`, ADR-0397, superseding
  ADR-0009), copies and moves into share folders with the modes of Repair permissions
  (`files.group-writable-copies-and-moves-in-shares`, ADR-0396), a dashboard that each user
  arranges (`webui.dashboard-layout`, ADR-0395), and the container stats endpoints removed
  (`system.no-container-stats-endpoints`). All four pass.
- On the morning of 2026-11-18 (Log): the tenth batch on the branch `mvp.batch-10`, merged into
  `main` with its record: the supervisor's log as one JSON object per line, silent while it idles
  (`architecture.structured-logging`, ADR-0398), an hour of the host's resource history in RAM
  with the host's processes for administrators only (`system.resource-monitor`, ADR-0399), a check
  that fails for raw controls and colours in the web UI's pages (`webui.design-system-lint`,
  ADR-0400), and every time of the API with its offset (`architecture.times-with-time-zones`,
  ADR-0401, superseding ADR-0237 and ADR-0300). All four pass.
- On 2026-11-18 (Log): the eleventh batch on the branch `mvp.batch-11`, merged into `main` with
  its record: audit entries for the administrator's actions that ADR-0359 had left open, the
  firewall, the login history's clear, pools, images, power and UPS settings, notification
  channels and the off-device settings among them (`security.audit-admin-actions`, ADR-0402,
  superseding ADR-0359), an App Store that offers only the apps whose images publish the host's
  platform, riscv64 included (`apps.catalog-platforms`, ADR-0403), a stored certificate that Caddy
  serves, with its local CA as the fallback (`security.custom-certificates`, ADR-0404, superseding
  ADR-0357), and a dark, light or system theme for each user (`webui.light-theme`, ADR-0405). All
  four pass; the catalog's check on the BPI-F3 is the owner's.
- On 2026-11-18 (Log): the twelfth batch on the branch `mvp.batch-12`, merged into `main` with
  its record: a supervisor tmpfs of 192 MiB on every board and a backup's database of at most
  48 MiB (`deploy.tmpfs-for-small-boards`, ADR-0406), power settings that shut the host down at a
  set time or when idle and arm the RTC to wake it (`system.scheduled-power`, ADR-0407), an
  update in place of an installed app with a rollback to its earlier image
  (`apps.update-in-place`, ADR-0408), and security keys (WebAuthn) as a second factor
  (`auth.security-keys`, ADR-0409, superseding ADR-0239). Three pass; the update in place waits
  for pinned catalog images. A real scheduled shutdown and wake and a hardware key in a browser
  are the owner's.
- On 2026-11-18 (Log): the thirteenth batch on the branch `mvp.batch-13`, merged into `main` with
  its record: every catalog image pinned by a version tag and digest, with a weekly audit of moved
  tags and Readarr removed (`apps.pinned-catalog-images`, ADR-0410), a disk added to a pool or
  removed from it in a host unit after typed confirmations and checks of the profile and the space
  (`storage.pool-add-and-remove-disks`, ADR-0411), check.sh's load check that fails for a UNOS
  container it could not measure (`system.idle-load-budget`, ADR-0412), and an install.sh without
  mdadm and five other unused packages (`deploy.no-unused-mdadm`, ADR-0413). The pinned images
  pass; the others wait for a spare disk, the owner's BPI-F3 and a fresh install, and
  transmission's real update for a pull that completes on the device's network.
- On 2026-11-18 to 19 (Log): the fourteenth batch on the branch `mvp.batch-14`, merged into `main`
  with its record: SMART of a disk attached after the supervisor started, through a node the
  supervisor makes in its own /dev (`storage.hot-plugged-disks-smart`, ADR-0414), BookStack,
  Paperless-ngx and Linkwarden with their database or broker as companions
  (`apps.catalog-companions`, ADR-0415), the code paths of floating images removed
  (`apps.no-floating-image-paths`, after ADR-0410), and the system, security, logs and NFS
  routers on the host only through host.py with the firewall as the host's ufw, turned on only
  with a revert armed (`architecture.host-command-layer`, `security.host-firewall`, ADR-0416).
  The host-command layer and the firewall pass; the others wait for a USB disk, the owner's
  install of the three apps and a pull of transmission that completes.
- On 2026-11-19 (Log): the fifteenth batch on the branch `mvp.batch-15`, merged into `main` with
  its record: the API documentation of every route, field, example and error status, with a test
  that derives the errors from the code (`architecture.openapi-descriptions`, ADR-0417), iSCSI
  targets of volumes with mandatory CHAP (`shares.iscsi-targets`, ADR-0418), every data path from
  `UNOS_DATA_DIR` (`architecture.configurable-data-dir`, ADR-0419), and remote access through
  WireGuard with local names for apps (`system.remote-access`, ADR-0420). The documentation and
  the data directory pass; iSCSI waits for a kernel with LIO's file backstore, remote access for
  the owner's router and a client outside the LAN. The checks that waited for the owner and
  need no hardware of theirs ran too, at the owner's word ("everything you can do without me, do
  it yourself"): `apps.manage-installed`, `storage.edge-cases`, `shares.rollback-era-safeguards`,
  `shares.nfs-exports-parser` and `apps.docker-calls-off-event-loop` pass; Paperless-ngx and
  Linkwarden installed and ran, BookStack's pull and transmission's update failed at lscr.io.
- On 2026-11-19 to 20 (Log): the seventeenth batch on the branch `mvp.batch-17`, merged into
  `main` with its record: ruff's rules that find bugs (`ci.wider-ruff-rules`, ADR-0425), the
  catalog's LinuxServer images pulled from ghcr.io instead of lscr.io
  (`apps.linuxserver-images-from-ghcr`, ADR-0426), the web UI on Svelte 5 in runes mode and
  composed of area components (`webui.svelte-5`, ADR-0427), the web UI redesigned at the owner's
  word (`webui.redesign`, ADR-0428), and TRIM for every pool, NVMe drives of a K1 included
  (`storage.nvme-trim-on-k1`, ADR-0429). The ghcr.io images, the update in place and the floating
  paths pass. The owner's BPI-F3 moved to its eMMC and one M.2 NVMe drive (Log).
- On 2026-11-22 (Log): the twenty-first batch on the branch `mvp.batch-21`, from `mvp.batch-20`
  (275016dd), at the owner's word ("do as much as possible without me"), not deployed: release
  images for riscv64 (ADR-0458), Install Update, Rollback and the automatic install audited
  (ADR-0457), every number and date in the language's format (ADR-0459), the web UI's fields by
  the design in Safari with a WebKit check (ADR-0460, after the owner's screenshot), the Trash
  page's stale list after Empty trash, and fixes found on the way: the web UI image's lock file
  that Alpine's npm refused, and an updater job that a stop did not end. The compose stack's
  sign-in limit, the Trash fix, the formats and the Safari fields pass.
- On 2026-11-22 (Log): the twentieth batch on the branch `mvp.batch-20`, from `mvp.batch-19`
  (2a42a82b), pushed and deployed on the dev device and the BPI-F3 at the owner's word: what can
  be decided and done without the owner. Releases publish
  amd64 and arm64 images to GHCR and update.sh switches to a release on the host, also for the
  in-app updater (ADR-0455, which settles ADR-0443's two choices); the web UI on SvelteKit 3,
  Vite 8 and Tailwind CSS 4 (ADR-0456; TypeScript stays at 6); the Russian web UI walked page by
  page and corrected (ADR-0453); the keyboard upload test's cause (ADR-0454, passes after five full E2E runs), the compose stack's
  sign-in limit (ADR-0452) and a weekly bootstrap job (ADR-0451); one host without high
  availability (ADR-0450), and ADR-0193 accepted, so `shares.acl-aware-parent-check` passes.
- On 2026-11-21 (Log): the nineteenth batch on the branch `mvp.batch-19`, from `mvp.batch-18`
  (876968d6), deployed on the dev device and the BPI-F3 and pushed at the owner's word: what
  needs neither the device nor the owner. A compose
  test stack per worktree (ADR-0439) and the coverage floor of 91 percent (ADR-0442) pass; no
  plugins (ADR-0440) and no telemetry (ADR-0441); the in-app updater up to its release installer
  (ADR-0443, two choices of the owner's open); Alembic migrations (ADR-0444, passes after the
  deploy); gitleaks over the history (ADR-0445), trivy over both images (ADR-0446), mypy
  (ADR-0447), shellcheck (ADR-0448) and ESLint with Prettier (ADR-0449), which pass once CI runs.
- On 2026-11-19 (Log): the sixteenth batch on the branch `mvp.batch-16`, merged into `main` with
  its record: off-device copies to a restic REST server and over SFTP through the host's ssh
  (`backup.off-device-copies-over-sftp`, ADR-0422), the workflows' actions pinned by commit and the
  audit's tools by hash, with wheels only outside the images (`ci.actions-pinned-by-sha`,
  `ci.pinned-check-tools`, ADR-0423), and bonds, VLANs and bridges with a revert of the uplink
  (`system.network-bonding-and-vlans`, ADR-0424). The off-device copy passes; the bond waits for a
  second network card, the pins for Dependabot and the owner's `make audit`. The triage labels
  exist and the merged branches are gone, on GitHub and in the local worktrees.
- On the device the NFS server runs (nfs-server, rpcbind.socket and rpcbind, enabled since
  2026-11-08, ADR-0303) and exports nothing for now; over IPv6 only LAN sources reach it
  (ADR-0301). avahi-daemon and wsdd2 run (network discovery), and nmbd is disabled since
  2026-11-09 (ADR-0275), which `scripts/dev/check.sh` checks.
- The CI workflow runs on GitHub again since 2026-11-22 (ADR-0462) on every push and pull request,
  besides `make check`; `scripts/dev/linux-tests.sh` still runs the Linux-only tests on the
  device. The weekly Audit workflow stays on. v0.1.0 is tagged and released (Log).
- The local venvs still hold the pip versions from before #25; `make setup` updates them (the
  network). The device has not had them yet either: the next supervisor deploy rebuilds the pip
  layer.
- The main checkout's working tree is at #22 (9a28743), far behind `main`: its `scripts/dev/` are
  old (its check.sh, for one, wants nmbd), so device work runs from a worktree of `origin/main`.
- The main checkout is set up: `supervisor/.venv`, `.venv-lint` and `webui/node_modules` were
  copied from environments verified against the pins (with `setup.sh`'s stamps), and the git
  hooks are on. Playwright 1.65.1's browsers, Chromium build 1255 and WebKit build 2388, are in
  this workstation's default cache since 2026-11-22 (ADR-0461), so `make e2e-local` needs no
  `E2E_CHROMIUM_PATH`; a checkout's `webui/node_modules` must hold that version (`make setup`).
- Feature work happens in worktrees (ADR-0210) from `origin/main`:
  `git worktree add --no-track -b <id> ../unos-<id> origin/main`. A worktree without
  `AGENTS.md` or `.claude/settings.json` is a stop.
- Next, in this order:
  1. `deploy.digest-pinned-base-images` (#80, ADR-0305) is deployed and its supervisor builds
     reused the cached base; the entry passes once a build shows that after the tag's arm64 image
     has moved upstream, and Dependabot has proposed a digest.
  2. The host-level entries still open (the feature-pass skill's table): after the re-check of
     2026-11-08 after a reboot (Log), 12 more passed, `deploy.health-checks-and-start-order`
     after the reboot of 2026-11-09 (ADR-0307; Log), and `shares.smb-conf-and-status` and
     `shares.edit-and-delete` with the steps checked by hand before and after the reboot of
     12:22 UTC that day (Log), and `files.group-writable-entries-in-shares` on the scenario
     checks around that reboot (Log), and `shares.samba-runtime-writes` and
     `storage.scrub-needs-mounted-pool` on the checks around the reboot of 18:41 UTC, and
     `storage.scrub` again on the scenario check scrub around the reboot of 21:12 UTC (Log), and
     on 2026-11-11 `system.telegram-from-the-device`, `backup.restore` and
     `backup.off-device-copies`, and that evening `deploy.container-logs-off-the-system-disk`,
     `shares.read-only-guest-share`, `shares.self-activation`,
     `shares.restore-keeps-smb-with-proof` and `backup.no-old-backup-import` on the checks around
     the reboot of 19:26 UTC, and `storage.commands-time-out-cleanly`, `system.temperatures`,
     `files.delete-to-trash` and `backup.edge-cases` on the checks around the reboot of 23:22 UTC,
     and on 2026-11-12 `files.upload-edge-cases` and `backup.drop-unused-include-options` on the
     checks around the reboot of 04:35 UTC, `storage.restore-copies-deletable` on the checks
     around the reboot of 13:11 UTC, `shares.keep-every-replaced-copy` on those around the
     reboot of 14:45 UTC, and `shares.repair-in-background`, `backup.streaming-restore`,
     `webui.no-http-polling` and `auth.user-rename` on those around the reboot of 19:37 UTC,
     and on 2026-11-16 `storage.disk-spindown` on those around the reboots of 14:03 and 14:42
     UTC (Log); `shares.repair-permissions` waits for its ACL step before and after a reboot
     (setfacl is on the device since 2026-11-15, and the step passed once after a reboot) and `shares.acl-aware-parent-check` for the owner's word
     on ADR-0193; the others need a device check first or, as `storage.pool-health`, a step the
     re-check could not show.
  3. `device.hdmi-kiosk` (ADR-0510), the owner's: on each board, `tv/k1-tv-host.sh` installed as
     `/usr/local/sbin/k1-tv` and the image rebuilt from `tv/` (`tv/AGENTS.md`), so that it runs
     ADR-0511; `docker inspect k1-tv` shows the empty mounts over the pools' hidden folders, `apps`
     `lost+found` and restored copies, and `docker version` is 25 or later, which keeps the pools read-only below
     their own mounts; a reboot with a display connected, after which `k1-tv.service` shows the
     menu again and the remote's Power still turns only the screen off (ADR-0018); and the current
     `yt-keys.js` watched on the BPI-F3's display (YouTube above 1080p30 where the display has
     it). Then the entry passes.

## Dev device

State on 2026-11-23. A Banana Pi BPI-W3 (ArmSoM W3, Rockchip RK3588, 8 GB), running
Armbian's community image for `armsom-w3`, upgraded on 2026-11-15 from 26.2.0-trunk.151 to
26.11.0-trunk.133 (Debian 13, kernel 6.1.172-vendor-rk35xx), from its eMMC since 2026-11-23;
its address and logins are in `dev.env` (ADR-0212). This journal called it a UGREEN board, after
the UGREEN firmware on its eMMC, until the owner set that right on 2026-11-15 (ADR-0376).

- Flash (ADR-0470, ADR-0486): the system runs from the soldered eMMC `mmcblk0`
  (Samsung, 29.1 GB): one GPT partition `mmcblk0p1` from sector 32768 (ext4, label `armbi_emmc`)
  and U-Boot of Armbian's package `linux-u-boot-vendor-armsom-w3` (fwver uboot-rmbian 11/12/2026)
  at sectors 64 and 16384. UGREEN's
  partitions are wiped from it. The SD card `mmcblk1` (SD32G, 31.9 GB) holds the SD standby since
  2026-11-23 (ADR-0471, ADR-0488): a GPT (the W3's U-Boot reads no partition of an MBR card), its
  own loader, the FAT `UNOS-BOOT` with the chooser and the btrfs `UNOS-STANDBY` with the
  generations; every boot passes its chooser, which U-Boot runs before the eMMC's script. Change
  it only through `/api/v1/system/standby`. No SPI flash. `UNOS_DEV_SYSTEM_DISK` is
  `mmcblk0` in `dev.env`, so the `SD writes` lines count the eMMC: 12.0 MiB since the boot from it
  on 2026-11-23.
- Docker (ADR-0486): its data root and containerd's root are the subvolumes `.docker` and
  `.containerd` of the pool `data` on the hard disk `/dev/sda` since 2026-11-23 (`daemon.json`,
  containerd's `config.toml` `root`, the drop-ins `data-root-on-pool.conf` and
  `root-on-pool.conf`); the eMMC's root uses 3.1 GiB of 29.
- SSH by key only, root by the workstation's key `~/.ssh/unos_dev_ed25519`; root's and the UNOS
  administrator's passwords were rotated and live only in `dev.env` (ADR-0226).
- Runs the release v0.1.4 since 2026-11-28 (ADR-0508): its checkout made a clean git checkout of
  8038359d (SD MiB 44.121), then `deploy/update.sh v0.1.4` pulled its images (6.730); check: OK,
  also after a reboot. System > Updates installs releases there. Since that evening the `unos` unit
  of `install.sh` starts and stops UNOS, as on the F3 (ADR-0509, SD MiB 0.461; check: OK after a
  reboot). Before it `main` 8038359d (the
  dashboard's scroll bar room, ADR-0506) since 2026-11-25, deployed with
  `scripts/dev/deploy.sh all` (SD MiB 3.637 in all; check: OK); b7effb45 (4.426), 53d5dd65 (by steps,
  3.313), 568bd9c5 (3.285) and 5372d86c (3.004) before it that day. Before them the tree of `mvp.batch-24` 8df52c5d (v0.1.2's
  tree with the way back from the standby) since 2026-11-24, deployed with `scripts/dev/deploy.sh all`
  (SD MiB 3.918 in all; check: OK). Before it the
  tree of a234cfce (SD MiB 7.496 in all; check: OK); before that
  `main` 29ccd7e2 (`mvp.batch-23` with the fix of Remove's wipe) since 2026-11-24, deployed with
  `scripts/dev/deploy.sh all` at the owner's standing permission (SD MiB, its eMMC: 2.004 in all; check:
  OK), with the SD standby removed and set up again (generation 1) and two reboots through its chooser (Log).
- By 2026-12-03 it also runs the HDMI kiosk (ADR-0510, Log), installed by hand outside
  `scripts/dev/`, so its SD MiB were not measured: the image `k1/cog:latest` (59ce1e91f235, from
  what is now `tv/Dockerfile.rk3588`) and the container `k1-tv` while a display is connected,
  started by the enabled `k1-tv.service` with `/usr/local/sbin/k1-tv`, and
  `/etc/udev/rules.d/72-k1-tv-power.rules`. Its build and data folders are
  `/mnt/pools/data/apps/k1-cog/{build,data}` on the pool, outside the release's checkout. It has
  had no reboot check (ADR-0018). The BPI-F3 runs the same kiosk from `tv/Dockerfile`. Both run
  the handoff's `/usr/local/sbin/k1-tv` and `k1-media.py`, not yet those of ADR-0511.
- Before it `main` 082b67e2 (`mvp.batch-22` with the fixes of `system.sd-standby-boot`, ADR-0488) since
  2026-11-24, deployed with `scripts/dev/deploy.sh all` at the owner's standing permission for the W3.
  SD MiB, its eMMC: sync 4.387, build-supervisor 0.500, build-webui 0.211, up 0.098, check 0.016;
  total 5.211. check: OK; GET /system/standby: every condition met, armed.
- Before it the fixes of `system.sd-standby-boot` (the working tree of 2026-11-24 of their branch, committed
  after the device check) since 2026-11-24 00:12 UTC, deployed with `scripts/dev/deploy.sh all` six times
  during the device check of `system.sd-standby-boot` at the owner's standing permission for the
  W3; the last: SD MiB sync 0.270, build-supervisor 0.406, build-webui 0.199, up 0.016, check 0.000;
  total 0.891 (the six: 1.090, 1.445, 3.359, 0.875, 0.840, 0.891). check: OK. The SD standby is set
  up, through the chooser, generation 12 current (Log, 2026-11-24). The commit differs from the
  deployed tree only in docstrings and comments of `supervisor/src/standby` and in docs.
- Runs `main` 0b7ba73e since the evening of 2026-11-22, deployed at the owner's word ("yes,
  deploy", in translation). SD MiB: sync 2.664, build-supervisor 1586.949 (pip's layer rebuilt for
  Dependabot's pins), build-webui 18.734, up 6.215, check 0.543; total 1615.250. check: OK.
- Before it, f8a8ed58 of the branch `mvp.batch-21` since 2026-11-22, deployed at the owner's word
  ("yes, deploy", in translation). SD MiB: sync 6.773, build-supervisor 15.371, build-webui 19.492, up
  6.168, check 0.301; total 48.105. check: OK, both containers healthy; no base image pulled.
- Before it, 202403f9 of the branch `mvp.batch-20` since 2026-11-22, deployed at the owner's word
  ("merge everything and deploy it to the devices", in translation) after `make check` and five
  full E2E runs. SD MiB: sync 6.758, build-supervisor 16.141, build-webui 19.461 (the web UI on
  SvelteKit 3, Vite 8 and Tailwind CSS 4), up 6.266, check 0.301; total 48.945. check: OK, both
  containers healthy; System > Updates answers why this host cannot install a release (a dev
  device deployed by scripts/dev/deploy.sh). No base image was pulled.
- Before it, 0c7b84b9 of the branch `mvp.batch-19` since 2026-11-21, deployed at the owner's word ("yes,
  all") after the owner's Open action 21, the pull of the pinned `caddy:2-alpine@sha256:003a9780…`
  (91.039 MiB on the SD card). SD MiB: sync 11.707, build-supervisor 471.352 (the pip layer and
  the new setuptools pin), build-webui 84.559 (the new Caddy base), up 6.500, check 0.133; total
  574.266. check: OK. The supervisor's log: "unos.db was brought from the revision none (no
  migrations yet) to 0001", and a WARNING that api_tokens, login_attempts, smb_state and users
  differ from the baseline and stay as they are: in a RAM copy, alembic_version holds 0001;
  `DEFAULT (CURRENT_TIMESTAMP)` where the baseline writes it without parentheses (create_all of
  January), users' 2FA columns of an old ALTER TABLE (`totp_secret TEXT`, `totp_enabled INTEGER
  DEFAULT 0`), and smb_state of ADR-0319's older layout. GET /api/v1/health 200, a sign-in and
  GET /api/v1/auth/users (2 users) work; after a restart of the supervisor (1.430 MiB) neither
  line again. The owner accepted the four tables as they are: `architecture.database-migrations`
  passes (Log).
- Before it, a64f891e of the branch `mvp.batch-18`: every page on the shared components and the
  design check without a baseline (ADR-0438), deployed on 2026-11-21 at the owner's request after
  `make check` and the full E2E (SD MiB sync 6.098, build-supervisor 4.766, build-webui 19.445,
  up 5.945, check 0.348; total 36.602). Both containers healthy, `post-up check: OK`, check: OK.
- Before it, 9daf179a of the branch `mvp.batch-18` (the eighteenth batch: loading without flicker,
  ADR-0430; every setting in one place, ADR-0431; the shared components, ADR-0432; area E2E per
  feature and the full suite once per batch, ADR-0433; the data, sharing, System and apps pages,
  ADR-0434 to ADR-0437), deployed on 2026-11-20 at the owner's request after `make check` and the
  batch's full E2E (1166 passed) on that commit (SD MiB sync 7.469, build-supervisor 15.824,
  build-webui 19.148, up 5.934, check 1.289; total 49.922). Both containers healthy,
  `post-up check: OK`.
- Before it, 69dfae5 of the branch `mvp.batch-18` (the eighteenth batch, in progress: loading without
  flicker, ADR-0430, and every setting in one place, ADR-0431), deployed on 2026-11-20 at about
  13:04 UTC at the owner's request before the batch's other UX changes (SD MiB sync 6.012,
  build-supervisor 14.750, build-webui 17.590, up 6.184, check 0.254; total 45.496). Both
  containers healthy, `post-up check: OK`; `GET /security/login-history?mine=true` answers.
- Before it, e00008b of the branch `mvp.batch-17` (the seventeenth batch, ADR-0425 to ADR-0429), merged
  into `main` with its record, whose commits on top of it change no runtime file. Its backend was
  deployed on 2026-11-19 in three steps (fc42813: sync 9.027, build-supervisor 18.461, up 3.293
  SD MiB; d907d94 with the web UI: sync 6.348, build-supervisor 15.016, build-webui 17.820, up
  3.461; e00008b: sync 2.523, build-supervisor 15.047, up 2.797), a reboot from the API at
  18:10:24 UTC. transmission runs the catalog's pin from ghcr.io, its `transmission.previous` on
  lscr.io's `latest`; BookStack's data folders stay on the pool after its uninstall.
- Before it, 988bf19 of the branch `mvp.batch-16` (the sixteenth batch, ADR-0422 to ADR-0424), merged
  into `main` with the record of its device check, whose commits on top of it change no runtime
  file. Deployed on 2026-11-19 (SD MiB sync 4.562, build-supervisor 15.062, build-webui 20.875, up
  5.719), a reboot from the API at 14:41:15 UTC (all containers healthy by about 14:43). No
  off-device copy is configured and no virtual interface of UNOS is there; `/etc/unos` is an empty
  folder that the check's kept interfaces left.
- Before it, 82346c1 of the branch `mvp.batch-15` (the fifteenth batch, ADR-0417 to ADR-0420, and its
  fixes), merged into `main` with the record of its device check, whose commits on top of it change
  no runtime file. 15cf31d was deployed on 2026-11-19 at 07:50 to 08:01 UTC (SD MiB sync 6.215,
  build-supervisor 17.715, build-webui 21.367, up 6.465), a reboot from the API at 08:21:50 UTC
  (all containers healthy by 08:23:04), and the iSCSI fix at 09:58 to 10:00 UTC (sync 0.527,
  build-supervisor 15.168, up 3.270). avahi-utils is installed since that check (53.121), and
  WireGuard's `/etc/wireguard/unos-wg.conf` and key are kept with remote access off; ufw stays
  installed and inactive, its files now holding 21 rules of UNOS (the iSCSI ones added by the
  check's Enable). Paperless-ngx's and Linkwarden's data folders stay on the pool after their
  uninstall; their images are removed. Transmission still runs its image of `latest`: its update
  failed a fourth time at the pull.
- Before it, 977b364 of the branch `mvp.batch-14` (the fourteenth batch, ADR-0414 to ADR-0416, and the
  fix of the firewall's FORWARD policies), merged into `main` with the record of its device check,
  whose commits on top of it change no runtime file. cbe437c was deployed on 2026-11-18 at 22:11
  to 22:13 UTC (SD MiB sync 4.234, build-supervisor 14.828, build-webui 20.387, up 5.898, check.sh
  0.254), a reboot from the API at 22:38 UTC (all containers healthy by 22:41), and the fix on
  2026-11-19 at 00:24 UTC (sync 0.457, build-supervisor 13.652, up 3.305). ufw 0.36.2-9 was
  installed then, inactive, with LOGLEVEL off. The device's users are `admin` and `test` (since
  2026-01-24).
- Before it, e5d531a of the branch `mvp.batch-13` (the thirteenth batch, ADR-0410 to ADR-0413),
  merged into `main` with the record of its device check, whose commits on top of it change no
  runtime file. Deployed on 2026-11-18 at 18:57 to 18:58 UTC (SD MiB sync 4.348, build-supervisor
  14.379, build-webui 20.816, up 5.883, check.sh 0.660). A reboot from the API at 19:12 UTC (all
  containers healthy by 19:14).
- Before it, 09e792a of the branch `mvp.batch-12` (the twelfth batch, ADR-0406 to ADR-0409), merged
  into `main` with the record of its device check, whose commits on top of it change no runtime
  file. Deployed on 2026-11-18 at 14:55 to 14:56 UTC (SD MiB sync 4.902, build-supervisor 15.219,
  build-webui 20.574, up 5.945, check.sh 0.844). A reboot from the API at 15:07 UTC (all
  containers healthy by 15:09). The supervisor's tmpfs is 192 MiB; the power settings are all
  off and the RTC holds no alarm.
- Before it, f281749 of the branch `mvp.batch-11` (the eleventh batch, ADR-0402 to ADR-0405), merged
  into `main` with the record of its device check, whose commits on top of it change no runtime
  file. Deployed on 2026-11-18 at 10:06 to 10:08 UTC (SD MiB sync 4.434, build-supervisor 13.746,
  build-webui 20.094, up 6.012, check.sh 0.262). A reboot from the API at 10:15 UTC (all
  containers healthy by 10:16). Caddy serves its local CA; a stored certificate from before stays
  stored and not served.
- Before it, 5412b79 of the branch `mvp.batch-10` (the tenth batch, ADR-0398 to ADR-0401), merged into
  `main` with the record of its device check, whose commits on top of it change no runtime file.
  Deployed on 2026-11-18 at 06:22 to 06:23 UTC (SD MiB sync 7.066, build-supervisor 14.367,
  build-webui 17.977, up 5.672, check.sh 0.219). A reboot from the API at about 06:40 UTC (all
  containers healthy by 06:43). The supervisor's log is JSON lines and the API's times carry
  their offsets.
- Before it, 991cb28 of the branch `mvp.batch-9` (the ninth batch, ADR-0395 to ADR-0397), merged into
  `main` with the record of its device check, whose commits on top of it change no runtime file.
  Deployed on 2026-11-17 at about 23:10 UTC (SD MiB sync 4.445, build-supervisor 14.023,
  build-webui 17.438, up 5.461, check.sh 0.242). A reboot from the API at 23:24:54 UTC (all
  containers healthy by 23:25:53). The web UI's sessions are cookies now: a browser that held the
  old token signs in again.
- Before it, 7f5dd29 of the branch `mvp.batch-8` (the eighth batch, ADR-0388 to ADR-0393), merged into
  `main` with the record of its device check, whose commits on top of it change no runtime file.
  The batch's 320d3ec was deployed at 18:58 to 18:59 UTC (SD MiB sync 5.398, build-supervisor
  13.543, build-webui 17.879, up 5.691, check.sh 0.258), then 7f5dd29, the supervisor alone, at
  about 20:20 UTC (sync 1.258, build-supervisor 12.488, up 2.969, check.sh 0.293). A reboot from
  the API at 19:23:11 UTC (all containers healthy by 19:25:26). SMB listens on every interface
  again, no app has limits, quotas are off; three alerts of the limits check went to Telegram.
- Before it, b17889f of the branch `mvp.batch-7` (the seventh batch, ADR-0383 to ADR-0387), merged into
  `main` with the record of its device check, whose commits on top of b17889f change no runtime
  file. Deployed on 2026-11-17 at 15:31 to 15:32 UTC, the supervisor alone (SD MiB status 0, sync
  0.406, build-supervisor 12.473, up 2.898, check.sh 0.016, status 0). Before it that day: 7cca7e9
  at 12:47 to 12:49 UTC (sync 6.777, build-supervisor 13.957, build-webui 17.262, up 5.652,
  check.sh 0.270), 73f547a at 14:45 (sync 0.875, build-supervisor 12.758, up 3.082) and 9ecd228 at
  15:01 (0.711, 12.062, 2.941). Reboots from the API at 13:31:12 UTC (the boot of 13:32:28; both
  UNOS containers healthy by 13:33:21, check.sh OK with 12.9 MiB on the card since the boot) and
  15:22:55 UTC (the boot of 15:24:14; check.sh OK at 15:30). Quotas are off on the pool `data`, as
  before the checks. Immich's four containers run, its CLIP model nllb-clip-base-siglip__v1 (only
  that model in its cache), its administrator registered and RKMPP chosen by the owner. The SD card
  holds 60 dangling images, the layers of the supervisor's builds, and about 60 MB of blobs of
  cancelled pulls in containerd's content store; pruning them is the owner's call.
- Before it, 41ad495 of the branch `apps.compose-stacks` (ADR-0381, ADR-0382): its feature commits and a
  merge of main ce5f86c, which holds the sixth batch. The branch is merged into `main` by #86 with
  the record of its device check, whose commits on top of 41ad495 change no runtime file. Deployed
  on 2026-11-16 at 21:38 to 21:40 UTC (SD MiB check.sh 0, status and sync --dry-run 0, sync 3.371,
  build-supervisor 11.934, build-webui 16.762, up 5.352, check.sh 0.227); both containers healthy
  after 7 s, check.sh OK: 112.8 MiB written to the SD card since the boot of 14:42 UTC. Immich
  installed on the pool `data` at 21:40 to 21:45 UTC, uninstalled and installed again at 21:52 to
  21:53 UTC, at the owner's word (Log, 2026-11-16, Immich). A reboot from the API at 22:24:02 UTC
  (the boot of 22:25:22; both UNOS containers healthy by 22:26:14, Immich's four by 22:26:35, with
  RestartCount 0 each; check.sh OK at 22:27, 13.4 MiB on the card since the boot). At 23:55 UTC,
  read only: GET /apps/installed listed Immich once with its three companions running, and
  transmission (0); at 00:03:56 UTC the boot id was still the one of 22:26:01, with RestartCount 0
  in Immich's four containers and transmission (0); at 00:09 UTC `deploy.sh status` found the
  runtime files equal to the record's tree (0).
- Before it, cc9482e of the branch `mvp.batch-6` (the sixth batch, ADR-0377 to ADR-0380, since
  merged into `main` as ce5f86c), whose runtime differs from the branch's head only in a comment of
  `deploy/uninstall.sh`, deployed on 2026-11-16 at 19:19 to 19:21 UTC (SD MiB check.sh 0.117,
  status and sync --dry-run 0, sync 1.652, build-supervisor 11.859, build-webui 16.672, up 6.102,
  check.sh 0.234); both
  containers healthy after 6 s. Then `scenario.sh smart` (14 steps, 0.328 MiB) and `balance` (11
  steps, 0.234) OK, `deploy.sh status` equal (0), no Traceback or Killed in the supervisor's log
  (0.016), and check.sh OK (0): 71.6 MiB written to the SD card since the boot of 14:42 UTC,
  14.70 MiB an hour. The batch's earlier trees that day: 57be517 at 01:02 UTC (sync 5.805,
  build-supervisor 12.461, build-webui 16.402, up 5.805), 434d410 at 06:53 UTC (1.996, 11.531,
  16.211, 5.578) and 5d79302 at 13:39 UTC (2.312, 12.051, 16.527, 5.906). Reboots from the API at
  04:26:13, 07:17:10, 14:03:25 and 14:42:26 UTC (both containers healthy by 04:27:26, 07:17:56,
  14:04:38 and 14:43:37; check.sh OK after each, with 9.6, 8.5, 9.2 and 8.1 MiB on the card since
  the boot). The checks and their results are in the Log (2026-11-16).
- sda, the pool's disk (WDC WD6400AACS-00G8B0, behind the JMB58x), as the batch found it: no idle
  timeout of UNOS and no `/etc/udev/rules.d/90-unos-disk-spindown.rules`, and its own automatic
  offline data collection on (read at 19:21 UTC). The smart check's Off at 19:21 UTC (its step
  12), like UNOS's Off at 17:48 UTC before it, ran `hdparm -S 0`, so it has no standby timer until
  its next power cycle. smartd (smartmontools) is inactive and disabled, as `deploy/install.sh`'s
  stop_smartd leaves it: it was active and enabled at 01:04 UTC on 2026-11-16 and was turned off
  during that night's measurements of sda's timer. The Jellyfin of the RK3588 checks is
  uninstalled, the folders `apps/jellyfin` and `media` that its install made on the pool are
  removed, and its image is no longer on the device (check.sh's image list at 19:19 UTC). The
  balance checks' fills are removed. From 22:28 to 22:48 UTC sda had UNOS's shortest idle timeout,
  5 minutes, while Immich ran, and never went to standby (Log); then UNOS's Off again, as found,
  and the rule file is gone. Saving that timeout turns the disk's own offline data collection off
  and Off turns it on again (ADR-0378): both answers had no warning, and the collection was not
  read after them.
- The owner had Armbian upgraded on 2026-11-15 ("update Armbian on the W3 to the current one"):
  a copy of `/boot`, `/etc/fstab`, `/etc/apt` and the package list on the workstation (the
  worktree's `tmp/`), `apt-get update` (166.512 MiB on the card), then `apt-get full-upgrade` in a
  systemd unit of its own, keeping changed configuration files: 136 packages upgraded and 9 new,
  none removed, among them Armbian 26.11.0-trunk.133 with kernel 6.1.172-vendor-rk35xx, Docker
  29.9.3, containerd 2.4.2, Samba 4.22.11, systemd 257.13 and OpenSSH 10.0p1-7+deb13u4 (3155.180
  MiB on the card, downloads and the restart of Docker included). `armbianEnv.txt` and
  `boot.scr` stayed as they were; the owner's device tree overlay, which no package owns, was
  copied into the new kernel's dtb directory. A reboot from the API at 16:02 UTC (the boot of
  16:03:11; both containers healthy by 16:03:33; check.sh OK). Then hdparm, nvme-cli and acl
  installed (63.137 MiB): the first two are in `deploy/install.sh`'s list and were missing, acl
  gives the scenario checks setfacl. `scenario.sh all` OK at 16:17 UTC, 157 steps without a skip
  (20.047 MiB).
- Before batch 6, main e80e2d5 (the merge of #81, the BPI-F3's change, ADR-0369 to ADR-0375),
  deployed to this device at 12:52 to 12:55 UTC on 2026-11-15 (SD MiB sync 2.520, build-supervisor
  440.910: the pip layer built again for #81's pip 26.3, build-webui 18.504, up 6.473, check.sh
  0.453); both containers healthy after 7 s, check.sh OK: unos-supervisor 0.6% of a core,
  unos-webui 0.0%, soc-thermal 42 C, first passive trip 75 C. Then `scenario.sh all` OK (10 areas,
  156 steps, one skipped for want of setfacl; 20.109 MiB), a reboot from the API at 13:39:55 UTC
  (the boot of 13:40:11; both containers healthy by 13:40:40; check.sh OK), and `scenario.sh all`
  OK again (20.125 MiB). Then the checks by hand of `deploy.arm64-bpi-w3` (its notes) before and
  after a second reboot from the API at about 14:21 UTC (the boot of 14:21:23; both containers
  healthy by 14:21:51; check.sh OK): all passed.
- Before it, the tree of main 7827340 (the fifth batch, ADR-0363 to ADR-0368), deployed as 5deee90 at
  20:14 UTC (SD MiB sync 2.941, build-supervisor 13.473, build-webui 19.176, up 6.012, check.sh
  0.016), then `scenario.sh shares`, `restore` and `smb` OK. Before it, the integration tree
  b9aaea5, deployed at 19:33 UTC and rebooted from the API at 19:37:03 UTC (the boot of 19:37:58;
  both containers healthy by 19:38:50): `scenario.sh shares`, `restore`, `smb` and `backups` OK
  before and after.
- Before it, the tree of main a9adcb1 (the fourth batch, ADR-0360 to ADR-0362), deployed as 2bb76a8 at
  15:23 UTC (SD MiB sync 2.062, build-supervisor 12.875, build-webui 19.156, up 6.492, check.sh
  0.016), then `scenario.sh smbconf` (17 steps) and `smb` OK. Before it, the integration tree
  d149c3a, deployed at 14:42 UTC and rebooted from the API at 14:45:53 UTC (the boot of 14:46:49;
  both containers healthy by 14:47:40): `scenario.sh smbconf`, `smb` and `files` OK before and
  after.
- Before it, the tree of main b01cf92 (the third batch, ADR-0356 to ADR-0359), deployed as 0a5294c at
  13:29 UTC (SD MiB sync 1.617, build-supervisor 13.117, build-webui 19.270, up 6.020, check.sh
  0.016). Before it, the integration tree 8150936, deployed at 13:08 UTC (sync 3.000,
  build-supervisor 13.484, build-webui 19.344, up 6.188), and rebooted from the API at 13:11:00
  UTC (the boot of 13:11:56; both containers healthy by 13:12:50): `scenario.sh volumes` and
  `files` and the checks by hand of the batch OK before and after, but for the line the Log
  names.
- Before it, main 641f2a5 (the second batch, ADR-0350 to ADR-0355), deployed on 2026-11-12 at 04:27
  UTC (SD MiB sync 3.898, build-supervisor 13.688, build-webui 18.734, up 6.281, check.sh
  0.016), and rebooted from the API at 04:35:30 UTC (the boot of 04:36:49; both containers
  healthy by 04:37:17; 8.7 MiB on the SD card from the boot to check.sh): `scenario.sh all`
  (147 steps passed, 1 skipped) and the checks by hand of the batch OK before and after.
- Before it, main 405d318 (the batch of ADR-0342 to ADR-0349), deployed at 23:44 UTC (SD MiB sync
  1.000, build-supervisor 12.754, build-webui 19.102, up 5.977, check.sh 0.016); after it
  `scenario.sh files` OK (1.148 MiB) and the upload and audit checks by hand. Before it, the
  integration branch's tree 8ea5a08, deployed at 23:06 UTC (sync 4.035, build-supervisor 13.840,
  build-webui 18.914, up 5.953), and rebooted from the API at 23:22:13 UTC (the boot of 23:23:10;
  both containers healthy by 23:23:59; 8.7 MiB on the SD card from the boot to check.sh):
  `scenario.sh all` (147 steps passed, 1 skipped) and the checks by hand OK before and after,
  but for what the Log names. Samba's `[global]` has `check password script = /bin/false`.
- Before it, main 96db310 (ADR-0338: the access log keeps refused and failed requests only), its
  supervisor deployed at 15:16 UTC (SD MiB sync 1.129, build-supervisor 12.336, up 3.250, check.sh
  0.016); `main` d6e98c0 differs from it at runtime only in a docstring of
  `supervisor/src/shares/smbconf.py`, so it was not deployed again. Rebooted from the API at
  19:25:58 UTC (the boot of 19:26:54; both containers healthy by 19:28:12): `scenario.sh all`
  from d6e98c0 (146 steps passed, 1 skipped) OK before and after, and `check.sh` OK after.
  Before it, main 27b840b (its tree is the branch backup.off-device-copies at c926016, deployed at
  13:08 UTC: SD MiB sync 1.012, build-supervisor 12.898, build-webui 18.852, up 5.742, check.sh
  0.016), with restic 0.18.0 of Debian 13 in an image layer of its own since 09:34 UTC (81.227
  MiB on the SD card that once). Rebooted from the API at 10:18:07 and at 12:51:45 UTC (the boots
  of 10:19:25 and 12:53:02): `check.sh` and `scenario.sh all` (101 steps) OK before and after
  both. Telegram alerts leave through the host's network (ADR-0336); the owner's Telegram channel
  received the test notification and the alerts of the checks (Log, 2026-11-11).
- Before it, on 2026-11-10: main bcc4eff, deployed in three steps, and rebooted from the API at 22:00:26
  UTC (the boot of 22:01:43 UTC; ssh answered by 22:02:17): `check.sh` OK after it, with the
  capped log options, Samba's lockout policies, uvicorn's `--limit-concurrency 128` and Caddy's
  431 for a 22 KB header block all kept, and `scenario.sh smb` OK, 28 steps (3.418 MiB).
  - 20:51 UTC, main 4b08419 (`system.alert-events`): sync 1.746, build-supervisor 12.695,
    build-webui 18.801, up 5.656, check.sh 0.016 MiB; no ERROR or Traceback in the log.
  - 21:22 UTC, main c1328ab (`security.server-limits`): sync 1.211, build-supervisor 12.090,
    build-webui 18.535, up 5.637, check.sh 0.031 MiB.
  - 21:58 UTC, main bcc4eff (`shares.smb-login-protection`): sync 1.652, build-supervisor
    12.184, up supervisor 3.344, check.sh 0.016 MiB; then `scenario.sh smb` OK, 28 steps
    (3.895 MiB).
  - Upload speed from the workstation (10GBASE-T) to the device's 2.5 GbE port,
    `scripts/dev/upload-speed.py`: 256 MiB at 239 MiB/s (2.01 Gbit/s), 4 GiB at 79 to 105 MiB/s,
    the write rate of the pool's 7200 rpm disk (sda, WDC WD6400AACS); 0.09 to 0.19 MiB on the SD
    card for its sign-in and sign-out.
- Before them, main 70dfec4 (System > General sets the hostname and the time zone), its web UI
  deployed at 20:13 UTC: SD MiB sync 0.973, build-webui 18.367, up webui 2.988. For the reboot
  check of `system.hostname-and-time-zone` the zone was set to Etc/GMT-3 (0.137 MiB) and the
  hostname to unoscheck-name (0.148 MiB), and the device was rebooted from the API at 20:14:04
  UTC (the boot of 20:15:21 UTC); both were kept on the host and in the API, then put back
  (0.074 and 0.102 MiB), and smbd, wsdd2 and avahi-daemon were restarted to take the old name
  again (0.105 MiB); `check.sh` OK. Before it, main e6a44d5 (the time zone and hostname on the
  host), deployed on 2026-11-10 at 19:25 UTC: SD MiB sync 1.129, build-supervisor 12.488, up 3.219 (the supervisor recreated without
  the bind mount of /etc/hostname), check.sh 0.016. Before it, main f68c7c1 (session revocation
  and log rotation), deployed on 2026-11-10 at 18:50 UTC:
  SD MiB sync 2.395 (41 files), build-supervisor 12.266 (pip's layer cached), build-webui
  18.480, up 5.938, check.sh 0.016; the UNOS containers' logs now show json-file
  `{"max-file":"3","max-size":"10m"}` (transmission keeps `{}`, created before). The first
  sign-in after the start, with its session row, and a GET: 0.086 MiB. Rebooted from the API at
  the owner's word ("do everything yourself", in translation): requested at 18:51:26 UTC, the
  boot of 18:52:42 UTC, ssh answered by 18:53:15, both containers healthy, `check.sh` OK with
  the log options kept, and `scenario.sh all` OK again, 88 steps: files 0.543 MiB, volumes 0.566,
  smart 0.098, backups 0.512, smb 3.199, smbconf 2.516, scrub 0.645. Before it, main 91ebf48 was
  deployed at 17:55 UTC: both images built from its runtime
  files, the supervisor on the base that ADR-0305 pins (pip's layer cached). SD MiB: sync 5.074 (128 files written; deleted: the
  Caddyfile copy that `deploy/` had, and `webui/src/lib/api/monitor.ts`), build-supervisor 14.082,
  build-webui 18.727, up 6.066, check.sh 0.016. Then `scripts/dev/scenario.sh all`: every area
  OK, 88 steps: files 16 (0.867 MiB), volumes 7 (0.582), smart 5 (0.125), backups 8 (0.445),
  smb 27 (3.207), smbconf 15 (2.363), scrub 10 (0.629). Before the deploy the SD card had 44.5
  MiB written in 20.7 hours
  since its boot (2.15 MiB an hour).
  The deploys' backup and rollback copies are in the main
  checkout's `tmp/dev/`. The device has no `unos` unit: `deploy.sh up` starts its containers, and
  at boot dockerd does, by their restart policy. Rebooted from the API twice on the morning of
  2026-11-08, for the reboot checks of the IPv6 filter, by the owner at about 22:57 UTC that day
  for the re-check of ADR-0018 (the boot of 22:59:48 UTC; it answered again at 23:00), and from
  the API at the owner's word ("permission granted") at 07:16:57 UTC on 2026-11-09 (the boot of
  07:17:13 UTC; ssh answered by 07:17:34), and at 12:22:52 UTC that day for the SMB steps
  checked by hand, at the owner's word ("Yes, check") (the boot of 12:23:08 UTC by `uptime -s`;
  ssh answered by 12:23:24, both containers healthy by 12:23:37), and from the API at 18:41:15
  UTC that day for the device checks of that evening, at the owner's word ("I allow
  everything", in translation) (the boot of 18:42:31 UTC; ssh answered by 18:42:47, both
  containers healthy by 18:42:59), and at 21:12:45 UTC, at the same word, for the checks of main
  eceead5 (the boot of 21:14:01 UTC; ssh answered by 21:14:17, both containers healthy by
  21:14:29). The prune before the reboot of
  07:17 UTC deleted the 11 dangling images (the old builds' layers) and reclaimed only 134.9 kB,
  where this file had said about 351 MB.
- Containers: unos-supervisor and unos-webui (both healthy), transmission (web login, data on the
  pool `data`), and Immich's four since 2026-11-16 (ADR-0381): immich, immich-database,
  immich-redis and immich-machine-learning, on the network `unos-app-immich`, running and healthy
  where they have a health check (22:26 UTC), with its folders in `apps/immich` of the pool `data`
  (library, model-cache with the machine learning's models, postgres with the database's data and
  its password file, redis). Immich has no administrator yet (Open owner actions, 12). Images
  (check.sh at 21:40 UTC on 2026-11-16): deploy-supervisor:latest (`3c6accde...`, 41ad495) and
  `:rollback` (`3847c5c5...`, cc9482e), deploy-webui:latest (`a855e354...`) and `:rollback`
  (`2276488b...`); 56 dangling images (the old builds' layers); Immich's four, pulled by digest
  at 21:40 to 21:45 UTC (3661.938 MiB on the SD card with the install): immich-server v3.4.1
  (`7c489add...`), immich-machine-learning v3.4.1-rknn (`b7baeb12...`), Immich's postgres
  14-vectorchord0.4.3-pgvectors0.2.0 (`bcf63357...`) and valkey 9 (`418652cf...`);
  lscr.io/linuxserver/transmission, alpine (the
  final backup of `deploy/uninstall.sh`) and caddy:2-alpine (the web UI's base: Caddy 2.10.2 of
  January 2026, `sha256:f2b257f2...`). The slice-2 rollback images and files were deleted on
  2026-11-07.
- Docker 29.1.5 with the containerd image store. The supervisor's base, python:3.11-slim
  `sha256:65bd3d9f...` (Python 3.11.18), is in BuildKit's build cache, not an image: the pins of
  ADR-0305 are these two digests. The supervisor builds of 2026-11-08, 22:28 UTC, and
  2026-11-09, 07:41, 18:24 and 21:06 UTC, started from it: every step of the first CACHED, of the
  others all but `COPY src/`.
- The audit log is `/data/audit/audit.jsonl` (ADR-0224); the old `/data/audit_log.json` was
  deleted.
- The Scheduler has no tasks of the checks; its history keeps their runs, which deleting a task
  leaves: three of `unos check keep 3` (2026-11-07), one of `unos check command` (2026-11-08)
  and four of `unos check scrub` (2026-11-09, two of them failed with "Scrub is already
  running"), and two of each run of the scenario check `scrub`, named `unoscheck<6 hex digits>`
  (one failed with the 409's text, one "Scrub started").
- Storage: the pool `data` (btrfs on /dev/sda) at /mnt/pools/data, root:root 755 (ADR-0220),
  with 1.7 GiB used of 597 GiB at 19:21 UTC on 2026-11-16, before Immich's install put its
  folders in `apps/immich` (not read since). The share DATA is served from
  /mnt/pools/data/shared (root:unos-smb 2770); no account has access to it yet. The regular
  account `test` stays for checks of a regular user's view.
- Scenario checks (ADR-0304): `scripts/dev/scenario.sh all` passed on 2026-11-08 at about 17:15
  UTC, at 22:33 UTC after the deploy and at 23:03 UTC after the reboot, and on 2026-11-09 at
  07:43 UTC after the deploy of main 12483dd, and left none of its users, shares, volumes,
  folders or backups; `scripts/dev/scenario.sh smbconf` (ADR-0309) passed at 13:22 UTC that
  day and, after its review's fixes, at 13:46 UTC, and left the device as it found it, and
  `scripts/dev/scenario.sh all` (six areas) at 13:58 UTC, after the reboot of 12:22 UTC, at
  18:25 UTC after the deploy of main 31ac73b and at 18:43 UTC after the reboot of 18:41 UTC, and
  with the area scrub at 21:09 UTC after the deploy of main eceead5 and at 21:14 UTC after the
  reboot of 21:12 UTC. The
  pool's trash `/mnt/pools/data/.unos-trash` (made at 00:05 UTC that night) is empty. The first
  run's short self-test of sda completed without error, as the two before it; sda's SMART status:
  PASSED.
  The RAM rootfs of `scripts/dev/linux-tests.sh` (560 MiB in `/dev/shm`), made again after the
  boot of 2026-11-09, 07:17 UTC, is gone since the reboot of 12:22 UTC; every reboot removes it,
  and `linux-tests.sh` prints the owner action that makes it again.
- Network: the inbound IPv6 filter is in place since 2026-11-08 (ADR-0301). The NFS server runs
  (ADR-0303), with no export.
- SD writes on 2026-11-16 (Immich; the deploy above): Immich's install with the pull of its four
  images 3661.938 MiB, its second install with the images there 6.059; stop 2.254, start 2.785,
  restart 5.023, the uninstall 3.695; 30 idle minutes 0.547; the reads and probes of the checks
  0 to 0.895 each, `scenario.sh hardware` 0 and 0.125, the reboot call 0.027, sda's idle timeout
  set and put back 0.105 and 0.074 and its 20 minutes of reads 0.219 (the Log).
- SD writes on 2026-11-16 (the sixth batch; the deploys above): `scenario.sh all` from 01:05 UTC
  20.160 MiB (files 0.551, volumes 0.859, smart 0.340, backups 0.441, smb 3.148, smbconf 2.906,
  shares 3.145, scrub 0.543, balance 0.234, offsite 0.527, restore 7.465, hardware 0) and from
  14:45 UTC, after the reboot of 14:42, 21.832 MiB (0.137, 0.914, 0.512, 0.426, 5.074, 2.816,
  3.055, 0.594, 0.234, 0.531, 7.539, 0); `scenario.sh smart` and `smb` 0.492 and 5.336 MiB from
  06:54 UTC, and 0.414 and 5.371 from 13:42 UTC; `smart` and `balance` 0.328 and 0.234 from 19:21
  UTC. Jellyfin's install, its image pulled onto the card, 1262.047 MiB; its uninstall 1.117. The
  other steps by hand, each at most 1.418 MiB (a full balance across a restart of the
  supervisor): the Log.
- SD writes on 2026-11-08: the deploy of main 78769b4 31.836 MiB (sync 1.527, build-supervisor
  6.094, build-webui 18.539, up 5.676, backup 0); the scenario checks 5.946 MiB at 17:15 UTC
  (files 0.418, volumes 0.938, smart 0.098, backups 0.512, smb 3.980, of which the smb check's
  account took 0.957 to make and 0.785 to delete), 5.259 MiB at 22:33 UTC (0.426, 0.641,
  0.125, 0.430 and 3.637) and 5.393 MiB at 23:03 UTC (0.441, 0.734, 0.105, 0.449 and 3.664);
  60.1 MiB in the 11.1 hours since that morning's boot, by 22:34 UTC; the boot of 22:59:48 UTC
  9.7 MiB by 23:00:29.
- SD writes on 2026-11-09: the web UI's deploy 3.265 MiB (sync 0.812, `up webui` 2.453, its
  backup 0); the read-only probes before it (the unit and the containers 0.031, busybox's wget
  0.016, 0 and 0, the image list 0.266) and after it 0.023, `check.sh` 0.055 and 0; a probe at
  02:55 UTC 0. Around the reboot: the old boot 36.0 MiB in its 8.3 hours, by 07:15 UTC;
  `check.sh` 0.039, the prune 5.371; the boot of 07:17:13 UTC 9.5 MiB by 07:21:37, the RAM
  rootfs's 1.148 among them; `check.sh` 0.023; the reads of the re-check 0.016, 0.141, 0, 0.016
  and `check.sh` 0; `linux-tests.sh` 0.039. The deploy of main 12483dd 17.731 MiB (sync 1.633,
  build-supervisor 12.836, up 3.262; `check.sh` 0.023 before it and 0.016 after it,
  `deploy.sh status` 0.016, `sync --dry-run` 0); then the database's files read 0.016, 30
  seconds idle 0 and 0, a sign-in right after the start 0.145, one in the middle of the log
  0.082, a call with a cached token 0.020, a restart of the supervisor 1.125, `check.sh` 0.016
  and `scripts/dev/scenario.sh all` 4.606 (files 0.434, volumes 0.559, smart 0.098, backups
  0.449, smb 3.066). The SMB steps checked by hand: the reads before them (`check.sh` 0.023,
  `deploy.sh status` 0, the Samba files 0.031, the status, the shares and the users 0.020
  each); two attempts that stopped on errors of the session's script, 0.016 and 0.230 (the
  second with its hand edit of smb.conf and its restore); the check before the reboot 1.082 (a
  share's create 0.242, the PATCH with a new folder 0.203, the delete with the share list read
  before it 0.219); `check.sh` 0.016 before the reboot and 0.016 after it, the reboot call
  0.020, the boot 8.5 MiB by 12:23:37 (the reboot script's polls over ssh among them, not
  measured on their own), the first call after it with its sign-in 0.133, the share list
  0.020; the check after the reboot 2.308, the restart of the supervisor's 1.230 among them;
  `check.sh` 0.016 at the end, 11.0 MiB since the boot. `scripts/dev/scenario.sh smbconf`
  2.621 MiB (15 steps; the new user 0.133, the share's create 0.250, the PATCHes 0.195 and
  0.184, the Delete 0.207, the restart of the supervisor 1.277; the user's delete 0.137); after
  the review's fixes, with the regular user `test` instead of a new one, 2.391 MiB (the create
  0.242, the PATCHes 0.176 and 0.191, the Delete 0.207, the restart 1.305).
  `scripts/dev/scenario.sh all` at 13:58 UTC 6.994 MiB (files 0.434, volumes 0.594, smart 0.098,
  backups 0.500, smb 2.973, smbconf 2.395); the audit log's search 0.027; the measurement of
  passdb.tdb's writes at 14:24 UTC 1.496 MiB (a temporary account with SMB made, five failed
  sign-ins, a password change, the account deleted). The deploy of main 31ac73b 39.168 MiB
  (`check.sh` 0.031, `status` and `sync --dry-run` 0, sync 2.059, build-supervisor 12.359,
  build-webui 18.457 after a first try that stopped at once, up 6.246, `check.sh` 0.016);
  `scripts/dev/scenario.sh all` 7.601 MiB before the reboot (files 0.871, volumes 0.570, smart
  0.117, backups 0.457, smb 3.180, smbconf 2.406) and 7.173 after it (0.555, 0.543, 0.098,
  0.465, 3.074, 2.438); the scrub steps by hand 0.220, 0.270 and 0.254 in three runs before the
  reboot and 0.285 after it; `check.sh` 0.016 before the reboot, 0.023 right after the boot and
  0.016 at the end; the reboot call 0.020, the boot 9.0 MiB by 18:42:59. Afterwards: a scrub of
  data with its status read every half second 0.031 (18:52 UTC); the Scheduler's tasks and runs
  read 0.020, and a scrub with btrfs's status read in the container 0.035 (19:06 UTC). The
  deploy of main eceead5 39.270 MiB (`check.sh` 0.023, `status` and `sync --dry-run` 0, sync
  2.176, build-supervisor 12.609, build-webui 18.688, up 5.758, `check.sh` 0.016);
  `scripts/dev/scenario.sh all` 7.613 MiB before the reboot (files 0.426, volumes 0.566, smart
  0.117, backups 0.398, smb 3.047, smbconf 2.504, scrub 0.555) and 7.746 after it (0.574, 0.523,
  0.098, 0.473, 3.027, 2.508, 0.543); `check.sh` 0.016 each time; the reboot call 0.027, the boot
  8.6 MiB by 21:14:29.
- SD writes on 2026-11-07: the audit log's deploy wrote 4.6 MiB (sync), 11.8 MiB (build of the
  supervisor; the base came from the build cache) and 2.6 MiB (up); deleting the old audit file
  0.06 MiB. A sign-in writes 0.156 to 0.168 MiB (0.172 to 0.195 MiB before), an API call with a
  cached token 0.020 MiB, the idle device 16 KiB a minute. Earlier that day: the slice-2 deploy
  about 45 MiB, the transmission image pull about 177 MiB.

Open owner actions:

1. GitHub: `main` stays without branch protection on the Free plan (ADR-0229), and the CI
   workflow is off (ADR-0230; "Enable workflow" in the Actions tab turns it on). The classic
   token the device used before 2026-11-05 can be revoked only on github.com (Settings,
   Developer settings, Tokens).
2. `make setup` in the owner's own terminal, where the network filter may allow it: Playwright's
   Chromium 1200, and the pip versions of #25 in the venvs of each checkout.
3. Who gets access to the share DATA (an SMB account for a regular user).
4. Sign in as the dev device's regular account `test`: main eceead5, deployed on 2026-11-09 at
   21:07 UTC, checks passwords as given (ADR-0315), so if its password is longer than 72 bytes it
   no longer signs in, and an administrator sets a new one on the Users page.
5. Done by the agents on 2026-11-19 at the owner's word: the supervisor image's root filesystem
   in the dev device's `/dev/shm` (about 1.5 SD MiB, the command that `scripts/dev/linux-tests.sh`
   prints). A reboot clears it; the agents make it again before a run of the Linux-only tests.
6. A microSD card for a fresh `deploy/install.sh` on the BPI-W3 with Armbian's `armsom-w3` image
   (`deploy.arm64-bpi-w3`, step 1); the board boots from the card while it is in the slot, before
   its eMMC (ADR-0470).
7. An NVMe drive for the BPI-W3's M.2 Key M slot, for an NVMe pool before and after a reboot
   (`deploy.arm64-bpi-w3`).
8. `storage.pool-balance`, on the dev device's Storage page in a browser (the agents do not sign
   in there as its administrator): step 1 of its notes' steps by hand, a full balance of `data`
   with its progress, Pause, Resume and the 90% note, and the page's parts of steps 2 and 3 (the
   reloaded page during a balance, the card's Last balance).
9. `shares.per-share-protocol-options`: a Mac on the LAN makes a Time Machine backup to a share
   with Time Machine on, and a Windows computer lists and opens a share's Previous Versions in File
   Explorer; then the Mac's list after a reboot (steps 3 to 5 of its notes' steps by hand).
10. `storage.disk-spindown`: a look in a browser on the dev device, no condition of the entry's
    steps: the Storage page with sda asleep, and GET /storage/disks a minute later, to record
    whether the page's pool lists wake it (step 6 of its notes' steps by hand). And two judgements
    of its pass (Log, 2026-11-16) for the owner to confirm or overrule, which sets it back to
    passes false: that this look is no condition of it (the Storage page itself is the E2E
    specs'), and that the reboot checks on 5d79302 stand for cc9482e, whose `read_rule` reads the
    lines that UNOS writes as before.
11. `apps.rk3588-hardware-acceleration`: step 1's open parts, with Jellyfin installed again at the
    owner's word (its image is a pull of about 1.3 GB onto the eMMC): the load on the decoder
    and encoder cores in `/proc/mpp_service/load` while ffmpeg runs, with `load_interval` set first
    (step 4 of its notes' steps by hand), and the owner's look at the App Store's card and details
    of the installed Jellyfin, with RKMPP chosen in Jellyfin's dashboard (step 6). Step 2's open
    parts are 13 and 14.
13. Immich with photos (`apps.rk3588-hardware-acceleration`, step 2's (4) of its notes' steps by
    hand): upload about 30 photos (faces, text, one HEVC video), run Smart Search, Face Detection
    and OCR in Administration > Jobs, record their durations and search for dog; while the jobs
    run, the agent reads the NPU's load, the log's recognition lines, check.sh's thermal margin and
    `docker stats` (`apps.compose-stacks`'s (7), whose peaks go to
    `apps.container-resource-limits`).
14. RKMPP in Immich (`apps.rk3588-hardware-acceleration`, the owner's part of step 2's (5)): the
    owner chose it (Immich's system-config reads ffmpeg.accel rkmpp on 2026-11-17); left: confirm
    that the App Store's hint names that menu, Administration > Settings > Video Transcoding
    Settings > Hardware Acceleration, as Immich does.
15. `apps.install-progress`, the steps of its notes that wait for the owner: (3) Immich installed
    from the App Store in a browser on the LAN with its four images pulled (after an uninstall that
    keeps its data and a removal of its images: a pull of about 3.6 GB onto the eMMC), the card
    with each image's bar and layers, a reload of the page and a second tab during the pulls, and a
    second install refused with 409 meanwhile; (3b) Cancel install on the card during the pulls;
    (4) a restart of the supervisor during Immich's wait for its database. The agent reads the job's
    API, the SD MiB and the audit log meanwhile.
16. The BPI-F3's old SATA SSD (the pool's devid 1 until 2026-11-19): it still holds a full copy of
    the pool as it was; the owner keeps or wipes it. The board's open checks of
    `deploy.riscv64-bpi-f3` and `storage.nvme-trim-on-k1` need this tree deployed there and a
    dev.env for the board with its UNOS administrator (the owner's).
17. A kernel with LIO's file backstore (`target_core_file`) on a board, for the device check of
    `shares.iscsi-targets`: neither the BPI-W3's vendor kernel nor the BPI-F3's has one.
18. `system.remote-access`, step 1: a port forward of UDP 51820 on the router to the dev device,
    remote access turned on, and a phone or laptop outside the LAN that imports a peer's
    configuration and reaches the web UI; a Mac's `dns-sd` for an app's name.
20. A second network card on the dev device (a USB NIC), for a real bond of
    `system.network-bonding-and-vlans`'s step 1, and `make audit` in the owner's terminal for
    `ci.pinned-check-tools` (pip cannot reach the index from the agents' sessions).
21. Done on 2026-11-21 at the owner's word: `caddy:2-alpine@sha256:003a9780…` (Caddy 2.11.9)
    pulled onto the dev device and the BPI-F3, which `scripts/dev/deploy.sh build-webui` asks for
    before it builds on a new base (ADR-0446, ADR-0305).
19. Done on 2026-11-19: the pulls from lscr.io failed on the dev device's network, those from
    ghcr.io of the same images do not; the catalog takes LinuxServer's images from ghcr.io
    (ADR-0426). BookStack's login page after an install is still to read (one install, about 1
    GB on the eMMC).
22. The kiosk from `tv/` on each host, then the steps of its entries on the display and a reboot
    check (ADR-0018): on the BPI-F3 and the BPI-W3 the host script and the image
    (`device.hdmi-kiosk`, `device.kiosk-shares`, `device.kiosk-youtube-faults`,
    `device.kiosk-sleep-hang`, the Raspberry Pi too: sound after a pause; `device.kiosk-mkv-subtitles`: a film
    of the pools, one with an `.srt`; `device.kiosk-louder`: the volume by ear). Done on the
    kitchen PC on 2026-12-13 (Log), but for the checks its entries name as missing. For step 1
    of `device.kiosk-shares`, a UNOS board with a guest share, if the owner wants one listed:
    the BPI-F3 serves none and refuses the guest (ADR-0339).
    From the release with ADR-0520 on, one command replaces the build and the installation by hand: on
    each board, once after the update to it, `sudo /opt/unos/deploy/kiosk.sh apply` (later updates do it);
    on the kitchen PC, moved to the names of ADR-0526 on 2026-12-26,
    `sudo /srv/unos-kiosk/unos/deploy/kiosk.sh update` after each release. The Raspberry Pi 400
    (`device.kiosk-pi400`, ADR-0521) runs the kiosk of 2026-12-18, with the host script of
    `device.kiosk-pi400-hotplug` (ADR-0523), and is updated as the kitchen PC is
    (`/srv/k1-tv/unos` is not cloned there yet). With the release that has it, on both boards:
    tty63 in front with its keyboard off while the kiosk shows, a CEC or IR Power turning the screen off,
    and a reboot check. On the PC tty63 is in front after its reboot; that its keyboard is off was not tried.

## Log

### 2026-12-29: FastAPI 0.168.4 (architecture.fastapi-lifespan-hang, ADR-0539)

- FastAPI moved from 0.165.1 to 0.168.4, the newest release that is a week old; 0.170.1 was a day old. No other pinned package
  changed.
- The lifespan tests, ten runs at a time, with 0.168.4: 7 hangs in 80 runs with the `sample_once` from before
  ADR-0538, none in 120 with the fix. So the hang of ADR-0528 was UNOS's own.
- `make check` passed with it, and so did the E2E specs of sign-in, roles, API tokens, files, backup and live
  updates (154 passed, 14 skipped). The review in a fresh context compared both versions: the dependencies of all 294
  operations and WebSockets, the OpenAPI schema and 2004 answers are the same. It found that no test would see
  FastAPI 0.170 answer `HEAD` on every `GET` route; one does now, and that update has to decide on it.

### 2026-12-28: v0.1.6 released (deploy.release-images, deploy.kiosk-ship)

- Tagged on 271003a6 after its CI passed, Build Check included, and the Audit on its branch (pull request
  #179). `make check` had passed on the same tree.
- `release.yml` (run 52380280540) took 72 minutes, 56 of them the riscv64 wheels, whose key had changed. It
  published the GitHub release with `unos-supervisor` and `unos-webui` 0.1.6 for linux/amd64, linux/arm64 and
  linux/riscv64, and for the first time the kiosk's images: `unos-kiosk-x86`, `unos-kiosk-rk3588` and
  `unos-kiosk-bcm2711`, tagged with the key of `tv/` (a536afc9), each built in about two minutes. The manifests
  of all five read without credentials right after the run.
- On the arm64 Lima VM `unos-host`, `deploy/update.sh` went from v0.1.5 to v0.1.6 in 59 seconds. After a restart
  of the VM the `unos` unit started v0.1.6 with no pull and no build: healthy, the web UI answered over
  HTTPS, no error in the supervisor's log.
- Not checked: v0.1.6 on any board, all powered off, so its riscv64 images have not run on a K1; on
  amd64; and the pull of a kiosk image by a host.

### 2026-12-28: The dependency updates before v0.1.6, and the shutdown's hang found (ADR-0538, architecture.fastapi-lifespan-hang)

- Dependabot's pull requests #166 (npm: @sveltejs/kit 3.5.3, svelte 5.63.0, svelte-check 4.8.1, vite 8.4.5),
  #167 (pip: starlette 1.11.2, uvicorn 0.58.0, python-multipart 0.0.37, croniter 8.0.1, PyYAML 6.0.5, type
  stubs), #174 (OpenTelemetry 1.47.0, which has #175 and #176 in it) and #178 (klauspost/compress 1.21.0,
  golang.org/x/crypto 0.62.0) merged into the branch `deps-2026-12-28`. FastAPI stays at 0.165.1 (ADR-0528).
- `make check` passed, but the lifespan tests, repeated beside `make e2e-local`, hung in 1 run of 30, with
  FastAPI 0.165.1. Ten at a time they hung in 4 of 60. A list of the event loop's tasks named the one that
  outlived its cancel, `unos-app-resources`: `asyncio.wait_for` of Python 3.11 swallows a cancel that comes
  with the result. `asyncio.timeout` in its place: 130 of 130 runs passed. pip could not reach PyPI from the
  session for a run with FastAPI 0.168.4.
- The review in a fresh context found the same loss on the way of an alert (`host_name`) and in the off-device
  copy (`run` of `restic.py`, `_unreachable`), and that python-multipart 0.0.37 reports a form without any
  boundary at the end of the body, which UNOS did not catch. All are fixed, each with a test that failed.
- `make e2e-local`: 1285 passed, 2 failed. The size of Linkwarden's images in `apps-companions.spec.ts` was
  still that from before the new pin of its PostgreSQL (pull request #150). One sign-in of
  `mobile-layout.spec.ts` ended with the browser's "Failed to fetch", without an error in the stand-in's logs.
  Run again, the first passed with the size of now, and the second 24 times of 24.
- In the VM `unos-host` (arm64) both new images ran on v0.1.5's installation and data: healthy, five stops
  in about 0.5 s each, and no fixable high or critical vulnerability. `go mod tidy` changes nothing.

### 2026-12-28: Fixes for the weekly Audit: our own build of Caddy, Traefik's pin (ci.container-image-scanning, ADR-0537, apps.pinned-catalog-images)

- The Audit on main had failed since 2026-12-21, as two entries of `.trivyignore.yaml` ended and new
  advisories came: seven fixable high findings, six vulnerabilities, in Caddy 2.11.9 (Go 1.27.3,
  golang.org/x/net 0.60.0), and `traefik:v3.7` moved. `caddy:2-alpine` still names the pinned digest, and Caddy has no newer release.
- Each vulnerability was held against `webui/Caddyfile`. Five are out of reach: nothing parses HTML or forms,
  the admin API answers inside the container only, no HTTPS proxy is set, and the upstreams are ours.
  CVE-2026-97044 is not: a probe against the web UI in the VM `unos-host` (arm64) reached it without a
  sign-in, and no longer does with the new image.
- So `webui/Dockerfile` builds Caddy 2.11.9 from `webui/caddy/` with Go 1.27.5 and x/net 0.65.0, on
  `alpine:3.24` (ADR-0537). The build lists the same modules as the published binary; the image is
  93.2 MB instead of 103 (166 on top of `caddy:2-alpine`). Caddy compiles in 42 s there, and for
  linux/amd64, linux/riscv64 and linux/arm/v7 too. `scripts/image-scan.sh` found no fixable high or
  critical vulnerability in the arm64 image.
- In the VM the new image took over v0.1.5's web UI: healthy, the same local CA, the same headers, the
  same redirect and the same type of every static file; `caddy reload` and a WebSocket's upgrade work. No board has run it yet.
- `scripts/dev/deploy.sh build-webui` compiles Caddy with the workstation's Docker, and the dev devices need
  `alpine:3.24` pulled first (the owner's, ADR-0211). Checked with the tests' stubs only.
- The review in a fresh context found a test that still wanted the old base, Dependabot settings that would
  have proposed neither x/net nor kept Go's minor version, and stale texts; all are fixed.
- PR #172 is merged, and the Audit of main passed the same day with every job. Dependabot's first run for
  `/webui/caddy` failed on `golang.org/x/crypto/x509roots/fallback`, a module without releases that the
  pattern `golang.org/x/*` had taken in: `allow` now names each module.
- `traefik:v3.7` moved for linux/riscv64 only: the index we had pinned as v3.7.23 still held v3.7.22 for it,
  and the new one has v3.7.23 on every platform. The other images are the same, so `disk_bytes` stays.
  `record` changed this key only, and `tags` passed for all 75 images.

### 2026-12-26: The kitchen PC runs the kiosk of main with the day's three fixes (device.kiosk-youtube-late-start, device.kiosk-jump-hang)

- `kiosk.sh apply` from main e6870b7c, which has ADR-0534, ADR-0535 and ADR-0536 together for the first time. The image
  before stays as `unos-kiosk:previous`.
- YouTube there, 7 starts, and WebKit paused none of them. Two as they come had sound after 14 s. Of five with OK handed
  to the page 7 s late, three had sound after 15 to 19 s, and two had none in 60 s:
  - In one, YouTube's player gave each video server 7.2 s and broke off four requests in a row. New connections to
    YouTube took 1.4 to 3.4 s from the PC in these minutes, and 0.7 to 1.8 s from another computer of the LAN, against
    0.02 to 0.1 s to Cloudflare. That is the network's, and the owner's to look at.
  - In the other the page did not act on the late OK. Probably the check's own fault: it hands OK to the element that
    had the focus 7 s before, half a second after the page had loaded, and YouTube may have drawn that element anew.
    Not proven; no start with a plain OK did so.
- OK paused and played a video 3 times of 3.
- A film of the share: sound back 1.2 and 3.0 s after a jump of 30 s, and at once when `kiosk-media.py` answered again after
  10 s of silence. Six jumps back in a row, 0.4 to 1 s apart: sound back within 2.5 s of the last, 12 times of 12.
- With it both entries are `passes: true`. Not checked: the boards and the Raspberry Pi.

### 2026-12-26: Why a YouTube video on the kitchen PC starts without sound (device.kiosk-youtube-late-start, ADR-0536)

- Two causes, traced in the page on the kitchen PC with the image of main 9845edcd; the first six starts had sound after 6 to
  16 s, and one had none in 50 s.
- The network, not fixed here: every new TCP connection to YouTube, Google and GitHub took 2 to 5.5 s at 18:20, and 11 to
  12 s or more at 18:57, from the PC and from a second computer of the LAN alike; Cloudflare opened in 0.02 to 0.1 s
  meanwhile. After the connection the answers are quick. YouTube opens several before a video plays. The router and
  what it sends the traffic through are the owner's to look at.
- WebKit, fixed: when YouTube began to load the video more than 5 s after OK, WebKit's autoplay policy paused it as soon as
  its sound track was there, and it stood ready until the next key. The page called `load()` after 0.1 to 4.4 s in the
  starts that played, and after 6.3, 6.7 and 7.7 s in three that stood paused.
- Proven with OK handed to the page 7 s late, in turn without Cog's feature and with it: without it WebKit paused 4 starts
  of 4; with it none of 4, of which 2 had sound after 11 and 15 s, and in 2 YouTube's own answer took 23 s and more, so
  that they had not begun within the 45 s of the check.
- Checked there on an image built from this branch: OK 7 s late, 4 starts of 4 had sound, after 13 to 20 s; two plain starts
  after 14 and 15 s; pause and play by OK, 3 times of 3; no sound on YouTube's home page in 160 s, 40 of them after Back
  from a video. The PC then got its own image back.
- The review in a fresh context found no fault in the change. Its points are in: an image's build fails if WebKit no longer
  knows the feature, Cog's `--media-playback-requires-user-gesture=false`, which did nothing, is gone, and the ADR
  names what else a key now allows.
- Not checked: the boards and the Raspberry Pi.
- Not a fault of the kiosk, though it looked like one: in the first tries of this check Back held did not lead to the menu,
  because the check ran Cog under another process name, by which `kiosk-keys.py` ends it.

### 2026-12-26: A film outlives a share that stops answering (device.kiosk-share-gap, ADR-0535)

- The cause was in `kiosk-media.py`: a read of the share that failed after 5 s broke the HTTP answer off, which WebKit takes
  for the end of the file. The film now waits in the server, which opens the file again where it stood, and the page asks
  `/api/film` before it takes an end for one.
- Measured in the kitchen PC's container with a proxy between libsmbclient and the share, without the TV: a silent share
  fails a read after 5.0 s and the file's close after 5.0 s more, a cut connection fails at once, and the same
  context opens the file again once the host accepts.
- Checked the same way with the new server and the real share, 48 MB of a film each time: silent for 10 s, the data came
  again after 16.3 s; gone for 6 s, after 7.1 s; every byte was the same, and `/api/film` said `waiting` meanwhile.
- The review in a fresh context found three small gaps, each fixed with a test: Back or Page down right after a false end lost
  the film's place, a film lost after a jump to its start went back to its old place, and a jump while a NAS starts,
  whose share is there before its files, gave up at once.
- Checked on the kitchen PC's TV with an image built from this branch, in Only Lovers Left Alive over Wi-Fi; a rule of the
  PC's firewall kept the kiosk from the share's port 445:
  - Silent for 10 s from 0.2 s after a jump: the film stood for 15 s and went on by itself where it had jumped to. From
    0.7 s and from 2.5 s after a jump, enough had been read ahead, and the film played on without a wait.
  - Silent for 345 s from a jump: after 5 minutes WebKit fired `ended`, with the film's whole length as its place. The player
    said that the share does not answer and started nothing. OK, once the share was back, went on at 2318.6 s,
    where the film had stood.
  - The film played to its real end: its place was gone, and the next film of the folder started.
- Found on the TV and fixed: the text that the player waits came only after 10 s, over a black picture, since an SMB call that
  waits holds the server. No answer for 1 s now counts as waiting; the text was then there within 8 s of the jump. The
  progress bar, at the film's end, stayed under the last text: it is hidden now, which the page's tests alone show.
- Not checked: the boards and the Raspberry Pi.

### 2026-12-26: A film goes on at once after a jump (device.kiosk-jump-hang, ADR-0534)

- The cause, traced on the kitchen PC with the image of main, 10 jumps, 3 of them stuck: after a jump `playbin`'s queue of
  2 MB runs empty again and again, WebKit paused and played the film for it 3 to 29 times a jump, and when the
  pipeline's state was looked at while such a pause was being made, it forgot that it was waiting for the queue.
- The first form of the fix, a queue that reports nothing at all, had no hang in 52 jumps, but with the film's loading
  stopped the film's time went on without a picture, and what it covered was lost. The second one silences the queue only
  from a jump until it has been full once. The review in a fresh context found that a film below 6.7 Mbit/s never
  filled it by the queue's own estimate: seen on the TV with a clip of 3 Mbit/s, and fixed.
- Checked there with the final code, the kiosk on an image built from this branch: 50 jumps of 50 in Heart of a Dog,
  sound back 0.4 s after the key (two more key presses came after the film's real end, at the credits); 8 of 8 in
  Only Lovers Left Alive, within 1.8 s; WebKit's loading stopped for 14 s after a jump, 5 times: the film waited each time
  and lost nothing, and so did the clip, stopped for 28 s; OK pauses, also right after a jump, in a freshly opened film
  too (4 of 4), a paused film stays paused after a jump, Back and OK goes on 10 times of 10. The web process had
  367 MB at the most. The PC then got its own image back.
- YouTube, one video that goes on where it was left, started again and again: with the image of this branch it played and
  jumped in 3 starts of 6, with the image of main in 4 of 9; in the others no sound came for as long as it was watched,
  25 to 60 s, and the sound card stood closed or, 3 times with this branch and 2 with main, prepared. So it is no fault
  of this change, which leaves `playbin3` alone. Its cause is not known: the network, or a seek that does not end, as on
  the Pi (ADR-0522). OK stopped the sound at the second press, with both images; that OK then plays it on was not
  checked, so step 5 of `device.kiosk-jump-hang` stays open until the PC runs the image of main with this change.
- Not fixed here, `device.kiosk-share-gap`: with `kiosk-media.py` stopped for 14 s, so that its read of the share failed
  after 5 s, the film ended as if it were over, with the image of main too.
- Not checked: the boards and the Raspberry Pi, a network slower than the film.

### 2026-12-26: The kitchen PC moves to unos-kiosk, and a jump that leaves a film paused for good (device.kiosk-jump-hang, ADR-0526, ADR-0531)

- After the pull requests 163, 164 and 165 were merged, the kitchen PC moved to the names of ADR-0526 by its steps, at
  the owner's word. `kiosk.sh apply` built the image of main 9845edcd while the old kiosk ran, with the new service stopped;
  then the data, the settings and the files of `tv/pc/` moved. YouTube's sign-in and the volume stayed.
- Differences from ADR-0526's steps: `k1/cog:latest` and the old files (`/srv/unos-kiosk/old-names.tar`) stay there
  for a way back. The old cache folder in the data, unused since ADR-0527, is gone, and the data folder has mode
  0700, which the host script gives only a folder that it makes.
- Checked there: a reboot (the kiosk, the watchdog, the kernel's settings, Power to logind, tty63 in front); the sleep
  timer, set to 70 s for the test, with a wake by the RTC and the same container after it; a film of a network share
  that starts, and goes on where it was left; the `.srt` with the menu key (again not by itself); VOL+ and VOL-;
  YouTube, which plays, pauses and closes, and the menu with Back held for 1.5 s in 4 tries of 4, within 5 s.
- Found: after 6 of 24 jumps in a 1080p film (Heart of a Dog, over Wi-Fi) the sound did not come back while it was
  watched, 5 to 42 s. The longest stood at its place with the sound card's stream prepared and the network idle: a pause for good,
  not a slow buffer. OK twice freed it, and so did the next jump. It is the pause that ADR-0531 names as possible
  and had not met in 38 jumps of another film (the entry above has its cause).
- Not checked: a wake by the remote after the move, a reboot at 04:00 for an update, the loudness by ear.

### 2026-12-26: YouTube on the Raspberry Pi goes black with the sound going on (device.kiosk-pi400-black, ADR-0533)

- The owner: when YouTube plays, the screen goes black after some time and does not come back, the sound going
  on; the screen must never go off while a video plays. The Pi was healthy (34.5 °C, no throttling, no kernel
  error), and the kiosk had not turned the screen off, which ends Cog.
- The kiosk's log had Cog's "Cannot schedule page flip (Device or resource busy)" exactly 30:00 minutes after
  YouTube was opened, in both sessions of the night before: 20:25:25 and 20:55:25, 22:27:19 and 22:57:19 UTC. It is
  the life of a page in WebKit's page cache, the menu's here. When it ends, WPEBackend-fdo sends the frame
  callbacks of the page that is left, and Cog's GLES renderer gets a frame during a page flip (ADR-0533).
- First suspected and ruled out: the air mouse's cursor, whose plane changes on the same display (1158 moves
  during a page of 60 frames a second, no failed flip).
- With an extra frame callback every 500 ms (`tv/test-tools/early-frame.c`), the old module lost the picture
  within seconds of a video's start: the display's plane without a frame buffer, every later flip busy, the
  sound going on, as the owner saw. With the new one a video kept playing at an extra callback every 30 ms with
  no failed flip, came back after a refused flip and two refused modes, and the menu's plane had its frame
  buffer in 60 samples of 60 with every flip refused.
- The review in a fresh context found that a flip refused right after the mode was set again would have removed
  the frame just shown; the frame now counts as shown. The three runs above are of the module with that fix.
- The real thing on the Pi, nothing preloaded, YouTube opened from the menu at 12:46:36: a long video played
  through the mark at 13:16:36 with its sound, the plane had a frame buffer in 475 samples of 475 from 13:16:05
  to 13:17:05, and Cog logged no failed flip. A first run did not count: its video had ended before the mark.
  The race did not hit at every mark before either, so the runs with the extra callbacks are the proof.
- Not checked: the W3's and the N3160's images, which take the same patch.
- The Pi still runs the kiosk under its old name (`k1-tv`), so the new module went into its image as one layer
  (`k1/cog:latest`; the image before is `k1/cog:previous`), and not with `deploy/kiosk.sh`.

### 2026-12-26: Films stuck at 0:00 in the kiosk, and its volume up to 150 % (device.kiosk-mkv-subtitles, device.kiosk-louder, ADR-0531, ADR-0532)

- On 2026-12-16 the owner reported that a film of a network share did not play on the kitchen PC: Only Lovers
  Left Alive, 18.6 GB, one H.264 video, four audio and four subtitle tracks. ADR-0531 has the two causes, both
  WebKit's: the `concat` of a file's subtitle streams, and the buffer on the disk.
- The first fix, the tracer alone, played five films in a headless Cog but not the owner's on the TV: the headless
  run did not meet the second fault. With `WPE_SHELL_DISABLE_MEDIA_DISK_CACHE=1` too, the film played on the TV
  for more than 6 minutes, without a wait and with no temporary file of WebKit's open.
- The owner then asked for more loudness: the remote goes up to 150 % (ADR-0532).
- The PC has run both since that day in an image built by hand from the kiosk's files of then. This change
  brings them to the names of ADR-0526 and to the Raspberry Pi's recipe.
- Two features in one branch, against ADR-0203, at the owner's word: both are the fix of one evening's film.
- Tests first: those of the loop, the tracer's name and the highest level failed on the code without them.
- Reviews in a fresh context: two, of the tracer on 2026-12-16 and of the rest. Fixed after them: the ADR no longer says
  that a file's own subtitles were never shown, that no subtitle stream at all reaches WebKit or that the permanent
  pause is gone for good; a ledger step that could not fail; the seeks and the read-ahead named; tests of
  the plugin's name, the recipes' COPY and the volume's bar.
- Checked on the kitchen PC's TV on 2026-12-26 with the image of `Dockerfile.x86` built from commit 6ba9b7df, run by
  this branch's host script from a temporary unit without the sleep timer:
  - The tracer loads under its new name: `uridecodebin`'s caps are pictures and sound, `decodebin`'s unchanged.
  - The film starts within a second, plays, jumps forward and back, and goes on where it was left. No WebKit-Media
    file is open. ADR-0531 has the figures of the jumps (0.7 to 5 s until the film is steady) and of the memory
    (444 MB at the most); the ADR's first text had the read-ahead wrong, 2 MB for up to 2 % of the film.
  - A clip made for it, with one embedded subtitle track that starts late and one early and an `.srt`, plays; the
    menu key turns the `.srt` on, then off, and offers no embedded one. The `.srt` did not come on by itself, though
    its `<track>` is `default`; whether it did before was not looked at.
  - VOL+ goes to 150 %, where the bar is full, and VOL- back; with the film paused, so not by ear.
  - YouTube plays, pauses and is left with Back.
- The PC has its own image again, and the test's images, files and units are gone. Open: the boards, the Raspberry Pi
  and the loudness by ear.

### 2026-12-26: The kiosk leaves a YouTube video after the PC slept (device.kiosk-sleep-hang, ADR-0530)

- The owner reported that the kitchen PC's kiosk now and then could not leave a YouTube video. The kiosk's log of
  those times was gone: the container is made anew, with its log, when the TV's HDMI goes and comes.
- Ruled out on the PC: about 40 openings and closings of videos at every stage, a video whose network goes, a
  suspend while the video plays, and a suspend on pause with Back right after the wake. Each left the video.
- Reproduced in 2 of 2 runs with the image before: a video on pause, a suspend, a wake and OK, then Back twice. The
  sound card ran and played 0 frames in 3 s, and the page's main thread hung. The stacks (gdb) and GStreamer's
  source gave the cause that ADR-0530 describes.
- Cog's "Segmentation fault" at Home is no part of it: it came at each of 3 counted presses, as Cog ends.
- `tv/kioskaudiosink.c`: a pause is alsasink's stop. The two new tests failed on the code before.
- On the PC, with the change in an image built by hand: after a suspend on pause the card played
  48 kHz and Back closed the video, 2 of 2 runs; after ten quick pauses and plays without a suspend it went on
  playing, and Back closed it.
- `tv/Dockerfile.x86`'s build stage compiled this branch's files on the PC. The other three recipes and the boards'
  sound are not checked.
- Review in a fresh context: the code held. Fixed: the ADR names its tests, the ADR of the ten idle minutes and
  the picture's skip at a pause, the pause test sees a call commented out or placed before the early return, and
  the ledger has a step for the boards and the Raspberry Pi, open, so `passes` stays false.

### 2026-12-20: The Qotom Q20321G9 (Atom C3558R): UNOS, its sensors and the temperature API (system.temperature-stub-values, ADR-0529)

- The owner's Qotom Q20321G9-S10: an Atom C3558R (Denverton, 4 cores, 2.4 GHz without turbo, 17 W), 8 GB of
  DDR4 ECC SO-DIMM, an SK hynix BC501 NVMe drive of 256 GB, five Intel I225-V (rev 03) and the SoC's X553
  (two 10 GbE SFP+ and two 2.5 GbE ports), and VGA only (an ASPEED AST1150 bridge). Debian 13.8 (kernel
  6.12.122) from the netinst image; its installer reported every mirror as not answering until the owner
  fixed the LAN's IPv6 (its router advertised the IPv6 tunnel's prefix but routed nothing from the LAN).
- UNOS v0.1.5 by `deploy/install.sh` of `main`: health 200 over HTTPS; v0.1.5 has no `kiosk.sh`, so no kiosk.
  `deploy/kiosk.sh install` of a clone of `main` on the board answered "no HDMI kiosk for this host", exit
  status 3, and installed nothing: its only output is `card0-VGA-1`, as ADR-0527 has it.
- Its temperature sensors: coretemp (Package id 0 and Core 2, 6, 8 and 12; IA32_TEMPERATURE_TARGET gives
  TjMax 91 °C, with "high" 71 °C at its fan offset of 20), the NVMe drive's Composite (warning 80.85,
  critical 81.85 °C), equal to its Sensor 1, and Sensor 2 (8 to 10 °C above the Composite; the drive does
  not say what it measures), and the
  DIMM's jc42 (TSE2004, thresholds unset). The ACPI zone reads 0 °C at every load. sensors-detect finds no
  Super I/O, EC or IPMI; the iSMT SMBus has no device. No sensor: the I225-Vs (igc gives none), the X553 (in
  the SoC), the ASPEED chip, the VRMs, the board and the power supply. No SFP module was fitted. The kernel
  has no `thermal_throttle` folder on this board; IA32_THERM_STATUS and IA32_PACKAGE_THERM_STATUS give the
  throttle log bits instead. RAPL gives the SoC's and the DRAM's power.
- UNOS showed the CPU's 45 °C on the dashboard and the NVMe drive's Composite on Disk Health; the API also
  listed the ACPI zone at 0 °C and Sensor 1 and 2 with thresholds of 65261.85 °C, the drive's unset FFFFh
  kelvin. `system.temperature-stub-values` (ADR-0529) leaves both out; tests in `test_system.py`, each failed
  first; the branch's `sensors.py` run against the board's sensors in its supervisor container listed them
  right. `make check` passed. The review in a fresh context found nothing blocking; its findings are fixed
  (the ledger entry lists them). The page that would show the DIMM and the drive's own sensors is
  `system.temperatures-page`, open: where it goes is the owner's choice.
- The thermal test, for the owner, who has fitted the SoC with a plain heatsink on a thermal pad: the board
  open on a table at 22.9 °C, a 120 mm fan blowing gently across the whole board from its side; the NVMe
  drive sits on the board's underside. Each load ran under a watchdog that stopped it at 95 °C on a core,
  79 °C on the drive's Composite or 85 °C (90 °C for the write runs) on its Sensor 2, a margin of the test's
  own, as the drive gives Sensor 2 no threshold; samples every 10 s. Peak °C:

  | Load (W of the SoC by RAPL) | Package | Cores | NVMe Composite / Sensor 2 | DIMM |
  | --- | --- | --- | --- | --- |
  | Idle, 20 min (8.4 W) | 46 | 43 | 54 / 64 | 38 |
  | stress-ng on 4 cores, 30 min (15.2 W) | 67 | 67 | 58 / 67 | 45 |
  | NVMe sequential reads, 1.34 GB/s (8.5 W) | 47 | 44 | 77 / 86 (stopped at 6 min) | 40 |
  | NVMe random 70 % writes, 342 + 147 MB/s, 5 min (8.8 W) | 47 | 45 | 76 / 85 | 39 |
  | 4 cores, 280 MB/s reads and iperf3, 20 min (14.3 W) | 66 | 66 | 64 / 72 | 46 |
  | Limit | TjMax 91 | 91 | warning 80.85, critical 81.85 / none | 85 (JEDEC) |

- The SoC with the fan: 2400 MHz on every core throughout, the throttle log bits of IA32_THERM_STATUS and
  IA32_PACKAGE_THERM_STATUS clear after all runs, steady within 2 °C after about 8 minutes, back to 46 °C
  about 7 minutes after the load; 2.9 °C/W from die to room. The drive heats from 54 to 76 °C in 3 minutes
  of full reads or writes and levels off 5 °C below its warning temperature in a 23 °C room, so in a case it
  would reach it; its SMART counters of warning time and thermal management stayed 0, its speed steady.
- Not measured: the board in its case (the owner plans an exhaust fan), and the board with the fan off,
  which needs the owner at the board. The network ran through an SSH tunnel, as the workstation's
  firewall answers only SSH: 0.97 Gbit/s in and 0.24 out at the combined load, short of the link's 2.5. No
  SFP module was fitted. The SoC's X553 counts in the package temperature; the I225-Vs (rated 0 to 70 °C
  ambient), the ASPEED chip, the VRMs and the power supply have no sensor.
- 2026-12-21, the owner asking why the drive runs hot: `nvme smart-log` gives the same Composite and Sensor 2
  as the samples. Its APST is on (to PS4, 3.5 mW, after 100 ms idle), but the firmware leaves ASPM off on its
  link, which both ends support at L1 and L1.2 (Link Control 0040; the platform's _OSC keeps LTR). A 1
  written to the link's sysfs `l1_aspm` left L1 off under the kernel's ASPM policy `default`, so setpci set
  Link Control to 0042 on root port 00:09.0, then on the drive, with the owner's yes, until the reboot, and back
  to 0040 after. 20 minutes of idle each, the fan as before: the Composite 54 to 50 °C, Sensor 2 64 to
  59 °C, the SoC's 8.41 to 8.40 W, no AER error, reads at 1.0 GB/s. L1 is worth 4 to 5 °C at idle and
  nothing under load, when the link is busy; the drive still idles 12 °C above the DIMM.
- 2026-12-21, evening: the owner put a heatsink on the NVMe drive (its kind not told); the room and the fan
  as on 2026-12-20, in the owner's words, and ASPM as the firmware sets it. The same loads under the same
  watchdog, but each until its temperature held (the writes 5 minutes). Peak °C, without to with:

  | Load | NVMe Composite / Sensor 2 | Package | DIMM |
  | --- | --- | --- | --- |
  | Idle, 17 min | 54 / 64 to 39 / 45 | 46 to 45 | 38 to 36 |
  | NVMe sequential reads, 10 min | 77 / 86 (stopped at 6 min) to 53 / 57 | 47 to 49 | 40 to 38 |
  | NVMe random 70 % writes, 353 + 151 MB/s, 5 min | 76 / 85 to 49 / 55 | 47 to 48 | 39 to 37 |
  | 4 cores, 294 MB/s reads and iperf3, 19 min | 64 / 72 to 45 / 51 | 66 to 67 | 46 to 43 |

  The SoC is as before, so the drive's 15 °C at idle and 19 to 27 °C under load are the heatsink's. The drive
  needs no more cooling on the open board; the board in its case is still not measured.
- The long reads ran at 1635 MB/s for 8 minutes, fell to 77 MB/s for about a minute with the drive at 52 °C,
  then held about 1400; fresh reads after the test ran at 1645. No thermal management time, media error or
  kernel error, so it is not heat; the cause is not known. The run without the heatsink had stopped earlier.
- Two more findings on the board. Root port 00:10.0, of the I225-V in use, logged 16 correctable PCIe errors
  (Replay Timer Timeout) in this boot and 8 in that of 2026-12-20, none uncorrected. Its RTC restarted from
  2023-01-01 after the power was off, so its CMOS battery is likely dead or missing; NTP then set the clock.

### 2026-12-20: The dependency updates of 2026-12-19, but FastAPI (ADR-0528)

- Dependabot's pull requests #152 (npm: @sveltejs/kit 3.5.2, svelte-check 4.8.0, vite 8.4.2) and #153 (pip:
  FastAPI, uvicorn 0.56.0, pyotp 2.12.5, pytest-xdist 3.9.0, httpx2 2.18.1, types-psutil) merged into the
  branch `deps-2026-12-20`, as the batch of 2026-12-12 was.
- With FastAPI 0.168.0, `make check` hung in `TestLifespanRunsReconcile`; the lifespan tests alone hung in
  3 of 28 runs, and in none of 30 with FastAPI 0.165.1. FastAPI stays there (ADR-0528) until
  `architecture.fastapi-lifespan-hang` finds the cause.

### 2026-12-20: The HDMI kiosk ships with UNOS (deploy.kiosk-ship, ADR-0527)

- The owner asked for the kiosk to be part of UNOS's delivery, and chose: install.sh installs it on a
  host with HDMI (opt-out `UNOS_KIOSK=0`), a release publishes the images of the PC, the W3 and the Pi
  and the K1 builds its own, and the data is always on the system disk.
- `deploy/kiosk.sh install` checks UNOS, an HDMI connector and the hardware of the recipe before any
  change, and answers exit status 3 for a host it is not made for, which install.sh takes for no kiosk.
  `apply` of a release pulls `unos-kiosk-<recipe>:<key>`, which the new job `kiosk` of `release.yml` builds
  natively (`ubuntu-latest`, `ubuntu-24.04-arm`) only for a key that GHCR lacks. The key hashes `tv/` without
  what `tv/.dockerignore` keeps out of the build (docs, the hosts' own files, the host pieces), so that a
  change of those makes no host pull 1.4 GB and restart.
  A board takes no image onto its system disk, pulled or built. The RK3588's image carries Arm's licence
  of libmali, which its clause 1.2 asks of a redistribution.
- The data folder moved to `/var/lib/unos/kiosk` (mode 0700), the caches to a 256 MiB tmpfs of the
  container. A host with UNOS gets the boards' power rule; `UNOS_KIOSK_POWER=host` is passed only where
  the unit's settings name it, the kitchen PC's `local.conf`.
- Review in a fresh context: fixed, each with a test, the name of the image by the tree of `tv/` (a change
  of its docs would have had every PC, W3 and Pi pull 1.4 GB and restart: now the key), `install` on a
  host whose kiosk is stopped (it started it without the wait for it to stay up: now `enable` alone),
  `UNOS_REGISTRY` that `update.sh` did not pass to the kiosk's unit, a Pi 4 with a 32-bit Docker (now no
  kiosk, exit status 3), install.sh with a release from before `kiosk.sh` (now no kiosk and no warning)
  and the docs that named the BPI-F3 alone as a board without a pool. Arm's licence is at the pinned
  commit (HTTP 200, 10040 bytes). Left as they are: a failed `imagetools inspect` that is no missing image
  builds and pushes the key's image again, as the job wheels does (ADR-0527); `mkdir -p -m 0700` leaves
  the mode of a data folder that exists, such as a board's on the pool.
- Checked on the owner's Celeron N3160 board with UNOS v0.1.5 (Intel HD 400, a 4K display on HDMI-A-3):
  its hand-made kiosk removed (unit, settings, host script, power rule, images), `kiosk.sh install` of a
  clone of the branch built `unos-kiosk:<key>` from `Dockerfile.x86`, installed the host pieces with the
  power rule and enabled the service; the menu showed at 1920x1080, with `/var/lib/unos/kiosk` (mode 700) at
  `/data`, the tmpfs `/cache` (256 MiB, Mesa's shader cache in it) and no `UNOS_KIOSK_POWER`. `kiosk.sh key`
  gave the same key on macOS and on the board. Its videos folder came back in a `local.conf` of its own
  (`UNOS_KIOSK_MEDIA=/srv/unos-kiosk/videos`). Not checked there: a reboot and the remote's Power (no
  remote yet).
- Not checked: the pull and the published images, until the first release with the job, whose three
  packages the owner makes public (`docs/maintenance.md`).

### 2026-12-20: The HDMI kiosk is named unos-kiosk (device.kiosk-rename, ADR-0526)

- The owner asked for the kiosk to ship with UNOS, and chose to rename `k1-tv` to `unos-kiosk` first. The
  rename covers the container, service, host script and image (`unos-kiosk`), the settings (`UNOS_KIOSK_*`),
  the kiosk's files (`kiosk-*`, `kioskaudiosink`, `kioskext`), the PC's and the Pi's host files and the
  update's unit (`unos-kiosk-update-<time>`). Old ADRs, this Log and the notes and passed entries of the
  ledger keep the old names; the five open entries of the kiosk name the new ones.
- On the N3160, ADR-0526's steps moved its kiosk by hand: `deploy/kiosk.sh apply` of the branch built
  `unos-kiosk`, `unos-kiosk.service` ran the container with the data of `/srv/unos-kiosk`, and YouTube played
  with `i965_drv_video.so`, `libgstkioskaudiosink.so` and `libkioskext.so` loaded and the HDMI sound running.
  After a reboot, which the owner allowed, the service was active and enabled, the menu showed at 1080p60
  and the console was unbound.
- The review in a fresh context found:
  - `deploy/uninstall.sh` removed the kiosk's container and images, whose names now match its filters, but
    left its service, whose watch loop would have started the container again. It now removes the
    service with its settings, the host script and the power rule first (tested).
  - The smart check would have taken the kiosk's reads of a video as UNOS's own and failed: it takes them
    as an app's now (tested).
  - The player's positions and the menu's last tile, in the page's local storage, start afresh under the
    new keys: written into ADR-0526.
  - ADR-0526's steps missed the kitchen PC's watchdog service: added.
  - `tv/AGENTS.md`, GLOSSARY.md and the audio delay's setting (`UNOS_KIOSK_AUDIO_DELAY_MS`) were brought in
    line.
  - Not done: a refusal in `kiosk.sh` while an old `k1-tv.service` is there. The move is made once, by hand,
    on four known hosts, and the repository keeps no code for old installations (ADR-0207).
- The W3, the F3, the kitchen PC and the Pi 400 still run `k1-tv`; an update of UNOS leaves their kiosk as
  it is. Each moves by ADR-0526's steps, with the owner's sudo, once the kiosk ships with UNOS.

### 2026-12-20: The HDMI kiosk on a PC with an Intel GPU before Skylake (device.kiosk-old-intel, ADR-0525)

- The owner's spare board, a Gigabyte GA-N3160TN (Celeron N3160, HD 400, a Braswell of Gen8), was to run
  the kiosk beside a Coral and Frigate. The PC's image showed a black screen there. Cog's modeset renderer
  logged "failed to create framebuffer: Invalid argument" for every frame: WebKit's Y-tiled buffers
  cannot be scanned out before Skylake. With its GLES renderer, Mesa chose a 10-bit frame (XR30), the
  display's pipe C logged FIFO underruns, and the screen stayed black, the console's too, until a reboot,
  which the owner allowed. Mesa's `allow_rgb10_configs=false` gives XR24, and the menu showed.
- Video: iHD does not run on a Braswell; i965 decodes H.264, HEVC, VP8 and MPEG-2 but not VP9. Without
  a VP9 decoder YouTube serves H.264, which i965 decodes on the GPU.
- The fix: `tv/k1-tv.sh` finds an Intel GPU of Gen6 to Gen8 by its PCI ID, before Cog starts, and sets
  the GLES renderer in 8-bit colour, the display's mode up to 1080p60, `LIBVA_DRIVER_NAME=i965` and VP9's
  decoders off. `tv/Dockerfile.x86` installs `i965-va-driver`. A GPU of Gen9 or later, the kitchen PC's,
  keeps everything as before. Asked whether to cap the mode at 1080p60 or run 4K30, the owner chose
  "1080p60" (in translation), which departs from ADR-0510's 4K.
- On the N3160's display, `deploy/kiosk.sh apply` of a clone of the branch built and installed the image:
  the pipe ran 1920x1080@60 with an XR24 frame, Cog logged no failed frame buffer, and YouTube played
  1080p60 with `i965_drv_video.so` and `libgstva.so` loaded in the web process and the video engine
  busy.
- The review in a fresh context found that `0x0a??` also matched Broxton's `0x0a84`, a Gen9: the pattern
  is `0x0a[0-2]?` now, with tests for it and for the kitchen PC's Jasper Lake, and a test that the choice
  comes before Cog starts. It also found that the air mouse's cursor could be on the wrong pipe: on the
  N3160, Cog put it on pipe A's cursor plane while the display was on pipe C, so it never showed. The PC's
  image now applies the Raspberry Pi's `cog-drm-pi-cursor.patch` too, which takes the cursor plane of the
  display's CRTC. On the N3160, with the image of the branch's last commit and a test mouse (uinput), Cog's
  cursor was on pipe C's cursor plane, visible, and moved with the mouse, and the menu still followed the
  keys.
- A load test there, at the owner's request: YouTube played 1080p60 in the kiosk while the official
  Frigate 0.18.2 (i965, the Coral) ran 2 to 8 cameras of a Hikvision-like pair of streams, recorded on
  detections only. YouTube dropped no frame at any count, and the video engine stayed under 20 % busy.
  The CPU was the limit: with a person in view on every camera half the time, Frigate skipped no frame
  at 2 cameras and up to half of them at 8 (CPU 93 %, the cores at 80 C).
### 2026-12-19: install.sh installs the driver of a Coral Edge TPU on PCIe (deploy.coral-pcie-driver, ADR-0524)

- The owner's decisions: `install.sh` installs the driver of a Coral on PCIe, so that Frigate of the
  App Store detects on it; for x86 CPUs without AVX only documentation. `install_coral_driver`, after
  `configure_spacemit_k1`, acts on a Coral (sysfs, `1ac1:089a`) with no driver bound that `modprobe
  apex` does not bind: `dkms`, `gcc` and the headers of each installed `linux-image-*` package in its
  version, then GitHub's archive of Google's gasket-driver 5815ee39 checked by SHA-256, UNOS's patch for
  6.12 and 6.13, `/usr/src/gasket-1.0-unos1` with a `dkms.conf` without `REMAKE_INITRD`, `dkms install`
  for each kernel with headers, `modprobe apex`. Every failure is a warning that the end repeats;
  Secure Boot on names the MOK enrolment. `uninstall.sh` keeps the driver and names its removal.
  `docs/INSTALL.md` has the Coral and the CPUs without AVX, GLOSSARY.md the Coral driver.
- Tests: `TestCoralDriver` (29 cases, fakes of apt, dpkg, dkms, modprobe and sysfs, the host's tar and
  patch on the sandbox's files), the uninstall completion and the guide. `make check` passed.
- The review in a fresh context found three bugs, all fixed: Coral's `gasket-dkms`, whose postinst
  fails from 6.12 on, stays half-configured and was not recognised (now any state but removed); the
  headers meta package came only from an image that depends on the running kernel's, which missed a
  kernel update waiting for its reboot and took a backports kernel's meta from the main archive (now
  the headers of each installed image package); Armbian's headers came in the sources' newest version
  (now the image's). Also fixed: `udevadm settle` no longer stops the installation, a failed build for
  another kernel names its `dkms install`, a source folder left without `dkms.conf` is made again, the
  version rule of `GASKET_VERSION`, the checksum's remedy, INSTALL.md's folder of the modules, a
  CHANGELOG entry and a note on the Raspberry Pi 5 (not checked).
- The device check on the GA-N3160TN (Debian 13.8, kernel 6.12.122, Secure Boot off, UNOS v0.1.5),
  not the dev device: the hand-built `gasket-dkms` 1.0-18 was removed first by the owner's side, and
  the board rebooted, since gasket would not unload. The branch's `install.sh` ran in 1 min 54 s, exit
  0: it added the headers of the older kernel 6.12.117, still installed, built `gasket/1.0-unos1` for
  6.12.122 and 6.12.117, signed with DKMS's key, and loaded it: `/dev/apex_0` (root's, 0600), status
  ALIVE, 52 C; no initramfs was made. The run wrote 307 MiB to the SSD, most of it the headers, the
  builds and apt's lists. A second run: 30 s, "it has a driver", the same `dkms status` and no new
  file in `/usr/src`, `/var/lib/dkms`, `/lib/modules` or `/etc/apt`; the rest of `install.sh` wrote
  100 MiB (apt's lists and the release images' pull). After a reboot (the owner's yes) udev loaded
  apex by itself: `/dev/apex_0` ALIVE, `unos` active, health 200 over HTTP and HTTPS.
- Not checked on a host: Secure Boot on and the MOK enrolment, Ubuntu, ARM64 boards and Armbian's
  headers.

### 2026-12-19: the Raspberry Pi's kiosk keeps its sound when the TV comes on (device.kiosk-pi400-hotplug, ADR-0523)

- The owner: "the sound is gone". The player played to `vc4hdmi0`, and the remote's volume was at 100 % and not
  muted. But debugfs's `hdmi0_regs` showed `HDMI_SCHEDULER_CONTROL` 0x000cb008: `MODE_HDMI` was clear, so the port
  was in DVI mode, with no AVI infoframe sent. The screen had been turned on with Power at 13:33, with an HDMI event
  from the TV during the blank before.
- The cause, in the Raspberry Pi kernel's `vc4_hdmi.c` (6.18): a detect that reads the hot plug low clears the
  EDID and `is_hdmi`, and the next modeset picks DVI from it. Nothing redoes the modeset when the hot plug comes back.
- A screen off and on brought the sound back (0x000cb00b). Two such cycles, with blanks of 8 s and 35 s and the TV
  left alone, stayed HDMI.
- The fix: `start()` in `tv/k1-tv-host.sh` sets the port's bit in vc4's `force_hotplug`, and test_tv_kiosk.py
  checks it. On the Pi, the parameter was set by hand and the new host script was installed
  (`/usr/local/sbin/k1-tv`).
- The review in a fresh context checked the kernel's paths and the bit of each port, and found two races at the
  first start. With no port found connected, HDMI-A-1 would have been kept for good: now none is kept. A hot plug
  back between `watch`'s check and the write would have stayed ignored and disconnected: `start()` now writes
  `detect` to the port's status file after the write. Both are tested. The ADR now states that the HDMI mode needs an
  EDID read at the probe, which the Pi's file always gives.
- The reboot check: after `systemctl reboot` at 14:14, the host script had set `force_hotplug` to 1, the port was
  connected and in HDMI mode (0x000cb00b), and the kiosk had started. Then the owner turned the TV off and on with
  its remote and the Pi's screen off and on with Power: the sound stayed, the port was still in HDMI mode, and the
  kernel logged no HDMI event. The owner's passwordless sudo on the Pi was removed afterwards.

### 2026-12-19: YouTube on the Raspberry Pi plays a resumed video (device.kiosk-pi400-resume, ADR-0522)

- The owner reported that YouTube on the Pi 400 did not play videos they had started on other
  devices, while videos from their start played. With the owner's passwordless sudo back on the Pi
  for this work, the cause was found by hand on its display, with a trace of the page's MediaSource
  appends and GStreamer's log: the resume is a seek 5.7 s into a 7 s fragment of a 1080p50 video;
  WebKit 2.48 seeks to the exact time, the Pi's H.264 decoder needs about 5 s for the frames before
  it, and YouTube appends that fragment again every one or two seconds, each time starting the
  decode over. The seek never ended: a black screen, the sound card prepared and not running.
- `tv/yt-seek.js`, loaded by `k1ext.c` when `K1_TV_KEYFRAME_SEEK` is 1 (`Dockerfile.bcm2711` only),
  reads the keyframes from the fMP4 boxes YouTube appends and moves a seek more than 0.5 s after a
  keyframe on to the next one, or back to the one before. `fastSeek` was tried first and stalled the
  same way.
- Checked on the Pi's display with the script put into the running container: the owner's 58-minute
  video resumed at 2974 s went on at 2975.34 s and played, with sound; two other partly watched
  videos resumed; scrubbing forward and back during playback played on. Then on the image built on
  the Pi by `deploy/kiosk.sh apply` from a clone of the branch (ef78190): a video from its start
  played, a scrub of 21 minutes forward played on, and that video resumed at about 21:40 and played,
  as did two other partly watched ones. Once, a reopened video stayed on YouTube's grey placeholder
  of the player page, with no player response logged for it; reopened, the videos played. The Pi
  keeps the branch's image, the one this change merges.
- Tests first: the script's tests in `test_tv_kiosk.py` and the gating test failed before it existed.
- A review in a fresh context (ADR-0017) found seven points, all fixed with a test that failed
  before: several fragments in one append gave one keyframe; a `moof` cut off by an append's end
  gave a keyframe a frame early; the keyframes were of the first open MediaSource, not the
  element's; the page's own small changes of the time were moved, and its seek back to the time
  moved away from would have been moved again; a stale `seeked` could drop a new seek, and a
  missed one leave it pending during playback; a resume in the last fragment was never moved; a
  fragment's first sample was taken for a sync sample without looking.

### 2026-12-18: The catalog's Traefik and Linkwarden PostgreSQL pins take the indexes their tags name (apps.pinned-catalog-images)

- The Audit workflow's Catalog image tags job had failed since 2026-12-12 on two tags that their
  publishers moved, left then because the new images were days old. Both had moved once more by
  now: `traefik:v3.7` names v3.7.23 (`sha256:6f1ea4f5...`, built 2026-12-17), and
  `postgres:16.16-alpine`, Linkwarden's database, names a rebuild of PostgreSQL 16.16 on Alpine
  3.25.1 instead of 3.24.4 (`sha256:e7642ac3...`, built 2026-12-16). The owner chose to pin them
  now rather than wait a week.
- Each new index lists the platforms of the old one, linux/riscv64 among them, and the same
  `VOLUME`s (none for Traefik, `/var/lib/postgresql/data` for PostgreSQL). `disk_bytes`, four times
  the larger of the amd64 and arm64 images' compressed layers, is 223 MB for Traefik (was 222) and
  476 MB for PostgreSQL (was 465). An installed Traefik or Linkwarden is offered the update
  (ADR-0408).
- `scripts/catalog-platforms.py record` changed only these two keys; then `tags` and `check`
  passed for all 75 pinned images.

### 2026-12-18: The HDMI kiosk on a Raspberry Pi 400 (device.kiosk-pi400, ADR-0521)

- The owner asked for the kiosk on a Raspberry Pi 400, driven by its own keyboard as well, and set up
  Raspberry Pi OS Lite (64-bit, Debian 13, kernel 6.18) with Docker on it, with a passwordless sudo
  for this work (`/etc/sudoers.d/90-k1-tv-setup`, removed at its end).
- `tv/Dockerfile.bcm2711` takes Debian's packages alone. Raspberry Pi's archive was tried first and
  dropped: its GStreamer handles the HEVC decoder's tiled frames, but WebKit 2.48's DMA-BUF video sink
  garbles them. With that sink off, GStreamer's GL upload shows them right. H.264 and 8-bit HEVC are
  decoded by the Pi's decoders; 10-bit HEVC does not play (GStreamer 1.26 has no format for its frames,
  and libav stutters in WebKit). Cog draws with its GLES renderer, the modeset one giving a black screen.
- Found on the Pi and fixed for every host: the keys reached the hidden console's login, and turning
  tty1's keyboard off did not last, as systemd turns it on with every getty restart (tty63 now, keyboard
  off); an HDMI port's CEC device counted as a mouse and put Cog's cursor on the Writeback's CRTC, which
  froze the display on its first frame (`cog-drm-pi-cursor.patch`, and rc-core is no mouse); logind
  watched the CEC devices' Power (the Power rule now drops rc-core devices' tag).
- An agent's mistake: to get a full modeset, a Power press was injected into the keyboard after the
  Power rule's install with `udevadm trigger`, which had made logind watch the keyboard again. logind
  powered the Pi off, and the owner powered it on. After a boot, logind watches none of the kiosk's
  input devices; `tv/AGENTS.md` now says to reboot after the rule's install, never to trigger.
- Checked on the Pi's display (1024x768: the display gives no EDID on either port): the menu from the
  service's start, the keyboard driving it, a local H.264 1080p30 video through `bcm2835-codec` at about
  15% of one core, a local 8-bit HEVC 1080p30 one through `rpi-hevc-dec` at about 22% with a correct
  picture, YouTube TV as a guest, a search typed on the keyboard and Big Buck Bunny through the H.264
  decoder at about 38%, no cursor without a mouse, tty63 in front with its keyboard off through a
  getty restart, and Power (Fn+F10) turning the screen off and on after a boot. The network entry
  found no guest share on the Pi's LAN. Sound: none, as vc4 drives a display without an EDID as DVI;
  with an EDID forced through debugfs (1024x768, stereo LPCM) and a full modeset, the port ran as HDMI
  and the owner heard a test video's sound. An agent's second mistake: the first edit of
  `/boot/firmware/cmdline.txt`, on the FAT partition, was not synced before the owner's reboot, and
  `fsck.fat` at boot cut it to nothing (the firmware still booted from the old line). It was written
  again from the copy and synced, and the fragment `FSCK0000.REC` removed.
- YouTube chose about 480p for the 1024x768 page. With a 1080p EDID forced the same way, the owner saw
  the picture and YouTube played Big Buck Bunny at 1080p (the decoder's buffers 1920x1088) at about 72%
  of one core, and the owner chose it. The Pi loads it at boot: `tv/test-tools/make-edid.py 1920x1080`
  as `/usr/lib/firmware/edid/k1-tv.bin`, and `drm.edid_firmware=HDMI-A-1:edid/k1-tv.bin,HDMI-A-2:edid/k1-tv.bin`
  in `cmdline.txt` (the line before it kept as `cmdline.txt.before-k1-tv-edid`). A display that gives
  its own EDID gets this one there until the parameter goes. After a reboot: 1920x1080, the port in
  HDMI mode, the menu, a clean `fsck.fat`.
- Reboot check (ADR-0018), the owner's reboot and two more: the menu came back by itself, tty63 in front with its
  keyboard off, logind watching none of the input devices, and Power from the keyboard (Fn+F10) and
  through an HDMI port's CEC turned the screen off and on, the Pi staying up.
- Tests first: the Pi's branch of `start()`, the sound, the cursor, `is_rc`, the console's ioctls, the
  recipe's ranks and renderer, the Power rule and `kiosk.sh` on a fake Pi failed before the change.
  `make check` passed but for the two tests of `test_request_limits.py` that want the lock file's uvicorn.
- A review in a fresh context (ADR-0017) found no fault for the boards or the PC, and six points, all
  fixed: the shared host pieces' checks on the boards and the PC were not asked for (ADR-0521's
  Consequences and a step of the ledger now ask for them); the Pi's cursor patch was not in the test
  of the patches; the made-up EDID had no home (`tv/test-tools/make-edid.py`, with a test); a local
  missing in `start()`; texts on the Pi suspending, the PC's Power, `kiosk.sh update` and
  `asound.conf`. Its doubt about `udevadm trigger` is answered by the Pi's journal: logind logged that
  it watched the keyboard and the CEC devices right after a trigger, with no current tag on them.

### 2026-12-13: An update of UNOS brings the HDMI kiosk with it (deploy.kiosk-updates, ADR-0520)

- The owner asked why a fix such as ADR-0518's gets no patch release. A release publishes the two
  images of UNOS alone, so a tag would have brought the boards nothing. ADR-0520 compares the ways; the
  owner chose the build on the host at the end of the update.
- `deploy/kiosk.sh apply` builds the kiosk image from the release's `tv/`, installs the host pieces that
  changed, restarts the kiosk once and puts the old one back when the new one does not stay up.
  `deploy/update.sh` starts it last, in a unit of its own. `kiosk.sh update` is the kitchen PC's.
- The recipes lost their `# syntax=docker/dockerfile:1` line, which fetched a moving tag at every build.
- Tests first: `TestUpdateScriptStartsTheKiosk` and `TestKioskScript` of `test_deploy_scripts.py`, with
  fakes of docker, systemctl and systemd-run, failed without the change; six deliberate faults in
  `kiosk.sh` each fail some of them.
- `kiosk.sh` also ran against the real Docker of the owner's Mac, with an image from scratch and fakes of
  systemctl: first install, unchanged, a change outside the image, a change in it, one that does not stay
  up, and the run after that. Its first version ended with `docker image prune -f`, as update.sh does, and so
  removed about 36 untagged images of other projects there. It now removes only `k1/cog` images of its
  own, with a test.
- A review in a fresh context (ADR-0017) had nine findings, all fixed, the first six with tests: `update`
  moved UNOS's own checkout while UNOS was stopped; a run cut off by the power or by Docker left a kiosk
  that nobody had seen run as installed; the way back one release built the image again; the build's output
  went to the journal; a needless error line in a rollback; nothing checked that `kiosk.sh` is executable;
  tests that let faults pass; no written way to look at a fix on a board before its tag; unfinished text.
- On the final tree `make check-fast` passed, and `make test` passed but for two of `test_request_limits.py`,
  which want the uvicorn of the lock file and find an older one on this Mac. In the `make check` before the
  review's fixes `test_lifespan_reconciles_pools` hung as it shut down; it did not again (it has hung so on
  `main`'s code). The web UI's part of `make check` did not run: this worktree has no packages of it, and
  nothing of it changed.
- No host was touched: the boards and the PC still get their kiosk by hand until a release has this.

### 2026-12-13: The kiosk's loudness jumps and black screens, and the PC's missed reboots (device.kiosk-youtube-faults, device.kiosk-pc, ADR-0518, ADR-0519)

- The owner reported that the kitchen PC's sound jumped to its maximum, mostly at the first video after a
  wake, until the volume key was pressed, and that YouTube had stopped on a black screen until Home.
- The volume: playbin took the sink's `volume` element as its own and wrote the page's volume over the
  remote's level. Reproduced on a bench with GStreamer alone, then on the PC with YouTube.
- The black screen: Cog crashed at 11:53 and 12:34 (Moscow time), when Mesa dropped a spare frame
  buffer, and WebKit's page process kept the display from the next Cog. Both reproduced on the PC.
- Found on the way: the PC did not wake for a scheduled reboot, and the remote had to wake it. logind
  drops the reboot at the sleep timer's suspend, before the hook can read it, so no alarm was set.
- Installed on the PC with the owner's temporary sudo, removed since: the new image (89fb322eafe5; the
  old one stays as `k1/cog:2026-12-04`), the host script and the files of `tv/pc/` as they are here, but
  for comments and its own `k1-tv-local.conf`. The files replaced are in `/var/backups/k1-tv-2026-12-13`.
  Its SSH, firewall and sudo settings are as they were.
- Checked there: ADR-0518 and ADR-0519, Consequences, and a reboot (ADR-0018): no failed unit, the menu
  up, the watchdog on. Not checked: the sound by ear, and a reboot at 04:00 for a real update.
- The image for the BPI-W3 was built up to its stage of Cog, on an arm64 Mac; neither board was touched.
- `supervisor/tests/test_tv_kiosk.py`: the sink's elements, the loop and the hook, eight new cases that failed
  first, and the new patch in the lists of patches.
- `make check`: lint and the backend tests passed but for two of `test_request_limits.py`, and the web
  UI's part did not run: the packages on this Mac are older than the lock files of `main`.
- A review in a fresh context (ADR-0017) found no fault in the main claims; from it, the texts on what the
  patch does on each board and on when logind drops a reboot, and the test that the hook clears the old
  alarm first. Left, with the reason: Cog destroys its GBM device twice as it exits, which is upstream's,
  was so before and has not crashed here; a suspend by hand between 03:57 and 03:58 may miss that night's
  reboot, and the next night has it; ADR-0519 changes one rule of ADR-0513 without superseding the whole,
  as ADR-0516 did.

### 2026-12-12: v0.1.5 released (deploy.release-images)

- Tagged on ec3294ec after its CI passed, Build Check included: what came since v0.1.4 is the kiosk
  in `tv/`, the SpacemiT K1's power cycle (ADR-0514), the day's dependency updates and Alpine's
  fixes in the web UI's image (ADR-0517). `make check` and `make e2e-local` had passed on the
  updated dependencies (2c4c49cb).
- `release.yml` (run 49019334369) took 69 minutes, 57 of them the riscv64 wheels, whose key had
  changed (cryptography 51.0.1 and bcrypt 5.1.0 among them). It published the GitHub release,
  Latest, with `unos-supervisor` and `unos-webui` 0.1.5 for linux/amd64, linux/arm64 and
  linux/riscv64 on GHCR; both manifests read without credentials.
- On the arm64 Lima VM `unos-host`, `deploy/update.sh` pulled the images and went from v0.1.4 to
  v0.1.5 in 54 seconds. After a restart of the VM the `unos` unit started v0.1.5 with no pull and no build,
  and the web UI answered over HTTPS.
- Not checked: v0.1.5 on either board, both powered off, so its riscv64 images have not run on a
  K1; and on amd64.

### 2026-12-12: The web UI's image takes Alpine's fixes at its build (ci.container-image-scanning, ADR-0517)

- The weekly image scan failed on 2026-12-07 with 7 fixable high findings in busybox, ssl_client,
  libcrypto3 and libssl3 of `caddy:2-alpine`; the supervisor's image was clean. `webui/Dockerfile`
  now runs `apk upgrade --no-cache` first in its last stage, as the supervisor's image does with
  Debian's packages (ADR-0507).
- The scan of the branch (run 49013365443) found no Alpine package any more, but a new high finding
  in Caddy itself: klauspost/compress 1.20.1 (CVE-2026-116591, a crash while decoding zstd, which
  nothing in the Caddyfile does). No Caddy image with the fix is published: `.trivyignore.yaml` leaves
  it out until 2027-01-12.
- Two older entries there, for Caddy's golang.org/x/net and Go, expire on 2026-12-21: the scan fails
  again then unless a newer digest of `caddy:2-alpine` has come.
- The same run's catalog jobs failed on ghcr.io's rate limit (HTTP 429), and on two tags that their
  publishers moved, traefik:v3.7 (now v3.7.22) and postgres:16.16-alpine (now on Alpine 3.25). The
  pins still work; the new images were 2 to 4 days old, so they wait for the monthly pass.
- The dependency updates of the same day came in one branch: Dependabot's #134, #136, #138, #139 and
  #140 as they were, and filelock 4.3.0 in `.github/lint-requirements.txt` by hand, as #137 dropped
  the pin of pip there. cryptography 51 raises ValueError for a certificate with an empty list of
  names: pinning such a REST server's certificate for off-device copies answered 500, and answers
  again that the certificate does not name the host.
- Review in a fresh context (ADR-0017): the finding in Caddy and the ValueError came from it. Left,
  with the reason: the new Python digest makes the next deploy of unreleased code to a board pull the
  base and run apt-get and pip again; a release's images are pulled instead.

### 2026-12-12: The kitchen PC's freezes: the suspects off, and a watchdog that resets it (device.kiosk-pc-freezes, ADR-0516)

- The owner reported that the kiosk's PC had frozen several times in YouTube, with no key working,
  until its plug was pulled. Its journal ended without a panic or a lockup report on 2026-12-11 at
  01:56 and on 2026-12-12 at 12:35 and 19:33 (Moscow time), the last while it was being examined,
  with the menu idle and the Wi-Fi card's ASPM just switched off by hand. Memory, CPU load
  and the graphics driver showed nothing. The cause is not proven: the last freeze's steps, repeated
  for 5.5 minutes with the deep idle states on, did not freeze it.
- Installed on the PC, then brought into `tv/pc/` at the owner's word: the CPU idles in C1 only, the
  card's ASPM and deep power saving are off, the Super I/O's watchdog (`it87_wdt`) is pinged by
  systemd and off during a suspend, a hard lockup panics, and the sleep timer is 10 minutes instead
  of 30, as the owner wants the PC to sleep and use as little energy as it can.
- The first watchdog tried, the chipset's `iTCO_wdt`, was active in the third freeze and did not
  reset the PC. Left without pings its time left stayed at 9 s for 90 s, so it never counts on this
  board. The Super I/O's reset the PC when left without pings.
- Checked on the PC: ADR-0516, Consequences, with the energy that C1 costs. Its SSH, firewall and
  sudo settings are as they were.
- `supervisor/tests/test_tv_kiosk.py`: nine new cases, and the list of the PC's files; those
  written before the review failed before the files were there.
- A review in a fresh context (ADR-0017) found, and this change fixes: the service armed whatever
  watchdog came first, the chipset's dead one included (it now fails then, a test failed first; the
  PC's copy lacks this); tests that passed on a wrong D-Bus path, a unit that never starts and any
  sleep timer; and, in the docs, checks not made that were not named, and the fact that the third
  freeze came with the card's ASPM off.

### 2026-12-12: The test of two events sockets no longer hangs on its database's first connection (testing.ws-first-connect-hang)

- `test_two_sockets_get_one_sample_taken_off_the_event_loop` of `test_ws_auth.py` hung in all three
  Unit Tests runs of pull request #134 until the 15 minutes of ADR-0492 ended it. Its two sockets
  run in two event loops and share one engine, which SQLAlchemy sets up on its first connection
  under an asyncio lock: released in one loop, it does not wake a waiter in the other. It hung when
  the second socket took the lock first.
- The fixture `ws_db` now makes that connection before a test opens a socket. With the order that
  hung forced by a plugin outside the repository, the test hung in 3 of 3 runs before and passed in
  3 of 3 after. The product makes its first connection in `init_db`, before the first request.
- Not explained: why #134 hung each time and the other pull requests did not. A race decides the
  order, and #134 changes only the Python image of the Dockerfiles, which Unit Tests does not use.
- The two tests of `test_api_times.py` that kept Unit Tests red beside it are fixed in
  `testing.date-bound-tests` (below).

### 2026-12-12: Two tests no longer fail once a stored date is 30 days old (testing.date-bound-tests)

- Since 2026-12-07 two tests of `test_api_times.py` failed on main and in the CI job Unit Tests of
  every pull request, with a 403: "Two-factor authentication is required". They store a requirement
  that starts on 2026-11-07 with a grace period of 3650 days, and the code holds it within 30
  (ADR-0386), so it ended by the real clock. The product is right; the tests now judge the
  requirement at the day after its stored start (`requirement._now`).
- Both pass with the process's clock 400 days and 10 years ahead. The whole suite with the clock 400
  days ahead shows no other test that a date of its own fails: its 4 other failures come from the
  method, since the files' times and Node.js kept the real clock.
- `make check` passes. A review in a fresh context (ADR-0017) found nothing to fix.
- Seen on the way, not changed: `test_lifespan_reconciles_pools` of `test_pool_persistence.py`
  sometimes hangs in the app's shutdown until the 15 minutes of ADR-0492 end it, on main's code
  too: 1 of 12 runs of the file beside another run.

### 2026-12-06: The btrfs check passes again: its supervisor starts no move of the runner's Docker (ci.btrfs-loop-device-tests, ADR-0515)

- The job **Storage on btrfs loop devices** had failed since 2026-11-23. It runs only for pull
  requests that change storage, and its failures went unread: on the pip updates of pull requests
  #126 (2026-11-28) and #133, and on a run by hand on main (run 47336386060, 2026-12-04), each time
  with 10 steps passed and 4 failed.
  The cause is ADR-0487: Create Pool of a host's first pool moves Docker's data onto it, and on the
  runner the job's pool is the first. The move stopped the runner's Docker, so step 11's Delete of
  the restored copy answered 503, and the clean-up's Forget answered 409 for a pool that holds the
  move.
- `btrfs_loop.py serve` now also replaces `docker_data.after_pool_created` with a function that
  starts no move, as it replaces the two functions of `src.storage.disks`. It reads the function
  first, so a rename stops it at its start. Step 5 expects the answer's `docker_move` to be null.
  The three new tests of `test_btrfs_ci.py` failed first.
- Run 47636624137 of the workflow on the branch (2026-12-06, 41 s): all 13 steps passed, step 11's
  delete and step 12's Forget included, ending with `scenario btrfs: OK, 13 steps passed`.
- Review in a fresh context: no defect. Fixed: the ADR's citation (ADR-0358, not ADR-0344, for
  the copy's delete, also in `docs/TESTING.md`) and history (pull request #126 failed too), a seam
  that did not fail fast on a rename, and a step 5 that passed without the field.

### 2026-12-04: The kiosk's search scans port 445, and the kitchen PC's kiosk comes into tv/ (device.kiosk-shares, device.kiosk-pc, ADR-0512, ADR-0513)

- At the owner's word ("add the scan and merge", in translation), `k1-media.py` also tries every
  address of the LAN on port 445 during the 1.5 s that it waits for mDNS's answers: at most 64
  at a time, each for 0.3 s, so that a /24 takes 1.2 s at most. A host found by its port alone is
  named by the first label of its address's name in DNS, else by its address; the lookup starts
  as soon as its port accepts. ADR-0512 is refined in place, since it was not committed.
- Run from the workstation on the LAN against its /24: 1.5 s for the search, three hosts on
  port 445, among them the BPI-F3, which answers no mDNS query (Home Assistant holds port 5353 of
  its address). The F3 serves no guest share and refuses the guest (`smbutil view -G`), so the
  kiosk does not list it (ADR-0339). The BPI-W3 did not answer on port 445 there.
- The same run found a bug of the mDNS search: a send blocked while the socket's buffer was full
  of queries to addresses that the neighbour table could not resolve, so that the search did not
  end. It cannot happen in the container, whose packets leave through the bridge, but the queries'
  sends now get half of the 1.5 s at most, so the answers to the ones that left are still read.
  A test failed first.
- The kitchen PC's kiosk (ADR-0513), set up on 2026-12-03 outside the repository: `Dockerfile.x86`,
  `cog-drm-x86-cursor.patch`, the PC's branch of `k1-tv-host.sh` and its sleep timer, `k1-tv.sh`'s
  sound device, `k1-keys.py`'s Power for the host and `/data/input`, `yt-keys.js`'s refusal of
  HDR, the host files of `tv/pc/` and the screenshot tool of `test-tools/`. The host script and
  `k1-tv.sh` were merged three-way with this branch's `K1_TV_LAN`: the merged host script is the
  one installed on the PC and checked there with the shares. Changed when they came in: the
  drop-in names `/srv/k1-tv/videos` instead of the PC's user's Videos folder, `20auto-upgrades`
  says where it is installed, and `start()` declares its two new variables local.
- `supervisor/tests/test_tv_kiosk.py` gained 40 tests, now 220: the scan (found, refused, its
  limits and its end with a fake connection, the DNS names and a lookup too slow), a send that
  cannot leave, the three recipes, each patch of Cog against the lines it names, the PC's branch,
  the sleep timer on a fake clock (no display, nothing played, a key, a login, a reboot due, a
  wake, the boards), the PC's host files and the HDR answers. The scan's tests failed before the
  scan; the PC's were written after its code.
- A review in a fresh context (ADR-0017) found, and this change fixes:
  - one blocked send took the whole wait, so that no answer was read: the sends' half of the
    wait, above (a test failed first);
  - the sleep timer's 60 s after a wake counted from the return of `systemctl suspend`, which
    comes before the host sleeps: a wake is now told by a jump of the clock of more than 10 s
    between two turns of the loop (a test failed first);
  - the RTC's alarm of a reboot cancelled since an earlier suspend stayed set: the hook clears it
    at each suspend;
  - Cog's cursor framebuffer took any side above 64, which i915's cursor planes refuse: it is
    now 64, 128 or 256, the smallest that holds the arrow at the display's scale;
  - ADR-0512 said the list comes no later than with mDNS alone: DNS can add 0.5 s, and the
    hosts' shares are checked one host after another;
  - the tests' LAN addresses are of 198.18.0.0/15 (ADR-0498).

  None of these fixes has run on the PC. The DNS names were not seen in the container: from the
  workstation, the router answered NXDOMAIN for every host of the LAN.

### 2026-12-03: The kiosk's video menu lists the LAN's guest shares (device.kiosk-shares, ADR-0512)

- At the owner's request ("New feature, separate thread. In the menu where you choose files, add a
  choice of network shares. Without a password. With the standard guest credentials, if SMB needs
  them", in translation), for the kiosk on the Ubuntu mini PC, which has no pools: the list of
  videos (`tv/www/videos.html`) starts with an entry for the network. It lists the hosts of the
  LAN that announce SMB and have a share that opens as guest, then their shares, folders and
  videos, played as the pools' are. ADR-0512 records the design, the agent's decision.
- How (ADR-0512): `k1-media.py` sends a unicast mDNS query for `_smb._tcp.local` to every other
  address of the host's LAN, which `k1-tv-host.sh` passes as `K1_TV_LAN` and `k1-tv.sh` gives it
  as `--lan`. avahi-daemon answers by unicast, through the host's NAT, so the container stays on
  Docker's bridge. Checked before the design from the mini PC: two NAS answered, and
  the router's DNS answer on port 5353 is told apart. The shares are read through libsmbclient
  (`python3-smbc`, added to both final stages) as the user `guest` with an empty password. Paths
  `//ADDRESS/SHARE/...` reach only a host the last search found and a share that opened as
  guest, with ADR-0511's names hidden in any case, only videos and the `.srt` beside one. NFS is
  not supported.
- `supervisor/tests/test_tv_kiosk.py` gained 92 tests, now 180: the network's lists, refusals,
  ranges and subtitles over a fake SMB layer, a host gone in the middle of a video, the answers'
  parsing, the search as a UDP exchange on the loopback, the SMB layer against a stand-in of
  `python3-smbc`, `main()` with and without the network, `start()`'s `K1_TV_LAN` with a fake
  `ip`, `k1-tv.sh`'s argument and both recipes' `python3-smbc`. They failed on main's files, and
  each check of the refusals, the search's filters, the share list and the subtitles' size fails
  on a mutation of it.
- The review in a fresh context found, and the change fixed: a host gone since the search held
  the server 20 s (libsmbclient's wait for a connection, tried again on NetBIOS's port 139),
  now port 445 only after a 1 s check of the port; a LAN of up to 1024 addresses swept, now
  256; `main()` that failed without `python3-smbc` and built the client without a LAN; a path's
  host and share read from two searches; a traceback for each host gone in the middle of a
  video; and in `videos.html` the folder before the search that stayed choosable while it ran,
  a failed fetch that left the list as it was, and an older list that could win after its JSON.
  Recorded, not fixed: a DFS link that leads to a server the search did not find (ADR-0512's
  consequences, under the same rules), and no test runs `videos.html`'s script, which the
  check on the display covers.
- On the mini PC's display, the first image found no share: libsmbclient 4.22 refuses every
  call with EINVAL while `optionNoAutoAnonymousLogin` is set, the guest's sign-in included. The
  option is gone (ADR-0512), and the stand-in of `python3-smbc` refuses as libsmbclient does
  while it is set.
- Checked on the mini PC's display with the second image, the remote's keys sent by `k1key.py`
  and the page's `k1-video:` lines in the container's log: the network's list in 1.6 s with one
  host, a Samba server of the LAN, its two shares that open as guest, a share's folder of 46
  entries, a 1080p x264 film played at 24 frame changes per second of the display's plane (the
  film's rate) with the sound running in real time, seeks of +30, +60, -10 and -60 s, the place
  kept after a stop, and Back from the player up to the folder, the share, the host, the
  network's list, the pools' root and the menu. `k1-media.py` read the share at 98 to 155 Mbit/s,
  eight times the film's rate, and a seek's first 64 KiB in 62 ms. Another NAS of the LAN
  answers the search but lists its shares to no guest, so it is not shown.
- Not found: the BPI-F3. It announces SMB, but Home Assistant on its host's network binds port
  5353 of the board's address, and the kernel gives the unicast query to that socket, not to
  avahi's (ADR-0512's consequences). The BPI-W3 announced no SMB to the LAN at the check. So the
  entry's first step holds for no UNOS board yet, and it stays `passes: false`: how the search
  should find such a host is the owner's decision (Open owner actions). Neither board runs this
  change yet: the host script and the image reach a board when the owner installs and rebuilds
  them, and then a reboot check on each board (ADR-0018).

### 2026-12-03: The HDMI kiosk comes into the repository as tv/ (device.hdmi-kiosk, ADR-0510, ADR-0511)

- At the owner's word ("commit, push and merge everything related to the kiosk", in
  translation; "unos, via a PR"), the kiosk's sources, which lived only in a session's scratch
  folder and in the boards' build folders, became `tv/`: the two image recipes (the K1's with
  Bianbu's VPU and GPU userspace, the RK3588's with MPP, gstreamer-rockchip, libmali and Cog's DRM
  platform rebuilt, each pinned by its commit), the scripts and pages of the container, the host's
  `k1-tv-host.sh`, `k1-tv.service` and `k1-tv-power.rules`, and three test tools that are never
  deployed. `tv/AGENTS.md` describes them; ADR-0510 records the kiosk, the 4K choice, YouTube's
  capability answers, the host pieces and the security notes.
- Changed against what the boards build: the base images pinned by tag and digest (ADR-0305),
  `debian:trixie-slim@sha256:8aa5a7bf…` and Bianbu's `2.3.5@sha256:d7ac5b52…`, read from the
  registries that day, where the boards' builds took the tags, so a board's next build may start
  from a newer base; lint fixes only (ruff: imports one per line, files opened with `with`, a
  lambda made a def, a parenthesised `and`; shellcheck: two directives on the counts of the build's
  log; the test tools reflowed; a docstring note in `drm-shot.py`); one comment of `k1-tv.sh` in
  English; the recipes' build arguments removed. `make lint` now checks `tv/`.
- The review in a fresh context (ADR-0017) found that the container's read-only view of the pools
  held Docker's data root, with UNOS's secrets, and the apps' folders, open to WebKit without its
  sandbox, and that `k1-media.py` served what its lists hide and a `.srt` a link led out of the
  pools. A second review of the fix found that a newline in a folder's name at a pool's top made
  an option of `docker run`, and that the copies of a snapshot's restore (`restore_*/apps`) and
  the volumes' own `.unos-iscsi`, `.snapshots` and `.unos-trash` stayed in view; and that
  `k1-media.py` served any file and answered any `Host`; a third, that an off-device restore keeps
  full paths, so its `apps` lands six levels down. Fixed, the agent's decision (ADR-0013,
  ADR-0511): `k1-tv-host.sh` covers every folder named `.*`, `apps`, `lost+found`, `restore_*` or
  `restored-*` down to four levels below the pools with an empty read-only tmpfs, the names passed
  from `find` with NULs into an array, and refuses to start when one cannot be covered or the walk
  fails; `k1-media.py` refuses those names at any depth, anything a link leads out, a file that is
  no video and another `Host`. Its natural sort no longer fails on a digit that is no number
  (`1²2`). These changes of behaviour have not run on a board. Also fixed from the review: the tests made exact (below),
  maintenance.md's pass of the base images names `tv/` as its exception, ADR-0510 says the BPI-F3
  gets H.264 up to 1080p, the RK3588's RGA node and that WebKit's fixes come only with a
  rebuild, and `tv/AGENTS.md` gives the install commands with their modes.
- `supervisor/tests/test_tv_kiosk.py` (88 tests) runs `k1-media.py` against a pools folder of
  its own (listing, ranges, subtitles, ADR-0511's refusals and its Host check), runs
  `k1-tv-host.sh`'s start with a fake docker and checks every argument of its `docker run` (a name
  with newlines, a failed walk and a media root with a trailing slash included), and its stop and
  usage; it runs
  `yt-keys.js`'s capability answers with node and reads the unit, the udev rule's order and lines
  and the recipes (each edit of a fetched file checked in the same step). The tests of the
  reviews' changes failed on the handoff's files, and on a mutation of the fix each (four levels
  cut to two, `apps`, `restore_*` or `restored-*` left out, a failed walk ignored, the names passed
  as text, the trailing slash kept, the Host check, the video check, the restored copies and the
  depth of k1-media's rule removed); the others came after the code, and each
  fails on a mutation of what it checks. `test_tv_kiosk.py` reads `tv/AGENTS.md`, so the
  workflow's Docs and Ledger job runs it too (`.github/workflows/test.yml`, docs/TESTING.md).
- The ledger's id is `device.hdmi-kiosk`, not the branch's name: a ledger id's category is one of
  the ADRs' areas (ADR-0001), and the kiosk is the boards'. Nothing ran on either board.
- `make check` passes on the branch, and the pull request's CI runs it again (ADR-0462).
- Dev device: the W3 runs the kiosk beside the release v0.1.4 (Dev device); the BPI-F3 too, its
  current `yt-keys.js` built but not yet watched, as its display was on the W3; both with the
  handoff's host script and `k1-media.py`. Next: the owner installs and rebuilds from `tv/`, then
  the reboot checks of both boards and that look (Now, Next 3).

### 2026-12-02: A reboot of a SpacemiT K1 is a power cycle (storage.nvme-power-cycle-on-k1, ADR-0514)

- The F3's Kingston A1000 had twice not answered its probe after a warm reboot (2026-11-24 and
  2026-12-02: "QID 0 timeout", "probe with driver nvme failed with error -4"), leaving the pool
  `data` and Docker down; a PCI rescan did not help, a cold power cycle did. `configure_spacemit_k1`
  of `deploy/install.sh` now writes the systemd-shutdown hook
  `/usr/lib/systemd/system-shutdown/unos-k1-power-cycle.shutdown`: at a reboot it waits for the
  other hooks (at most 30 s, zombies counted as ended), syncs, sets the alarm of the PMIC's clock
  (`spacemit-pmic-rtc`) 120 s ahead and runs `systemctl poweroff --force --force`; otherwise, or
  when the kernel does not take the alarm, the reboot stays warm. `uninstall.sh` keeps it and names
  it. The owner chose the margin (120 s, after the review showed 60 s too short for a drive that
  stops answering during the shutdown), every K1, and that uninstall keeps the hook.
- On the F3, the hook written by the branch's `configure_spacemit_k1` sourced without `main`
  (SD MiB 0.129 and 0.082), then three `systemctl reboot`s at the owner's word for each: each
  powered the board off and on by itself, SMART Power Cycles 1,561 → 1,562 → 1,563 → 1,564 with
  Unsafe Shutdowns at 108, the pool mounted, Docker and UNOS up, `check.sh` OK. The kernel started
  145 s after the request with 120 s of margin; SSH about 6 minutes after it.
- Review in a fresh context: three RISKs and four NITs, all fixed (the entry's notes). Left, with
  the reason: the board stays off if the kernel's device shutdown outlasts 120 s or the PMIC does
  not power it on; no drive hung during the tests, so the hook never power-cycled a hung one.
- Seen beside it, not this change's: after each power cycle the F3's system clock was about
  343 s behind its RTC, which was right, until systemd-timesyncd synchronized (6.5 minutes after
  the shutdown, its IPv6 servers timing out first). `fake-hwclock-load` set the clock back to the
  time `/etc/fake-hwclock.data` saved at the shutdown, after the kernel had set it from the RTC:
  the board's `/usr/sbin/fake-hwclock` loads when `[ "$FORCE"x = "false"x ] || [ $NOW_SEC -le
  $SAVED_SEC ]`, so always under its default `FORCE=false`. Warm reboots lose their own minutes
  the same way. The power schedule (ADR-0407) refuses an RTC more than 5 minutes from the system
  clock until then.

### 2026-11-28: Both boards run the release v0.1.4 (ADR-0508)

- At the owner's word ("Yes, switch them"), each board's `/opt/unos`, synced by `deploy.sh` and no
  git workspace of GitHub's repository, became one with no file changed: its origin set to
  `https://github.com/und3f1ned/unos.git`, the commit it ran (8038359d) fetched and checked out with
  `git checkout -f`, `git status` empty (SD MiB 44.121 on the W3, 41.656 on the F3). Then
  `deploy/update.sh v0.1.4`: the images from GHCR, the backup in `/var/lib/unos/backups`, the images
  that ran tagged `:previous`, the restart and the health check (SD MiB 6.730 and 7.223; the F3's
  riscv64 images pulled, nothing built). Both boards' backups by `deploy.sh backup` came first.
- On both: `/updates/current` v0.1.4, `UNOS_RELEASE=v0.1.4` in the supervisor, `/updates/progress`
  `install_unavailable` null, so System > Updates installs releases there; `check.sh` OK (on the F3
  a first run a minute after the restart reported problems, the next OK); the apps ran on (Immich
  and Transmission on the W3; Frigate, Home Assistant, k1det and Mosquitto on the F3). After a
  reboot from the API (UNOS healthy 71 s after the W3 answered SSH again, 62 s on the F3), the same, with
  no image pulled or built since the boot.
- `deploy.sh` keeps its use: a deploy of unreleased code makes a board a dev build again, which
  `update.sh` refuses until `git checkout -f` and the next release (ADR-0508, `deploy/AGENTS.md`).
  The W3 started UNOS by the containers' restart policy then, without a `unos` unit.

### 2026-11-28: The W3 gets the unit of install.sh (ADR-0509)

- At the owner's word, install.sh's own `check_compose_wait`, `generate_secrets` and
  `create_systemd_service`, from the release's script in the W3's checkout without its `main`,
  made `/etc/unos/secrets.env` and `unos.service`, the F3's unit line for line, and enabled and
  started it; no container was recreated (SD MiB 0.461). After a reboot from the API the unit
  started both containers (Result success), `check.sh` OK, Immich and Transmission ran.

### 2026-11-28: v0.1.4 released; v0.1.3's run stopped at its image scan (ADR-0507)

- Before the tag, `make check` failed on main f4469c48 in the standby tests: their set-up times,
  fixed at 2026-11-23 and 24, had grown three days old against the real clock, so each test that
  read it found `standby_copy_old` besides what it expected. They are now an hour before the clock
  the code reads (a18602b7). The README names the SD standby and System > Updates (ddc399af).
- v0.1.3, tagged on a18602b7 after its CI passed: `release.yml` stopped at the scan of the riscv64
  supervisor image, before any push, for libzstd1 1.5.7+dfsg-1 of the pinned base
  (CVE-2026-124851, HIGH), fixed in trixie-security's deb13u1 for all three architectures. Its tag
  stays, with no release and no images (`docs/maintenance.md`).
- Fixed (ADR-0507, 9a71ef31): the system stage of `supervisor/Dockerfile` runs `apt-get upgrade`
  before its installs, checked for each architecture by a test that failed first. `make check`
  12125 passed, CI passed, and the Audit workflow's Image vulnerabilities job passed on both images;
  its Catalog image tags job failed: `traefik:v3.7` names a new digest.
- v0.1.4, tagged on 9a71ef31: the run took 12.5 minutes (the riscv64 wheels' key unchanged) and
  published the GitHub release, Latest, with `unos-supervisor` and `unos-webui` 0.1.4 for
  linux/amd64, linux/arm64 and linux/riscv64 on GHCR, which pull without credentials. On the arm64
  Lima VM `unos-host`, System > Updates offered v0.1.4 to v0.1.2 and installed it in about a minute
  (`unos-update-<time>`, `update.result` success); its supervisor image holds libzstd1
  1.5.7+dfsg-1+deb13u1.
- The tags job's `traefik:v3.7` had moved on to v3.7.20 (built 2026-11-23): its pin takes that
  index, `sha256:8301d6f6...`, with the same six platforms, linux/riscv64 among them, no `VOLUME`
  and the same `disk_bytes` (four times amd64's 55.4 MB of layers), so an installed Traefik is
  offered the update (ADR-0408). `scripts/catalog-platforms.py tags` then reported no moved tag,
  and a fresh-context review that read the registry again found nothing.
- Both boards still run 8038359d's runtime, built on each by `scripts/dev/deploy.sh`; main differs
  from it in `supervisor/Dockerfile`, whose changed layer rebuilds the supervisor's layers at the
  next deploy.

### 2026-11-25: The dashboard's three columns pass after their review (webui.dashboard-three-columns, ADR-0506)

- The fresh-context review that the second pass (ADR-0484) left out found no blocking problem; fixed:
  a classic scroll bar no longer makes the first load's skeleton and the page take different columns
  (`<main>` keeps the scroll bar's room), the Containers card's counts no longer spill the Russian
  label in its narrowest third (a spec that failed first), and the ADR's and the guide's widths.
  `make e2e-local` passes (a change to the layout).

### 2026-11-25: System > Updates on a host installed from a release (system.in-app-updater, deploy.update-script)

- On the arm64 Lima VM `unos-host` (v0.1.1 from install.sh; its origin set from the old mirror to
  GitHub now that the repository is public, which a fresh install has), through the API inside the VM
  as a test administrator of its first-run setup: the tab saw v0.1.2; Install updated to it through
  the unit `unos-update-<time>` with the backup in `in-app-<time>`; Rollback brought v0.1.1 back with
  the backup's database; an install whose unit was stopped while it waited for UNOS rolled back; the
  automatic install of every hour installed v0.1.2 by itself; and after a reboot v0.1.2 started with
  no pull or build. All of `system.in-app-updater`'s steps pass on a release host, and at the owner's
  decision the same day it passes.
- `deploy.update-script` passes: `update.sh` to a release that does not answer in time (127.0.0.1:80
  refused in the VM, `UNOS_HEALTH_TIMEOUT=20`) rolled back with the backup's database.
- Fixed: a rolled-back update's error read "...with v0.1.2.; rolled back to v0.1.1" (361548d4).
- Blocked: the amd64 VM (QEMU) reaches neither GitHub nor GHCR through the workstation's network
  filter, which lets only the arm64 VM through; `deploy.release-images` step (2) on amd64 waits for it.

### 2026-11-25: A pool held by its earlier mount is freed by stopping its containers (storage.mount-after-a-disk-returns, ADR-0505)

- Built from the drills' finding: a pool that the kernel still has mounted while the host mounts it
  nowhere lists its holders (`held_by`), its card names them, and Mount answers 409, or with
  `stop_holders` (the Mount dialog) stops them, waits for the kernel, mounts and starts them again.
  The FakeHost refuses a held filesystem's mount on another device as btrfs does, so each new test
  failed first with the device's 500. Review in a fresh context: BLOCKING fixed, the holders were
  stopped before the Mount's other refusals, which then left them stopped and unnamed (the held check
  now comes last), and a `docker stop` that failed midway lost the names of those already stopped (now
  503 naming them, and a failed pool_mounted audit entry for any failure after a stop); RISKs fixed: a
  timed-out app check no longer lets later holders start unchecked, a holder gone meanwhile is passed
  over, the texts say "most likely" and that Docker may not have answered; left, as ADR-0505 says, the
  lock held during the stops, a holder bound through a link not found, and the narrow race with a
  critical app's move. `make check` and `storage.spec.ts` pass.
- Device check on the BPI-W3 (b7effb45): the stick deleted under a running Uptime Kuma and found again
  through its SCSI host as sdc; the pool listed `held_by` uptime-kuma, Mount answered 409, Mount with
  `stop_holders` stopped it, mounted the pool and started it again (each step 0.016 MiB on the eMMC);
  the same after a reboot. `storage.mount-after-a-disk-returns` and `storage.hot-plugged-disks` (the
  stick listed within 2 seconds, before and after the reboot) pass.

### 2026-11-25: The critical apps' and the way back's drills pass on the BPI-W3 (system.sd-standby-critical-apps, system.sd-standby-failback)

- With the owner's USB stick (Transcend JetFlash 32 GB, wiped at the owner's word) as the test pool `usb` and
  Uptime Kuma 2 on it, D0 to D7 and F0 to F6 ran on the BPI-W3; the entries' notes give each step's
  result and its MiB (the eMMC by `sd.sh measure`, the card and the stick by field 7 of their
  `/sys/block/<disk>/stat`). The owner took the stick out before the standby's run and put it back
  after; every other step went through the API, `scripts/dev/ssh.sh` and the stick's SCSI layer
  (`device/delete` and a rescan). Both entries pass.
- Three defects found and fixed on the way, each with a test that failed first, a review in a
  fresh context and a deploy to both boards (their own Log entries): the stick read standby, so its
  pool was never synced (ADR-0502); the dialog put an hourly interval at 98902 MiB a week (ADR-0503);
  the start reported a pool without its disks mounted (ADR-0504). Also a flaky update test whose fake
  wrote its result in place (53d5dd65).
- Seen, not fixed: a Mount of a pool whose disk came back while an app's container still held its
  earlier mount answered 500 (new entry `storage.mount-after-a-disk-returns`); the card's root runs on
  its generation's clock until NTP sets it, so its first log lines and `standby_ran`'s time are the
  generation's; the return's unit logs to the card's RAM, so its journal is seen only when followed
  live (the second run's showed check to verify).
- `system.alert-events`: ADR-0496's device check passed (a pool created and forgotten between two
  RAID passes, no alert, recorded as released); the entry stays open for the webhook, the banner, a
  degraded pool, a failed SMART test and scrub errors.
- Ended with Uptime Kuma uninstalled and the pool forgotten; its image stays on the data pool. The
  in-app updater cannot be checked on the W3: a dev device deployed by `scripts/dev/deploy.sh` is not
  a release (`system.in-app-updater` step 4 of its device check).

### 2026-11-25: A pool mounted at the start counts only when the host's mounts show it (storage.mount-and-unmount, ADR-0504)

- Found by the critical apps' drill D6 on the BPI-W3: the SD standby, run with the test pool's USB stick
  out, logged "Pool 'usb' was not mounted at startup; mounted it at /mnt/pools/usb" while nothing was
  mounted there: the entry's `nofail` makes util-linux's `mount` exit 0 without the disk. The start then
  also started the pool's apps (Uptime Kuma was created on the card by the standby's start anyway, which
  checks the pool itself). Fixed: after `mount` the host's mounts decide; a missing pool's result is
  failed with `pools.NOTHING_MOUNTED` and its apps are not started. `test_pool_persistence.py`
  `test_a_pool_whose_disks_are_missing_is_not_reported_mounted` failed on 568bd9c5 first; the FakeHost's
  `mount` honours `nofail` now, which changed the error expected for the missing pool of
  `test_mounts_every_entry_the_host_did_not_mount` (still failed). Review in a fresh context: no blocking
  finding; fixed its RISKs: the error names the cause as likely, not certain (`NOTHING_MOUNTED`), a mount's
  own non-zero exit has a test again (`test_a_mount_that_fails_names_its_error`), and the standby's set-up
  checks its card's two `nofail` mounts the same way before it enables its units and writes the chooser
  (`test_a_partition_that_did_not_mount_stops_the_set_up_before_the_chooser`); left, as ADR-0504 says, a
  pool that mounted while its mounts could not be read is reported failed.

### 2026-11-25: The writes a week of a critical app's interval leave out its first copy and images (ADR-0503)

- Found by the critical apps' drill D2 on the BPI-W3: after Uptime Kuma's first sync (588.7 MiB, its
  image's archive 586 of them), its dialog put an interval of 1 hour at 98902 MiB a week, since every
  sync's sectors went into the average. Fixed: the record's `mib` leaves out the first copy and the
  sectors of the archives' step (flushed and read at both ends); the sync's own MiB still counts
  everything. The dialog says that an update writes its image once. `test_standby_apps.py`
  `test_the_writes_a_week_count_neither_the_first_copy_nor_the_image_archives` failed on 5372d86c
  first; the fake card no longer counts a flush as a write. Review in a fresh context: no blocking
  finding; fixed its RISKs, the first copy is no longer measured (no flush right after its rsync) and
  the flushes around the archives may take 600 s, and the API's and the Standby tab's texts of the
  average ("a sync of its changes"); left, as the ADR says, a sample that spans more than one
  interval. The BPI-W3's record of Uptime Kuma keeps its first sync's 588.7 MiB until 8 newer samples
  replace it (no migration, ADR-0207). NITs fixed: the ADR's wording, the Russian text.

### 2026-11-25: A USB stick's power is asked again, not read as standby (storage.disk-spindown, ADR-0502)

- Found by the critical apps' drill D1 on the BPI-W3 (system.sd-standby-critical-apps): the pool `usb`
  on the owner's USB stick (Transcend JetFlash, USB ID 8564:1000) was never synced after Uptime Kuma
  was marked critical, since GET /storage/disks read the stick as standby: it refuses ATA
  PASS-THROUGH, and hdparm 9.65 prints `SG_IO: bad/missing sense data` on stderr, then the zeroed
  sector count as `drive state is:  standby`, with exit status 0. `spindown.pool_sleeps` then passed
  over the pool at every RAID pass.
- Fixed (ADR-0502): a mode that `hdparm -C` prints beside that text, or beside `questionable sense
  data`, is asked again with `smartctl -n idle`, as an EPC disk's; the stick, which smartctl cannot
  open, is unknown (counted as awake). `test_disk_spindown.py`
  `test_a_mode_hdparm_read_without_the_disk_s_ata_status_is_asked_again_with_smartctl` failed on
  04987148 first. Review in a fresh context: no blocking finding; its RISK, that answering unknown at
  once would wake a sleeping disk behind a bridge that answers fixed-format sense (which smartctl
  read before), is why smartctl asks again; its NITs (the second text, the ADR's wording) fixed.

### 2026-11-24: v0.1.2 released; the way back from the SD standby on both boards (ADR-0501)

- v0.1.2, tagged on main ed9ff7ea after its CI passed (131 commits since v0.1.1): `release.yml`
  ran 18 minutes (the riscv64 wheels' key unchanged), and published the GitHub release with
  `unos-supervisor` and `unos-webui` 0.1.2 for linux/amd64, linux/arm64 and linux/riscv64 on GHCR,
  which pull without credentials.
- `system.sd-standby-failback` (ADR-0501), built from the batch with the critical apps: the return
  of the critical apps to their pool copies the card's changes back, keeping each replaced file in
  `{pool}/apps/<app>.before-failback-<time>/`, and the return to the eMMC runs in the transient unit
  `unos-standby-return` after an `fsck.ext4 -n` of the eMMC's root, keeping the card bootable until
  the copy is checked; 47 tests, a fresh-context review with no blocking finding. Gates on the batch:
  `make check` 12109 passed, the standby, critical apps, storage and phone specs 373 passed.
  Deployed with `scripts/dev/deploy.sh all`, the W3 first, then the F3: SD MiB 3.918 and 3.898,
  check: OK, the standby armed with no problem on both. Its drills (F0 to F6 in the entry's notes)
  need the owner's USB stick, as the critical apps' do.
- Dependabot's first security update after the switch to public, minimatch through typescript-eslint
  (the lint tools only; no image holds it), merged as pull request 124 with its checks green.

### 2026-11-24: The twenty-fourth batch, the repository public (ADR-0498 to ADR-0500)

- At the owner's word to go on without them. Builders in worktrees of their own:
  `system.sd-standby-critical-apps` (ADR-0500: the mark, the sync from a snapshot into card
  generations, the move to the card and the discarding return, the planned move from an unmount),
  `deploy.armv7-supervisor-build` (ADR-0499: the supervisor builds for linux/arm/v7 with its
  compilers in a build stage; the amd64 and arm64 images unchanged to the byte), and
  `process.public-repository` (ADR-0498), merged to `main` first (b6942696, 97b9ad09).
- A read-only audit of the tree, the history of every ref, the pull requests and the CI logs found no
  live secret; the history keeps the two passwords rotated on 2026-11-07 and the owner's e-mail address
  (the owner's decision: open it as it is, the passwords used nowhere). At the owner's word the lead
  deleted the two CI runs whose logs printed the old administrator password, cleaned 26 pull requests'
  texts and deleted five stale remote branches; the Secret Scan job, red on main for four false
  positives, passes again (95d5cd11). The owner made the repository public before the release, since
  the private repository's Actions minutes were at 90%; the lead turned on the settings of
  docs/maintenance.md at their word (`ci.branch-protection` passes).
- Gates on the batch: `make check` 12060 passed; `make e2e-local` 1279 passed, 1 failed (a layout
  spec that read the cards' boxes one by one while the page settled, under a builder's load: it now
  measures a row in one snapshot, 150 runs green alone), and the specs both sides touched (401) passed
  after the merge of `main`; `test_ws_auth.py`'s 5 s guard became 30 s (ADR-0497).
- Deployed with `scripts/dev/deploy.sh all`, the W3 first, then the F3: SD MiB 7.496 and 7.250 in all,
  check: OK on both, the standby armed with no problem. The critical apps' and the failback's device
  drills need a USB stick for a test pool (the owner's); the ARMv7 build has no ARMv7 board to run on.

### 2026-11-24: The timing tests hold under load (testing.timing-tests-under-load, ADR-0497)

- On the branch `testing.timing-tests-under-load` from main 7f069d07, at the owner's word to go on
  without them. Reproduced with three copies of `test_command_timeouts.py`, `test_notifications.py` and
  `test_containers.py` run at once (8 workers each) beside 60 busy loops, load average 130 to 210 on
  10 cores: each of the first 6 runs failed, on 1 to 4 wall-clock margins (a reset of the stats
  answered in 3.1 to 3.7 s where 2.5 were allowed, the health check in 1.0 to 1.6 s where 1 was);
  40 busy loops alone (load 30) did not reproduce it.
- Cause, in the tests only: they judged an answer by how fast it came. Now (ADR-0497) a test finds
  the held thing still held after the other went on (the held write's `ended`, the mail server's
  `stalled`, the fake process's `returncode`), counts the waits that ran out
  (`FakeProcesses.waits_timed_out`), and measures "at once" against a timeout of 10 s with a bound of
  5; the host-name test waits once 4 s for 5 messages, bounded by 3 waits. Holds and guards are 25 to
  90 s, so a fault fails the test there instead of passing late.
- Each changed check fails on its fault made into `src` by hand and then reverted: a turned-away run
  that waits its own timeout (13 failures), a run that waits for its process twice (15), the mail, the
  channel write and the history writes on the event loop (5, and the alert's history 1).
- Proof under the same load (load average 120 to 246): 6 rounds of three copies, then 3 more
  after the review's changes, 27 runs of the three files (316 tests each), all green.
- Review in a fresh context (ADR-0017): nothing blocking; each changed check still fails on its
  fault. Fixed from it: the guards left at 5 to 10 s in `test_notifications.py` (an alert's
  `wait_for`, the history writers' joins, the host-name read's result) wait up to HOLD; HANG_LIMIT 60
  outlasts GUARD, so that a killed process's waiting thread does not give up during a slow test; the
  answering-run test's timeout is 20 s with the guard as its join; the host-name wait is 4 s (12 s
  against 20); ADR-0497 names `test_containers.py` and every hold. Left: `test_storage.py` and
  `test_scheduler_validation.py` still count event-loop ticks in a fixed time (ADR-0497).

### 2026-11-24: The twenty-third batch on both boards; Remove of the SD standby waits for udev before each wipe

- `mvp.batch-23` (ADR-0490 to ADR-0496) merged into `main` ed871d6d, `make check` and `make e2e-local`
  green (11994 and 1269 passed), deployed on the BPI-W3 (SD MiB 7.988 in all, check: OK) and the BPI-F3.
- `architecture.fast-page-reads` passes on the W3 (`scripts/dev/api.py GET --repeat`, p50/p95 in ms):
  containers 203/251, share paths 51/85, smb-interfaces 59/101, smb-status 42/45, pools 55/71,
  disks 56/66, each below its p50 before; 0.023 MiB to the eMMC.
- `apps.catalog-start-defects` passes on the W3: Authelia 404; Mosquitto installed with a password
  (0.000 MiB), RestartCount 0 and listening on 1883 and 9001; anonymous and wrong-password clients
  refused (CONNACK 5), `mqtt` accepted (0) on 127.0.0.1 and the bridge's gateway, the WebSocket 101;
  the same after a reboot; uninstalled with its folders kept.
- The App Store's free-space check (ADR-0493) measures `/mnt/pools/data/.containerd`, the pool `data`,
  on the W3; the catalog answers `images_bytes`.
- `system.sd-standby-remove-interrupted` (ADR-0494): Remove answered 500 on both boards, wipefs
  EBUSY right after the unmounts, while udev probed the card. Fixed on the batch (29ccd7e2, now
  `main`): udev settles before each wipefs, and a wipe that still finds the card busy tries again, up to
  3 times; the two new tests failed first with the device's message. With it deployed (W3 2.004 MiB,
  F3 2.180 MiB, check: OK), Remove and Set up again answered 200 on both boards: W3 0.449 and 0.746 MiB
  to the eMMC, 16 and 1665 MiB to the card, F3 0.258 and 0.508 MiB, 16 and 1696 MiB, generation 1.
  The W3 rebooted through its chooser (83 s, `unos.chooser=card unos.root=emmc`), check: OK, and its
  boot-ok unit set the counter back to 0 (`unos_tries=0`).
- The F3 also rebooted through its chooser (352 s), but its NVMe did not answer the kernel's probe
  (`I/O tag 27 QID 0 timeout`, `probe with driver nvme failed with error -4`): the pool `data` stayed
  unmounted, Docker and UNOS stayed down, `multi-user.target` was never reached, and the boot-ok unit
  did not run, so the card's counter stayed at 1, as ADR-0486 and ADR-0494 intend (two more such boots
  would start the card's root). A PCI rescan found the controller again, but it failed the same way
  (`Identify Controller failed`). A second warm reboot through the API brought it back
  (`nvme0: 8/0/0 default/read/poll queues`): the pool mounted, Docker active, `unos.chooser=card
  unos.root=emmc`, the counter back to 0, check: OK, the standby armed with no problem. Both
  `system.sd-standby-remove-interrupted` and the boot part of `system.docker-root-on-pool` step 6
  (without the pool's disk UNOS stays down, the chooser counts the boot) are seen on the board.
- Open: `system.alert-events` needs a USB stick on the W3 for a scratch pool made and removed between
  two RAID passes.

### 2026-11-24: The btrfs CI, stats and network tests hold under load; a hung test ends its worker (testing.btrfs-ci-under-load, ADR-0492)

- On the branch `testing.btrfs-ci-under-load` from origin/main 80fe1f51, at the lead's brief. The
  flakes reproduced with five other builders on the workstation (load average 60 to 150 on 10
  cores): `test_btrfs_ci.py` failed 29 of 33 looped runs and a `make check` beside them, and
  `test_ws_stats.py` and `test_virtual_interfaces.py` failed 2 and 1 of 4 runs. Causes, all in the
  tests and the CI script, none in `src`: the fake check ended before the fake supervisor had set
  its TERM trap (it now waits for it, as the real check waits for GET /health); `btrfs-loop.sh`
  kept each PID one command after starting its process, so a signal between the two left the
  check or the supervisor running (its trap takes the PID from `$!` now); the stats test counted
  the read of a busy process that had just ended; the network test read the wall clock across a
  second boundary (`revert_in` 119). The `make check` that hung at 99% left no trace of its test:
  `supervisor/pytest.ini` now ends a test after 900 s, printing its stack, and the run fails
  naming it (ADR-0492).
- A fresh-context review found, all fixed: the supervisor's PID had the same window as the
  check's; the first hold of the script (a `sleep 2`) could be outrun under load (a loop that the
  trap ends now); counting the read after it returned loosened the stats test (it now checks that
  every full read is of a listed process or of one that ended); the xdist test needs
  `importorskip`; the limit is checked per command, not per test. ADR 0490 may collide with other
  branches' new ADRs: the lead renumbers on merge.
- Proof under load (load average 100 to 160): 90 of 90 looped runs of the three files green, and
  the three files green inside a `make check` beside them, which took 50 minutes and failed on
  three other tests with fixed wall-clock margins (`test_containers.py`, `test_command_timeouts.py`,
  `test_notifications.py`), each green alone: candidates for an entry of their own.
- The pre-commit `make check-fast` under that load timed out the new guard test's inner pytest at
  120 s (8 to 58 s in later runs): it runs one worker now and waits up to 600 s, as it checks
  that the run ends, not how soon.
### 2026-11-24: The App Store's free-space checks measure the pool of Docker's images (ADR-0493)

- On a branch of its own from 80fe1f51, at the lead's brief: the open item
  of `system.docker-root-on-pool`. An install's check (`apps/preflight.py`) and an update's plan
  (`apps/updates.py`) read `df` of the one folder that holds Docker's images, containerd's root with
  the containerd image store of the host's containerd service, else Docker's data root
  (`docker_data.images_root`, the rule of GET /system/docker-data), no longer the lower of Docker's
  data root and a fixed `/var/lib/containerd`. Their 409 texts name the pool ("on the pool data")
  or the system disk; ADR-0381's 2 GiB floor stays. The catalog's and the update plan's
  `system_disk_*` fields are `images_bytes`, `images_free_bytes` and `images_pool`; the update
  dialog's row is "Pool <name>" or "System disk", the details' row "Disk space" (English and
  Russian), and the user guide and `docs/TESTING.md` say so. Read-only on the W3 before: GET
  /system/docker-data names `/mnt/pools/data/.containerd` (pool data, 581 GiB free) and the host
  has no `/var/lib/containerd`.
- The review in a fresh context found: an E2E locator that matched nothing (`has:` from the
  dialog), the compose test stack answering 500 where its container has no systemctl (now logged
  and not checked when Docker's data root is missing too, `test -e`), the open entry
  `apps.catalog-companions` and the feature-pass skill still naming `system_disk_bytes`, ADR-0493
  not naming ADR-0415 and ADR-0437, stale comments (registry.py, host.py, a spec), "2 GB" for
  2 GiB in the guide, and no test of `images_root` or of an update with the containerd store. All
  fixed. Left: ADR-0493 changes parts of ADR-0381, ADR-0408, ADR-0415 and ADR-0437 without
  superseding them, since the rest of each stays.
- Left: the lead's device check after the deploy (the entry's notes). `passes` stays false.
### 2026-11-24: A stopped Remove of the SD standby leaves no chooser that counts boots (system.sd-standby-remove-interrupted, ADR-0494)

- On the branch `system.sd-standby-remove-interrupted` from origin/main 80fe1f51, at the lead's brief.
  Cause of the defect recorded the same day: Remove dropped UNOS's fstab lines and took away the
  eMMC's units before it wiped the card, so a Remove that stopped in between left a card whose
  chooser ran at every boot; with nothing to set the counter back, three boots of the eMMC counted
  1, 2 and 3, and the fourth and every later one started the card's root, an old copy of the system,
  with `unos.reason=tries`. Set up (the chooser before the units), a sync (a missing chooser before
  missing units) and a Remove without the card (the card back later) had the same window.
- Fixed (ADR-0494): Remove unmounts and wipes the card first, then takes away the units, the mount
  points and the folders, and drops UNOS's fstab lines last, so that a Remove that stopped shows as
  set up with its card missing and runs again to its end; a failed Remove reads the state again, so
  that the tab offers that Remove without a model to type. Set up writes the chooser after it enabled
  the units, a sync writes and enables missing units (and a disabled boot-ok unit) before the chooser,
  Remove with no SD card in the slot keeps the boot-ok unit for the card that may come back, and a
  boot through the chooser of a card whose standby is not set up here is the error `standby_leftover`.
- Tests stop Set up and Remove on the fake W3 and F3, and a sync on the W3, before each of their
  changes (`supervisor/tests/standby_fake.py`) and run Remove again; all but three (the second
  Remove's and the leftover's two negative cases) failed on the code before. A fresh-context review
  found six gaps, all fixed (the ledger entry's notes). The device check, for the lead after the
  batch's deploy, is in the ledger entry; until it passes the entry stays `passes: false`.
### 2026-11-24: A pool released between two RAID passes is not alerted (system.alert-events, ADR-0496)

- On a branch from origin/main 80fe1f51, at the lead's brief: the
  gap of 2026-11-23, "RAID Pool 'sdcheck' UNMOUNTED" for a pool created and removed between two
  passes. The cause: the RAID monitor inferred a removal from its own history (ADR-0479: managed at
  the previous pass, entry gone now), so a pool no pass saw managed looked like one UNOS never
  managed. Now Unmount and Remove Pool record the UUID of the filesystem they unmount or whose
  fstab entry they drop (`supervisor/src/storage/released.py`, `released_pools.json`), until UNOS
  mounts it again; and they, and Create Pool, mark the pool in RAM while they run, which each check
  reads before and after its read of the host: a pool read as not mounted meanwhile is neither
  judged nor recorded in that check, without the pools' lock. ADR-0496 supersedes ADR-0479; the
  RAID status loses `managed`.
- Tests that failed first on 80fe1f51: eleven of `TestThePoolsOfTheRaidMonitor` (made and released
  between two checks by Remove Pool and by Unmount, after a restart, mounted again and falling off,
  mounted by hand and unmounted by UNOS, a read inside a removal, a check while a removal waits after
  its unmount, a read between mkfs and the mount, a creation failing after mkfs, an unreadable record,
  the record's writes); the two removal race tests fail again without the mark.
- Review in a fresh context: fixed ruff's RUF009 (BLOCKING), Create Pool's window between mkfs and
  the mount, Unmount of a pool without UNOS's fstab entry, an unreadable record written over, and an
  overlapped read that recorded the pool as unmounted; the record-writes test counts the writes.
- Not deployed. `passes` stays false until the lead's device check on the W3 with a USB stick as
  the scratch disk (the W3 has no free disk, and its SD card is the SD standby).

### 2026-11-24: The SD standby passes on the BPI-W3 and the BPI-F3 (system.sd-standby-boot, system.sd-standby-bpi-f3)

- The last step of both entries, at the owner's hands: both cards pulled from the running boards, both
  rebooted by the lead. The W3 booted its eMMC in 85 s and the F3 in 309 s, with no `unos.*`
  argument on the command line, check: OK and 0.000 MiB on each; the Standby status named the missing
  card (`standby_card_missing`). With the cards back, the next reboots (83 s, 300 s) went through the
  cards' choosers again (`unos.chooser=card unos.root=emmc`), check: OK, no problem, and the start
  syncs wrote a generation (W3 3.0 MiB, F3 2.8 MiB to the card). Both entries pass.

### 2026-11-24: The SD standby on the BPI-F3: SpacemiT's official SD layout, a booti chooser, its drills pass (ADR-0489)

- On the branch `system.sd-standby-bpi-f3` from 9cc06747 of `mvp.batch-22`, at the lead's brief,
  begun by a builder that was stopped mid-work and finished by another from its uncommitted tree.
  The F3's profile (`BPI_F3`: card mmc 0, eMMC mmc 2, the package's folder
  `/usr/lib/linux-u-boot-current-bananapif3`, its name from dpkg) and what an extlinux board needs:
  SpacemiT's official SD layout written by UNOS (a generated boot info in bytes 0 to 79 of the card,
  a GPT from first-lba 34 with the loader's named partitions `fsbl`, `env`, `opensbi` and `uboot`, the
  FAT from sector 16384, the tries counter in the gap sector 960), and a chooser that boots the eMMC's
  extlinux label itself with `booti`, its append line followed by UNOS's arguments: the F3's U-Boot
  has `CONFIG_SYS_CBSIZE=256`, and sysboot cuts an expanded append line at 255 characters, while the
  eMMC's line has 223 and UNOS's arguments 58 more. Nothing of UNOS goes into the eMMC's boot path.
  The card's root boots the label's files from the boot folder, which `boot.txt` names with the
  card's command line. The card is bootable only once Set up is complete: its loader is written last
  of all, every wipe clears the boot info first, and a Set up whose card writes fail wipes the card
  again. ADR-0489.
- Device check on the F3 (card SC64G, 59.5 GB, as mmcblk0; eMMC MiB by `scripts/dev/sd.sh measure`,
  card MiB from field 7 of `/sys/block/mmcblk0/stat`), first on the tree before the last two reviews,
  then Remove, Set up, the syncs and a reboot twice more on the code after them: the ledger entry's
  notes have each step. In short: the five conditions met; Set up in 3 min 50 s, eMMC 0.496 MiB,
  card 1690 MiB (generation 1 of 1664.8 MiB), the card's layout, boot info and loader images as
  proven; Sync now twice unchanged, 0 on both disks; a change synced by trigger change; a reboot
  through the card's loader (boot mode 0x55e) and chooser (`unos.chooser=card unos.root=emmc
  unos.reason=emmc panic=10` after the eMMC's own append line, 310 characters), the counter back to
  0, the start sync unchanged, check OK; D1 to D4 and the NVMe pool's failure each booted the card's
  root (`unos.reason=marked`, `emmc_unreadable`, `marked` after D3's ext4 error, `tries` with the
  counter at 3, `marked` with `reason=docker_pool_failed detail=read_only`) and returned through the
  chooser, 0.000 to 0.016 MiB on the eMMC a call, nothing written to the eMMC from the card's root,
  Docker on the card there; Remove 0.273 MiB on the eMMC, 16.0 on the card, which is empty again.
  Every boot of the F3 takes about 4 minutes, about 200 s of it before the kernel, with or without
  the standby.
- Defects found on the board and fixed with a test that failed first: Set up's re-read of the card's
  table failed with EBUSY while udev probed the card after the loader's writes (now settled and
  retried, and the loader comes last); the start sync after every reboot wrote a generation of
  2.5 MiB for what the F3's root rewrites at each boot (`etc/armbian-release`, systemd's backlight
  and rfkill states, smartd's state: now followers). The NVMe drive's admin queue timed out at the
  first boot of D1 and D2 on the card's root (the K1's NVMe fault of ADR-0369 and ADR-0370), so the
  pool was not mounted at those boots; a reboot from the card mounted it. The first Set up's
  2.840 MiB on the eMMC did not come again (0.508 and 0.496).
- Left: the boot with the card pulled, a physical step, is the owner's. `passes` stays false.
- Review in a fresh context, three times. The first: the extlinux parser refuses what U-Boot's pxe
  could read otherwise (`ontimeout`, a global keyword after a label, a keyword twice, `initrd=` in the
  append line), the re-read retries, the ADR states why the chooser's buffer is `${scriptaddr}` and
  that an unbootable extlinux.conf fails every sync, and the tests run every branch of the chooser
  against the F3's commands and U-Boot's 16 arguments. The second: every wipe clears SpacemiT's boot
  info first, so that the F3's first stage, which has no fallback device, never meets a card whose
  GPT is gone; a Set up whose card writes fail wipes the card again; `include` is refused; the W3's
  chooser and table are pinned byte for byte. The third: pxe lowercases keywords (the second's claim
  that it does not was wrong, and its change was undone after reading pxe_utils.c); a card that is
  gone is not wiped (a `dd` to its path would make a file in `/dev`); the loader is written after the
  eMMC's units, so that no failure of Set up leaves a bootable card without its chooser; the UUIDs
  are read before the counter's write to the whole card (on the W3 too); Remove reads the board
  first and clears the boot info when it cannot; the fake models the wipes. Not fixed, recorded: a
  Remove that stops after it took away the eMMC's units but before it wiped the card leaves a card
  whose chooser counts tries that nothing resets (both boards, as before).

### 2026-11-24: The SD standby boots through its chooser on the BPI-W3, and its drills pass (ADR-0488)

- On a branch from origin/main 8328a9e7, at the lead's brief after the
  first device check of `system.sd-standby-boot` had failed at step (4). The cause, found without a
  serial console by U-Boot scripts that put what they found on the kernel's command line through
  `${extraboardargs}`: the W3's vendor U-Boot 2017.09 scans the card before the eMMC and reads its
  raw sectors and IDB, but sees no partition of its MBR (`part list mmc 1` empty, also after
  `mmc rescan`; the eMMC's GPT lists 1), so the card's `boot.scr` never loaded. The boot ROM's order
  did not decide it. The card now gets the profile's partition table, GPT on the W3; after that, every
  boot passed the chooser. A UNOS hook `/boot/boot.scr.uimg` on the eMMC was proved to run before
  Armbian's `/boot/boot.scr` (the way for a board whose U-Boot scans the eMMC first) and removed again.
- ADR-0488 supersedes ADR-0471 and ADR-0481 and keeps what it does not change: the profile's table and
  board-neutral fields for the BPI-F3 (the owner: "Yes, for F3 too"; a ledger entry of its
  own), Docker's data root no condition (ADR-0486), the card's Docker and
  containerd roots on the card, `unos-standby-watch.service` for a failed Docker pool, the seven
  defects of the first check, and three found by the drills: a third boot folder that did not fit
  the FAT partition (a discard failed with rsync's status 11), the run's time on the card's stale
  clock, and Caddy's and the SMART monitor's writes at every start. The card's btrfs is no longer
  logged as an unmanaged pool at each start.
- Device check on the W3 (card SD32G, 31.9 GB; eMMC MiB by `scripts/dev/sd.sh measure`, card MiB
  from its stat): (1) five conditions met, dry run 0.000. (2) Set up: eMMC 0.605 MiB (was 32.363),
  card 1733 MiB (@sys-1 2.51 GiB, image archives 218 MiB), the card's loader byte-identical to the
  package's images; Remove before it left no folder (0.332 MiB). (3) Sync now twice: unchanged, 0 on
  both disks; a channel and Sync now: 2.1 MiB on the card, eMMC 0.016; 10 minutes after another
  change: trigger change. (4) reboot through the chooser (`unos.chooser=card unos.root=emmc
  unos.reason=emmc panic=10`), counter back to 0, watchdog 1min, switch ready. D1 to D4 each booted
  the card's root and returned: UNOS answered 95 to 108 s after a drill's call (D1, D2), 319 s after
  D3's write to `trigger_fs_error` (the mark at 3 min 41 s), 237 s after D4's call (three failed
  boots, then `tries`); the card's root wrote nothing to the eMMC, served Samba with the pool mounted,
  refused an app's uninstall (409) and stayed on the card at a reboot; each discard 6.5 to 226 MiB on
  the card, 0.000 to 0.016 on the eMMC. (10) after the reboot
  check on the last build the start sync found nothing to write; an idle hour wrote 0.355 MiB to the
  eMMC and nothing to the card (an hour before it, Armbian's daily logrotate wrote 12.570 MiB).
- Left: step (9), the card pulled, needs hands. D3's switch audit entry and the supervisor's last
  log lines, on the pool, were lost to the SysRq reboot, as by a power cut; the card's FAT is left
  marked dirty by it (Linux warns at the next mount). `passes` stays false.
- Review in a fresh context: fixed the reads of dpkg's lists outside the read-only unit, a watch
  that would switch to a card whose btrfs is not mounted or for a disk that came up late, the loader
  rewrite's order (the first stage's header now last), the clock-based boot test (now the kernel's
  boot_id), the eMMC's own units copied to the card, Remove leaving the watch running, part names
  shown as keys, and stale user docs.

### 2026-11-23: The first pool takes Docker's data (system.docker-root-on-pool, ADR-0487)

- Built on the branch `system.docker-root-on-pool` (base main 8328a9e7) as ADR-0486 decided:
  Create Pool of the host's first managed pool, when Docker's data is not on a pool, moves Docker's
  data root and containerd's root into the pool's subvolumes `.docker` and `.containerd` in the
  transient unit `unos-docker-move` (`supervisor/src/system/docker_data.py`,
  `supervisor/src/system/host/unos-docker-move.sh`): its files in `/run/unos-docker-move`, a record
  in `docker_move.json`, then stop, copy (`rsync -aHAXx --numeric-ids`), configure (daemon.json's
  `data-root`, config.toml's `root`, the two drop-ins), start, verify, restart, delete; a failure up
  to verify, or a stop of the unit, restores. The supervisor follows the unit across its own
  restart and alerts and audits the outcome (`docker_data_moved`). GET /system/docker-data and
  System > General show the pool; Unmount and Remove pool answer 409 naming Docker for it, also
  while Docker is down. The upload-leftover walk leaves containerd's root out too (ADR-0421).
- Checks: `make check` passed; `test_docker_data.py` (70 tests) runs the unit's script on a fake host
  of stub programs, every failure path and a SIGTERM of the unit during the copy, also under dash;
  the E2E specs of General, Storage, the Audit Log, System, page loads, loading, language and the
  phone layout passed on the stand-in (426, chromium).
- The Lima VM, 23:14 to 23:23 CET, with no download: the idle `unos-host` (Debian 12, UNOS v0.1.1
  from GHCR, Docker 29.1 with the containerd image store, containerd 2.4.2) was stopped for a moment
  and cloned to `unos-move` with two raw disks of 1 and 8 GiB, and started again as it was. The clone
  ran a supervisor image built from v0.1.1's with the branch's `src` (the requirements are those of
  v0.1.1); the pools were made and the move started by `pools.create_pool` and
  `docker_data.after_pool_created` in its container, as the endpoint calls them, since the clone's
  administrator password is not known here. The 1 GiB pool: the copy failed with "No space left on
  device", and the restore put Docker back on `/var/lib/docker` with both containers healthy, no
  daemon.json, no drop-in and the subvolumes deleted; the supervisor that started again recorded it
  (`docker_data_moved`, failed). It named rsync's last line, the sender's broken pipe, as the
  cause: fixed, the first rsync error is named. With that pool removed, the 8 GiB pool `data`:
  moved in 20 s, `docker info` names `/mnt/pools/data/.docker`, `containerd config dump`
  `'/mnt/pools/data/.containerd'`, daemon.json, config.toml and both drop-ins as ADR-0486 says, the
  old folders gone, the audit entry by system, and Remove and Unmount of `data` refused naming
  Docker. 31.1 MiB were written to the clone's system disk during the move, mostly ext4's metadata
  of deleting the 2.3 GiB of the old copies. After a reboot Docker and UNOS ran from the pool,
  healthy; booted without the pool's disk, `Dependency failed for docker.service` and
  `containerd.service`, UNOS down; with the disk again, healthy. The clone and its disks were
  deleted; `unos-host` runs as before. Seen: on a host booted without the pool, a `docker` command
  hangs on docker.socket's activation.
- The review in a fresh context found no blocking fault. Fixed: layers that are btrfs subvolumes
  (Docker's btrfs driver or snapshotter) are not moved (only overlay2, overlayfs, fuse-overlayfs and
  vfs); a Docker that answers too late or an unexpected error no longer fails Create Pool; a stop of
  the unit before Docker answers from the pool restores (a trap, `TimeoutStopSec=1200`); a restore
  that partly failed keeps the pool's copies, which Docker may still name; an image that came
  meanwhile no longer fails the verify (every image listed before must be listed after); a move
  whose container did not start again, or whose old copy stays, is alerted as a warning; a unit
  that ended without a result says what the move may have left; no move starts while an update of
  UNOS runs; a root with something mounted below it is neither copied (`-x` too) nor deleted. Left
  with their reasons: two administrators who make two pools in the same second on a new NAS both see
  the other's and move nothing (Create Pool is rate-limited, and both moves would race anyway); the dialog's note shows
  while no pool is managed, also on a host whose Docker's data is on a pool that UNOS does not
  manage (such a host is made by hand); a container that ran and no longer exists after the stop (a
  `--rm` one, or one that compose down removed) is not named.
- Left: the board check of the steps' last item (a fresh install on a board: the first pool, a
  reboot, a boot without the pool's disk) with `sd.sh measure` of the move's writes (step 5), the
  SD standby's part of step 4 (`system.sd-standby-boot`, another builder), and the App Store's
  free-space check, which still calls the place of Docker's images the system disk
  (`apps/preflight.py`). `passes` stays false.
### 2026-11-23: The BPI-W3 runs from its eMMC, its SD card wiped (ADR-0470)

- At the owner's word (in translation: "W3: move the system from SD to eMMC"; asked about the
  eMMC's UGREEN firmware and the SD card: "erase without an image" and "wipe after the check")
  the lead moved the dev device's system from its SD card to its eMMC, from 11:25 to 11:31 UTC:
  `scripts/dev/deploy.sh backup` first, Docker stopped, the eMMC's signatures and partition table
  wiped, one GPT partition from sector 32768 (ext4 `armbi_emmc`), Armbian's bootloader of
  `linux-u-boot-vendor-armsom-w3` written as its `platform_install.sh` does, `/` copied with
  `rsync -aAXH --one-file-system --numeric-ids` (4.5 minutes), the new UUID in the eMMC's fstab
  and armbianEnv.txt and the SD card's armbianEnv.txt pointed at it. A reboot with U-Boot from the
  card and the root on `mmcblk0p1`: check.sh OK with `UNOS_DEV_SYSTEM_DISK=mmcblk0`. Then the
  card wiped with `blkdiscard` (sector 64 reads zeros) and a reboot from the eMMC alone: U-Boot
  and the root from the eMMC, check.sh OK, both UNOS containers healthy with no restart, the apps
  healthy, 12.0 MiB written to `mmcblk0` since the boot. The lead set `UNOS_DEV_SYSTEM_DISK=mmcblk0`
  in `dev.env`.
- ADR-0470 supersedes ADR-0225 (the SD card as the system disk, the eMMC never written) and
  ADR-0228 (Docker's data root on the SD card; it stays on the system disk). The rules, skills,
  docs, `dev.env.example`, the scripts' comments, the guard's messages and the board's model in
  `test_disk_safety.py` say so; the label `SD writes` stays, as tests and ADR-0304 name it.
  `device.w3-system-on-emmc` passes on the lead's checks before and after the reboots. Not
  recorded: the MiB written by the move itself and up to the first check, and what the eMMC's
  boot partitions hold.
- The review in a fresh context found no blocking fault. Fixed: SD-card phrases left in
  `docs/TESTING.md`, comments, test docstrings and the open procedures of ledger notes, a step
  cited for the wrong boot, a test of `dev.env.example` added for step 4, and ADR-0470 now says
  that "the SD card" in the ledger's steps that measure writes means the system disk, so the
  steps of passing entries stay as they are. Left: the ledger's notes and this Log both tell the
  move (the notes hold its checks), the label `SD writes`, and no case of `mmcblk1p1` in
  `bpi_w3`'s refusals, as the wiped card has no partition (`mmcblk0p1` covers a partition's name).

### 2026-11-23: install.sh on a host, the pruning script

- At the owner's word ("you have extended rights: do everything you can without me") the lead
  installed Lima and ran the host checks of the scripts on a throwaway Debian 12 VM (arm64,
  Apple Virtualization): the repository is private, so install.sh of main ran through a local
  mirror (UNOS_REPO) instead of the one-liner. install.sh installed v0.1.0 from GHCR with nothing
  built, two more runs kept UNOS's smb.conf and recreated nothing, a header-less copy was replaced
  like a host file, and after the VM's reboot the unos unit started v0.1.0 with no pull and no
  build. `deploy.no-legacy-smb-conf-recognition` passes. Found: install.sh leaves the unos unit
  inactive until the first reboot (`deploy.install-script` stays open for the fix); Samba 4.17
  ignores `smb3 unix extensions`; System > Updates sees no release while the repository is
  private (GitHub's API answers 404).
- `process.prune-merged-branches` passes: pull request 113 (ADR-0465) merged as a44d5377, and its
  script removed its own worktree and branch.
- v0.1.1 (240ec09f, the runtime of v0.1.0) was tagged and released, so that the VM could check
  update.sh: the rollback of an interrupted update with the backup's database, the update to
  v0.1.1 and its reboot, a second run refused, uninstall.sh with Samba's restore before and after
  a reboot, and an install on an emulated amd64 VM all passed. `deploy.install-script` (fixed in
  pull request 114: the unit starts with the install), `deploy.uninstall-script`,
  `deploy.uninstall-samba-restore` and `deploy.no-legacy-network-recreate` pass. The VM's network
  needed Lima allowed in the workstation's network filter, by the owner.
- Pull request 115 (ADR-0466): CardAction links and EmptyState's action wired, StatusSummary
  removed; `webui.design-foundations` waits for its feature pass. TypeScript 7 cannot be the
  web UI's typescript yet (its API comes with 7.1); the side-by-side check was not merged.
- At the owner's word ("add the filter, maximum savings") pull request 116 (ADR-0467) runs only
  the jobs that the changed files need, and the merge push of a tested pull request skips the
  heavy ones, which its own merge showed.
- The owner (in translation): "I took SvelteKit to have a minimum of preloaders; now the interface
  works as if server-side rendering did not exist, hence constant skeletons." A spike measured both
  boards (branch spike.rendering): universal `load` with preloading and a cache keeps the old page
  until the data is in and shows a revisited page in about 31 ms, at no cost on the boards;
  server-side rendering with Node takes 66 to 100 MiB per board, renders signed out (ADR-0397)
  and is 5.5 times slower on the K1, where it did not crash in a 30-minute soak. The owner chose
  the first for all pages ("yes, all pages"); its builders and those of the supervisor's six
  slowest page reads are at work, each with an entry of its own.

### 2026-11-22 to 2026-11-23: CI on GitHub again, v0.1.0, Samba in CI

- At the owner's word ("start the other features in the order of my growing part", in
  translation) the lead turned the CI workflow on again (ADR-0462, pull request 109, merged as
  5745ea71 after a test fix: an RK3588 of the fake host is arm64 on any machine). The throwaway
  pull request 110 put one finding in for each check and failed each job on it; it was closed
  without a merge and its branch deleted. So six entries pass (d913a66e): `ci.python-type-check`,
  `ci.shellcheck`, `ci.wider-ruff-rules`, `ci.webui-eslint`, `ci.ledger-changes-checked`,
  `ci.secret-scan-of-history`.
- At the owner's word ("yes, deploy") both boards were deployed with `main` 0b7ba73e (W3: check
  OK, 1615 MiB on the SD card, pip's layer rebuilt; F3: check OK, 3.5 MiB); `main`'s later commits
  change no runtime file. After the F3's deploy, fstrim on its NVMe pool and a warm reboot showed
  no NVMe error, so `storage.nvme-trim-on-k1` passes.
- The tag v0.1.0 on 68d26cc5 started the Release workflow (run 45068295885), which passed in
  1 h 13 min, the riscv64 wheels under QEMU included.
- The session stopped at 22:32 on a billing error of the subscription and was picked up on
  2026-11-23. `ci.samba-in-ci` (ADR-0463, pull request 111): its run 45071062266 installed Samba
  4.23.6 on Ubuntu 26.04, and the summary of `make test` (-rfEs) lists no skip or failure of
  tests/test_smbconf_testparm.py; merged as ef7f04e8, the entry passes.
- `ci.btrfs-loop-device-tests` (ADR-0464, pull request 112): cut off before its review and
  commit, its builder finished in its worktree on 2026-11-23. The workflow runs the real
  supervisor as root on a GitHub-hosted runner with two loop devices as its disks; its first run
  passed all 13 steps (a raid1 pool, a volume, a snapshot, a restore, a scrub of 128 MiB, forget,
  the runner as found), merged as 454db1e3, so the entry passes.
- 2026-11-23: at the owner's word the packages unos-supervisor and unos-webui are public on GHCR:
  their 0.1.0 manifests answer without credentials, each for linux/amd64, linux/arm64 and
  linux/riscv64. The W3's GET /api/v1/updates/progress names why it cannot install (0b7ba73e is
  not a release, and the supervisor's image was built on the host), step 4 of
  `system.in-app-updater`. The README is shorter and current, with badges that work while the
  repository is private.
- `process.prune-merged-branches`: all three steps seen (GitHub deleted pull request 109's branch
  two seconds after its merge by itself, mvp.batch-21, equal to main, is deleted, and only
  origin/main is merged on GitHub), but no test can name them, so it stays open. `ci.actions-pinned-by-sha` waits only for Dependabot's first github-actions
  pull request.
- Open for the owner: public GHCR packages for v0.1.0, `make setup` in the main checkout (the
  Dependabot pins and Playwright 1.65.1 since 89ca9fca).

### 2026-11-22: The twenty-first batch, merged on `mvp.batch-21` (ADR-0457 to ADR-0460)

- The owner: "do as much as possible without me" (in translation). Five branches from
  `mvp.batch-20` (275016dd) and one from the batch (c9d1ca27), each built by its own agent with
  one fresh-context review and merged here by the lead; every builder wrote ADR-0457, renumbered
  at the merge: 0457 the updater's audit, 0458 riscv64 releases, 0459 the formats, 0460 Safari.
- The lead found, running the compose stack's full E2E for `testing.compose-stack-sign-in-rate-limit`:
  the web UI's image no longer built from its whole Dockerfile. Alpine's npm 11.6.4 in the builder
  refused the lock that the workstation's npm 11.6.2 wrote after webui.toolchain-major-versions (a
  missing peer of a wasm32-only bundle), which would have failed the release workflow and a riscv64
  host's web UI image; scripts/dev/deploy.sh builds only the final stage on the devices and was not
  affected. The lock is written again by Alpine's npm (38d745b7). The stack's next full run had 1150
  passed and no 429, and 3 failures that were a real bug: at 375 px in Russian, System > Network's
  interface card cut off 43 px with the stack's real traffic rates; fixed by webui.locale-formats.
- `system.update-actions-audited` (ADR-0457): six audit actions for an update's and a rollback's
  start and end, by the administrator or `system`, also when the next supervisor follows the job,
  and `settings_changed` for the automatic install, written only on a real change. The batch's
  make check hung 45 minutes in its test: `asyncio.wait_for` of Python 3.11 lost a cancel that
  came as an installer step finished, so a supervisor stopped as `systemd-run` answered kept its job
  following the unit for 2700 s. The step now runs in the job's own task under `asyncio.timeout`;
  a test makes the race happen on every run and failed before the fix. Passes after the device
  check of two releases.
- `deploy.riscv64-release-images` (ADR-0458): release.yml builds linux/riscv64 under QEMU (the
  pinned tonistiigi/binfmt); its job `wheels` compiles the supervisor's wheels once per key of
  requirements.txt and the wheels' Dockerfile and keeps them on GHCR; riscv64 hosts pull both images
  and build nothing, and System > Updates installs there. ARMv7 gets none. Needs a pushed tag and
  the BPI-F3's device check.
- `webui.locale-formats` (ADR-0459): `lib/format.ts` and `lib/time.ts` write every number, size,
  percentage, duration, date and time in the interface's language; the design check fails for one
  written by hand. Passes.
- `webui.fields-in-safari` (ADR-0460): the owner's screenshot of Create task in Safari showed short
  native selects and WebKit's spin buttons. Measured: WebKit's menulist appearance sets a select's
  padding to 0 and its height to 22 px, where Chromium honours the 36 px of `.form-select`; the E2E
  ran only in Chromium. Selects drop the native appearance, number fields lose spin buttons (counts to
  keep step with Input's steppers), date and time fields lose WebKit's padding, Select's chevron and
  framed fields are 36 px in every browser; `form-fields.spec.ts` runs in WebKit and Chromium, and
  `make setup` installs WebKit. Passes.
- `testing.empty-trash-shows-the-empty-state`: the rare failure of 2026-11-22 was not reproduced
  in about 400 runs under load; the probes found a real stale-list bug, a list asked for before
  Empty trash that answered after it brought the deleted items back, fixed by keeping only the
  latest load. Passes.
- `storage.nvme-trim-on-k1`, read on the BPI-F3 with mvp.batch-20: the NVMe pool's fstab entry has
  neither nodiscard nor X-fstrim.notrim, its mount shows discard=async, and the boot mounted it
  from the entry with no NVMe error; fstrim.timer's run of 2026-11-23 01:34 MSK and a warm reboot
  by the owner remain.
- Gates on the merged batch (782181bb): `make check` 11151 passed, 124 skipped, 1 xfailed;
  `make e2e-local` 1188 passed, 14 skipped, 0 failed (29.8 min), form-fields.spec.ts in WebKit
  among them; the compose stack's full `scripts/test-cycle.sh --e2e` 1171 passed, 31 skipped, 0
  failed, no 429 in the supervisor's log (29.1 min), so `testing.compose-stack-sign-in-rate-limit`
  passes.
- At the owner's word ("merge everything into main and do everything you can yourself", in
  translation) `main` moved from 89ca9fca to f8a8ed58 (a fast-forward: batches 18 to 21), and both
  boards run f8a8ed58 (Dev device). The lead then dispatched the Audit workflow on main (run
  45038615417): Python, Node.js, Image vulnerabilities and Catalog image platforms passed, so
  `ci.container-image-scanning` passes; Catalog image tags found mariadb:11.8.9 and
  postgres:16.16-alpine pushed again and traefik:v3.7 moved on, whose pins the lead moved
  (fd2d03a2); Bootstrap failed in make setup: "Playwright does not support chromium on
  ubuntu26.04-x64", since ubuntu-latest is Ubuntu 26.04 and @playwright/test 1.57.0 knows it not
  (1.65.1 does), which also fails make setup on a fresh Ubuntu 26.04 machine.
- After that run, at the owner's word ("update it so that those branches are not there"), the
  lead took Dependabot's pull requests 107 (fastapi 0.163.1, pydantic-settings 2.16.3, croniter
  7.0.0, pyotp 2.11.2, pytest-asyncio 1.5.0, coverage 7.17.3, types-psutil 7.2.2.20261111) and 84
  (python:3.11-slim at sha256:07d48240..., whose linux/arm64 image is the one pinned before) into
  the batch (5aa9ae3a): pip cannot reach its index from the workstation, so the backend tests ran
  in a Linux container with the old and the new dependencies, 10849 passed in both and the same 8
  failures and 11 errors of the container's own (no .git, root): nothing new fails. The next W3
  deploy reruns pip in the supervisor's build (hundreds of MB on the SD card). `ci.bootstrap-in-ci`
  got @playwright/test 1.65.1 (ADR-0461, on a branch of its own), which knows Ubuntu 26.04;
  `ci.pinned-check-tools` passes on the Audit run; a backup spec that cleared the cookie while the
  tab still loaded waits for its loads (5b00c01f). Gates on 5b00c01f: `make check` 11153 passed,
  `make e2e-local` 1188 passed, 14 skipped, 0 failed (28.0 min). `main` takes the batch again.
- `main` moved to cf3ae7f6 at the owner's word. The Audit workflow dispatched on it (run
  45056365778) passed all six jobs, Bootstrap (make setup) on Ubuntu 26.04 among them, so
  `ci.bootstrap-in-ci` passes; Dependabot closed pull requests 107 and 84 and removed their
  branches, and no pull request is open.
- Open for the owner: a tag and public GHCR packages for the first release, and the BPI-F3's warm
  reboot after fstrim's next run.

### 2026-11-22: The twentieth batch, merged on `mvp.batch-20` (ADR-0450 to ADR-0456)

- The owner: "decide everything that can be decided without me; do it" (in translation). The lead
  decided the in-app updater's two open choices (ADR-0443): a release's images come from GHCR,
  published by a workflow on a tag push, and the switch runs on the host in a transient systemd
  unit, outside the containers it replaces. Six branches from `mvp.batch-19` (2a42a82b), each
  built by its own agent in its own worktree with one fresh-context review, merged here by the
  lead; every builder wrote ADR-0450, renumbered at the merge on the lines its branch added.
- The lead: ADR-0450, UNOS is a NAS of one host, so the ledger's entry for high availability
  leaves it; ADR-0193 accepted at the owner's delegation, and `shares.acl-aware-parent-check` passes
  (its steps asserted by the tests, its sticky rule checked on the device before and after a
  reboot on 2026-11-11).
- `ci.bootstrap-in-ci` (ADR-0451, b75fb34b): a job `bootstrap` in the weekly Audit workflow, which
  ADR-0230 keeps on, runs `make setup` on a fresh ubuntu-latest runner (it ends with check-fast and
  smoke); at most 30 minutes a week. Passes once it has run on GitHub.
- `testing.compose-stack-sign-in-rate-limit` (ADR-0452, cca0a927): the cause is one client, the
  stack network's gateway, for the whole run; the test image runs `stack_app`, the supervisor's app
  with the sign-in limit off, which no production file names. Found on the way and closed: slowapi
  read `RATELIMIT_ENABLED` and `RATELIMIT_STORAGE_URL` from the environment on a NAS too; every
  limiter now comes from `client_limiter()` of `src/rate_limits.py`. Three `test-cycle.sh --quick`
  runs in a row passed; a full stack run was stopped after 446 tests (no 429), so `passes` stays
  false until a full run.
- `webui.redesign` and `webui.loading-without-flicker`, the walk in Russian (ADR-0453, ba1ea978):
  163 views at 1440 and 375 px in both themes, and all 3,215 Russian catalog texts against the
  English: 149 problems, 142 fixed (grammar and case, plural forms for 21, 13 things with two names,
  English left on screen, clipped texts). Left: server messages and app descriptions in English
  (ADR-0287), the decimal point of the dashboard and Files (ADR-0297), date formats across areas.
  The owner's look on the device is still open.
- `testing.keyboard-upload-opens-the-file-chooser` (ADR-0454, d2991288): the listener for the file
  chooser came too late for Enter, which clicks within its key press; the test now listens before
  the page opens (300 presses per variant under load: 4 and 3 misses before, 0 after). Playwright's
  Chromium build 1200 is now in the default cache, so `E2E_CHROMIUM_PATH` is no longer needed.
- `deploy.release-images` and `system.in-app-updater` (ADR-0455, 640fabd2): `release.yml` builds
  and pushes both images for amd64 and arm64 on a tag `v<x.y.z>` and then publishes the release;
  `install.sh` and `update.sh [<tag>]` pull them where Docker is amd64 or arm64 and build elsewhere;
  the in-app updater runs `update.sh --fetch` and, in a transient systemd unit, `update.sh
  --in-app`, and the next supervisor takes over the job from the unit's result. The tab names why
  a host cannot install (the dev device among them: its images are built by `scripts/dev/deploy.sh`).
  Both entries need a pushed tag, public packages and the device check, the owner's.
- `webui.toolchain-major-versions` (ADR-0456, supersedes ADR-0373; 6300ae03): SvelteKit 3.2.0,
  Vite 8.3.8, Tailwind CSS 4.3.5, svelte-check 4.7.8, adapter-static 4.0.1, lucide-svelte 1.0.1,
  TypeScript 6.0.3 (SvelteKit 3 takes ^6 only, so the entry stays open). Vite 8's Rolldown and
  Lightning CSS have no riscv64 or 32-bit ARM builds, so every riscv64 and ARMv7 host takes its web
  UI image from another machine, and the web UI's build stage runs on the builder's own platform.
  Two looks change on purpose: a toast's left edge takes its tone, and the Updates interval field
  its width, rules that Tailwind 3 had dropped. The browser floor is Chrome 111, Firefox 128 and
  Safari 16.4.
- Found at the merges: the toolchain's and the release's changes to `install.sh`, `update.sh` and
  their tests met: amd64 and arm64 pull, riscv64 and ARMv7 build the supervisor alone; the tests
  that expected both images built on riscv64 now expect the supervisor alone.
- Gates on the merged batch: `make check` 11050 passed, 124 skipped, 1 xfailed, coverage 91.87
  percent, with lint, mypy, shellcheck, svelte-check, the design and text checks, the build, ESLint
  and Prettier; `make e2e-local` 1172 passed, 14 skipped, 0 failed (28.8 min) with Chromium build
  1200, and four more full runs in a row, each the same (28.6 to 28.8 min): the five that the
  keyboard upload entry's step 3 asks for, so `testing.keyboard-upload-opens-the-file-chooser`
  passes.
- Pushed at the owner's word ("yes, push", in translation), then deployed on the dev device and
  the BPI-F3 ("merge everything and deploy it to the devices"; Dev device). The merge into `main`
  is the owner's (ADR-0208). Open for the owner: a tag and public GHCR packages for the first
  release; the look at the web UI in Russian on the device.

### 2026-11-21: architecture.database-migrations passes on the dev device (ADR-0444)

- The deploy of 0c7b84b9 brought the dev device's unos.db from no revision to 0001, and the
  supervisor's WARNING named api_tokens, login_attempts, smb_state and users, where the entry's
  notes had expected smb_state alone. In a RAM copy they differ from the baseline only as
  create_all of January and an old ALTER TABLE left them: `DEFAULT (CURRENT_TIMESTAMP)` in
  parentheses, users' `totp_secret TEXT` and `totp_enabled INTEGER DEFAULT 0`, and smb_state of
  ADR-0319's older layout. Asked whether to accept them as they are or rebuild them in a revision
  0002, the owner answered "yes, accept" (in translation): a revision that changes one of them
  copies the table it finds (batch_alter_table), and the warning is logged once, at the adoption.
- After `docker restart unos-supervisor` (1.430 MiB on the SD card) neither line was logged again
  and GET /api/v1/health answered 200; a sign-in and GET /api/v1/auth/users (2 users) worked
  before it. The BPI-F3's unos.db was brought to 0001 with no warning. `passes` is true.

### 2026-11-21: The nineteenth batch, merged on `mvp.batch-19` (ADR-0439 to ADR-0449)

- The owner: "do everything that needs neither the hardware nor me", then "do it yourself" for the
  packages and "decide yourself" for plugins, telemetry and the coverage floor (in translation).
  Nine branches from `mvp.batch-18` (876968d6), each built by its own agent in its own worktree
  and merged here by the lead, with the Log entries below; ci.shellcheck and ci.webui-eslint
  started from the batch after the first seven merges, ESLint's one Prettier reformat last.
- Every builder wrote ADR-0439, the next free number on its base; at the merge each became the
  next one, on the lines its branch added: 0439 compose stacks, 0442 coverage, 0443 updater,
  0444 migrations, 0445 gitleaks, 0446 trivy, 0447 mypy, 0448 shellcheck, 0449 ESLint. The
  baseline revision's pinned SHA-256 (`test_migrations.py`) follows its renumbered docstring;
  the revision has not reached a database yet. The lead wrote ADR-0440 (no plugins) and ADR-0441
  (no telemetry), which remove the ledger's entries for plugins and opt-in telemetry, and
  recorded that ADR-0439 supersedes the once-per-machine rule of ADR-0210.
- Found at the merges: mypy over the updater's and the migrations' code, which its builder had not
  seen, 17 errors in 2 files (alembic's `configure` keywords typed, an update's action a
  `Literal`, a missing job not shielded), fixed; the updater's schema fields in mypy's
  `Field(default=...)` form; duplicate rows and blank lines in docs/TESTING.md and
  docs/maintenance.md, the Makefile's `.PHONY` lines and the targets of `test_repo_tooling.py`.
- The batch's venvs got alembic 1.20.1 (with Mako and MarkupSafe), mypy 2.4.1 and its stubs,
  shellcheck-py 0.11.0.1 and the ESLint and Prettier packages, copied from the builders' worktrees,
  which installed them from the pinned files; `make setup` on the main checkout installs them.
- Gates on the merged batch: `make check` 10920 passed, 124 skipped, 1 xfailed, coverage 91.87
  percent; 2 tests of `test_command_timeouts.py` (a scrub's and a stats reset's stuck command,
  answered in 2.98 s and 4.1 s where the test allows 2.5) exceeded their time while the owner's
  own processes loaded the machine (load average 22) and passed alone (22 passed); the gate passed
  again with `TEST_WORKERS=4`: 10922 passed, 124 skipped, 1 xfailed. `make e2e-local` 1171 passed, 14 skipped,
  0 failed (36.8 min). `make secret-scan` after the gitleaks merge: no leaks in 646 commits.
- New entry `testing.compose-stack-sign-in-rate-limit`: on the compose test stack, auth.spec.ts's
  invalid-credentials test meets the sign-in rate limit, since every spec reaches the supervisor
  from the network's gateway (seen by the compose builder, also on the base).
- Open for the owner: the updater's two choices (where a release's images come from, how the
  supervisor replaces its own container); the deploy, which applies the baseline revision,
  rebuilds both images (hundreds of MB on the SD card) and needs the new Caddy base pulled first
  (Open owner actions 21); the push. The commits' `Feature:` line and `Co-Authored-By` are in
  separate paragraphs, so git reads only the second as a trailer; the commit-msg hook accepts it.

### 2026-11-21: shellcheck checks the shell scripts in make lint (ci.shellcheck, ADR-0448)

- shellcheck 0.11.0 (the wheel `shellcheck-py` 0.11.0.1, hashed in `.github/lint-requirements.txt`
  and in `.venv-lint`) runs in `make lint` as `lint-shellcheck` over the 23 scripts of `deploy/`,
  `scripts/` and `.claude/hooks/` that `bash -n` checks, with its default checks and none turned
  off; `.shellcheckrc` only lets it follow sourced files. The CI Lint job installs it with the
  other hashed tools and names it in the step's `SHELLCHECK` (setup-python's folder): the runner
  has its own. Its 45 findings: fixed without a change of behaviour (quoted expansions, the secrets
  files sourced on lines of their own) or kept with a directive and its reason, SC2016 for the
  whole of the six `scripts/dev` scripts that send single-quoted scripts to the device. `passes`
  stays false: the Lint job's failure on a finding cannot be seen while CI is off on GitHub
  (ADR-0230).
- The wheel was fetched with curl, its sha256 checked against PyPI's and the pin, and installed
  from the file with `--require-hashes`: pip of the venvs' Python got `Errno 9` connecting to
  pypi.org. `make setup` installs it from the lock file; there is no wheel for Linux on ARM.
- Review in a fresh context: no blocker; fixed: "every check on" was false (the optional checks
  stay off; about 1,470 more findings with `enable=all`, mostly SC2250 and SC2292, also SC2310 and
  SC2312 on `set -e`: a candidate entry), the directive test missed `#shellcheck` and a nested rc
  file, the count of findings, a message for a missing shellcheck, a directive replaced by
  `read ... _`, and the CI job now names its shellcheck. Left: SC2016 stays off for the whole of
  `bin/testparm`, `check.sh` and `env.sh` (one or two strings each), one rule for the six
  scripts that send scripts to the device.

### 2026-11-21: ESLint and Prettier check the web UI (ci.webui-eslint, ADR-0449)

- `ci.webui-eslint` (branch `ci.webui-eslint`, from `mvp.batch-19` at 0d275963), `passes` false:
  the Frontend job's failure on a finding cannot be seen while CI is off on GitHub (ADR-0230).
  eslint 10.15.0, @eslint/js 10.0.1, typescript-eslint 8.72.2, eslint-plugin-svelte 3.24.1,
  prettier 3.10.1 and prettier-plugin-svelte 4.1.1, exact dev dependencies (indirect ones a week
  old too: minimatch held at 11.0.8 and ignore at 7.0.14). `make frontend` runs `frontend-lint`
  (`eslint --max-warnings 0 src`) and `frontend-format` (`prettier --check src`); Dependabot leaves
  the six alone, the monthly pass moves them.
- ESLint: the recommended rules of the three; 172 findings on the base tree. 144 went with four
  Svelte rules turned off with their reasons (`require-each-key` 74, `no-navigation-without-resolve`
  43, `prefer-svelte-reactivity` 18, `no-useless-mustaches` 9), `no-undef` is off as
  typescript-eslint advises, and 28 were fixed (15 `any`, 11 unused names, 2 counters), plus the
  one `no-unexpected-multiline` that the reformat would have made. Prettier: tabs, single quotes,
  no trailing commas, 120 columns (of 100 to 140, the fewest files changed), written once over
  `webui/src` in a commit of its own (275 of 424 files). Svelte's compiler gives the same output
  for every component before and after the fixes and the reformat, but for the fixes' own lines
  and two re-indented line breaks inside a text; the `.ts` modules keep their syntax trees and
  comments; two places keep their source with `<!-- prettier-ignore -->`, where a line break after
  `{' '}` would be a second space. Two backend tests that read web UI source by its format
  (`test_firewall.py`, `test_token_scopes.py`) now read the lists whatever the format.
- Gates: `TEST_WORKERS=3 make check` exit 0 (10916 passed, 124 skipped, 1 xfailed). Full
  `make e2e-local` on the stand-in: 1171 passed, 14 skipped, none failed (1185 tests, 31.5 min).
- Review in a fresh context: 2 should-fix and 7 nits. Fixed: a warning (`$inspect`, `{@debug}`)
  and an unused exemption passed ESLint (now `--max-warnings 0` and `reportUnusedDisableDirectives:
  error`, with a test); minimatch 11.0.9 and ignore 7.0.16 were under a week old; the comment's
  `.prettierrc`; `svelteConfig` with functions broke `--cache` and `--print-config` (dropped, runes
  set directly); the ADR's lists; the CI step's name and comment; a test comment; the ESLint test
  now takes the options of `npm run lint`. Left: nothing checks that an exemption gives its
  `-- reason` (review reads it, as for ruff's `noqa`; a rule for it is a plugin more); `engines`
  stays `>=22` (its test holds it at the builder's major), though ESLint 10 needs 22.13, which the
  builder (22.23) and CI's Node 22 meet; the Prettier test passes the configuration by its path
  (the real run over `src` finds it itself).
- For the owner: keys of `{#each}` and `resolve()` stay with features that need them. Branches made
  before the reformat merge with conflicts in nearly every component; `npm run format` on their
  side first shrinks them.

### 2026-11-21: The in-app updater, built up to its release installer (ADR-0443)

- `system.in-app-updater` (branch `system.in-app-updater`, from `mvp.batch-19`), `passes` false.
  The cause first: the backup before an update is `copy_database` (with the commits still in
  `unos.db-wal`; the base's `shutil.copy2` lost them, shown by a test on the base tree) into
  `/var/lib/unos/backups/in-app-<time>/`, which compose now mounts into the supervisor, and a
  rollback puts it back through the open database with the restore's `_replace_database`. Then
  Install Update (images, backup, switch, a health check of 300 s, an automatic rollback), Rollback,
  the automatic install at its interval, the progress over `/ws/v1/events` and System > Updates
  wired to them, shown only where the supervisor can install.
- Open for the owner (ADR-0443, the entry's notes): where a release's images come from while GHCR
  has none, and how the supervisor replaces its own container. Until then the release installer
  is `Undecided`: Install Update, Rollback and the automatic install answer its reason, and the tab
  names `update.sh`. The compose mount makes the entry host-level: its device check waits for an
  installer and a release.
- Gates: `TEST_WORKERS=4 make check` exit 0 (10797 passed, 124 skipped, 1 xfailed). E2E on the
  stand-in: `updates.spec.ts` 14 passed, with the Updates views of `mobile-layout.spec.ts`,
  `information-architecture.spec.ts` and `times.spec.ts` 23 passed after the review's fixes; before
  them the seven specs that visit the tab ran 314 tests, 312 passed, and the 2 failures (Russian
  Users cut off by the boot screen, and this change's own view waiting for an English heading,
  fixed) passed on a rerun.
- Review in a fresh context: 7 should-fix and 6 nits, all fixed: a rollback offered after update.sh
  installed another version (now only while the newest backup is of the version that runs), no
  deadline on the installer's steps (health checks cut off at 300 s, an hour for images, 700 s a
  switch), the rollback's restore without the restore's post-restore step (now under smb_lock with
  it), a stale next look and a layout shift on the tab, the race of two installs and the compose
  mount untested, corrupt backups, text-only lifespan tests, the automatic job cancelled at a stop,
  a dev build that could install its own release (downgrade) or an unknown version, and texts.
- Seen, not changed: `test_api_times.py` fails after `test_state_files.py` in one worker process
  on the base tree too (`/api/v1/health/raid-monitor/status` and a pool `tank`), an order
  dependence of those two files.

### 2026-11-21: Changes to existing tables ship as Alembic migrations (ADR-0444)

- `architecture.database-migrations`, at the lead's word on the owner's ("do it yourself", "decide
  yourself", in translation): Alembic 1.20.1 pinned in `supervisor/requirements.txt` and installed
  into the worktree's `supervisor/.venv` with the pip step of `make setup` (pip waited about a minute
  per new connection: the workstation's IPv6 to PyPI's file host times out, IPv4 answers).
  The baseline `0001` of today's schema (IF NOT EXISTS) in `supervisor/src/migrations/versions`;
  `init_db` brings unos.db to the head first in the lifespan, in one SQLite transaction; no
  create_all in `supervisor/src`; a restore upgrades the backup's copy before the swap and refuses
  an unknown revision. ADR-0444 supersedes ADR-0022 and ADR-0319 in part. `passes` stays false
  until the deploy (the entry's notes say what the device must show); the deploy rebuilds the
  supervisor image from its pip layer on.
- Review (ADR-0017, a fresh subagent), 9 findings, all fixed: a test of test_smb_models.py left
  expecting no alembic_version; a hostname in this entry read as a feature id; CHECK constraints
  and collations that autogenerate does not compare (now each table's clauses against
  create_all's); the dev device's smb_state of ADR-0319's older layout taken as the baseline
  silently (now a warning names it, and the baseline's SHA-256 is pinned); several rows of
  alembic_version in a backup; the restore's upgrade after the swap (now of the copy, before it);
  a deferred BEGIN (now none at the head, BEGIN IMMEDIATE otherwise); the deploy's pip layer
  rebuild not stated; decided-by and ADR-0022's partial supersession.
- Gates: `TEST_WORKERS=3 make check` passed: 10786 passed, 124 skipped, 1 xfailed, the lint and
  the frontend. A run before it hung in `test_smb_startup.py` TestFirstRequest at the lifespan's
  shutdown, under a load average of 85 from other worktrees' gates; that file passes alone and
  after `test_migrations.py`, and the rerun passed.

### 2026-11-21: The whole history is scanned for secrets by gitleaks pinned by digest (ADR-0445)

- `ci.secret-scan-of-history`: `make secret-scan` (`scripts/secret-scan.sh`) and the Secret Scan
  job of the CI workflow run gitleaks v8.30.1 from its image pinned by digest, without the
  network, over every commit that HEAD reaches, merges by their remerge-diff, with gitleaks' rules
  and two of `.gitleaks.toml` (sshpass's password, a literal assigned to a secret's name), and
  `scripts/published-passwords.py`, which finds the two passwords once published by their SHA-256.
  Findings show rule, file and commit only. The first local run: gitleaks read 635 commits and
  found 55 findings in 23 pairs of commit and file, allowed by commit and path with their reasons
  (the rotated passwords only in `CLAUDE.md` of da193b8b); the digest check read 839 commits, its
  16 pairs allowed. Step 3 of the entry names the allowlist instead of a rewritten history.
- Reviewed in a fresh context: 9 findings, all fixed (gitleaks' commit count, which skips
  deletions, renames, modes and binaries, replaced by its ERR lines; the guard's secret names in
  the rule; merges scanned; tests with the real image; the digest check over the history; the
  entry's ADRs; the template's exact text; no file-wide skip; a doc's wording).
- `passes` stays false while the CI workflow is off (ADR-0230).

### 2026-11-21: Both images are scanned weekly by trivy pinned by digest (ADR-0446)

- `ci.container-image-scanning`: `make image-scan` (`scripts/image-scan.sh`) and the Image
  vulnerabilities job of the weekly Audit workflow build the supervisor's and the web UI's image
  and scan each with trivy 0.76.2 from its image pinned by digest, from an archive and without
  the network: a HIGH or CRITICAL vulnerability with a fixed version fails, minus the entries of
  `.trivyignore.yaml`, each with its reason and expiry. The first local run failed with 143
  findings (Debian's kernel headers of a cached apt layer, Alpine 3.22's packages, Caddy 2.10.2's
  Go modules, the vendored packages of setuptools 79.0.1). The scan now builds without the cache,
  as update.sh does; `caddy:2-alpine` moved to its digest of 2026-11-21 (Caddy 2.11.9 on Alpine
  3.24) and the pip layer pins setuptools 84.2.1, after which it passed with 3 entries ignored
  (pip's SBOM; Caddy 2.11.9's x/net and Go, until 2026-12-21). `python:3.11-slim` keeps its pin:
  its newest digest changed only the riscv64 image.
- Reviewed in a fresh context: 6 findings, all fixed (trivy as the calling user, which Linux
  needs without capabilities; findings exit 3, apart from trivy's own errors; the build without
  cache and the base pin kept; the owner's pull of the Caddy base, Open owner actions 21; the
  ignore file's date check; the reason the SBOM entry has no path).
- Not deployed: the new Caddy base and the setuptools pin rebuild both images on the dev device
  at the next deploy, hundreds of MB on its SD card (ADR-0214). `passes` stays false until the
  job has run on GitHub.

### 2026-11-21: mypy checks supervisor/src in make lint (ci.python-type-check, ADR-0447)

- mypy 2.4.1, hashed in `.github/lint-requirements.txt` and in `.venv-lint`, runs in `make lint`
  over `supervisor/src` with `mypy.ini`, against `supervisor/.venv` (stubs of croniter, docker and
  psutil in `requirements-dev.txt`); the CI Lint job installs those packages and runs `make lint`.
  The code meets it, no module exempted: `Field(default=...)`, `Mapped[...]` models with the same
  tables, narrowed Optionals. `passes` stays false: the Lint job's failure on a type error cannot
  be seen while CI is off on GitHub (ADR-0230).
- Review in a fresh context: no blocker; fixed: the supervisor's unhashed packages now go into a
  venv of their own after the audit in CI, reasons on the older `type: ignore`s, a split table
  row and stray blank lines, docs (AGENTS.md, supervisor/AGENTS.md, Dependabot, CHANGELOG), the
  ADR's claims, `MYPYPATH` in the green-run rules and a test case for `mypy_path`. Left: the test
  cannot see a missing `python_version`, which the Python of `.venv-lint` (3.11) hides.

### 2026-11-21: Every page on the shared components; the design check keeps no baseline (ADR-0438)

- At the owner's word (the design was left half done), two builders moved the data and sharing
  pages (873f6b63) and the apps, containers, System, Account, sign-in and layout pages (692746cc)
  onto `webui/src/lib/components/ui` (ADR-0432): every raw checkbox and radio, the hand-made
  selection bars (BulkBar), long dialogs and details (Sheet), menus, tabs, loads, pills and
  single-question dialogs (confirm()), and success notices as toasts. Each reviewed in a fresh
  context (11 and 10 findings, fixed but for the ones in their commits). Merged as 39e67336 and
  58b87177.
- a0f852f3 (ADR-0438): the design check's baseline is gone, and success Alerts, spinners and raw
  `<details>` fail unless a `design-ignore` gives the reason; the Button tooltip got the token
  `surface-inverse` instead of a theme.spec exception. At the owner's word ("remove this line from
  everywhere") the Live/Disconnected line left the dashboard and the sidebar, with its spec
  assertions. `make check` 10765 passed; full E2E 1163 passed, 2 failed (a class `times.spec`
  reads, restored, and a sign-in timeout of shares.spec that passed alone), 14 skipped.
- Deployed at the owner's request to the dev device and the BPI-F3 (Dev device).

### 2026-11-20: A seventeenth batch: ruff, ghcr.io, Svelte 5, the redesign, TRIM; the BPI-F3 moved

- A diagnosis first: the transmission image of the catalog's pin came from ghcr.io in 10 s
  (147.820 SD MiB) where every pull from lscr.io had failed. Three builders in parallel worktrees
  from main 2ac1cbb (ruff's rules, the LinuxServer images on ghcr.io, Svelte 5), then, at the
  owner's word ("together with Svelte, refactor and redesign the interface"), a design proposal
  with a mockup shown to the owner, its implementation on top of Svelte 5, and TRIM for NVMe
  drives of a K1 after the BPI-F3's check below. Each reviewed in a fresh context by its own
  builder, which fixed its findings. Recorded, not fixed: the updater's rollback reports success
  when its build or up failed, and 51 findings of ruff's ASYNC rules (`ci.wider-ruff-rules`); the
  two catalog tags that moved upstream (traefik v3.7, Linkwarden's postgres 16.16-alpine) need a
  re-pin; the redesign keeps six confirmation dialogs as their pages had them, Button's touch
  size for coarse pointers only, and the Security split and Disk Health's move for later
  (`webui.redesign`); ADR-0370 and the F3's other docs still describe its SATA pool.
- Fixed at the merge: an image's removal answered 500 after 60 s on the SD card while Docker
  removed it (3b0ba0b: it waits up to 600 s); BookStack's disk estimate was a quarter short; the
  ML probe's test collided with a timing of 0.012 s; a stray `node_modules/node_modules` link
  loaded Playwright twice; the deploy tree's `webui/node_modules` was Svelte 4's (`npm ci`). The
  builders' E2E port prefixes 71 and 72 were above 65535. `make check` 10707 passed, 124
  skipped, 1 xfailed; the full E2E run 1100 passed, 14 skipped.
- Device check of fc42813 before and after a reboot from the API at 18:10:24 UTC: no lscr.io
  image in the catalog; BookStack installed from ghcr.io (968.223 SD MiB) and uninstalled;
  transmission updated to the pin, rolled back and updated again. The new web UI's pages and
  scripts answer 200 on the device.
- The owner's BPI-F3, at the owner's word ("the F3 goes onto one M.2 SSD, the system onto the
  eMMC, ..., the SD wiped", in translation): the system copied by `armbian-install` to the eMMC
  (its built-in check of OpenZFS's versions hung on the board's broken IPv6 until wget was made
  IPv4-only; it wrote the SD's root UUID into extlinux.conf, dropped the pool's fstab line and
  copied no `/mnt`: fixed by hand), booted from the eMMC with the SD out; the SD wiped and the
  pool's apps (52 MB), Docker's volumes with UNOS's database and the needed images (5.4 GB) saved
  to it, checked by sha256 read back from the card; the owner put a Kingston A1000 M.2 NVMe drive
  in place of the SATA adapter; its exFAT partition (a 16 GB installer folder) wiped at the
  owner's word; the pool `data` made on it (btrfs, one disk) with UNOS's fstab entry and restored;
  TRIM checked (256 MiB, all free space, a 4 GiB write with a parallel fstrim, a warm reboot: no
  NVMe error) and turned on (`discard=async`, `fstrim.timer`); the SD erased with blkdiscard.
  The board's UNOS is still the older version of 2026-11-13.

### 2026-11-19: A sixteenth batch: off-device copies over REST and SFTP, pinned actions and tools, virtual interfaces

- Three builders in parallel worktrees from main 4575c68, each reviewed in a fresh context by its
  own builder, which fixed its findings. The lead had the pins' builder leave the supervisor image
  alone: `--no-binary=nut2` goes on the command lines, so the image's pip layer is not rebuilt on
  the SD card (about a hundred MB), and pip's default already takes the pinned wheels there
  (ADR-0423). Recorded, not fixed: the audit with wheels only could check another version than the
  image builds of a package that is not pinned and has no wheel (ADR-0423); NetworkManager and
  ifupdown hosts, the inert boot unit after an uninstall, and Docker's macvlan networks on a card
  that becomes a port (`system.network-bonding-and-vlans`); the private key is not in the device
  check's log scan (`backup.off-device-copies-over-sftp`).
- Merged as ADR-0422 to ADR-0424 in that order. `make check` 10631 passed, 124 skipped, 1 xfailed;
  the full E2E run 1093 passed, 14 skipped. By the lead at the owner's word: the triage labels
  made on GitHub, its setting that deletes a merged pull request's branch turned on, the 86 merged
  remote branches deleted, 170 clean local worktrees and 12 local branches of merged work removed.
- Device check of 988bf19 (SD MiB per step in each entry's notes), before and after a reboot from
  the API at 14:41:15 UTC: a REST server and a second sshd on the device's LAN address as copy
  targets, each saved, run with its check and restore test, restored from and refused at a changed
  certificate or host key; a bridge without ports and a VLAN on the uplink, its revert, kept, back
  after the reboot and deleted, with every LAN check OK; `scenario.sh all` (all areas but balance,
  whose step 10 failed twice: after Resume the balance of 13 to 14 chunks finished before Cancel
  took effect, the check's timing on a pool with little data, not shown to be UNOS's, open); the
  audit chain unbroken over 3213 entries. One fault of the check's own tooling:
  `scripts/dev/restic-rest-server.py` refused restic 0.18's POST without a Content-Length; fixed
  with a test.

### 2026-11-19: A fifteenth batch: API documentation, iSCSI, the data directory, remote access; the owner's open checks

- Four builders in parallel worktrees from main 9061fb0, each reviewed in a fresh context by its
  own builder, which fixed its findings. Recorded, not fixed: the derivation of a route's errors is
  a floor, the plain-dict answers are documented by example only, and the code weaknesses the
  documentation found are described as they are (`architecture.openapi-descriptions`); nothing
  tears iSCSI targets down at a host's shutdown, and the 3260 rule is added only at the firewall's
  Enable or Reset (`shares.iscsi-targets`); a container is reachable at its published ports by its
  own address where Docker's FORWARD rules come first, and SMB bound to chosen interfaces leaves
  the tunnel out (`system.remote-access`); `/run/samba` stays fixed, and step 2 says so now
  (`architecture.configurable-data-dir`, ADR-0419). The routes of iSCSI and remote access were
  brought to ADR-0417's documentation at the merge.
- Merged as ADR-0417 to ADR-0420 in that order. Fixed at the merge: the command palette lacked
  System > Remote Access; the tests of the live statistics used psutil's private named tuples,
  which the image's psutil 7.2.2 lacks (8 failures on Linux, none on the workstation's psutil
  5.9.8). `make check` 10380 passed, 124 skipped, 1 xfailed; the full E2E run 1072 passed, 14
  skipped.
- Before the batch's deploy, at the owner's word, the checks that waited for them and need no
  hardware of theirs, on main 9061fb0, before and after a reboot from the API at 05:57:39 UTC:
  Paperless-ngx and Linkwarden installed with their companions (3524.414 and 3029.160 SD MiB),
  checked, rechecked after the reboot and uninstalled with their data kept, their images removed;
  BookStack's install failed at Docker's pull of an lscr.io blob (587.672) while curl fetched the
  same blob in 0.3 s; GET /api/v1/health within 0.062 s during the pulls and a stop of
  transmission; a bind mount's rename and move answered 409; the NFS parser against exportfs; the
  supervisor's root filesystem in /dev/shm again and the Linux-only tests (test_share_repair.py 68
  passed; 8 failures of psutil's tuples, fixed above); transmission's update failed a fourth time
  at the pull (148.309). Found and fixed: Linkwarden's start wrote Prisma's cache into its layer
  (now a tmpfs), and the estimates of the system disk were 3% and 8% short (3ab6dde).
- Device check of 15cf31d, before and after a reboot from the API at 08:21:50 UTC (SD MiB per step
  in each entry's notes): the schema on the device; the data directory where it was; remote access
  on, a peer in a network namespace through the tunnel and not without it, the LAN unreachable
  through it, with the firewall on, revoked, off, and back after the reboot; app names announced
  and served over HTTPS; the NFS parser again; the Linux-only tests 106 passed; `scenario.sh all`
  (all 12 areas, 23.505 MiB); the audit chain unbroken over 3072 entries; every LAN check OK. One
  fault of the device and one of UNOS: the device's vendor kernel has LIO's core and iSCSI modules
  but no backstore, so no target can be served, and a create there made its file, secret and rows
  before failing with 500. Fixed with a test that failed first (82346c1: 409 before any change)
  and rechecked on the device after its deploy.
- The owner's BPI-F3, switched on by the owner at about 09:15 UTC: its pool `data`, the btrfs
  RAID1 on its two SATA SSDs (ADR-0372), does not mount because its second SSD is not there (the
  adapter's second port has no link): `btrfs device ready` fails, so Docker, whose data root is on
  the pool, and UNOS stay down by design. docker.socket retried the start every 15 s, which wrote
  0.133 SD MiB in two idle minutes; stopped until the next boot, 0.016. Its thermal zones read 70
  to 97 C within ten seconds at a load of 0.1 with the fan at 3 and 4 of 4, too fast a swing for a
  real temperature. Its kernel (6.18.45-current-spacemit) has no LIO.
- The BPI-F3 again, after the owner reconnected its disks and rebooted it (about 10:27 UTC): the
  SSD of the pool's devid 1 on the adapter's second port, the first port without a link, the
  second SSD (devid 2) seen on neither. At the owner's word ("Mount it degraded") the pool was
  mounted by hand at 10:51 UTC with `degraded,noatime` (0.000 SD MiB), outside UNOS and its fstab
  entry, which stays as it was: the mount does not survive a reboot, by the owner's choice ("Leave
  it for now") over converting the pool to one disk. Docker and UNOS started (0.992): both of
  UNOS's containers and the Home Assistant and Frigate stack healthy, /api/v1/health 200. A scrub
  of devid 1 found no errors in 13.82 GiB (38 s, 0.148), and its error counters are 0. Under a
  load of about 2 the thermal zones read 39 to 64 C with the fan at 1 and 2 of 4, cooler than at
  idle in the morning. `scripts/dev/check.sh` on the board (0.023): its idle CPU and the
  containers' within budget, and two problems: the inbound IPv6 filter (ADR-0301) was never put on
  the board, and the K1's top and gpu zones have their first passive trip at 40 C, which drives
  the fan, not the CPU's clock, so the check's warning for them is a false one. Fixed the same day
  (ADR-0421, superseding ADR-0374): the margin counts only the zones that bind a cooling device
  other than a fan, and every zone is a problem 5 C before its critical trip; reviewed in a fresh
  context, whose findings (cluster1_thermal unwatched, user_space, an unreadable type) are fixed;
  check.sh then shows on the BPI-F3 only its missing IPv6 filter, and on the BPI-W3 check: OK.

### 2026-11-18: A fourteenth batch: hot-plugged SMART, companions, no floating images, host commands and firewall

- Four builders in parallel worktrees from main 140adad, five entries, each reviewed in a fresh
  context by its own builder, which fixed its findings. Recorded, not fixed: UNOS's firewall rules
  come after the host's own; an address outside the LAN gets a warning before Enable, not a
  refusal; Disable is not refused while a revert runs; the AST check does not look inside
  run_in_container's argv; with ufw on, containers that reach the host's ports through
  host-gateway (Open WebUI to Ollama, Zigbee2MQTT to Mosquitto) may be blocked
  (`security.host-firewall`, `architecture.host-command-layer`); the companions' containers make
  small writes into their layers at a start, and Mosquitto's template binds an empty folder over
  its config (`apps.catalog-companions`); a ValueError at an install ends the job as a generic
  failure, and ADR-0408's sentence on floating apps is stale (`apps.no-floating-image-paths`);
  `scenario.sh smart` runs outside the wrapper (`storage.hot-plugged-disks-smart`); ADR-0002 still
  names lm-sensors. Flaky: test_ws_stats's read of the listed processes, and a hang in a `make
  check` run that a rerun passed.
- Merged as ADR-0414 to ADR-0416 in that order. The host-command layer's SMART half is ADR-0414's:
  smartctl stays in the container and makes the host's node. A disk removal already holds a
  scheduled shutdown (ADR-0407's btrfs jobs). `make check` 10075 passed, 124 skipped, 1 xfailed;
  the full E2E run 1029 passed, 14 skipped.
- Device check of cbe437c (SD MiB per step in each entry's notes): before a reboot from the API at
  22:38 UTC, the host's time zone, hostname, scheduled reboot and its cancel, journal and NFS
  through the API; ufw installed by the check, Enable with its revert, Keep, a rule added and
  deleted, the revert of an Enable that was not kept, and access from the LAN at every step;
  SMART and a short self-test of sda; the companions in the catalog, read-only; transmission
  offered its pinned version. Transmission's update failed at the pull a third time (lscr.io,
  55.539 MiB of partial layers). After the reboot, with ufw on and a failsafe unit armed: ufw
  active with its rules, access and check.sh OK, the failsafe removed, Disable; the same reads;
  `scenario.sh all` (all 12 areas, 23.426 MiB); the audit chain unbroken over 2814 entries. One
  fault of UNOS: Disable put back ufw's own FORWARD policies, so IPv6's stayed DROP where it had
  been ACCEPT. Fixed with a test that failed first (977b364: off4 and off6, ADR-0416; `make check`
  10085 passed) and rechecked on the device on 2026-11-19 after its deploy: Disable and the
  revert both put back DROP and ACCEPT. Not run: a USB disk attached while UNOS runs, the install
  of the three apps, a real update and rollback.

### 2026-11-18: A thirteenth batch: pinned catalog images, pool disks, load check, no mdadm

- Four entries built in parallel worktrees from main f0511fc, each reviewed in a fresh context
  by its own builder, which fixed its findings. Recorded, not fixed: the code paths of floating
  images are unreachable now (a new entry, `apps.no-floating-image-paths`), Traefik keeps its line
  tag `v3.7` since `v3.7.19` lacks riscv64, and the space estimate errs high on arm64
  (`apps.pinned-catalog-images`); a removal cannot be cancelled from UNOS, a scheduled scrub can
  start during one, an uneven layout can still run out of space midway (btrfs keeps the disk), and
  a replace, a profile conversion and a removal from a degraded pool are not covered
  (`storage.pool-add-and-remove-disks`); the 15% budget is compared on the printed average
  (`system.idle-load-budget`); ADR-0002 still names lm-sensors (`deploy.no-unused-mdadm`).
- Merged as ADR-0410 to ADR-0413 in that order; only the feature-pass table and the changelog met,
  joined by hand. A disk removal already holds a scheduled shutdown (ADR-0407's btrfs jobs).
  `make check` 9837 passed, 123 skipped, 1 xfailed; the full E2E run 1010 passed, 14 skipped.
- Device check of e5d531a (SD MiB per step in each entry's notes): before a reboot from the API
  at 19:12 UTC, check.sh's CPU and thermal lines, no md array, the pinned catalog with Immich
  offered nothing and transmission 4.1.4-r0-ls370, the update plans read with no pull, and the
  pool disks' refusals with no unit and no audit entry. Transmission's update was tried twice and
  failed at the pull both times (Docker's timeout awaiting response headers on lscr.io's blobs,
  63.582 and 14.516 MiB of partial pulls); it was never stopped. After the reboot: the same
  answers; `scenario.sh all` (every area passed, smart's sleep steps ran; 22.8 MiB in all); the
  audit chain unbroken over 2687 entries. No fault of UNOS. Not run: an add or removal that moves
  data (no spare disk), the dashboard tabs on the BPI-F3, a fresh install on old md disks, and a
  real update and rollback.

### 2026-11-18: A twelfth batch: tmpfs for small boards, scheduled power, update in place, security keys

- Four entries built in parallel worktrees from main 145632f, each reviewed in a fresh context
  by its own builder, which fixed its findings. Recorded, not fixed: restic's cache of an S3 store
  is unbounded in /tmp, and the 48 MiB limit of a backup's database holds on every board
  (`deploy.tmpfs-for-small-boards`); the power card reads the plan without polling, a damaged
  settings file leaves an alarm set before, a SMART self-test holds nothing, the UPS's
  low-battery shutdown stays with `system.ups-monitoring` and the Wake-on-LAN flag is unused
  (`system.scheduled-power`); the rollback relies on the current catalog's copy marks, the
  registry reads have no overall timeout and images built reproducibly are never newer
  (`apps.update-in-place`); turning two-factor authentication off removes the keys without the
  password, a registration refused after the touch leaves the credential in the authenticator,
  and an administrator cannot reset a regular user's two-factor authentication (ADR-0284)
  (`auth.security-keys`).
- Merged as ADR-0406 to ADR-0409 in that order. Joined by hand: the power plan's running jobs
  name an app's update and rollback (findings app_update and app_rollback, from the install jobs
  of ADR-0408), in the backend, the card and both catalogs. `make check` 9696 passed, 123
  skipped, 1 xfailed; the full E2E run 995 passed, 14 skipped.
- Device check of 09e792a (SD MiB per step in each entry's notes): before a reboot from the API
  at 15:07 UTC, the tmpfs and the database size, the power settings armed far ahead and put back
  (the RTC's alarm matched the plan, nothing logged a minute), the update's refusal paths with no
  container changed, and a software security key of a temporary regular user, audited with no
  secret. After it: the tmpfs, the alarm and the refusals as before; `scenario.sh all` (every
  area passed, smart's two sleep steps skipped while Immich uses the pool; about 23 MiB in all);
  the audit chain unbroken over 2577 entries. No fault of UNOS. Not run on the device: a real
  shutdown and wake, a real update and rollback (transmission floats on latest until
  `apps.pinned-catalog-images`), and a hardware key in a browser.

### 2026-11-18: An eleventh batch: audit of the rest, image platforms, served certificate, light theme

- Four entries built in parallel worktrees from main 4ed4ab3, each reviewed in a fresh context
  by its own builder, which fixed its findings. Recorded, not fixed: an Unmount that fails after
  the umount, an off-device copy whose second file write fails and the image that Docker pulls
  for a created container write no entry (`security.audit-admin-actions`); Readarr's develop tag
  publishes an empty index, so Readarr is unavailable on every platform, and 6 of the 67 apps
  publish riscv64 (navidrome, prometheus, zigbee2mqtt, pihole, traefik, gitea); a weekly job of
  the Audit workflow checks the record (`apps.catalog-platforms`); Ed25519 and P-521 keys are
  refused, OCSP stapling is off and the page has no upload form (`security.custom-certificates`);
  System is the default theme, the E2E suite runs in the light theme that Playwright's browser
  gives, and an account that may only set up 2FA gets 403 for the theme (`webui.light-theme`).
- Merged as ADR-0402 to ADR-0405 in that order; the audit's and the certificates' changes met in
  the audit schema, its catalog and the audit page and were joined by hand. `make check` 9388
  passed, 123 skipped, 1 xfailed; the full E2E run 969 passed, 14 skipped.
- Device check of f281749 (SD MiB per step in each entry's notes): before a reboot from the API
  at 10:15 UTC, the theme as a temporary regular user; the safe audit steps (power and UPS
  settings, a disabled webhook channel, the login history's no-op) with no URL in any entry; the
  catalog with readarr alone unavailable and its install refused with no pull; a generated
  certificate served across a restart of the web UI. After it: the certificate, the theme, the
  entries and the catalog kept; an uploaded leaf with its chain, a broken served.pem that fell
  back to the local CA with one log line, then the local CA again and the check's certificates
  deleted; `scenario.sh all` (every area passed, smart's two sleep steps skipped while Immich uses
  the pool; 22.7 MiB in all); the audit chain unbroken over 2454 entries. No fault of UNOS. Not
  run on the device: the firewall, mounts, container creates, pulls, suspend and the off-device
  settings; also left: the catalog's check on the BPI-F3 and the owner's look at the light and
  dark tokens.

### 2026-11-18: A tenth batch: JSON logs, resource history, design lint, times with offsets

- Four entries built in parallel worktrees from main b5b0060, each reviewed in a fresh context
  by its own builder, which fixed its findings. Recorded, not fixed: INFO is the default level,
  set by UNOS_LOG_LEVEL in /etc/unos/secrets.env; the emergency CLI writes through `_say()`; the
  four commit handlers of `shares/accounts.py` log with their traceback and rely on
  hide_parameters and the masking, which may mask more than a secret
  (`architecture.structured-logging`). The tab draws its charts only after the first stats
  message, and regular users no longer get processes or block device names
  (`system.resource-monitor`). The lint runs in `make frontend`, not `make lint`, and does not
  see arbitrary values, `[&_svg]` variants or `.ts` modules; Button defaults to type="button" and
  the warning button is orange now (`webui.design-system-lint`). A schedule's next_run stays in
  the host's zone; boot_time is a time now and last_boot comes from the uptime; ADR-0298
  (proposed) still names ADR-0237; the walk of GETs cannot reach those that need the host
  (`architecture.times-with-time-zones`).
- Merged as ADR-0398 to ADR-0401 in that order. MonitorTab kept the resource monitor's rewrite,
  on which the design check then passed (58 files); the time walk's floor came down to the 55
  GETs left after six monitor routes went (5412b79). `make check` 9073 passed, 123 skipped; the
  full E2E run 945 passed, 14 skipped.
- Device check of 5412b79 (SD MiB per step in each entry's notes): before a reboot from the API
  at about 06:40 UTC, every supervisor log line JSON, a sign-in silent and a wrong password one
  access line, no secret in the log; the users' times and 58 time-like fields with offsets, the
  audit chain unbroken over 2216 entries (185 older than the chain carry none); the resource
  history, a 1 GiB direct read on the pool seen at 65.7 MiB/s, the processes' users as ps has
  them, a regular user's socket without processes, 600 s idle at 0.086 MiB with the container log
  unchanged. After it: no point when the health answered and 6 a minute later, the log and the
  chain again, `scenario.sh all` (every area passed, smart's two sleep steps skipped while Immich
  uses the pool; 22.2 MiB in all). No fault of UNOS. Not run: an hour's 360 points (the smbconf
  scenario restarts the supervisor), the tab in a browser, the owner's look at the new tokens.

### 2026-11-18: A ninth batch: session cookie, copies into shares, dashboard layout

- Four entries built in parallel worktrees from main e8384c3, each reviewed in a fresh context
  by its own builder. Findings fixed: the token that earlier versions left in localStorage stayed,
  and the browser also sends the cookie to HTTPS apps on other ports of the NAS's name, which the
  session key now closes; Sign Out Again could end a newer session (`auth.token-storage`, two
  reviews); a folder swapped in at a copy's name would have been filled and set to 2770, and modes
  were taken before the source was opened (`files.group-writable-copies-and-moves-in-shares`, two
  passes); the stat cards' height, Refresh during a save, focus after Hide, Show and Reset, a
  failed save unannounced (`webui.dashboard-layout`). No blocking finding for
  `system.no-container-stats-endpoints`. Recorded, not fixed: only Chromium runs the cookie's
  specs; a 401 to the sign-out counts as signed out; a tab that misses another tab's sign-in goes
  to the login page; the legacy token's session is not ended but expires within 24 hours; the Vite
  dev server over plain HTTP cannot sign in; two identical concurrent layout PUTs may both write
  and audit; ADR-0388, ADR-0346 and ADR-0006 still describe the removed stats routes.
- Merged as ADR-0395 (dashboard layout), ADR-0396 (copies into shares) and ADR-0397 (session
  cookie). The full E2E run of the merge found one spec that expected a single 401 where the
  dashboard's Refresh now sends two requests; fixed in 991cb28. `make check` 8935 passed; the full
  E2E run 948 passed, 14 skipped, then `roles.spec.ts` 30 of 30 with the fix.
- Device check of 991cb28 (SD MiB per step in each entry's notes): `scenario.sh smb` 40 of 40 and
  `files` 17 of 17, the session cookie's checks through Caddy, the removed endpoints' 404s and the
  layout's write and audit before a reboot from the API at 23:24:54 UTC; `scenario.sh all` after it
  (every area passed, smart's two sleep steps skipped while Immich uses the pool), the layout kept
  and deleted, the 404s again; `linux-tests.sh tests/test_files_security.py -k 'default_acl or
  share'` 42 passed. No fault of UNOS. Not run: Firefox and Safari against the cookie.

### 2026-11-17: An eighth batch: palette, bulk actions, app limits, SMB interfaces, token scopes

- Six entries built in parallel worktrees from main 05d7bf5, each reviewed in a fresh context
  (the owner then asked to save tokens: the builders of `shares.smb-bind-interfaces`,
  `apps.container-resource-limits` and `auth.api-token-scopes` ran that review themselves and fixed
  its findings, and no second review followed). Findings fixed: regular users got the host's
  interfaces on the stats socket and Disk I/O counted zram, loop, dm and md (`system.dashboard`);
  a full /data lost the audit entries of a bulk delete, Restart selected restarted stopped
  containers (`webui.bulk-actions`); the palette's Russian layout, held key and hand-written
  dialogs were untested (`webui.command-palette`). Recorded, not fixed: the palette's
  `test_command_palette.py` and the SMB interfaces' E2E spec were written after their code, and
  the palette's builder once ran pytest directly; the dashboard still sends regular users the
  process list and block device names.
- Merged as ADR-0388 to ADR-0393, after main's PRs #88 (the Audit Log's long names on a phone),
  #89 (the smart check skips the sleep step while apps use the pool) and #90 (the sideways balance
  dialog test waits for the list to rest), all three merged into main that day. #89's ADR-0388 took
  the number 0394 in the batch's merge of main. `make check` 8752 passed; the full E2E run 926
  passed, 14 skipped, no failure.
- Device check of 320d3ec (SD MiB per step in each entry's notes): `scenario.sh smb` and `shares`
  before a reboot from the API at 19:23:11 UTC, `scenario.sh all` after it (187 steps passed, smart's
  sleep steps skipped), and every entry's steps before and after the reboot. One fault of UNOS:
  removing a memory limit of a running container answered 500, since Docker 29.9 with runc 1.5
  keeps the swap limit for MemorySwap -1 and runc refuses a memory limit above it; fixed in
  7f5dd29 (a swap limit twice the new memory limit; the fake Docker refuses -1 as the device did,
  and the tests failed before), deployed, and both removals then passed. Not run: a reinstall
  with a limit (transmission's image tag floats, so its install pulls) and the bulk actions'
  container steps on the device (the E2E specs show them).

### 2026-11-17: The balance dialog's check on a phone held sideways no longer depends on timing

- `webui.balance-dialog-sideways`, seen while `webui.audit-log-long-token-name` was built: "On a
  phone held sideways › Dialog: balance a pool fits the screen" of `mobile-layout.spec.ts`
  (`storage.pool-balance`) failed alone, 10 times of 10, and with `audit.spec.ts`, but passed in
  two full runs. The cause was the test's, not the page's: the view clicked the option "Every
  chunk (full balance)" while Select's list still flew in (150 ms). Playwright's click tried
  again, and the try that found the option at rest, the fourth, forced `scrollIntoView` with
  `block: 'start'`, which scrolled the dialog's overlay to its end (109 px at 667 x 375); the
  overlay kept that when the dialog grew, and the title was out of view. A finger scrolls
  nothing there. How many tries the list takes depends on timing, the likely reason for the
  passes in the full runs: on main 5623bc1 a full run failed the test the same way. Now
  `settled()` waits until the list has no animation left, and the first try taps the option
  without scrolling. Not host-level: no device check.
- Test first (ADR-0186): on main the test failed 3 of 3 alone and in a full run with
  Playwright's log. With the change it passed 10 of 10 alone, `mobile-layout.spec.ts` with
  `audit.spec.ts` passed (174), `make check` passed and `make e2e-local` passed (842, 14 skips on
  listed conditions); after the review's wording changes the three views of the balance dialog
  passed 10 times each. The review in a fresh context found no defect; fixed: the comment and
  the ledger's notes said that every later try scrolls (only the one that finds the element at
  rest does) and counted the tries one short, and the wait had no message. Kept as it is: the
  entry's category is `webui`, not `testing` as for the keyboard upload's flaky test, after the
  branch's name and the check of the web UI it fixes. Outside this change: in the full run on
  main, `security.spec.ts`'s "a failed reload of the certificates shows no stale list, and a
  reload clears its error" failed once (its row not found); it passed in the run with the change.

### 2026-11-17: The smart check skips the disk's sleep while apps use the pool

- `scripts/dev/scenario.sh smart` no longer fails its wait for the pool's disk to sleep when apps
  keep it awake (ADR-0394): after the seventh batch's reboot `scenario.sh all` failed only that
  step (sda active after 1980 s, 13 reads and 649 writes), caused by Immich, transmission and
  others with their data on the pool (ADR-0381's cost), which hid any real fault of
  `storage.disk-spindown`. Before the wait, after each of its rounds and once more after the last
  power read, the check now reads the disk's reads and writes and each running container's on it
  from its cgroup's io.stat (cgroup v2: the device runs Docker with the systemd driver on it),
  through `docker ps` and `docker inspect` under `timeout` alone. A disk that the Storage page
  shows active after the wait is a SKIP that names the containers when, in the wait's last 660 s
  (two rounds: longer than sda needs unused to sleep), the kernel counted reads or writes on it
  and containers other than UNOS's own (`unos-*`) did too, and UNOS's own did not; so is the next
  step, the SMART reads of the sleeping disk, and those reads are a SKIP when they find the disk
  awake after such a container used it. Every other case fails as before. Tests first in
  `supervisor/tests/test_dev_scenarios.py` (they failed on main with the device's FAIL).
- The review in a fresh context (three rounds) found these faults, all fixed with tests: an app's
  read or write anywhere in the 1980 s made the SKIP, so an app that wrote once early hid a fault
  that kept the disk awake for the 1650 s after it (now only the last 660 s count, and the power
  read that restarts the timer, or the scans turned on again, still fail after an early write); a
  state of `unknown` was skipped too (now only `active`); the SMART-read step turned any failure
  into a SKIP, an HTTP 500 among them (now only the disk found awake, or reads and writes
  counted); a failed `docker inspect` read like a host without that container, whose lifetime
  counts then looked like a use during the wait, at first for all of them and then, keyed by ID
  in one reading and by name in the next, for one (now every container is known by its name from
  `docker ps`, and one without a PID has no count); UNOS's own writes beside an app's made a SKIP
  (now a FAIL that names both); an app that wrote until shortly before a pass of the SMART monitor,
  which reads a disk used since its last read and so restarts its timer (ADR-0378), made a FAIL
  that blamed UNOS (a window of 1320 s, tried for it, hid that fault again in a run whose apps
  went quiet 990 s before the end; now the FAIL names the apps' use in the 660 s before and the
  monitor's pass, which a second run clears, since the check cannot see the monitor's passes); an
  app's write between the last reading and the last power read
  went unseen (now a reading follows it); and the inspects could outlast the device call's 300 s
  (now 120 s at most). Fixed too: UNOS's own containers are every `unos-*`, as the supervisor's
  `is_system_container` says, and the texts of ADR-0394, the CHANGELOG, the ledger's notes and the
  feature-pass row say what the code does. Left as is: ADR-0394 changes ADR-0378's device check
  without superseding the whole ADR, in the way of ADR-0291 and ADR-0298, since every other rule
  of ADR-0378 stays; a container started again whose new counts are above its old ones is counted
  short, and one that ran only between two readings is not seen (ADR-0394 says so).
- On the device, read only: the helper listed every container with its counts, and in two minutes
  Immich's database sent sda 22 writes while sda completed 42 (0.016 MiB); its final form, names
  from `docker ps`, again listed all seven containers (0.000 MiB). `scripts/dev/scenario.sh smart`
  with the first version: OK, 12 steps passed and 2 skipped, step 10 a SKIP after 1980 s with 0
  reads and 623 writes on sda, naming immich-database (335 writes) and immich-redis (68), the
  device as found (SD MiB 0.758 in all, 0.508 for the wait). With the final code: OK, 12 passed
  and 2 skipped, step 10 a SKIP after 1980 s with 0 reads and 688 writes on sda, naming
  immich-database (96 writes) and immich-redis (10) in the last 660 s; the timeout Off again and
  the offline data collection on, as found, and the device as the check found it (SD MiB 0.000 to
  0.113 for the other steps, 0.746 for the wait with its 16 readings, 0.309 for the restore,
  1.207 in all). The device's runtime is unchanged: the check runs on the workstation.

### 2026-11-17: The Audit Log fits a phone with an API token's name of 64 characters

- `webui.audit-log-long-token-name`, found while `auth.mandatory-two-factor` was built: on a
  375 px screen the Audit Log scrolled sideways when an entry named an API token of 64
  characters, the most the server takes, with no place to break. The supervisor writes the name
  into the entry's details ("Created API token: <name>"), which the page showed without
  breaking, and the user (a name tried at sign-in, up to the 128 characters the audit log keeps)
  and a full IPv6 address did not break either. Now the details break (`break-words`) and the
  user and the address break anywhere (`break-all`), as ADR-0302 asks and as the resource and
  the browser already did. Not host-level: no device check.
- Test first (ADR-0186): the view "Audit Log with long names" of `mobile-layout.spec.ts` serves
  three entries as the server writes them, the token's creation and deletion and a failed
  sign-in, each from a full IPv6 address. On the page of main 05d7bf5 it failed in both
  languages (the page scrolled 615 px in English, 678 px in Russian). A fresh-context review
  found that the view did not wait for the deleted entry and the failed sign-in, that the spec
  bounded the sign-in name at 64 characters (the audit log keeps 128), and fakes unlike the
  server's answers (the id, the hash chain, no browser): all fixed. `min-w-0` on the user and
  address items, which changed nothing, is gone. Kept as it is: an action the page does not know
  shows as it comes, without breaking. The server writes only the actions of `AuditAction`, and
  the longest older one (ADR-0359) fits; only a line edited in the file, which the page marks
  Chain broken, could carry a longer one.
- `make check` passed, and so did `make e2e-local` (842, 14 skips on listed conditions), both
  before and after the review's changes. Outside this change: "On a phone held sideways ›
  Dialog: balance a pool" of `mobile-layout.spec.ts` (`storage.pool-balance`) passes in the full
  run but fails when the spec runs without the others. It failed with `audit.spec.ts`, 10 times
  of 10 alone, and 3 of 3 alone with main's spec and Storage page: the dialog's title is out of
  view once Every chunk is chosen.

### 2026-11-17: A seventh batch: install progress, groups, required 2FA, quota use; faster gates

- Immich's smart search, at the owner's word: its CLIP model is nllb-clip-base-siglip__v1, which
  understands Russian, instead of the English-only ViT-B-32__openai (Immich's system-config,
  `machineLearning.clip.modelName`), and the search index was rebuilt to 768 dimensions; Immich's
  server stopped once during the rebuild with "could not open relation with OID 17716" (a race of
  Immich's) and came up clean at Docker's restart. Both nllb models load from their rk3588 files on
  the NPU; `scripts/dev/immich-ml-probe.py --clip-model nllb-clip-base-siglip__v1 --language ru`
  answered the picture in 46.19 s first (the models' load), then 0.373 s, the text in 0.049 s, and a
  Russian "photo of a dog" against the English one at a cosine of 0.988 (0.090 MiB). ViT-B-32 was
  then deleted from the model cache on the pool, at the owner's word: only nllb's 3.4 GB are left.
- The branch `mvp.batch-7` (from main dd95822) holds six entries, each built test-first in a
  worktree of its own by a builder, then reviewed in a fresh context (ADR-0017) as soon as its
  builder finished, its findings fixed, and merged; the ADRs that the builders all numbered 0383
  were renumbered at the merges: `testing.per-test-temp-paths` and
  `ci.pre-commit-reuses-green-run` (ADR-0383), `apps.install-progress` (ADR-0384),
  `shares.group-access` (ADR-0385), `auth.mandatory-two-factor` (ADR-0386) and
  `storage.volume-quota-usage` (ADR-0387); and `scripts/dev/immich-ml-probe.py`'s
  `--clip-model`, `--language` and `--text` (f577ef2), since Immich on the dev device searches
  with nllb-clip-base-siglip__v1.
- The gates are faster (ADR-0383): backend tests run in pytest-xdist workers, each process with
  temporary paths of its own, without the machine-wide lock; on the workstation the backend
  tests take 112 s instead of 719 s, `make check` 132 s instead of 746 s and `make check-fast`
  60 s instead of 324 s. A passing `make check` or `make check-fast` records the working tree's
  state, and the pre-commit hook skips `make check-fast` for a commit that holds all of that
  tree. A second review recorded a failing tree as green in several ways (a TEST_WORKERS value
  that reached pytest's command line unquoted, another makefile, tools from the environment, a
  write into `tmp/stop-check` by hand); each is closed and tested (cffcae9), and
  `.claude/settings.json` gained the deny rules `Write(//**/tmp/stop-check/**)` and
  `Edit(//**/tmp/stop-check/**)` (a tightening only). Disclosure: that entry's builder used
  `git commit --no-verify` once, in a scratch clone of its own without hooks, which skipped
  nothing there; the guard forbids the flag to agents.
- The reviews' findings, all fixed before the merges: the install job's waiting GET held
  uvicorn's shutdown back from the lifespan (both images and the stand-in now run uvicorn with
  `--timeout-graceful-shutdown 3`), installs could not be cancelled and a stalled pull held the
  one install slot (Cancel install, a 10-minute read timeout on Docker's pull stream), at most 4
  GETs wait at once (63056a1); a group's rename did not raise its shares' versions, a restore
  took a group whose name breaks the rule, the account page showed the wrong level of duplicate
  grants (955f46a); a stored 2FA requirement that cannot be read could fail requests, a start
  ahead of the clock could skip the grace period, a restore did not say that it turned the
  requirement on or off (a320b04); counts that need a rescan moved the quota alerts, points
  ahead of the clock stopped the history, a restart forgot the levels reached, a quota of 0
  bytes was not full (cf7b656).
- `make check` passed after each merge (about 2.5 minutes, 8144 tests and more), and the full
  E2E run on the stand-in passed before the deploy: 840 passed, 14 skipped, 16.1 minutes. The
  balance dialog of mobile-layout.spec.ts, flaky on main before the batch, passed in it. The 2FA
  builder found that the Audit Log page overflows on a phone for an API token of 64 characters, a
  bug from before the batch.
- The deploy of 7cca7e9 on 2026-11-17 at 12:47 to 12:49 UTC (SD MiB status 0, sync 6.777,
  build-supervisor 13.957, build-webui 17.262, up 5.652, check.sh 0.270, status 0). The device
  check (12:53 to 14:28 UTC; each step's SD MiB in the ledger's notes), with a reboot from the
  API at 13:31:12 (the boot of 13:32:28, both UNOS containers healthy by 13:33:21, check.sh OK
  with 12.9 MiB on the card since the boot): `scenario.sh volumes`, `shares`, `smb` and
  `hardware` passed before the reboot (0.875, 3.176, 5.031, 0.059); the install job through its
  API with restic-rest-server, a cancel during mosquitto's pull, a restart of the supervisor
  during heimdall's pull with a GET waiting, and Immich uninstalled and installed again without
  a pull, the same database and settings (`apps.install-progress`); the ML probe with
  nllb-clip-base-siglip__v1 and `--language ru`, the models loaded from their rk3588 files and
  none downloaded (0.066); the group's access over smbclient (`shares.group-access`); the 2FA
  requirement read, off (`auth.mandatory-two-factor`); quotas enabled on `data` (btrfs quota
  enable and rescan -w, inconsistent 0), `scenario.sh volumes` with the 1 GiB quota, and a volume
  of 100 MiB filled to 84, 92 and 97 MiB, each with one alert at the next pass (80% failed to
  send to Telegram, a ConnectTimeout from the device's network, recorded as failed; 90% and 95%
  sent), then down to 50 MiB, the problem gone and nothing sent (`storage.volume-quota-usage`).
  After the reboot: the group, the apps, the 2FA requirement and the quota history kept, and
  `scenario.sh all` with 185 steps passed and one FAIL, smart step 10: sda stayed awake for 1980
  s with 13 reads and 649 writes, which Immich, transmission and restic on the pool cause
  (ADR-0381's cost), not UNOS; the check put the disk's settings back as found.
- Two faults found by the device check. (1) A deleted volume's quota group was never destroyed:
  Linux 6.1.172 refused `btrfs qgroup destroy` as busy right after every delete, and the code
  only logged it, so the scenario runs left 14 stale groups, one with the 1 GiB limit. The group
  can be destroyed only once btrfs has dropped the subvolume and committed its counts (the device
  showed it after `btrfs subvolume sync` and `btrfs filesystem sync`). Fixed in 68c5724: each
  list of a pool's volumes by the volume usage monitor, after a change of the pool's generation,
  destroys the groups whose subvolume is gone (ADR-0387 rewritten in place); the tests failed on
  the old code. Its review in a fresh context found that a group that stays busy (counts that need
  a rescan, a deleted subvolume still open) would bring a destroy at every pass, each starting a
  transaction that moves the generation, so the disks would never sleep: 9ecd228 destroys a group
  only once two lists in a row found it without its subvolume and sysfs reads 0 for its counts, and
  gives a group up after three refused destroys. A second review found that the two lists could
  straddle a remount after which btrfs gives the id to a new subvolume: b17889f counts them only
  within one quota tree (the inode of sysfs's `qgroups` folder) and stops every pool's destroys
  after one that hangs. Not fixed, accepted in ADR-0387: another btrfs mounted over the pool's
  mountpoint between the RAID monitor's read and a destroy could lose a group of the same id that
  counts nothing. The re-checks on the device, quotas on: 73f547a destroyed a deleted volume's group
  and the four that `scenario.sh volumes` left at the next pass; 9ecd228 left a deleted volume's
  group, reading 0, after the first pass and destroyed it at the second, did the same with the
  four groups of `scenario.sh volumes` (0.984), and after a reboot from the API at 15:22:55 UTC (the
  boot of 15:24:14) destroyed the group of a volume deleted just before it by the second list after
  the start, with no warning in the log; b17889f, deployed at 15:31 UTC, kept a deleted volume's group
  after the first pass and destroyed it at the second, of the id 257 that btrfs had given out
  again after the reboot (the highest live subvolume is 256): the reuse that ADR-0387 guards
  against. Each step's SD MiB is in the entry's notes. check.sh 23 s after that boot found the
  containers still starting, and OK at 15:30. (2) A GET that waits for an install's end gets 500
  at a stop of the supervisor, with an "Exception in ASGI application" error in the log, when uvicorn cancels it
  at its graceful bound: ADR-0384's choice, now named among its consequences; the web UI never
  waits that way.
- Left on the device: containerd's content store on the SD card holds about 60 MB of blobs of
  the cancelled pulls (no image record; pruning them is the owner's call), the
  supervisor's `/data/volume_usage.json` (306 B), the notification history's 3 alerts and the
  audit log's entries of the checks, and 60 dangling images (the layers of the supervisor's
  builds). Quotas are off on `data` again (btrfs quota disable), as before the check.
- Passing now: `shares.group-access`, `auth.mandatory-two-factor` (not host-level; the
  requirement stays off on the dev device, the owner's choice) and `storage.volume-quota-usage`,
  with `testing.per-test-temp-paths` and `ci.pre-commit-reuses-green-run` (passing since their
  merge). `apps.install-progress` stays false: Immich's install with its images pulled and its Cancel during the pulls, the App
  Store's card with a reload and a second tab, a second install refused during the pulls and a
  restart during Immich's wait for its database wait for the owner (Open owner actions, 15).

### 2026-11-16: Immich of four containers on the dev device, its machine learning on the NPU

- `apps.compose-stacks` (ADR-0381, ADR-0382), built test-first on its branch: an app of several
  containers installs, lists and changes as one app through the Docker API, with images pinned by
  tag and digest, a database password generated on its pool and checks of the host ports and the
  system disk's space before any pull. Immich is its server, database, Redis and machine learning,
  the last on the RK3588's NPU with the -rknn image (step 2 of
  `apps.rk3588-hardware-acceleration`). The branch was merged with main ce5f86c (the sixth batch)
  as 41ad495. Before the deploy `make check` passed (8048 passed, 118 skipped, 1 xfailed), and so
  did the E2E specs apps, apps-stacks, apps-hardware, appstore and storage on the stand-in (121
  passed).
- Device check (the dev device, kernel 6.1.172, RKNPU driver v0.9.8, the pool `data` on sda; times
  UTC; each step's SD MiB; the deploy's MiB in Dev device), the pulls, the installs, the app
  actions and the reboot at the owner's word, run by the agent through the API. On 2625f84 at
  20:07, read only: check.sh OK (0.016), 24206 MiB free on the system disk, port 2283 free, 3
  Docker volumes, and the NPU's render node at its stable name (0.031). Then the deploy of 41ad495
  at 21:38 to 21:40.
- The install at 21:40: the catalog gave the server rk3588-video and the machine learning
  rk3588-npu with the -rknn image (0), `scenario.sh hardware` passed its 7 steps (0), and the
  install answered 200 in 299 s with the three companions, the machine learning with `/dev/dri` and
  the server with the five video nodes (3661.938 MiB, the four images' pull included). All four
  containers ran, healthy where they have a health check, by 21:46:24, with pong, 3.4.1 and GET
  /apps/installed listing Immich (0.230); docker inspect, the password file, the network and the
  listeners as the entry's notes ask, and docker diff naming only the mount points `/data`,
  `/run/secrets` with its file and `/cache` and their parent `/run` (0.895). The probe of Immich's
  machine learning answered 200 to every request: the picture first in 32.17 s (the models'
  download into the new model-cache on the pool), then a median of 0.281 s, the text first in
  1.49 s, then 0.025 s (0.129); the NPU's load during a second probe Core0 61 to 75%, Core1 6 to
  18%, Core2 0 to 4%, in 10 of 10 reads (0.016); RKMPP in Immich's server, a decode with
  `-hwaccel rkmpp` and an hevc_rkmpp encode, exit 0 (0).
- That run printed 7 FAILs, all faults of the check script, not of Immich, as its recheck showed:
  (a) the machine learning's image, tested for "rknn" in its Config.Image, which Docker fills with
  name@digest without the tag (the image's RepoTags name
  ghcr.io/immich-app/immich-machine-learning:v3.4.1-rknn, and its digest is the -rknn one that
  `supervisor/src/apps/catalog.py` pins); (b) the six "runs on the NPU" checks, which read the log
  line by line, while Immich's machine-learning log (Python's rich) wraps each record at 80 columns,
  so that a line holds "Loaded RKNN model from" and the model's path follows on the next lines. The
  script was fixed: it reads the tag from the RepoTags of the container's image, and it takes the
  colours off the log and joins each record's continuation lines before it picks the RKNN lines. Its
  recheck at 21:49 to 21:50 passed all 24 checks (0.730, 0): the -rknn image, and all six models
  loaded from their rknpu/rk3588 files (CLIP's visual and textual ViT-B-32__openai, buffalo_l's
  detection and recognition, PP-OCRv5_mobile's detection res736 and recognition), with no failure
  line. The grep of the log in `apps.rk3588-hardware-acceleration`'s notes had the same fault, and
  the log's colours, which rich puts into a path, could hide a failure line from it: like the
  script, it now takes the colours off and joins each record before the grep (tried on the
  workstation on a log that rich wrote with the settings of Immich's handler, not yet on the
  device).
- Its life, 21:50 to 21:53: stop (2.254), start (2.785) and restart (5.023) answered 200, docker
  events showed the starts database, redis, machine-learning, immich and the stops in reverse, and
  all four were healthy again after the start and after the restart; GET /audit/logs had the entries
  and transmission still ran (0.016); the uninstall left no container or network of Immich and kept
  its folders and the password file, 600 root 64 (3.695); the second install answered 200, healthy,
  with no 'password authentication failed', and used the same database: its version_history's first
  record (2026-11-16 21:46:29 UTC, 3.4.1) and its administrator state were the same before and after
  (6.059). The entry's notes ask that the administrator still signs in; the owner had not registered
  one (isInitialized false at 21:52 and at 21:53), so the check compared the database's own
  first-start record instead.
- 30 idle minutes, 21:53 to 22:24: 0.547 MiB. docker stats then: immich 577 MiB and 0.06% of a
  core, immich-machine-learning 144.9 MiB and 0.41%, immich-redis 5.664 MiB and 0.92%,
  immich-database 70.42 MiB and 0.00%, unos-supervisor 103.2 MiB and 0.24%, transmission 14.7 MiB
  and 0.08%, unos-webui 12.57 MiB and 0.00%.
- A reboot from the API at 22:24:02 (0.027), the boot of 22:25:22, check.sh OK (0.016): all four
  running and healthy by 22:26:35, RestartCount 0 each, pong (0); docker inspect, the password
  file, the network and the listeners as before (0.773); `scenario.sh hardware` 7 steps (0.125); a
  probe answered 200, its first call in 4.25 s, the medians 0.270 s and 0.024 s, with the six
  models loaded from `/cache` on the NPU and no failure line (0.055); no Traceback or Killed in the
  supervisor's log, and check.sh OK (0). After the reboot `scenario.sh hardware` read GET
  /apps/installed for the apps' names, which it compares at its start and its end and does not
  log; the logged read of 23:55 below shows the listing.
- The pool's disk, 22:28 to 22:48: sda got the shortest offered idle timeout, 5 minutes (0.105),
  with Immich running; 40 reads 30 s apart found it active/idle each time, with writes between every
  two reads (its count of completed writes rose from 112 to 467, its reads not), so that no stretch
  without I/O came near the 5 minutes (0.219); then Off again, as found, and the rule file gone
  (0.074). This is ADR-0381's cost: the pool's disk stays awake while Immich runs.
- GET /apps/installed at 23:55:53, read only, in the boot that the reboot started (the boot id,
  logged at 00:03:56, the same as at 22:26:01, with RestartCount 0 in Immich's four containers and
  in transmission, 0 MiB): 200, two apps, immich and transmission, both running; Immich once,
  running and healthy, with the five video nodes, its companions database (running, healthy), redis
  (running, no health check) and machine-learning (running, healthy, `/dev/dri`), each by its
  image's digest, and none missing.
- `apps.compose-stacks` passes, its verified_by now `test_app_stacks.py`, `test_apps.py`,
  `test_audit_storage_and_apps.py`, `apps-stacks.spec.ts` and `apps.spec.ts`: every step of its
  notes' device check passed on the dev device, but for the owner's items and (6)'s sign-in, named
  below, and its optional (3), the pull measured alone: (1) to (8) before the reboot, but for (7)'s
  pool disk, (5)'s one Immich with its three companions and (8)'s listing of the apps installed
  before, which were shown after it, and (9) after it. (9)'s GET /apps/installed by the read of
  23:55, which also shows the one Immich with its three companions running that (5)'s logged
  listing, cut at 1500 characters after the companion database, did not (so after the reboot only),
  and transmission listed and running beside it, as (8) asks of the apps installed before. A port
  conflict and a failed install, of steps 2 and 3, are the backend tests' (`test_app_stacks.py`,
  `test_apps.py`), not the device check's. The owner's items of its notes, the administrator's
  registration and docker stats while Immich's jobs run, are no condition of its three steps, nor is
  (6)'s administrator's sign-in, for which the database's own first-start record and no 'password
  authentication failed' stand: a judgement the owner may overrule (Open owner actions, 12).
  `apps.rk3588-hardware-acceleration` stays false, with `test_app_stacks.py` and
  `apps-stacks.spec.ts` added to its verified_by: step 2's (1), (2), (3), the server's part of (5)
  and (6) passed, and open are (4), the owner's photos and Immich's jobs, (5)'s RKMPP chosen in
  Immich and the names of the App Store's hint, and step 1's open parts (Open owner actions, 11, 13
  and 14). Of its (2), the reads of `/proc/device-tree/compatible` and `/dev/dri` inside the
  container were not run (the models loaded from their rk3588 files, and the log has no 'Could not
  read /proc/device-tree' line), and the log of (6)'s probe was not searched for a download.
- Review findings: the branch's history names the findings of its reviews in a fresh context as
  fixed (d587d32: an install that started every companion before it waited for any, and a rollback
  that removed the containers without a stop; 3071f26: the tests from the review of the web UI
  stage) and records none left unfixed. The first review of this record (9c3714f) in a fresh context
  found a false sentence (that nothing read GET /apps/installed after the reboot), the grep that
  could miss a failure line, and inexact wording (a sampling interval given as the longest stretch
  without I/O, health after each action where it was read after the start and the restart, the Now
  bullet's before and after the reboot, the listing of (5), a confirmation by hand that no log
  records, the sda and pool bullets' older reads): all fixed in b2c9dce. The review of the pass
  (e2a5c86) in a fresh context found claims wider than the device check (every condition of the
  three steps, before and after the reboot), (6)'s administrator's sign-in not named among the
  owner's items, (8)'s "still list" without its evidence, "merged into `main`" before the pull
  request, a boot id that no log held, `make check` named for a tree it had not run on, this bullet,
  the Dev device bullet's wording, the Now bullet's order and the state's time: all fixed in the
  next commit. The review of that fix in a fresh context found its "(1) to (8) before the reboot"
  false for (7)'s pool disk and for the listings of (5) and (8), shown after the reboot, (6)'s
  sign-in missing from the steps left aside, the order of steps 2 and 3, a count that read as a
  second count, and a `deploy.sh status` without a log: fixed in the same commit, with `make check`
  run again on its final tree.
- Open, the administrator first: Immich has no administrator, and until the owner registers one,
  anyone on the LAN who opens port 2283 can register as its administrator (Open owner actions, 12).
  Immich stays installed on the dev device. `make check` passed on the tree of this record's last
  commit.

### 2026-11-16: A sixth batch: the RK3588's video hardware, disk idle timeouts, a pool's balance, share options

- Four entries, each built test-first on a branch of its own on 2026-11-15, merged into the branch
  `mvp.batch-6` (not into `main`) with their ADRs numbered in merge order: Jellyfin gets the
  RK3588's video hardware for RKMPP through a hardware profile, unprivileged
  (`apps.rk3588-hardware-acceleration`, ADR-0377); data disks get an idle timeout kept in UNOS's
  udev rule, and nothing UNOS does periodically wakes a sleeping disk (`storage.disk-spindown`,
  ADR-0378); a pool's balance runs in a host unit, by default with a usage limit of 20% and a full
  balance behind a confirmation, with pause, resume and cancel (`storage.pool-balance`, ADR-0379);
  a share can require encryption, serve Time Machine and list its snapshots as Previous Versions
  (`shares.per-share-protocol-options`, ADR-0380, superseding ADR-0086 and ADR-0161). The merge of
  the disk branch renumbered the hardware entry's own ADR in its adr list, set right in d70dd12.
- Reviews in a fresh context before the device, the findings fixed with tests: the hardware profile
  applies only with Rockchip MPP's node, and a Jellyfin installed without it says so on its card
  and after the install; a balance's pause and cancel kept apart (the kernel pauses a balance with
  both asked), and a shutdown pauses a balance instead of cancelling it; the RAID monitor, the
  monitoring endpoints, the trash expiry and the SMART monitor leave sleeping disks asleep, and
  `install.sh` turns smartd off, whose reads every 30 minutes restart a disk's standby timer; the
  share options' checks at the render and the import, avahi-daemon's restart, and an smb check that
  asks Avahi itself.
- Device check (the dev device, kernel 6.1.172, the pool `data` on sda; times UTC; each step's SD
  MiB; the deploys' MiB in Dev device). The integration tree 57be517 at 01:02: `scenario.sh all`
  from 01:05 (20.160 MiB) passed 10 areas and failed two steps. `smart`: sda still active 990 s
  after its 5 minutes, with no read or write; the power read of GET /storage/disks, `smartctl -n
  standby -i`, sent an awake disk IDENTIFY, which restarted its timer (smartd also ran then).
  `smb`: after the last snapshot's Delete, Samba 4.22's smbclient reports smbd's empty list of
  shadow copies as NT_STATUS_INVALID_NETWORK_RESPONSE. Fixed on the branch: the power read is
  `hdparm -C` (97bc1a4; its reviews: EPC and SCSI power conditions, a hung read bounded, c9a2b68
  and 434d410), and the smb check proves Previous Versions with two snapshots and the SHA-256 of
  the version it opens (8921320, 784fb5f, 677610a). By hand then: Samba's vfs modules fruit,
  shadow_copy2 and btrfs installed (0.016), the 19 tests of `test_smbconf_testparm.py` passed with
  the device's testparm (0; the cycle script's FAIL line there looked for a summary line that
  pytest's `-q -q` leaves out), `storage.disk-spindown`'s step by hand (2), the rule's line with
  `-S 240` and udevadm test's RUN for sda (0.105), and `storage.pool-balance`'s (2), a full balance
  running on across `docker restart unos-supervisor` (1.418), and (3), pause, resume and cancel
  with their audit entries (0.047).
- RK3588 at 04:21 on that tree, at the owner's word for the image: Jellyfin installed (1262.047
  MiB, the image's pull), its container unprivileged with the five nodes, Docker's masks without
  `/sys/firmware` and AppArmor unconfined (1.137), ffmpeg in it decoding with rkmpp and encoding
  with hevc_rkmpp at 15.4x and h264_rkmpp at 16.9x, where libx265 ran at 0.267x (0.227), and OpenCL
  on the Mali-G610 (0); the same after a reboot from the API at 04:26:13 (0.121, 0.016, 0), then
  the uninstall and the folders `apps/jellyfin` and `media` removed (1.117).
  `/proc/mpp_service/load` showed no load: it wants `load_interval` set first, which the check did
  not write, so step (4)'s load on the decoder and encoder cores was not shown.
- 434d410 at 06:53: `scenario.sh smart` (12 steps, 0.492 MiB) and `smb` (37 steps, 5.336) OK; step
  18 recorded smbd's NT_STATUS_INVALID_DEVICE_REQUEST for a volume without `.snapshots`, which the
  user guide now names (cc8aba3). A reboot from the API at 07:17:10: `storage.pool-balance`'s step
  by hand (5) failed, the full balance idle after the boot (5 chunks, 2 balanced a minute before
  the reboot; 0.133), and `storage.disk-spindown`'s (3) and (4) failed: sda, with the rule's 20
  minutes, still active after 22 minutes (0.164; the step read no I/O counts, and from 07:44 to
  08:13 the kernel's counts since the boot stayed at 182 reads and 22 writes).
- The finding of that reboot: sda's own automatic offline data collection ("Auto Offline Data
  Collection: Enabled", suspended by each command of the host and resumed later) kept it out of
  standby for hours, with `-S 240`, `180` and `120` through 35, 27 and 18 minutes of watching; with
  `smartctl -o off` and `-S 120` it slept 661 s later (10:29 to 10:40), and it was then restored
  (ADR-0378). Fixed: a Save with a timeout turns the collection off and records that in the rule,
  and Off turns it on again for a recorded disk alone (7f33ede; its review: an unclear answer
  recorded, the old state put back when the rule cannot be written, 5d79302); the smart check reads
  it, proves it off and restores it.
- 5d79302 at 13:39: the Save of sda's 20 minutes turned its collection off and recorded it (0.398);
  `scenario.sh smart` (14 steps, 0.414) and `smb` (37, 5.371) OK. Then 20 GiB of zeros into the
  pool (0.070), sda's own timer off (`hdparm -S 0`, so that only the rule could set it), a full
  balance started, and a reboot from the API at 14:03:25: sda's collection still off and recorded
  (0); sda in standby 1201 s after its last read or write, with `hdparm -C` a minute apart, so udev
  applied the rule's 20 minutes at boot; GET /storage/disks standby, Disk Health STANDBY, and sda
  still asleep after that read (0.168). `storage.pool-balance`'s (5) failed again: idle after the
  boot (0.145); the kernel log says the balance ended at 14:04:32, about a minute after the boot
  (the cycle's log kept no earlier kernel line of that boot), as the kernel's resume with usage=90,
  which passes over full chunks, ends it (0ccb107's measurement; the reboot of 14:42 showed that
  resume line).
- The finding of that reboot: on every resume, the kernel's at a mount and Resume Balance's, Linux
  6.1's update_balance_args() (fs/btrfs/volumes.c) gives each chunk type without a usage filter
  usage=90, so a paused full balance goes on only through the chunks less than 90% full. No
  behaviour change: the card's note of a paused balance and the full balance's warning (en, ru),
  the user guide, ADR-0379 and the entry's notes say so, with the way to rewrite every chunk:
  cancel it and start a new full balance (0ccb107, 26921a6).
- With 256 MiB files in the pool, every second removed (chunks about half full; 0.078), a full
  balance and a reboot from the API at 14:42:26: the kernel log said `balance: paused` before it
  and `balance: resume -dusage=90 -musage=90 -susage=90` at the mount, no unit `unos-balance-data`
  was loaded, GET answered running at 6 of about 31 chunks, and Cancel ended it (0.160). Then
  `scenario.sh all` OK, 12 areas, 187 steps (21.832 MiB), no Traceback or Killed in the
  supervisor's log, check.sh OK (30.1 MiB since the boot).
- `storage.disk-spindown`'s step by hand (7): smartmontools inactive and disabled, as found (it was
  active and enabled at 01:04, and was turned off during that night's measurements of sda's timer);
  sda got 1 hour at 15:17:52 (0.145) and was in standby at the step's one read at 17:47:55
  (0.023): nothing restarted its timer in the hour before that read, so no hourly check of UNOS
  kept it awake, as the step asks (one read does not show that nothing woke it earlier in the 2.5
  hours); then its timeout went back to 0, as found at 01:04 (0.309): the rule removed and the
  collection on again.
- The uninstallation (c6b2fa5, then its reviews' fixes 93a4c81, 19593be and cc9482e; 1040834 a
  comment): `deploy/uninstall.sh`'s remove_disk_idle_timeouts runs `hdparm -S 0` on the disks of
  UNOS's rule and turns their recorded collection on again, then removes the rule, keeping the
  records of the disks it could not undo, each tool bounded and its output in files of its own, and
  a stop in the step leaves the rule whole. It has not run on a host: only the stub tests of
  TestUninstallScript in `test_deploy_scripts.py` show it.
- The final tree cc9482e at 19:19 to 19:21, with sda as found (timeout 0, the collection on, no
  rule; 0): `scenario.sh smart` (14 steps, 0.328 MiB) and `balance` (11 steps, 0.234) OK,
  `deploy.sh status` equal, no Traceback or Killed in the supervisor's log, check.sh OK (71.6 MiB
  since the boot of 14:42). The reboot checks ran on 5d79302; cc9482e differs from it at runtime in
  `read_rule`'s reading of lines that UNOS does not write, the balance card's texts and
  `deploy/uninstall.sh`. `read_rule` reads the lines that UNOS writes as before, udev applies the
  rule at boot, and the uninstallation is no step of `storage.disk-spindown`, so its pass rests on
  the reboot checks of 5d79302, without a reboot of cc9482e (Open owner actions, 10). 1040834 and
  this record change no runtime behaviour.
- Review findings left unfixed, with the reason: (a) the balance card's 90% sentence shows under
  every paused balance, also one with a usage limit, where it does not apply; it is worded as a
  condition ("When a paused full balance goes on"), so it is not false, and telling the kinds apart
  needs the supervisor to report the balance's filters (`btrfs balance status -v`), a behaviour
  change left for later. (b) The uninstaller: when Docker cannot be reached, its backup step says
  the data volume is gone (as after an earlier run) although the daemon is only down; before this
  change it printed a false "Backup created" in that case. (c) The uninstaller: a failed `mktemp
  -d` also skips `hdparm -S 0`, on purpose: the tools' output must go to files, so that a stuck
  tool cannot hold the script's output, and the end names the command. (d) The uninstaller: no test
  asserts that hdparm and smartctl read from /dev/null (the tests already run with standard input
  at /dev/null). (e) A byte-for-byte copy of the rule in the backup folder was rejected: nothing
  would read it, while the records-only rule is read by a new installation and by another run. From
  the branch's history: no test checks that the ADR an entry's notes open with is in its adr list
  (d70dd12: no rule of ADR-0203 asks it, and four older entries would fail it); and the pages that
  list the pools still scan every disk when an administrator opens them (ADR-0378, Consequences),
  which the browser look of `storage.disk-spindown`'s step by hand (6) would observe on the device.
- A review of this record in a fresh context corrected it: the reason for `test_storage.py` in
  `storage.disk-spindown`'s verified_by (the SMART monitor's read of a disk in standby leaves it
  asleep; GET /health/full without a scan of the disks is `test_health_monitor.py`'s), its notes'
  HUP sentence, which 1040834 made false, what step (7)'s one read shows, and the I/O counts of
  07:17 and the 14:03 balance's resume, which the cycle's logs do not show; and
  `apps.rk3588-hardware-acceleration`'s step 1, whose step by hand (4) did not show the load on the
  decoder and encoder cores either. Its doubt of `storage.disk-spindown`'s pass (step (6) not run,
  no reboot of cc9482e) is the owner's to settle (Open owner actions, 10).
- Passing now: `storage.disk-spindown`, with `test_storage.py` and `test_files_security.py` added
  to its verified_by. Open, waiting on the owner (Open owner actions, 8 to 11):
  `storage.pool-balance` (its step by hand (1), and the page's parts of (2) and (3), in a
  browser), `shares.per-share-protocol-options` (a Mac's Time Machine backup, Previous Versions on
  a Windows computer), and `apps.rk3588-hardware-acceleration` (step 1's load on the decoder and
  encoder cores and its look at the App Store and Jellyfin's dashboard, with Jellyfin installed
  again at the owner's word; step 2, Immich's NPU, once `apps.compose-stacks` is merged, and the
  Immich administrator account). `GLOSSARY.md` gained Protocol options. `make check` passed on
  this record.

### 2026-11-15: Armbian on the dev device upgraded to 26.11.0-trunk (kernel 6.1.172)

- The owner asked to "update Armbian on the W3 to the current one". The board tracks Armbian's
  nightly repository for `armsom-w3` (beta.armbian.com); its package lists dated from January.
  The upgrade stayed on that repository and on the vendor kernel branch (the kernel choice is the
  owner's, ADR-0376): 26.2.0-trunk.151 to 26.11.0-trunk.133, kernel 6.1.115 to 6.1.172 (Dev
  device has the steps, versions and SD writes). The owner's overlay lived in the old kernel's dtb
  directory, which `/boot/dtb` no longer points to after the upgrade: it was copied over, and
  `docs/INSTALL.md` now says so for any overlay of one's own.
- After the reboot: the RK3588's video, GPU and NPU nodes, the JMB58x and the RTL8125 are there,
  the pool mounted with UNOS's options, check.sh OK, and `scenario.sh all` passed with its ACL
  step, which had been skipped for want of setfacl.

### 2026-11-15: Notes, a ledger entry and guard tests for the BPI-W3 (ADR-0376)

- The owner asked to describe support for the BPI-W3, the dev device, by analogy with the BPI-F3's
  #81, then to do it, after merging #81 and asking for the dev device to be brought up to `main`.
  `main` e80e2d5 was deployed to the device first (Dev device): its supervisor's pip layer built
  again (440.9 MiB on the SD card), and check.sh passed. Nothing went to the BPI-F3, which is
  switched off.
- Read on the board, without changing it: the device tree of Armbian's `armsom-w3` image; the
  eMMC with nine partitions beside two boot partitions; the pool's hard disk behind a JMicron
  JMB58x AHCI controller on a PCIe 2.0 x1 link, the M.2 Key M slot empty; only soc-thermal with
  passive trips (75 and 85 C), the six other zones with a critical trip alone; no fan among the
  cooling devices; an extra device tree overlay that turns on two PCIe controllers with nothing
  on them. The review in a fresh context took the UGREEN firmware on the eMMC (ADR-0225) for the
  board's own; the owner set that right: the device is a BPI-W3, and the firmware is the owner's.
- ADR-0376 (proposed): no code of its own for the RK3588; a section of `docs/INSTALL.md`, a line
  of `README.md`, the ledger entry `deploy.arm64-bpi-w3` and guard tests on the board's facts:
  the flash never listed or formatted, SATA and NVMe pools made without the K1's workarounds, the
  board's compatible among the RK3588 cases of the K1's NVMe rules, and check.sh against
  soc-thermal's 75 C. `GLOSSARY.md` named the dev device an ArmSoM Sige7; it names the BPI-W3 now.
- The review's other findings, fixed: btrfs turns on discard=async by default only from kernel
  6.2 and UNOS mounts pools with noatime alone, so the texts say what UNOS does under the vendor
  kernel 6.1 (no K1 workaround, fstrim.timer) instead of "with TRIM"; `install.sh`
  and the web UI's builder stage have not run on the board; `update.sh` builds both images
  without a cache; the entry's notes say what `scenario.sh all` covers and give the checks by hand.
- The device check: `scenario.sh all` before and after a reboot from the API, then the checks by
  hand of the entry's notes before and after a second one (Dev device; the results in the
  entry's notes); all passed. The entry stays open: step 1 needs
  a second microSD card, and a pool made on the board a spare disk.
- Three reviews in a fresh context; the last found only wording, fixed. `make check` passed on the
  final commit (7416 tests), which was merged as main dfe81f5.

### 2026-11-13: The idle load of UNOS within a budget on the BPI-F3 (ADR-0374, ADR-0375)

- The owner found the board at about half its CPU and memory and 71 C without a fan, and asked
  that such load never happen again. Most of it was a test video that Frigate decoded and searched
  in a loop (its camera `test` is now off in the stack's config, on the pool), the rest UNOS's:
  each open dashboard tab took a stats sample every two seconds in the event loop, 0.4 s of the
  K1's CPU each (the list of 311 host processes), the walk for upload leftovers went through
  Docker's data root on the pool, and the healthcheck started a Python every 10 seconds, 0.5 s of
  CPU each. ADR-0374 (d76096a) shares one sample between the tabs, in a worker thread, with the
  process list at most every 10 s, leaves Docker's data root out of the walk, and gives
  `scripts/dev/check.sh` a section that fails for a container of UNOS above 15% of a core or a
  thermal zone within 5 C of its first passive trip. ADR-0375 (07f9c47): the healthcheck asks
  with bash over `/dev/tcp` (0.01 s) and the process list reads the ten it shows in full only
  (0.41 s to 0.13 s).
- Measured on the board with the cgroup's CPU counter, `install.sh` of 07f9c47: unos-supervisor
  3.5% of a core with no dashboard open (its process 2.9%, spread over the event loop and four
  worker threads; before, peaks of 40 to 46% every ten seconds), 5.6% with two simulated tabs
  (two threads that call `shared_system_stats` every two seconds in the container; before, with
  one real tab, 15.5% on average and peaks of 58.8%); unos-webui 0.3%; load average 0.2; the
  thermal zones 45 to 47 C.
- Review in a fresh context: no finding. Not done: the same measurement with two real tabs,
  which needs the owner's sign-in, so `system.idle-load-budget` does not pass yet.

### 2026-11-13: UNOS deployed on the BPI-F3, with Home Assistant and Frigate on its pool

- At the owner's request ("deploy UNOS on the board, then the custom Home Assistant and Frigate
  containers by the rules of UNOS; do everything yourself"), on the board that ran the stack of
  github.com/und3f1ned/bpi-f3-frigate-ha. `install.sh` from a bundle of this branch set up the
  host and built the supervisor on the board (about 35 minutes); the web UI's build crashed in
  Node.js 22 twice, also with `--no-maglev` (nodejs/node#66845), so ADR-0373 superseded ADR-0371:
  on a K1 the web UI's image comes from another machine, and `install.sh` and `update.sh` build
  only the supervisor there. Its image was made from static files built on the workstation, and
  `install.sh`'s own functions started UNOS and its unit.
- Storage (ADR-0372, the owner's decisions): the stack's data (15 GB with Docker's) was copied to
  a USB disk and checked with checksums, the md RAID1 of the two SATA SSDs was taken apart (fstab,
  mdadm.conf and the initramfs follow; the old files are kept as `*.k1-before-unos`), UNOS's
  `create_pool` made the pool `data` (btrfs RAID1, with TRIM), and Docker's data root (the
  subvolume `.docker`) and the apps' data moved to it. The stack runs with a `compose.override.yaml` (data in `apps/<app>`, log
  rotation). Downtime of the cameras: 15:44 to 16:04 and 16:26 to 16:40 MSK.
- Checked on the board: Frigate's detector on the NPU about 24 ms, its camera at 5 fps; Home
  Assistant answers; UNOS's health 200; the pool healthy; `fstrim` trimmed the pool;
  `cpu_temperature` is cluster0's. After the reboot of 16:43 MSK everything came back by itself
  (the pool 203 s into the boot, Docker at 220 s) with 3.2 MiB written to the microSD card.
- Review in a fresh context: no blocker. Fixed: a rollback of `update.sh` on a K1 gives
  `deploy-webui:latest` back to the previous image, so it now says to load the new one again; the
  subvolume of Docker's data root is `.docker`, which the Storage page neither lists nor deletes
  as a volume (it was `docker`); the steps of `docs/INSTALL.md` for a fresh K1 (a first run of
  `install.sh` before the image, `scp` and `docker load -i` instead of a pipe into sudo, QEMU's
  binfmt, the manual build and upgrade).
- `install.sh` of 6007166, run again on the board at 17:37 MSK, went to its end on the K1 path: the
  supervisor from the build cache, no web UI build beside the loaded image, UNOS and its unit up.
- Not done: the administrator account of UNOS and the board's dev.env (passwords, the owner's),
  so `scripts/dev/scenario.sh` did not run and `deploy.riscv64-bpi-f3` does not pass yet. The USB
  disk keeps the checked copy of the old data. The board's sshd allows root to sign in with a
  password (Armbian's setting); root's key login of `scripts/dev/` was added.

### 2026-11-13: On the K1 only NVMe drives go without power saving and TRIM (ADR-0370)

- The owner's BPI-F3 showed that NVMe, not TRIM, is the K1's problem: its NVMe drive hung under
  load and, after a warm reboot, never became ready again, and the slot's power is not switched by
  the K1's PCIe driver. The board now runs two SATA SSDs in an md RAID1 behind a JMB582
  M.2-to-SATA adapter, with TRIM and `fstrim.timer`. At the owner's request ADR-0370 supersedes
  ADR-0369: `install.sh` no longer turns `fstrim.timer` off on a K1 (its udev rule touches NVMe
  drives only), a pool is made with `--nodiscard` and mounted with `nodiscard` only when an NVMe
  drive is among its devices, and its fstab entry then keeps fstrim off it with
  `X-fstrim.notrim` (util-linux 2.41 on the board knows it); `docs/INSTALL.md` advises SATA
  behind an M.2-to-SATA adapter or USB SSDs and advises against NVMe.
- Checked as well: a pool's disk missing at boot leaves nothing on the system disk, since the
  mountpoint of a pool that is not mounted is immutable and the supervisor mounts the pool at its
  next start (ADR-0034); UNOS does not move Docker's data root, and `docs/INSTALL.md` now tells a
  K1 host that moves it to make Docker require that mount, as the stack does with
  `RequiresMountsFor=`. `install.sh` installs mdadm, which UNOS does not run, and Debian's mdadm
  writes the arrays of old NAS disks into mdadm.conf: the new entry `deploy.no-unused-mdadm`.
- Review in a fresh context: no blocker. Fixed: the ledger's steps, which wanted an NVMe pool to
  survive a reboot on a board without one (the NVMe behaviour stays with the backend tests), the
  mount again after a busy unmount, which now cannot fail on reading the pool's devices and keeps
  TRIM off on a K1 whose devices it cannot read, the claim that the supervisor mounts a late disk
  by itself, the advice to move Docker's data off the card without a guard, NVMe filesystems that
  UNOS does not manage, and the tests of the import and of that mount again on a K1. Recorded in
  ADR-0370: an NVMe drive below device mapper, or missing from a degraded pool, is not seen.
- The board was only read over ssh. Open as before: every step on the board (ADR-0018).

### 2026-11-13: UNOS for the Banana Pi BPI-F3 (SpacemiT K1, riscv64), built but not yet on the board

- At the owner's request, `deploy.riscv64-bpi-f3` (ADR-0369, proposed): `install.sh` accepts
  riscv64 and takes Docker from the distribution there; the supervisor's pip layer installs pip
  26.3 and on riscv64 compiles five packages with a Rust toolchain it removes again; the web UI's
  builder runs Alpine 3.22's Node.js 22 everywhere, since the `node` image has no riscv64 build;
  on a SpacemiT K1 a udev rule turns off the NVMe drives' APST and ASPM L1, `fstrim.timer` goes
  off, and pools are made and mounted without TRIM; the dashboard shows the K1's
  `cluster0_thermal`. The K1's VPU and NPU serve apps, not UNOS: they went into the new entry
  `apps.spacemit-k1-hardware-acceleration`, and the App Store's platforms into
  `apps.catalog-platforms`.
- Checked on the workstation: both images built for linux/riscv64 under QEMU from the pinned
  bases (whose indexes list riscv64), the supervisor's pip layer in about 25 minutes; the riscv64
  supervisor answered `/api/v1/health` with 200, and the arm64 images built as well. The udev rule
  passed `udevadm verify` (systemd 257). The board was only read over ssh. `make check` passed.
- Review in a fresh context: the first version turned NVMe power saving off in a unit before
  `local-fs-pre.target`, as the stack on the board does; the board's journal showed the drive
  appearing 63 ms before that target, so it became a udev rule, and the reviewer then found that
  the controller's APST setting appears only after identify, so the rule runs the script when the
  drive's disk appears. Fixed as well: the docs, the ADR and the changelog that still named the
  unit, a `udevadm settle` that could stop the installation, the trim decision read twice in one
  Create, the ledger's notes, "tested" where nothing ran on the board, a wrong Dockerfile comment
  and the Docker packages `uninstall.sh` names. Recorded in ADR-0369: a pool mounted before UNOS
  took it over keeps its options until it is mounted again, and `nodejs~22` and `pip==26.3` are
  not fixed by a digest.
- Open: every step on the board (it runs another stack; making it a device for UNOS is the
  owner's call), then the device and reboot checks (ADR-0018).

### 2026-11-12: A fifth batch: a repair job, a streaming restore, no polling, renamed users

- Four entries, each test-first by an agent of its own: Repair permissions as a background job
  with progress over the events socket, one at a time and a stop (`shares.repair-in-background`,
  ADR-0363, superseding ADR-0155 and ADR-0006); a restore that checks and extracts the archive in
  one streaming pass, half the room in /tmp (`backup.streaming-restore`, ADR-0364); no page polls
  the API, with a check that fails for one (`webui.no-http-polling`, ADR-0365 to ADR-0367); and
  renaming a user with its SMB account and uid (`auth.user-rename`, ADR-0368). The repair and
  polling branches both added messages to the events socket; the merge keeps both. The ADRs were
  renumbered in one pass; the repair entry's adr list line, the same in two branches, was then
  corrected by hand.
- Review, a reviewer per branch and a skeptic per pair: one major finding, fixed: after a restart
  of the supervisor the Shares page kept a dead repair showing with only Stop. Fixed too: a share
  deleted or renamed during its repair, an audit entry for a repair a stop cut short, the
  scrubs after a reconnect, a stronger polling check, a file named unos.db/. in an archive, and
  for renames each name of a uid recorded for restores, a stale row of the new name, and the
  login history of a renamed user. `make check` passed on the fixes, and 298 E2E tests of the
  pages touched. Merged as main 7827340.
- Device check of the integration tree b9aaea5 around the reboot from the API at 19:37:03 UTC:
  `scenario.sh shares` (3.945 and 3.227 MiB), `restore` (7.648 and 7.367), `smb` (32 steps
  now, with the rename: 3.988 and 3.812) and `backups` (0.406 and 0.383) OK before and after.
  After the deploy of the fixes (5deee90, 20:14 UTC): `shares`, `restore` and `smb` OK; that
  restore measured 48.664 MiB, 35.5 of them in its read-only step 2 while the deploy's writes
  still went on, and a run on the idle device right after it 7.262 MiB, as before.
- Passing now: `shares.repair-in-background`, `backup.streaming-restore`,
  `webui.no-http-polling`, `auth.user-rename`. The Linux-only tests of the repair walk wait for
  the rootfs of `scripts/dev/linux-tests.sh` in the device's RAM (the owner's).

### 2026-11-12: A fourth batch: hot-plugged disks on the Storage page, a dialog stack, every smb.conf copy kept

- Five entries were taken; two were built already: `auth.api-token-last-used-throttle` waits only
  for its device measurement, which needs an API token on the device (a credential, the owner's,
  ADR-0024), and `apps.no-legacy-default-pool` only had one stale test comment, reworded. New:
  the Storage page reloads its lists when the stats stream's block devices change
  (`storage.hot-plugged-disks`, ADR-0360), open dialogs form a stack whose top one alone answers
  Escape and under which the others are inert (`webui.dialog-stack`, ADR-0361), and every replaced
  smb.conf and import backup is kept in a dated copy, the newest 10 of each kind
  (`shares.keep-every-replaced-copy`, ADR-0362, superseding ADR-0085, ADR-0092 and ADR-0309).
  SMART of a hot-plugged disk got an entry of its own, `storage.hot-plugged-disks-smart`.
- The merges were plain and renumbered in one commit; the device cycle ran on the integration
  tree while the review ran. Review, one reviewer per branch and a skeptic: no blocker; fixed:
  the Storage page's loads numbered so a late answer cannot overwrite a newer one, a device
  reload leaving the error alert, the dialogs under the top one made inert, a depth per dialog,
  only regular files counted as copies, no copy written when any kept one has the same bytes,
  and the smbconf check making two copies to show that the first stays. `make check` passed on
  the fixes, and 272 E2E tests of the pages touched. Merged as main a9adcb1.
- Device check of the integration tree d149c3a around the reboot from the API at 14:45:53 UTC:
  `scenario.sh smbconf` (2.988 and 2.477 MiB), `smb` (3.617 and 3.148) and `files` (0.148 and
  0.125) OK before and after. After the deploy of the fixes (2bb76a8, 15:23 UTC): `smbconf` OK
  with its 17 steps (3.469 MiB) and `smb` OK (3.070 MiB). No second reboot for the fixes.
- Passing now: `shares.keep-every-replaced-copy`. Open: `storage.hot-plugged-disks` and
  `storage.hot-plugged-disks-smart` (a spare disk, the owner's), `webui.dialog-stack` (the Users
  page in a browser on the device), `auth.api-token-last-used-throttle` (its measurement with an
  API token, the owner's).

### 2026-11-12: A third batch of four, checked on the device across a reboot, faster

- Four branches, each test-first by an agent of its own: the NUT password write-only and upsc
  on the host (`system.ups-monitoring`, a safety fix, ADR-0356), the certificates' honest status
  (`security.custom-certificates`, ADR-0357), restored copies listed and deleted
  (`storage.restore-copies-deletable`, ADR-0358) and step 5 of `security.audit-admin-actions`,
  the action filter (ADR-0359). The certificates agent stopped before its commit; its staged
  work was checked (backend tests, 161 E2E tests, svelte-check, the texts) and committed through
  the hooks. To go faster, as the owner asked, the last merges were plain and renumbered in one
  commit, and the device cycle ran on the integration tree while the review's fixes were made.
- Fresh-context review, one reviewer per branch and a skeptic per pair: no blocker; fixed: an old
  0644 UPS settings file, UPS values with decimals, the certificate store made atomic under a
  lock, the country field and the dialog's errors, a stale certificate list, printable
  organizations, a copy's btrfs description forged through its name, and log_action taking only
  known actions. The device check showed one more, fixed: a self-signed certificate made with an
  organization was listed as Custom. `make check` passed on the fixes, and 202 E2E tests of the
  pages touched. Merged as main b01cf92.
- Device check of the integration tree 8150936 around the reboot from the API at 13:11:00 UTC:
  `scenario.sh volumes` (11 steps, now with a restored copy) and `files` OK before and after (SD
  MiB 1.516 and 0.910, 0.121 and 0.121); the checks by hand (0.421 and 0.644 MiB) OK but for the
  self-signed type above. After the deploy of the fixes (0a5294c, 13:29 UTC): `scenario.sh
  volumes` OK (1.559 MiB) and the checks by hand (0.969 MiB) OK; their one FAIL line read the
  key's and the certificate's stat in each other's place, a fault of the check script (the key
  is 600, the certificate 644), corrected since. No second reboot for the fixes.
- Passing now: `storage.restore-copies-deletable`. Open: `system.ups-monitoring` (no UPS, NUT an
  owner install), `security.custom-certificates` (serving stored certificates),
  `security.audit-admin-actions` (pools, containers, apps and network interfaces on the device;
  auditing the firewall, the certificates and the login history's clearing).

### 2026-11-12: A second batch of six, reviewed, merged and checked on the device across a reboot

- Six entries' steps, each test-first by an agent of its own, merged into one integration branch
  with their ADRs renumbered in merge order: the audit of pools, volumes, snapshots, containers
  and apps (`security.audit-admin-actions` steps 1 and 2, ADR-0350) and of backups, power,
  scheduled tasks and the host's settings (step 3, ADR-0351, with the new action task_run);
  steps 1, 2, 4, 5, 6 and 8 of `storage.edge-cases` (ADR-0352); step 2 of
  `shares.restore-uid-guards`, a record of every SMB uid handed out (ADR-0353); step 2 of
  `files.upload-edge-cases`, leftovers of interrupted uploads found 10 minutes after each start
  and removed on request (ADR-0354, which supersedes ADR-0167); and
  `backup.drop-unused-include-options` (ADR-0355). The two audit merges conflicted in their
  docs, the audit page's names and the entry's notes; both sides were kept.
- Fresh-context review, one reviewer per branch and a skeptic per pair: no blocker; the
  confirmed findings were fixed, among them a failed part-way change that wrote no entry (a pool
  create after mkfs, a removal after the unmount, an uninstall that stopped the app), a restart
  of UNOS's own containers, a hung realpath on a network mount, the rows from before the uid
  record, the leftovers walk's threads, memory and depth, and a stale list after a refusal. A
  second reviewer on the fixes found three more, fixed too: a leftover whose folder was replaced
  blocked every later removal, realpath killed by timeout reaches the supervisor as -9, and a
  quota limit that does not answer. Three paths that keep a new volume after a 409 or a failed
  removal still write no audit entry (ADR-0350, Consequences). `make check` passed (7049 tests
  on the last fixes) and 367 E2E tests of the pages touched on the stand-in. Merged as
  main 641f2a5.
- Device check of main 641f2a5 around the reboot from the API at 04:35:30 UTC: `scenario.sh all`
  OK before and after, 147 steps passed and 1 skipped (SD MiB files 0.715 and 0.207, volumes
  0.449 and 0.484, smart 0.035 and 0.020, backups 0.441 and 0.391, smb 2.969 and 3.031, smbconf
  2.277 and 2.371, shares 3.027 and 3.203, scrub 0.516 and 0.449, offsite 0.480 and 0.555,
  restore 7.645 and 7.652). The checks by hand (1.138 and 1.222 MiB): the audit entries of a
  volume, its snapshot, a scrub task (created, changed, run, deleted), the time zone there and
  back and a backup, and nothing for refused or unchanged requests; the reboot's system_reboot
  entry in the log after the boot, the chain intact; a subvolume whose name forges list lines
  shows no phantom volume; the smb_uids table; a leftover found, listed with its size, the
  refusals of a plain and a fresh file, and its removal; a backup's manifest without options.
- Passing now: `files.upload-edge-cases` and `backup.drop-unused-include-options`. Open:
  `security.audit-admin-actions` (step 5, and pools, containers, apps and network interfaces
  on the device), `storage.edge-cases` (step 7 with a real bind mount on the device),
  `shares.restore-uid-guards` (its crafted cases rest on the tests; no marked SMB account on the
  device now).

### 2026-11-12: Six MVP fixes, reviewed, merged and checked on the device across a reboot

- Six branches, each test-first by an agent of its own, merged into one integration branch with
  their ADRs renumbered in merge order: Samba's refusal of SAMR password changes
  (`shares.password-changes-only-through-unos`, ADR-0342), the own-account audit entries
  (`security.audit-admin-actions` step 4, ADR-0343), an unmount without Docker refused
  (`storage.edge-cases` step 3, ADR-0344, superseding ADR-0070), the backup upload and restore
  guards (`backup.edge-cases` and `shares.restore-uid-guards` step 1, ADR-0345, superseding
  ADR-0166), the CPU's temperature (`system.temperatures`, ADR-0346) and the upload idle
  timeout (`files.upload-edge-cases` step 1, ADR-0347). The agent of the last one stopped
  before its commit; its staged change was committed through the hooks by the integrator.
- Fresh-context review, one reviewer per branch and a skeptic per pair of branches, then one more
  reviewer on the fix commits. Fixed: the smb check's SAMR step would have misread Samba 4.22's
  answer (its smbpasswd prints MS-ERREF's description, not "Password restriction"); turning 2FA on
  or off is conditioned on the current state and on the secret its code was checked against, and
  a setup never replaces the secret of 2FA that is on; a move checks every item, a bind-mounted
  file too, against the mount table before any moves (ADR-0348, superseding ADR-0170); AMD's Tdie
  before Tctl; a restore refuses a database that gives one SMB uid to two accounts (ADR-0349); the
  E2E stats fakes, stale ledger notes and ADR texts. Refuted: a second gzip pass of an upload
  check, and a dated research note's sentence (given a dated remark instead). New ledger entry
  `backup.drop-unused-include-options`. `make check` passed (6852 tests, then again on the last
  fixes), the E2E specs of the pages touched passed on the stand-in (270). Merged as main 405d318.
- Device check of tree 8ea5a08 (23:06 UTC deploy) around the reboot from the API at 23:22:13 UTC:
  `scenario.sh all` OK before and after, 147 steps passed and 1 skipped (SD MiB files 1.242 and
  0.094, volumes 0.488 and 0.488, smart 0.020 and 0.020, backups 0.355 and 0.363, smb 3.000 and
  3.020, smbconf 2.219 and 2.359, shares 3.004 and 3.184, scrub 0.406 and 0.438, offsite 0.516
  and 0.512, restore 7.332 and 7.574). The smb check's new step 21 got Samba's refusal of a SAMR
  change (`smbpasswd -r`) with passdb.tdb unchanged; the restore check's backups hold no fstab.
- Checks by hand, before and after the reboot (scripts of this session, not in the repository): the command
  timeouts' scrub in a session of its own, its cancel, reset-stats, a SMART short test, Run now
  of Scrub, Snapshot and SMART Test tasks, no Killed or Not started in the log (0.480 and 0.591
  MiB); the dashboard's cpu_temperature equal to soc_thermal in sysfs; a volume's own trash, the
  409 of a snapshot, the 0700 of a trash another account made, 0 MiB for a delete, a restore and
  an expiry pass, an item kept across the reboot and an entry 31 days old gone after the pass at
  the start (0.079 and 0.161 MiB); a gzip `.enc` upload refused; a user's own password change,
  2FA on and off and sign-out in the audit log, kept across the reboot (0.713 and 0.706 MiB).
- Two FAIL lines that are no defect of UNOS: the 408 of a stalled upload reached the client only
  when it sent again, since Caddy holds an early answer while the client is silent; the
  supervisor freed the upload's file at 120 seconds, and ADR-0347 now says so. The trash check's
  comparison of the boot with the supervisor's start used the API's boot_time, which moved with
  the clock's correction after the boot; `uptime -s` (23:23:10) and the container's start
  (23:23:23) are in order.
- Main 405d318 deployed at 23:44 UTC (its runtime adds to 8ea5a08 the move check of bind-mounted
  files and the 2FA secret conditions): `scenario.sh files` OK and the upload and audit checks by
  hand OK, but for the same 408 line; `check.sh` OK. No second reboot for that difference.
- Passing now: `storage.commands-time-out-cleanly`, `system.temperatures`,
  `files.delete-to-trash`, `backup.edge-cases`. Open: `shares.password-changes-only-through-unos`
  (a Windows client, an owner action), `security.audit-admin-actions` (steps 1-3 and 5),
  `storage.edge-cases` (steps 1, 2, 4 to 6 and 8, and step 7 with a real bind mount),
  `shares.restore-uid-guards` (step 2), `files.upload-edge-cases` (step 2).

### 2026-11-11: The access log keeps refusals and failures, and the shares and restore checks pass across a reboot

- `deploy.container-logs-off-the-system-disk` (ADR-0338, superseding ADR-0176): uvicorn's access log
  keeps only requests answered 400 or above (test_authz.py's real server, which failed before).
  Before it (main b290ada, 14:42 UTC): 60 idle seconds 0.000 MiB, 100 calls of GET /auth/me with
  the cached token 0.105 MiB, one access line per call in the supervisor's json-file log. Deployed
  as main 96db310 at 15:16 UTC (SD MiB sync 1.129, build-supervisor 12.336, up 3.250, check.sh
  0.016): idle 0.016 MiB a minute, the 100 calls 0.016 MiB, docker logs with the start lines and
  no access line. After the reboot below: idle 0.016, the 100 calls 0.000 MiB; docker logs of
  unos-supervisor and unos-webui (Caddy's TLS lines) both showed their recent lines.
- The scenario check `shares` (ADR-0340) checks a sticky folder of another account (step 3 of
  `shares.acl-aware-parent-check`), Repair permissions, a user's own SMB activation with a token of
  its own, and a guest share. Its first device run (15:24 UTC, 2.859 MiB) failed at the anonymous
  share list, which names no share under restrict anonymous = 1: ADR-0339 supersedes ADR-0098 and
  says so; the check now reports that list and asserts the session to the share by its name. Then
  OK at 15:27 UTC, 25 steps and the ACL step skipped (no setfacl on the device), 2.941 MiB.
- The scenario check `restore` (ADR-0341) restores a backup it made moments before, twice, with two
  SMB users and a share: first run at 15:13 UTC (19 steps, 7.504 MiB; its two copies of the
  database removed by hand afterwards, 0.070 MiB), then OK at 15:38 UTC, 20 steps, 7.207 MiB.
- Fresh-context reviews, three lenses and two refuters per finding: `shares` 14 findings, 13 of
  them fixed in 702ef6f (among them the sticky helper's chmod order, which could have followed a
  symbolic link swapped in by the other account, and a tabbed password printed after tail()) and
  the missing Log entry by this one; `restore` 6, then 8 more on the fixes and the merge, all fixed in fc06047 (the clean-up waits
  for a restore whose answer was lost and keeps the copies of the database when what is not the
  check's changed; the API tokens compared are the relay administrator's, the only ones its API
  lists; with a guest share the refused sign-ins are left out, ADR-0339). Merged as main 1555716
  and d6e98c0 after `make check`; the E2E specs shares.spec.ts and account-smb.spec.ts passed on
  the stand-in (53).
- The reboot from the API at 19:25:58 UTC (the boot of 19:26:54, check.sh OK at 19:28): before it
  `scenario.sh all` OK, 146 steps passed and 1 skipped (SD MiB files 0.145, volumes 0.727,
  smart 0.035, backups 0.379, smb 3.250, smbconf 2.586, shares 3.078, scrub 0.410, offsite 0.520, restore
  7.215); after it the same (0.199, 0.426, 0.062, 0.395, 2.930, 2.145, 3.020, 0.406, 0.469,
  7.117). 10.5 MiB written to the SD card from the boot to check.sh.
- Passing now: `deploy.container-logs-off-the-system-disk`, `shares.read-only-guest-share`,
  `shares.self-activation`, `shares.restore-keeps-smb-with-proof`, `backup.no-old-backup-import`.
  Open: `shares.repair-permissions` (its ACL step needs setfacl, the package acl, on the device:
  an owner action), `shares.acl-aware-parent-check` (ADR-0193 waits for the owner), and copies to
  an S3 store or a second disk, which the owner left for later.
- An intermediate amend of the restore branch ran with the git hooks off by mistake; that commit
  was replaced, and the commits merged ran the hooks.

### 2026-11-11: Telegram alerts, restores and off-device copies on the device

- `system.alert-events`, device check of 2026-11-10 22:13 to 22:33 UTC (main a7aa7c9): a webhook
  channel to a listener on the device's unos-net bridge got its test at 22:13:14; a custom task
  `false` failed at 22:13:24, and the task check of 22:17 sent "Task 'unoscheck-fail' failed" once:
  the checks of 22:22, 22:27 and 22:32 sent nothing more while it lasted. The same alert went to
  the owner's enabled Telegram channel, which failed then (ConnectTimeout). The healthy pool and
  disk raised no problem. SD MiB of the setup 0.141 and 0.094, the cleanup 0.168.
- The wait of that check never ended (a bash-only test under zsh, with no deadline) and the session
  stalled for nine hours: ADR-0335 since then.
- `system.telegram-from-the-device`: Telegram answers the device's network over IPv6 only (`curl -6`
  302 in 0.2 s, `curl -4` fails), and the containers have no IPv6. After the deploy of main 53396c0
  (09:12 UTC: SD MiB sync 1.867, build-supervisor 12.512, up supervisor 3.383, check.sh 0.016) a
  test notification to the owner's Telegram channel answered "sent" (09:12:52; the history's entry
  at 09:12:58, after the container's 5 s connect timeout and the host's curl; SD 0.137 MiB), and
  the owner confirmed it arrived. After the reboot below, the first alert of the start reached
  Telegram the same way.
- `backup.restore` on the device for the first time, on the branch backup.off-device-copies
  (e663f14) at 09:36 UTC: the configuration snapshot of an off-device copy put into the backup list
  as offsite_20261111_093643.tar.gz, and the regular restore of that backup: "success", database and
  smb_config restored, and the users, SMB shares, API tokens, smb.conf (the same sha256) and Samba's
  passdb users the same before and after (SD 0.906 MiB, the copy included); at 09:37 UTC an
  encrypted backup made as the Backup & Restore tab makes it restored with its passphrase, with the
  same result (SD 0.617 MiB). Its refusal without the passphrase or with a wrong one is in
  `scenario.sh backups`. The restores ended the other sessions (ADR-0329).
- `backup.off-device-copies`, the first runs of the real restic (0.18.0-1+b4 of Debian 13, its own
  image layer: the deploy of e663f14 at 09:34 UTC wrote SD MiB sync 2.504, build-supervisor 81.227,
  build-webui 19.074, up 5.648): `scenario.sh offsite` OK, 12 steps (1.160 MiB). The fresh review's
  13 findings were fixed in 8fef386 (deployed at 11:21 UTC: sync 2.230, build-supervisor 12.949,
  build-webui 19.266, up 5.812; `scenario.sh offsite` OK, 12 steps, 1.449 MiB). Save and test
  refused a folder on the system disk and a wrong password at once, with their reasons, saving
  nothing (0.371 and 0.238 MiB); it held an S3 store out of reach for its whole 10-minute timeout,
  fixed in 38a6da5 (a connection test of 10 s, and 120 s for Save's restic): since then it answers 400 within a second.
- The reboot from the API at 10:18:07 UTC (at 10:19:08; the kernel's start 10:19:25, ssh at
  10:19:44): before it, `scenario.sh all` OK, 101 steps (SD MiB files 0.426, volumes 0.578, smart
  0.098, backups 0.457, smb 3.137, smbconf 2.457, scrub 0.629, offsite 0.801); a failing task's
  alert of 10:10:52 went to Telegram (delivered through the host's network) and to a webhook with
  no listener (failed, both attempts named). After it the first task check of the start sent the
  alert again at 10:19:51 (the problems are kept in RAM, ADR-0332), delivered to Telegram;
  `check.sh` OK; `scenario.sh all` OK, 101 steps (0.469, 0.570, 0.141, 0.461, 3.258, 2.531, 0.660,
  0.816). The supervisor was back before 10:20, so a task due then ran at its time, and the
  missed-run alert needs a reboot asked at second 54.
- The second reboot, on f4ecd22: before it a disk target, one copy (check and restore test
  passed) and a custom task due at 12:53 UTC; the reboot asked at 12:51:45 (at 12:52:45; the
  kernel's start 12:53:02, the API at 12:53:29), so the task's time fell while the supervisor was
  stopped. After it the settings and the password were kept, a second copy succeeded and both
  copies' snapshots were listed (SD 0.227 and 0.113 MiB), and the check of 13:03:29 UTC sent "Task
  'unoscheck-miss' missed its run", delivered to Telegram; `check.sh` OK; `scenario.sh all` OK, 101
  steps (0.441, 0.547, 0.125, 0.461, 3.191, 2.445, 0.641, 0.805).
- A last review of 8fef386..f4ecd22 with three lenses and two refuters per finding: eight
  findings, fixed in c926016 (restic's lock removed on a stop: SIGTERM, then SIGKILL after 5 s;
  python -B for the host-name step; the disk rule when the disks of /mnt or /data cannot be found;
  Delete Volume atomic with a copy; tests and docs). Deployed at 13:08 UTC: SD MiB sync 1.012,
  build-supervisor 12.898, build-webui 18.852, up 5.742, check.sh 0.016; `scenario.sh offsite` OK,
  12 steps (1.852 MiB). Merged as main 27b840b after `make check` passed on c926016 and the E2E specs
  of the area 181 passed.
- Passing now: `system.telegram-from-the-device`, `backup.restore`, `backup.off-device-copies`.
  `system.alert-events` stays open for the kinds that need a fault or spare disks.

### 2026-11-11: Off-device copies with restic

- `backup.off-device-copies` is built to the design of ADR-0337, which supersedes the proposal
  ADR-0041; `passes` stays false. restic, in a layer of its own of `supervisor/Dockerfile` after
  pip's, copies the configuration archive of Create Backup and the chosen pool folders to one copy
  repository: a folder on a disk mounted below /mnt that is not the system disk, or an
  S3-compatible store. Saving the settings tests the target and makes the repository there only; a
  task of the new type `offsite_copy` or Run now runs unlock, the two backups, forget with
  `--prune`, check and the restore test, one copy or restore at a time; the snapshots restore the
  configuration into the backup list (`offsite_<snapshot time>.tar.gz`) and the files into a new
  folder `restored-<UTC time>` of a pool. The secrets live in `/data/offsite_secrets.json` (0600)
  and reach restic only in its own environment. The web UI's section Off-device copy is on System
  > Backup & Restore, and the Scheduler offers the task type.
- Tests first: `test_offsite.py` (89 tests against the fake restic of
  `supervisor/tests/fake_restic.py`, which restic's absence on the workstation calls for; the
  stand-in runs it too), the state files, the routes' roles, the stand-in, the Dockerfile's layer,
  and `webui/tests/offsite.spec.ts`, which failed without the section. The scenario check gets the
  area `offsite` (`scripts/dev/scenario.py`), with its fake in `test_dev_scenarios.py`.
- `backup.off-device-copies-over-sftp` records the SFTP and REST targets that ADR-0337 leaves out.
- On the dev device, e663f14 of the branch with the real restic 0.18: `scenario.sh offsite` OK,
  12 steps, and a copy, Restore configuration and the regular restore of that backup left the
  users, shares, tokens, smb.conf and passdb the same. Its copies name the container's hostname,
  so `forget` keeps them as a group of their own beside those of `--host unos` (below).
- The review in a fresh context (ADR-0017) of e663f14 found 13 points. Each got a test that failed
  on e663f14 first (30 more in `test_offsite.py`, 2 in `test_pool_persistence.py`, 1 in
  `test_dev_scenarios.py`; the fake restic now takes locks and exits with 3), and each was fixed:
  1. An unmount of the target's disk during a run let restic's local back end make the missing
     folders on the empty mount point, on the system disk. The target, the sources and a
     restore's new folder are now held open while restic runs (Save's init too), so a plain
     umount fails as busy; Unmount and Remove Pool answer 409 naming the copy while a copy or a
     restore uses the pool. No code of UNOS unmounts lazily.
  2. `forget` and `check` failed at once beside any other lock: every step of a copy and of the
     restores waits up to 10 minutes (`--retry-lock 10m`), and the listing takes no lock.
  3. Exit status 3 of the data's backup failed the run although the snapshot was saved: now the
     other steps run, vanished files are a note, and other unreadable files fail the run at its
     end, the first 5 named with the count. The status and the Scheduler's record say which, and
     the page shows the note.
  4. Run now of a task ran as a background task of Starlette, for which uvicorn waits at its stop
     without a limit: it is a task of the scheduler now, which the stop ends and records. The
     scheduler and backup tests' clients wait for those runs (`waiting_for_runs`).
  5. `check` of an s3 store made a second cache: `--with-cache`; ADR-0337 says the cache in /tmp
     counts against the 2 GiB of the tmpfs.
  6. A target folder that could not be made answered 500: 400 with the reason, as a restore's.
  7. A failed restore of files left its empty folder: it is removed.
  8. The system disk was compared by filesystem: whole disks now (another partition of the system
     disk, btrfs with all its devices, device mapper and md), for the target and the same-disk
     warning; the sources and a restore's pool keep the filesystem rule (a pool not mounted).
  9. Forget this target left `offsite_secrets.json.bad`: it removes the `.bad` copies, and a file
     that fails validation is logged without its values.
  10. The configuration archive stayed in RAM for the whole copy: it is let go after its step.
  11. `docs/INSTALL.md` did not say that update.sh's copy of the data volume holds
      `offsite_secrets.json`: it does.
  12. The device check could start beside a task that copies: it refuses to; that no route cancels
      a copy, so one that outlives the waits fails the clean-up, is in its docstring.
  13. The snapshots named the container's hostname: every backup names `--host unos`.
  Two tests changed their setup with the code, not their assertions: the refusal of a target on
  the root filesystem sets both real checks, and the refusal of a source that is not mounted
  replaces `on_system_filesystem`, which judges the sources now.
- The device check of 8fef386 (deployed; `scenario.sh offsite` passes; Save refuses a folder on
  the system disk and a wrong password): Save and test with an S3 store out of reach
  (`https://127.0.0.1:9`) held the request and the lock of the module for restic's whole 10
  minutes, from 11:23:28 to 11:33:33 UTC, while the HTTP client gave up after 150 s and every other
  action of the copy answered 409: restic 0.18 retries a refused connection for that long. Save and
  a run now connect to an S3 store first (TCP and the TLS handshake, 10 s, nothing sent) and refuse
  one that does not answer at once, and Save's `cat config` and `init` end after 120 s with 400
  "The store did not answer within 120 s"; tests first (7, each failed on 8fef386).
- A second review of 8fef386 (the coordinator's decisions, the reviewer's reading of restic
  0.18.0) found, each with a test that failed first: (1, 2) restic tests a lock of its own host
  name by sending SIGHUP to the lock's PID, any host process with `pid: host` after a crash, and
  every installation is "unos": each restic now runs in a UTS namespace of its own with the host
  name `unos-<12 hex>` (`unshare --uts` and a Python step that writes it, restic's arguments and
  environment unchanged), and one copy repository serves one installation; (3) `check
  --with-cache` read a warm cache, so a damaged store passed: `check --no-cache` for both kinds;
  (4) a disk target whose disks cannot be found was taken by the filesystem rule: 400 "UNOS
  cannot tell which disk holds ...", logged, and a partition of an md or device-mapper device
  follows to its members (loop devices stay as they are); (5) restic leaves out a file that
  vanished before its first open without a word: the docs say so, and the fake restic does too
  unless a test asks for the reported case; (6) the scheduler tests' clients raise what a run
  raised, Forget removes a staged `.offsite_secrets.json.<hex>.tmp`, and Delete Volume answers
  409 naming the copy while it uses the volume.
- f4ecd22 on the device: `scenario.sh offsite` OK, the S3 refusal answers at once; make check
  6676 passed, the E2E specs 181. A three-lens review of 8fef386..f4ecd22 then found, each with a
  test that failed first where one could: a stop or a timeout killed restic with SIGKILL, so its
  lock, of its own host name now, stayed for 30 minutes and failed the next copy at forget: restic
  gets SIGTERM first and SIGKILL 5 s later (the fake removes its lock on SIGTERM, and its unlock
  follows restic's rule); the host-name step runs with `-B`; the system-disk rule refuses when
  the disks of only one of /mnt and /data are known; Delete Volume checks and deletes under the
  lock with which a copy names and opens its folders; tests of the fake's vanished files and of
  the stand-in's overrides. The guide says that a copy ended hard leaves the repository locked
  for up to 30 minutes.
- Open: the deploy of these fixes, `scripts/dev/scenario.sh offsite` again before and after a
  reboot (ADR-0018), a copy to a USB disk and to an S3 store, and `passes`.

### 2026-11-11: HTTP notifications that cannot connect from the container go from the host's network

- `system.telegram-from-the-device` (ADR-0336, which supersedes the proposal ADR-0046): from the
  dev device's network Telegram answers over IPv6 only, and the containers have no IPv6, so every
  Telegram alert of the device failed with ConnectTimeout. Now Telegram, webhook, Discord and
  Slack send each request from the container with a connect timeout of 5 seconds and, only when
  httpx made no connection, so that the request was not sent, once more from the host's network:
  the host's curl through `host.run_on_host_async`, the request as curl's config on its standard
  input and fixed options alone on its command line. An HTTP answer or a timeout after the
  request is never followed by a second try. curl joined `HOST_TOOLS` (`deploy/install.sh`
  installs it); e-mail is unchanged. Neither IPv6 for the compose network nor e-mail instead:
  ADR-0336 says why.
- Settled beyond the brief, with the reasons in ADR-0336: `data-raw` for the body, not
  `data-binary` (curl would read a body that starts with "@" from a file of the host);
  `--disable` (no curlrc of the host) and `--globoff` (the URL is one URL) on curl's command
  line; the URL as httpx sends it; Telegram's `"ok": true` needed on both paths (before, HTTP 200
  alone counted); no attempt from the host for a request with a NUL character or a header that
  httpx would not send; curl gets what is left of the channel's time (15 seconds for Telegram, 30
  for the others), so that a send that connects nowhere ends as soon as before; secrets shorter
  than 8 characters are not replaced in error texts.
- Tests first: 42 tests of `TestFromTheHostsNetwork` in `test_notifications.py` failed before the
  change, and so did 4 older tests that the decision changes. `FakeHost` got a curl that reads its
  config as curl does; one test sends through the workstation's real curl to a local receiver,
  and fails without `--globoff` or with `data-binary`.
- A review in a fresh context (ADR-0017) found, each fixed with a test that failed on the code
  before the fix: a header name that starts with "@" made curl read headers from a file of the
  host, and curl sent other headers that httpx refuses once connected (now such a request is not
  sent from the host; a header without a value is written `Name;`, which curl sends as such,
  where `Name:` dropped it); a service that names a webhook URL's path alone ("Cannot POST
  /<path>") showed its key, and a short header value such as "1" garbled every error text (the
  path with the query is a secret now, and values under 8 characters are left); httpcore gives
  the connect timeout to the name lookup and TCP and again to TLS, so curl's fixed 10 seconds
  could make a Telegram send last 25 (curl gets what is left of the channel's time now); a
  captive portal's whole page became Telegram's failure text (now its first 200 characters).
  Not changed, with the reason: the host's attempt runs in asyncio's default thread pool, as every
  `run_on_host_async` does, which the brief named; a loopback URL names the host on the host's
  network, which ADR-0336 states.
- Open: the deploy, the device check (a test notification to the owner's Telegram channel from
  the dev device) and the re-check after a reboot (ADR-0018).

### 2026-11-11: Every background command of an agent has a deadline

- `process.background-commands-have-deadlines` (ADR-0335): on 2026-11-10 a wait loop written for
  bash, `until [ "$(date -u +%H%M%S)" \> "222340" ]; do sleep 15; done; ...`, ran in the
  background in the Bash tool's zsh, whose `[` does not know `\>`: the loop never ended, so
  nothing woke the session, which stalled for nine hours. The guard's new rule
  background-deadline refuses a command that the Bash tool runs in the background unless it is
  one call of `timeout` with a deadline of more than 0 and at most 7200 s, after at most
  `cd DIR &&`, assignments and redirections, with nothing after it and no `$(...)`, backticks
  or `<(...)` outside single quotes; loops and pipelines go inside
  `timeout <seconds> bash -c '...'`. The SIGKILL of `-k` counts into the 7200 s, `-s` names a
  signal that ends a process, and `--foreground` is refused. The rule reads the line with the
  guard's own lexer, so a quoted heredoc may follow the call, and a line with an unbalanced quote
  passes: the shell refuses it and runs nothing. Foreground commands and the terminal tool are
  not affected.
- Tests first: on the guard of main 75 tests of `test_agent_guard.py` failed, the 53 refused
  cases of `BACKGROUND_CASES` (the loop of 2026-11-10 among them), 17 checks of the messages,
  the 3 lexer cases of `CASES`, the docstring check and the denials log check.
- AGENTS.md (Hard rules), `docs/TESTING.md` and GLOSSARY.md (Background command) state the
  rule, and the device-checks skill runs `scenario.sh all` in the background under
  `timeout 3600`.
- The review in a fresh context (ADR-0017) found commands of the outer shell that the guard's
  lexer missed, for every rule: the substitutions inside `$((...))`, a heredoc delimiter
  `<<$'EOF'` and a carriage return before `#`; and in the new rule signals of `-s` that do not
  end a command, `--foreground`, an unbounded `-k`, words of the command echoed in its messages
  and a trailing `;` refused. All fixed, with cases in both tables. Kept as they are, with the
  reasons in ADR-0335: a command that ignores SIGTERM runs on unless `-k` is given (`-k` is not
  required, since its SIGKILL would cut the clean-up of a scenario check), and a redirection of
  a FIFO waits without a deadline; the rule also refuses the rare forms `1e3`, `+60`,
  `--kill=10` and `-vk 10` that GNU timeout takes.

### 2026-11-10: SMB lockout, server limits and the upload speed pass on the device

- `shares.smb-login-protection`, `shares.samba-runtime-writes` and `security.server-limits`
  pass: the smb scenario check, with its new lockout step, passed before and after the reboot of
  22:01 UTC; the policies, uvicorn's limit and Caddy's 431 were kept after it; the upload speed
  was measured from the workstation (the Dev device section has the figures and the MiB). The
  new `scripts/dev/upload-speed.py` measures it: it signs in from dev.env without showing the
  password, uploads through Caddy into a folder of the pool, deletes it and signs out.

### 2026-11-10: Samba locks an SMB account after 5 failed sign-ins

- `shares.smb-login-protection`, step 1 (ADR-0334, which supersedes ADR-0280 and ADR-0310): the
  startup reconcile keeps Samba's account policies "lockout duration" 5 (minutes), "reset count
  minutes" 5 and "bad lockout attempt" 5 beside the password history of 3, each read at every
  start and set only when it differs (`accounts.ensure_account_policy`). After 5 wrong passwords
  in a row Samba refuses the account, the right password too, with NT_STATUS_ACCOUNT_LOCKED_OUT
  for 5 minutes. Tests first: 19 tests of `test_smb_reconcile.py` and 27 of
  `test_dev_scenarios.py` failed before the change.
- The smb scenario check: step 3 reads the four policies, the step with a wrong password expects
  passdb.tdb to change, and a new step, the last that signs in, locks the check's account and
  expects the refused right password to leave passdb.tdb as it was; the account is deleted
  while it is locked.
- `shares.samba-runtime-writes` is back to `passes: false`: ADR-0334 rewords its description and
  step 2 (a counted failure writes passdb.tdb), until the smb check passes with the lockout
  before and after a reboot. Open: the deploy and the device checks of both entries, and the
  review in a fresh context (ADR-0017).
- A fresh-context review found the threshold set even when one of the lockout's times failed,
  which would lock on the host's terms (30 minutes, or 0, which never unlocks): now the
  threshold waits for both. Also fixed: turning SMB off and on ends a lock (ADR-0334 said the
  web interface could not), the policy locks accounts that UNOS did not make too, and the
  reworded step of `shares.samba-runtime-writes` names the one write of a retry that clears an
  old count.

### 2026-11-10: Limits on open connections and header blocks

- `security.server-limits` (ADR-0333): uvicorn took any number of connections and Caddy header
  blocks up to 1 MB. Now uvicorn serves at most 128 open connections (503 beyond them), the
  supervisor at most 64 sockets and 16 waiting for their sign-in, and Caddy refuses a header
  block over 16 KB (431). Tests first: `test_request_limits.py` (both images, and a real uvicorn
  refusing over its limit and serving again), `test_ws_auth.py` and `test_deploy_scripts.py`.
  A fresh-context review found that uvicorn's limit never refuses a WebSocket upgrade while
  every socket counts toward it, so unauthenticated sockets could have filled it for every
  request: hence the socket caps. Open: the throughput over 2.5 GbE (a LAN client) and the
  device check of Caddy's 431.

### 2026-11-10: Problems reach every channel once and show in a banner

- `system.alert-events` (ADR-0332, which supersedes the proposal ADR-0047): the branch's first
  commit sent the SMART and RAID alerts through every enabled channel (`send_through`). Now
  `supervisor/src/health/problems.py` keeps the problems that are still there in RAM, by source:
  the RAID monitor's pass reports the managed pools (not mounted or no disk found, degraded,
  read-only after an error, 90% and 95% full), the SMART monitor's the disks (health FAILED, a
  failed self-test) and a new check every 5 minutes the scheduled tasks (last run failed, a missed
  run). A new problem is alerted once through every enabled channel; one that is gone is dropped
  without an alert. The events socket sends administrators the list after auth_ok and when it
  changes, and the web UI shows it above every page (`ProblemsBanner.svelte`, `problems.ts`).
- Beyond the brief, with the reasons in ADR-0332: a managed pool none of whose disks is
  connected is reported as not mounted, from the same read of the host's fstab
  (`pools_and_managed_names`); a failed self-test is a problem beside health FAILED; a missed run
  counts only the times after the task's new field `schedule_since` (set when it is created,
  enabled again or given another schedule, in writes made anyway) and after a change of the
  host's zone, and a run that still runs counts as its start; a managed pool's new-errors alert
  is left out in the pass whose new pool_degraded or pool_read_only alert names the errors. A
  socket whose user is no longer an administrator gets an empty list.
- Tests first: `test_alert_events.py` and the new loop of `test_lifespan.py` failed before.
  `test_storage.py`'s Telegram timeout test patched `send_telegram`, which the first commit took
  out of the health router, and failed on the branch: it patches `send_through` now. E2E:
  `health-banner.spec.ts` (English, Russian, a regular user), the banner's view of
  `mobile-layout.spec.ts`, and `websocket.spec.ts` expects the problems message between auth_ok
  and the stats. The first `make check` failed `test_dev_scenarios.py`'s signal test: a thread of
  the alerts' pool, left alive by a new test that ran before it, took the SIGINT that the test
  sends its process while the main thread blocks it; that test now ends a pool of its own.
- A fresh-context review found, fixed with a test that failed first: a task enabled again or
  rescheduled was reported as missed after a restart (the time it was seen so lived in RAM: now
  `schedule_since`); an NVMe disk only beyond its temperature threshold counted as failing; a
  pool hovering at 90% was alerted at each crossing (now it stays low on space until below 85%);
  a check of GET /health/raid could hand the RAID monitor another read of the pools (the read is
  now kept on the event loop as its check returns); a pool made read-only with new errors got two
  alerts; a managed pool whose state cannot be read was no longer alerted (the RAID monitor
  alerts it, once from healthy); a disk replaced at a path while asleep kept the old verdict. Not
  fixed: a host command that does not answer within its timeout fails the RAID monitor's whole
  pass, as before this change (storage.commands-time-out-cleanly); a disk that comes back at
  another path is alerted again (verdicts by path). Open: the device check of the real pools,
  disks and tasks, and a reboot.

### 2026-11-10: The hostname and the time zone pass

- `system.hostname-and-time-zone` passes: System > General's card sets both (E2E), the API
  changed both on the device, and a zone and a hostname set before a reboot were still the
  host's after it (the Dev device section has the MiB). Samba and wsdd2 take the hostname when
  they start: after a change of the name they show the old one until they restart or the host
  reboots.

### 2026-11-10: System > General sets the hostname and the time zone

- `system.hostname-and-time-zone`: the page only showed the name. Now its card Name and time
  zone sets the hostname (`PUT /network/hostname`) and the time zone, chosen from the host's
  list (`PUT /system/timezone`), with the host's message when it refuses a change. Test first:
  `system-general.spec.ts` on route fakes (the stand-in has neither hostnamectl nor
  timedatectl), in English and Russian; the phone layout spec passes (121). What is left: the
  deploy and the re-check after a reboot.
- A fresh-context review found nothing serious; fixed: an Unknown or unlisted zone showed
  "Select an option" (now the zone, or Unknown); the Select of ~600 zones had no type-ahead (the
  shared `Select` now jumps to the first option with the typed letters, with PageUp and
  PageDown and `aria-activedescendant`); a refused zone stayed selected; one failed GET hid
  both rows; the notices lacked `role="status"` and `role="alert"`; the zone's hint pushed
  Save down; a Russian calque; the spec now covers a refused hostname, typing a zone and an
  unknown zone.

### 2026-11-10: The time zone and the hostname change on the device

- Main e6a44d5 deployed: through the API the device's zone changed to Etc/GMT-3 on the host and
  in the Scheduler, and back to Etc/UTC; its hostname changed and showed at once in both GETs,
  and went back to its old name (the MiB are in the entry's notes). `system.hostname-and-time-zone`
  stays open for the controls on System > General and the reboot check.

### 2026-11-10: The time zone routes ask the host

- `system.hostname-and-time-zone` (ADR-0331), found while checking the device: the time zone
  routes of `/api/v1/system` ran timedatectl inside the supervisor container, which has no
  systemd, so the zone read as Unknown and could not be set; `PUT /system/hostname` ran
  hostnamectl there too. Now timedatectl runs on the host through `host.py`, and the duplicate
  hostname route is gone (`PUT /network/hostname` sets the host's name). Tests first:
  `test_system_time_zone.py` (all six failed before), and `api.spec.ts` on the stand-in. No page
  of the web UI sets the hostname or the zone yet: that, the device check and the reboot check
  stay open.
- A fresh-context review found, all fixed: the zone pattern refused 45 of the host's zones
  (`Etc/GMT-3`, `America/Port-au-Prince`); both GETs of the hostname read a bind mount of
  /etc/hostname, stale after a change (now `hostname` on the host, and the mount is gone); a
  failed hostnamectl fell back to `hostname NAME`, lost at the next boot (now 500); the old
  `TestTimezone` of `test_system.py` passed for either code (removed); timedatectl runs under the
  host's `timeout` (ADR-0258); the ADR's wording.

### 2026-11-10: The device after the second deploy and a reboot

- Main f68c7c1 deployed and the device rebooted from the API at the owner's word; before and
  after the reboot every scenario area passed, 88 steps (the Dev device section has the MiB).
  `deploy.docker-log-rotation` passes: `check.sh` lists the capped log options of both UNOS
  containers after the deploy and after the reboot. A sign-in with its session row wrote 0.086
  MiB. The other open host-level entries need checks by hand (their notes), spare disks, the
  install scripts on a fresh host, or the owner (the firewall, a security setting, ADR-0024).

### 2026-11-10: Docker rotates the containers' logs

- `deploy.docker-log-rotation` (ADR-0330, which supersedes the proposal ADR-0178): the
  containers' json-file logs grew without a limit on the system disk. Now the compose file caps
  the logs of `unos-supervisor` and `unos-webui` at 10 MB with 3 files, and the App Store and
  the Containers page create their containers with the same cap. Tests first:
  `test_deploy_scripts.py`, `test_containers.py`, `test_apps.py`. The device check after the
  next deploy: `check.sh` lists the options.
- A fresh-context review found the code right (docker-py 7.2.0 passes `log_config` to the
  HostConfig of `run` and `create`); fixed: an upgrade note in CHANGELOG.md, the ADR's
  consequences (the container's options override the host's defaults), `check.sh`'s comment,
  and a test of every service of the compose file.

### 2026-11-10: Sessions end on the server

- `auth.session-revocation` (ADR-0329): a JWT stayed valid for 24 hours whatever happened. Now a
  sign-in stores its session as a row of `user_sessions`, in the commit it made before, and a
  session token is valid only while its row exists. Logout ends the session on the server, a
  password change the user's other sessions, and a password set by an administrator, the
  deletion of the user, `reset-admin` and the Users page's End sessions button all of them; a
  live-data socket closes at its next check. API tokens stay as they are. Tokens of before the
  update are refused: everyone signs in once more.
- Tests first: `tests/test_sessions.py`, the ended-session case of `test_ws_auth.py` and of
  `test_emergency.py`; the specs `auth.spec.ts` (a copy of the token gets 401 after Logout) and
  `users.spec.ts` (End sessions). Database only: not host-level.
- A fresh-context review found, all fixed: a sign-in on a full `/data` answered with a token
  that did not work (ADR-0251): the session is kept in memory then; the deletes ran before a
  password's guarded commit: they go with it now; a restore brought the backup's sessions back:
  it ends every session but the restoring administrator's, who sees the result (the full E2E
  run showed the four restore specs failing without that); four more pages per sign-in: the
  table is `WITHOUT ROWID` without indexes; `two-factor.spec.ts` reused a session after Logout;
  an administrator setting their own password lost their session. E2E: 675 passed in the full
  run, then the restore, scheduler, two-factor, auth, users and backup specs, 93 passed. The SD
  MiB of a sign-in is measured after the deploy.
- The full E2E run of `security.tamper-evident-audit-log` had one failure, "uploads files from
  the keyboard" of `files.spec.ts` (no file chooser within 15 s while backend tests ran beside
  it); it passed three times alone. A flake to fix, not a regression of that branch.

### 2026-11-10: Each audit entry carries the hash of the one before

- `security.tamper-evident-audit-log`, under the owner's delegation: the audit log's reader
  skipped what it could not read, so an entry edited or removed in the file left no trace. Now
  each entry stores the hash of the one before it and its own, over the fields of its line,
  chained under the log's lock across the rotated files and processes. `GET
  /api/v1/audit/logs` says for each entry whether its place in the chain holds, and the Audit
  page marks one where it does not with "Chain broken". The newest entries have no entry
  after them: the supervisor keeps the last entry it wrote or read at the end, and a critical
  entry of the user `system` says when that is gone or changed (ADR-0328).
- Test first (ADR-0186): the 7 tests of `TestHashChain` in `test_audit_log.py` failed before.
  Four tests that size their files by entries, three in `test_audit_log.py` and one in
  `test_emergency.py`, now leave room for the two hashes.
- A fresh-context review found steps 1 and 3 met, and step 2 not for the newest entries: a
  removed or rewritten end left no trace. It also found:
  - an entry without hashes inside the chain that showed no mark;
  - a hash over every field of the model, which a new field would have broken for every older
    entry;
  - no check of the chain under concurrency;
  - a false break of a clearing when the file's order is not the order of the times;
  - the texts;
  - `make check` failing: the emergency test's size and the order of the index row.

  Fixed with the end that the supervisor keeps and the entry that reports it, the mark for
  entries without hashes after the chain, the hash over the fields of the line (a clearing's
  rewrite keeps them), chain checks of eight threads and of the other process's appends, and
  `TestTheEndOfTheChain`. The false break of a clearing is recorded in ADR-0328, with what the
  chain cannot show: removing the oldest entries, and a chain written anew while the supervisor
  was stopped. The audit tests: 131 passed. Not host-level.

### 2026-11-10: The dashboard's header fits a phone with a long host name

- `webui.mobile-layout`, a regression that the full E2E run of `apps.catalog-without-docker`
  showed: on a 375 px screen the dashboard's header did not wrap. On the stand-in, the
  workstation's host name (beast.tail.home.arpa), the live stats' time and Refresh then reached
  past the screen, and two menu checks of `mobile-layout.spec.ts` failed: the entry failed on
  main c1e8032 while the ledger said it passed. Now the header wraps and a long host name
  breaks (`break-words`), as ADR-0302 asks, and so does the host name in System > General.
- Test first (ADR-0186): the view "Dashboard with a long host name" of `mobile-layout.spec.ts`
  waits for a name with no place to break and for the time beside Refresh; it failed in both
  languages before the fix. A fresh-context review found that the view did not wait for the
  name, which the page shows after all its requests, and that `break-all` is ADR-0302's class
  for code, not names: both fixed. The phone layout and dashboard specs: 131 passed. Not
  host-level.

### 2026-11-10: The App Store lists its catalog without Docker

- `apps.catalog-without-docker`, under the owner's delegation: the Apps page loaded the catalog
  and the installed apps in one `Promise.all`, so a Docker that could not be reached hid the
  catalog too. Now each loads on its own, with a state each. The catalog is listed as soon as it
  came, a count shows only from a load that succeeded, and a failed load says so with the
  server's message, as the 503 of ADR-0323 (ADR-0327).
- Test first (ADR-0186): on the stand-in, which has no Docker, "should show app cards in
  catalog" of `appstore.spec.ts` runs without its skip. The Apps page check of
  `containers.spec.ts` expects the catalog and the message; both failed before.
- A fresh-context review found both steps met, and five points:
  - the catalog still waited for Docker's answer, under one loading flag;
  - counts of 0 during a refresh;
  - a spec that matched the Installed tab with its count;
  - a catalog error without its name;
  - the record.

  Fixed with "the catalog does not wait for the installed apps" (a held answer on a route
  fake), exact tab names, and the texts. The notes of `apps.install-on-a-pool` still say that
  the catalog cards skip on the stand-in, which no longer holds.
- The App Store, container, app and phone layout specs on the stand-in: 163 passed. The whole
  of `make e2e-local`: 674 passed, 14 skipped, and 2 failed. The two are the phone layout's menu
  checks of the dashboard, whose header does not wrap the workstation's host name
  (beast.tail.home.arpa) beside "Updated" and Refresh: a bug of the dashboard on main, not of
  this change, which the next change fixes (`webui.mobile-layout`). `make check` passed. Not
  host-level.

### 2026-11-10: JSON state files are replaced whole, and a damaged one is kept as .bad

- `architecture.atomic-state-files`, under the owner's delegation: ten of the supervisor's 14
  JSON state files in `/data` were rewritten in place, and most loaders read a file that they
  could not parse as the defaults. So the next write made the loss final, for the firewall
  rules, the scheduled tasks and the power, UPS and update settings, and nothing said so.
- Now `src/state_files.py` replaces each of them through a temporary file and a rename.
  Synced first are the SMART history, the notification files and the key file, as their ADRs
  want; no other write gained a sync on the event loop. `load_json` renames a file that cannot
  be read as its state to `<name>.bad`, names it in a warning and answers the defaults. A file
  that cannot be opened reads as none where it is a history or a cache, and raises where it
  holds settings, rules or tasks. The SMART history's endpoints keep their 500 until the
  monitor's pass, which keeps the file as `.bad` and starts anew (ADR-0324).
- The key file of the backup tasks and the notification files had decisions of their own, now
  restated: ADR-0325 supersedes ADR-0240, and ADR-0326 supersedes ADR-0260. The references to
  the two older ADRs moved; GLOSSARY.md has the term State file.
- Test first (ADR-0186): `test_state_files.py` kills a writer with SIGKILL before and after the
  rename. For each of the 14 files, a table checks the rename and the `.bad` file, and scans of
  `src` keep the table and the writes in step. On the code before, 10 of the 14 rename checks
  and every `.bad` check failed.
- Four existing tests followed the new writes:
  - `test_notifications.py`'s full disk also fails the write of a file made with `os.open`;
  - `test_scheduler_validation.py`'s sync check counts only the key file;
  - the SMART monitor's check in `test_smart_predictions.py` expects the `.bad` file;
  - `test_standin.py` lists no probes of the two files that `main.py` reads through their loaders now.
- A fresh-context review found every step met, and:
  - a runs file that cannot be opened stopped the supervisor's start, a task's run and the RAID
    check;
  - a reader could set aside a file that a writer had just put in place;
  - writes that were synced on the event loop;
  - RAID gauges that went missing for a status without pools;
  - claims of the ADR and the records.

  Fixed:
  - the start and a run go on, and the RAID monitor reads such a status as none;
  - renames take the path's lock, and a reader checks the inode;
  - only the files that an ADR wants durable are synced;
  - the health outputs read the status as before;
  - the texts.

  Each fix has a test. Not host-level.

### 2026-11-10: The container and app routes answer 503 when Docker does not answer

- `apps.docker-down-503`, under the owner's delegation: while Docker could not be reached, the
  container API answered 500 with docker-py's error, the Apps API 500 also for errors that Docker
  answered, and the Containers tab showed counts of 0 and "No containers found" with its Create
  button under the error (ADR-0175). Now `get_client` raises `DockerUnavailable` when Docker
  does not answer `docker.from_env`'s version request, and `NO_ANSWER` holds it and the forms of a
  refused or broken connection. The containers API answers them with 503 `Docker is not
  available: <reason>` on every route. The Apps API does so for the first request of each route to
  Docker, and an operation that fails after it keeps its 500 `Failed to ...` (ADR-0254,
  ADR-0256). A read timeout and an error that Docker answers keep their status, and the
  Containers tab shows the error alone (ADR-0323).
- Test first (ADR-0186): 41 tests of `TestADockerThatDoesNotAnswer` in `test_containers.py` and
  `test_apps.py` failed before. On the stand-in, which has no Docker socket, `api.spec.ts`
  checks the 503 and its reason for three routes that it skipped there. The "Containers without
  Docker (stand-in)" specs check the Containers tab, its Images tab and the Apps page; the test
  stack skips both, as it skips the specs that need Docker (ADR-0215).
- A fresh-context review found the step met for a Docker that is down, and nine points:
  - the tab's error, shared with the Create dialog, which cleared it;
  - a broken stream or chunked answer that gave 500;
  - a read timeout of a long stop that was called unavailable, and so was an error answer to the
    version query;
  - the Apps API's operations, which ADR-0254 and ADR-0256 keep at 500;
  - the API checks, which ran on the test stack against ADR-0215;
  - an Apps-page spec that passed before;
  - records that claimed more than the code did.

  All are fixed as ADR-0323 now says. Left: the Apps page's empty texts under the error
  (`apps.catalog-without-docker`), and the dashboard, which does not show the 503.
- The whole of `make e2e-local` on the first version: 674 passed, 15 skipped. After the fixes,
  the specs of the API, the Containers and Apps pages, the App Store, the phone layout and
  the languages: 218 passed, 15 skipped. Not host-level: it changes the answers, not the host's
  containers. A stopped Docker on the dev device stops UNOS with it, so the stand-in is the test
  host.

### 2026-11-10: Uninstall restarts smbd once and restores smb.conf through a temporary file

- `deploy.uninstall-samba-restore`, under the owner's delegation ("work on through the
  features, ask no questions; I allow everything", in translation): with `smb.conf.original`,
  `deploy/uninstall.sh` restarted smbd twice when it removed a Samba password, and copied the
  file straight over smb.conf, so that a copy that stopped halfway left a part of a file
  (ADR-0175). Now `remove_samba_passwords` leaves the restart to `restore_samba_config`, whose
  restart with the restored file also ends the removed passwords' connections; when the restore
  fails, it runs the `try-restart` itself. The restore copies the file to
  `.smb.conf.unos-restore` next to smb.conf and renames it over smb.conf, and a failed restart
  after it is reported (ADR-0322, which supersedes ADR-0180).
- Test first (ADR-0186): `test_with_smb_conf_original_smbd_restarts_once`,
  `test_a_restart_that_fails_after_the_restore_is_reported` and
  `test_a_copy_that_fails_halfway_leaves_smb_conf_whole` failed on the script before.
- A fresh-context review found both steps met in the code, but the rename and its order before
  the restart unasserted, a failed removal of the temporary file that ended the script under
  `set -e`, a new file's mode taken from the umask, a warning that named one cause of a failed
  restart of two units, a CHANGELOG line that said the restart only comes when smbd runs, and the
  entry passed without the device check of a host-level change. Fixed: three more tests (the
  copy, the rename and the restart in order, a rename that fails, a temporary file that cannot
  go), `rm -f ... || true`, `cp -p`, the warning and the CHANGELOG line; the temporary file takes
  a name of the supervisor's temporary files, which a new installation removes. The entry stays
  open as host-level (GLOSSARY.md), in the by-hand row of the feature-pass skill: uninstall.sh
  never runs on the dev device, as for `deploy.uninstall-script`, which names ADR-0322 now. The
  uninstall tests, 36 passed.

### 2026-11-10: The web UI's Caddyfile exists once

- `deploy.one-caddyfile` (ADR-0201), under the owner's delegation ("work on through the
  features, ask no questions; I allow everything", in translation): the copy of
  `webui/Caddyfile` in `deploy/` is deleted. Nothing used it: the web UI image copies
  `webui/Caddyfile` (`webui/Dockerfile`), and neither compose file mounts a Caddyfile. Its
  references went with it: the deploy component's runtime files of `scripts/dev/tree.py`, the
  copy's header check in `test_standin.py`, the web UI container of `test_apps.py` (a bind of the
  copy that the real container never had), the comment of `webui/Caddyfile`, `deploy/AGENTS.md`,
  `webui/AGENTS.md` and ADR-0025, whose decision is unchanged, corrected in place (the adr
  skill's first case).
- Test first (ADR-0186): `test_the_web_ui_has_one_caddyfile` of `test_deploy_scripts.py` failed
  with the copy, which it listed beside `webui/Caddyfile`; it also checks that `webui/Dockerfile`
  copies the file and that no compose file mounts one.
- A fresh-context review found both steps met, but step 2 without a test, and the record of the
  checks missing: `test_nothing_refers_to_a_copy_of_the_caddyfile_in_deploy` runs `git grep`
  for the copy's path, which only this entry's steps name. `make check` passed; `make e2e-local`
  did not run: the stand-in serves the web UI through `scripts/standin/front.mjs`, never through
  `webui/Caddyfile`, and the build does not read it. The review also found that the Dev device
  section said main's later commits change no runtime file: corrected.
- The dev device's checkout keeps the copy until the next sync of `deploy.sh`, which deletes the
  files that the tree no longer has; nothing on the device reads it. The new comment of
  `webui/Caddyfile` is a change of the web UI's runtime files, as the web UI changes merged since
  the last deploy are. Not host-level.

### 2026-11-10: The E2E specs fail where an API answers an error

- `testing.no-skips-that-hide-api-errors`, under the owner's delegation ("work on through the
  features, ask no questions; I allow everything", in translation): four checks of the E2E specs
  passed over an API that answered an error, as the reviews of `testing.no-compat-skips` found.
- `files.spec.ts`: the File Browser specs skipped whenever POST /files/mkdir failed in every
  folder of the pools. A folder that takes no new folder answers 403 "Permission denied" (an
  unmounted pool's mountpoint is immutable); any other answer, a 403 for another reason included,
  now fails the test with its status and text, and the skip fires only when every folder refused
  so.
- `shares.spec.ts`: the seeded share's import-notes specs skipped without notes, which e2e.sh's
  new stand-in always has; they fail now. Run twice on one stand-in (`--repeat-each 2`), both
  failed in the second round, where the old skip passed over them. On the test stack a second
  run fails them until `down -v` gives it a new database (docs/TESTING.md). The IPv6 hints skip
  only when the request to `[::1]` is refused or this machine has no IPv6 loopback; any other
  failure of the request, and an answer that is not OK, fails.
- `api.spec.ts`: GET /files/list expects 200, and GET /snapshots/ of the pool folder testpool 200
  with no snapshots. GET /containers/images and GET /snapshots/subvolumes, which the stand-in
  answers with 500 (no Docker; no findmnt), skip with their reasons on `E2E_STAND_IN=1`, which
  both local targets set, so that no E2E check runs them now: the backend tests hold their
  answers (`test_containers.py`, `test_snapshots.py`), and `apps.docker-down-503` is to give the
  images' answer on the stand-in, 503, a check of its own. `test_standin.py`'s
  `SKIP_CONDITIONS` lists `health === null` in place of `!reachable`, and `notes.length === 0`
  no more, as ADR-0317 foresaw.
- The three specs on the stand-in: 134 passed, 17 skipped (the stand-in skips of `api.spec.ts`);
  the whole of `make e2e-local`, 668 passed and 18 skipped, the two new skips more than before.
- A fresh-context review found every step met and five points, none blocking: a 403 for another
  reason than "Permission denied" (a path refused as outside the pools, a symbolic link) also let
  the File Browser specs skip; the two skipped checks run on no local target; any failure of the
  request to `[::1]` skipped the IPv6 hints; two comments still said that the test stack's pools
  folder is empty; and a word of docs/TESTING.md. Fixed: the first by the detail, the third by
  the reasons of no answer, the fourth and fifth in place; the second is recorded above. Not
  host-level.

### 2026-11-10: SMB changes are audited with actions of their own

- `shares.rollback-era-safeguards`, at the owner's word to go on ("Continue", in translation),
  under ADR-0207: the SMB code audited with `other`, `user_updated` and `share_updated` only, because a release
  after an update's rollback dropped the whole audit log at an action it did not know. The
  audit loader of this release skips a line it cannot read and keeps the rest, so SMB changes
  have actions of their own now: `smb_account_updated`, `smb_shares_imported`,
  `smb_reconciled`, `smb_restored` and `share_permissions_repaired`, and the NFS exports
  `nfs_export_created` and `nfs_export_deleted`; the audit page names them in English and
  Russian (ADR-0320, which supersedes ADR-0157). The purge of SMB rows (ADR-0137) and the copy
  of foreign share sections (ADR-0092) stay, for restored and hand-edited databases and files;
  only their remarks on older releases went from the comments.
- Tests first (ADR-0186): the tests of the startup reconcile, the restore, an SMB account, the
  import and the NFS exports expect the new actions and failed before the change (Repair
  permissions' test runs on Linux only). 1075 tests of those files and of the audit log, the
  share API and the SMB integration passed; svelte-check and the text check passed. Not
  host-level.
- The fresh-context review (ADR-0017) found no blocker. Fixed: ADR-0292 still said that NFS
  changes are audited as share changes, so ADR-0321 supersedes it with that sentence changed;
  ADR-0320 names all changes of an SMB account (also disallowed and revoked at a promotion),
  says that a user's deletion keeps one `user_deleted` entry, and says what a release before an
  action does with it after an update's rollback: it keeps it when it appends or rotates, but a
  deletion of old entries by date rewrites the file without it; the code and tests that applied
  the rule cite ADR-0320; remarks on older releases in tests and a stale comment on the audit's
  writes are gone; USER_GUIDE.md lists the NFS exports and the SMB state after a restore among
  the recorded changes. Open: `test_share_repair.py` is Linux-only, and `linux-tests.sh` needs
  the supervisor's root filesystem in the device's `/dev/shm`, gone since the reboot; making it
  again is an owner action, so `passes` stays false until that run.

### 2026-11-10: a restore refuses backups without SMB tables, and backups hold no smb.conf

- `backup.no-old-backup-import`, at the owner's word to go on ("Continue", in translation),
  under ADR-0207: a restore created the SMB tables in a backup's database that had none, of a
  UNOS before shares were stored in the database, and imported their shares from the archive's
  smb.conf, which every backup carried for that (`include_shares`). Now a database that lacks
  the SMB tables is refused with 400 and nothing changes; a database with the tables but
  without the import marker imports the live smb.conf, never with guest access, as it did when
  an archive had no smb.conf; backups hold no smb.conf, `include_shares` is gone from the API
  and the web UI's type, and an smb.conf in an archive is ignored; `pending_import_conf` is gone
  from the model (ADR-0319, which supersedes ADR-0040, ADR-0077, ADR-0139, ADR-0142 and ADR-0143
  and restates their rules that stay). The import's note is
  "Guest access was not restored", as the guest share now comes from the live file. USER_GUIDE.md
  and CHANGELOG.md say so.
- Tests first (ADR-0186): the refusal of a backup without SMB tables, the live import beside an
  archived smb.conf, BackupConfig without `include_shares`, and the pending sources of the model
  failed before the change; the tests of the archive's import are
  gone or read the live file, and the test databases of this release have the SMB tables. The
  restore, import, model, account and backup file tests passed (587). The entry is host-level
  (the smb.conf that a restore leads to), so `passes` stays false until the device check by hand
  in its notes, with the reboot check (ADR-0018); the feature-pass skill lists it.
- The fresh-context review (ADR-0017) found one blocker and fixed it: scheduled backups still
  copied the host's smb.conf, and the test of a backup without smb.conf could not fail on this
  workstation, which has no `/etc/samba/smb.conf`; the copy is gone, and the tests of manual and
  scheduled backups pretend that the host's file exists and fail when it is read (the scheduled
  one failed before). Also fixed: a test of the tables that a restore created now passed only
  because the test database had them, and is gone; the end-to-end checks of a restore that
  imports, which only the removed test of the archive held (the restored parts, the access rows,
  the marker, the rendered smb.conf, the audit text), are on the test of the live file now; a
  database of the previous layout, with `pending_import_conf` and the source 'backup', restores
  (new test); ADR-0040, ADR-0077 and ADR-0139 stated the removed rules, so ADR-0319 supersedes
  them too and restates what stays, with why the model change needs no `ALTER` (ADR-0022);
  stale comments and the refusal's text for one missing table. The tests of restore, scheduler,
  import, model, accounts, apply, backup files, upload checks and startup passed (888).
- `make check` passed, and `make e2e-local` 669 with 16 skips on listed conditions; `files.spec.ts`
  "uploads files from the keyboard" failed again, this time without a second stand-in, so it is
  the new entry `testing.keyboard-upload-opens-the-file-chooser` (it passed in three of five full
  runs of the day and alone).

### 2026-11-10: the stats message and the web UI's stats code carry nothing unread

- `system.stats-without-unread-parts`, which the review of `system.no-legacy-basic-stats`
  found, at the owner's word to go on ("Continue", in translation), under ADR-0207 and
  ADR-0006: the stats message sent the history of the last two minutes, about 17 of its 25 KB
  every 2 seconds, which no page read; `stats.ts` had a `temperatures` store that nothing set
  and derived stores that nothing read, and `api/system.ts` clients of `/system/stats` and
  `/system/temperatures` that nothing called. They are gone; the endpoints stay. The spec fakes
  of the message have no history, webui/AGENTS.md names the stats store as it is, and
  CHANGELOG.md says so.
- Tests first (ADR-0186): `test_ws_stats.py` checks that the message has no history and the
  rule for the web UI's code: every module of `$lib/api` and `$lib/stores` has a reader, every
  value of the stats store is imported somewhere, and no client asks for `/system/stats` or
  `/system/temperatures`; both failed before the change. Not host-level.
- The fresh-context review (ADR-0017) found no blocker. Fixed: the first test only looked for
  the removed names, so a new unread store would have passed it; it now checks the rule. Also
  gone with it: `webui/src/lib/api/monitor.ts`, a client of the ten `/api/v1/monitor/*`
  endpoints that nothing imported since the move to the socket, `formatBytesPerSecond`, which
  no page calls (webui/AGENTS.md no longer names it), the connection manager of `events.py`,
  whose `broadcast` nothing called, and unused imports and a memory history that no chart drew
  in `MonitorTab.svelte`. Kept and recorded: the fields of the message that the Resource Monitor
  may show; `system.resource-monitor` builds its history in the tab, from the message, so it
  needs no history of the socket. ADR-0006 and ADR-0297 keep their text on the derived stores and
  the formatters as written then. `/api/v1/system/stats` still answers the flat shape and has no
  caller in the web UI; it is the example of `scripts/dev/api.py`, and removing it would be an
  entry of its own. `getPCIeDevices` of `api/system.ts` has no caller either, and is no stats
  code.
- On the stand-in with `E2E_CHROMIUM_PATH`, `make e2e-local` passed (670, 16 skips on listed
  conditions), and so did `make check`: the entry passes.

### 2026-11-10: the apps keep no code for apps of older versions under /mnt/pools/default

- `apps.no-legacy-default-pool`, at the owner's word to go on ("Continue", in translation),
  under ADR-0207 and ADR-0039: the start of an installed app had a 409 of its own for an app
  without a pool label, whose data was in `/mnt/pools/default` on the system disk, and counted a
  catalog pool volume outside the pools base as data; the web UI had a warning and texts for
  such apps. They are gone: data is what lies under the pools base, where an install puts every
  pool volume, and the one 409 for data that is not on a mounted pool names the pool that the
  folder lies on, so a folder on another pool than the install's (a share's folder) names that
  pool, not the install's. The comments of `apps/schemas.py`, `health/router.py` and
  `webui/src/lib/api/apps.ts` no longer speak of older versions, and the fake of `apps.spec.ts`
  is an app whose pool is not mounted.
- Tests first (ADR-0186): `test_the_answer_names_the_pool_that_holds_the_folder` and
  `test_no_code_for_apps_of_older_versions` failed before the change; the tests of an app under
  `/mnt/pools/default` and of an override outside the pools base are gone. `test_apps.py`,
  `test_containers.py` and `test_health_monitor.py` 340 passed; svelte-check and the text check
  passed. `passes` stays false: the entry is host-level (the host's containers), with its device
  check by hand in the notes. ADR-0318 supersedes ADR-0039: the same rules without the handling
  of apps of older versions.
- The fresh-context review (ADR-0017) found one blocker and fixed it: the Russian test of
  `apps.spec.ts` still faked an app of an older version and looked for the removed warning; it
  now fakes an app whose pool is not mounted, and the text check also reads the spec. Also fixed:
  with the pools base set to a path through a symbolic link, the pool volumes, which an install
  gives Docker under the resolved base, no longer counted as data, so an app whose pool was not
  mounted would start; data is now what lies under either form of the base
  (`test_data_under_a_pools_base_reached_through_a_link_is_checked`, which failed on the code
  that the review read); remarks on older installs in `router.py` and `test_disk_safety.py` are
  gone. Recorded in ADR-0318, not changed: a container that UNOS did not install and that binds
  the pools base itself is told to mount the pools base. `test_apps.py`, `test_containers.py`,
  `test_disk_safety.py` and `test_health_monitor.py` 413 passed, and `make check` passed.
- `make e2e-local` with `E2E_CHROMIUM_PATH`: 669 passed and 16 skips on listed conditions, and
  `files.spec.ts` "uploads files from the keyboard" failed once (the file chooser did not open
  within 15 s) while a second stand-in ran on other ports; `files.spec.ts` and `apps.spec.ts`
  alone then passed (65), as that test did in the other full runs of the day. Not changed: if it
  fails again without such a load, it becomes an entry of its own.

### 2026-11-10: the stats message of the WebSocket has one shape

- `system.no-legacy-basic-stats`, at the owner's word to go on ("Continue", in translation),
  under ADR-0207: the stats message of `/ws/v1/events` repeated the CPU, memory and network
  values as flat fields kept for backward compatibility, and sent the usage of the container's
  root as `disk_*`, which no page read. They are gone, with the legacy `SystemStats` type of
  `webui/src/lib/stores/stats.ts`; `temperatures` stays, the only copy of the sensors. The
  dashboard reads `cpu.percent` and `memory.percent`, `used` and `total`, as the Monitor tab
  does, and the fake message of `dashboard.spec.ts` has the current shape.
- Test first (ADR-0186): `test_ws_stats.py` checks the keys of the message and of the objects
  that the web UI reads, and failed before the change. `test_ws_stats.py`, `test_ws_auth.py` and
  `test_system.py` 58 passed; svelte-check found no error. On the stand-in, with
  `E2E_CHROMIUM_PATH`, the specs that use the stats socket passed (165 tests), and so did
  `make e2e-local` (670 passed, 16 skips on listed conditions). Not host-level.
- The fresh-context review (ADR-0017) found no blocker. Fixed: CHANGELOG.md says that the flat
  fields are gone, as a script that read them over an API token breaks; the test pins the
  `memory` and `network` objects too; a comment of `stats.ts` still spoke of extended types.
  Found beside the change and taken into the new entry `system.stats-without-unread-parts`:
  the message's history, about 17 of its 25 KB every 2 seconds, which no page reads, the HTTP
  stats client of `webui/src/lib/api/system.ts` without a caller, and stores of `stats.ts` that
  nothing sets or reads.

### 2026-11-10: the skip detector sees every form, and testing.no-compat-skips passes

- At the owner's word to go on ("Continue", in translation), after the review of 2026-11-09 had
  stopped the pass: `test_standin.py`'s detector of skips matched only `test.skip` and its
  `test.describe` and `testInfo` forms in the top folder's `.ts` files. It now sees a skip, fixme
  or fail call on any object (`test.step`, a TestInfo under any name, `test.info()`) in every file
  of `webui/tests` and its folders, of every extension Playwright loads; the fake of
  `logs.spec.ts` names its method `failWith`, so that no helper looks like a skip.
- Test first (ADR-0186): `test_every_skip_form_in_every_spec_file_is_seen` failed on the old
  detector, which found one of its five skips. With the new one no real spec has a skip on an
  unlisted condition (`test_standin.py` 51 passed); `logs.spec.ts` on the stand-in, 19 passed.
- `testing.no-compat-skips` passes: its step 1 since 2e4306d, its step 2 as ADR-0317 rewords it.
  The review's skips that can still pass over a broken API became the entry
  `testing.no-skips-that-hide-api-errors`. Not host-level.
- A second fresh-context review found that step 2 as written was not met (eight of the nine
  listed conditions are properties of the target, not missing stand-in features), forms that
  the detector still missed (a skip after a `//` in a string, `?.`, `['skip']`, `.only`, aliases,
  annotations) and that a `test.fail` on the stand-in's condition passed. Fixed: ADR-0317 rewords
  the entry to what the check holds; comments are blanked with strings and regular expression
  literals kept, and the detector finds those forms and refuses every `test.fail`
  (`test_an_expected_failure_is_refused_on_any_condition`); the new entry has the review's
  further checks.
- A third fresh-context review found step 2's "in any form" still not met: a `{ skip }`
  destructured from `test`, a template literal or `?.` in brackets, a parenthesized `(test)` and a
  template literal annotation passed unseen. It also found that ADR-0317 called the listed
  conditions permanent while `testing.no-skips-that-hide-api-errors` changes one, and, as nits, a
  division or a regular expression literal that the heuristic misread and that hid the skip after
  it, two quadratic paths on long words and chains, a stale count in the notes and a `test.fixme`
  that passed on a listed condition. Fixed: `test_standin.py` reads the files with TypeScript's
  parser (`SKIP_SCAN`, run by node with `webui/node_modules/typescript`), which finds a skip,
  fixme or fail called or referenced on any object, destructured or as an annotation, and fails
  on a file that does not parse; the regex detector and its tokenizer are gone, and with them the
  misreads and the quadratic paths; every `test.fixme` is refused like `test.fail`; ADR-0317 and
  step 2 say what the check holds and what it does not see (a name that the code computes or
  passes as a value), and the notes give the counts of the new test.
- Tests first (ADR-0186): `test_every_skip_form_in_every_spec_file_is_seen`, now with 22 skips in
  four files, failed on the regex detector (it stopped with an error at the regular expression
  literal after `if (ok)`, and without that line missed the new forms and the skip after a
  division), and so did the fixme case of `test_an_expected_failure_is_refused_on_any_condition`
  and `test_a_file_that_typescript_cannot_parse_fails_the_check`. In the real specs the parser
  finds the same 28 skips, all on listed conditions, in 0.3 s; `test_standin.py` 53 passed.
- A fourth fresh-context review found step 2 still not met as written: a cast around a key
  (`test['skip' as const]`, `'fixme'!`, `<const>'skip'`, `satisfies`), an import alias
  (`import s = test.skip`), a class field `type = 'skip'` as an annotation, and
  `expectedStatus = 'failed'`, which marks an expected failure as `test.fail` does. Fixed: the
  scan no longer looks for forms one by one; it reports every use of the names skip, fixme, fail
  and expectedStatus that a file writes out, a member, a destructured name, a key
  `expectedStatus`, an import alias or any other string of a name alone, and the check refuses
  all of them but a skip on a listed condition (ADR-0317 and step 2 say so). Also fixed from its
  nits: the reason check takes a folder and has a test of its own
  (`test_a_skip_without_its_reason_is_refused`), the parse test feeds a file whose readable skip
  is on a listed condition, and the notes say that the skip on `E2E_OLD_SUPERVISOR` was a manual
  run. Recorded in ADR-0317: conditions are compared as text, a comment in a condition or a reason
  makes the check refuse more, and the Unit Tests job of the CI workflow (off, ADR-0230) installs
  no web UI packages, so the checks would skip there. The forms test holds 36 uses in five files,
  which the scan before failed on; `test_standin.py` 54 passed.
- A fifth fresh-context review found that the scan still took a set of forms: a key, a method,
  an enum member, a class field or a declaration named after one of the names (`{ fixme: 0 }`
  read by a `for ... in`, `class { expectedStatus = 'failed' }`, `enum Mark { expectedStatus }`
  passed to `Object.assign`), and JSX, passed unseen, and that `test.describe.skip(!httpUrl, body)`
  read as a skip on a listed condition, though it takes a title. Fixed: the scan reports every
  token whose text is one of the names, an identifier, a string, a template or a part of one, and the check
  refuses all of them but a skip on a listed condition; a skip of `test.describe` or `test.step`
  gives `(a title)` and is refused; a file with JSX fails the check
  (`test_jsx_in_a_spec_fails_the_check`); the variable `fail` of `health.spec.ts` is
  `listingFails`. ADR-0317 and step 2 say so, and that modules outside `webui/tests` are not
  read. The forms test holds 53 uses in six files; `test_standin.py` 55 passed, `health.spec.ts`
  on the stand-in 14 passed (with `E2E_CHROMIUM_PATH`), and `make check` passed.

### 2026-11-10: install.sh recognizes the smb.conf of UNOS by its header alone

- `deploy.no-legacy-smb-conf-recognition`, at the owner's word to go on ("Continue", in
  translation), under ADR-0207: `configure_samba` of `deploy/install.sh` kept any smb.conf with
  `server string = UNOS NAS`, for installations whose shares were not imported into the database
  yet. It now keeps only a file whose first two lines are the header that the supervisor writes
  (ADR-0074), as the supervisor's own check does; any other file, one with only that server
  string included, is replaced, and kept as `smb.conf.original` only when there is none yet
  (ADR-0316). The text it writes is the function `unos_smb_conf`, which the check compares with.
  CHANGELOG.md says so; the server string stays in the `[global]` of ADR-0281 but marks nothing.
- Tests first (ADR-0186): a re-run over a file with the header and without the server string
  keeps it; a file with only the server string is replaced; these failed before the change. A
  file with a part of the header, the header below its first line, indented, after a byte order
  mark or with CRLF line ends is replaced too, and a re-run keeps no copy of a file it replaces
  when `smb.conf.original` exists. 182 tests of `test_deploy_scripts.py` passed. The entry is
  host-level (GLOSSARY.md: Samba's smb.conf on the host), so `passes` stays false until a run of
  `install.sh` on a host with the reboot check (ADR-0018), like `deploy.install-script`; the
  feature-pass skill lists it among the checks by hand, and the notes give the steps.
- The fresh-context review (ADR-0017) found no blocker. Fixed: the texts said that a replaced
  file is always kept as `smb.conf.original`, but after the first run that file exists and a
  re-run keeps no copy (now said, and tested); a comment of `test_smbconf.py` still named the old
  recognition; the check read a prefix of the first line, looser than the supervisor's, so it
  kept a file cut off in its header, and no test pinned that it must be the first line: it now
  compares the whole header, and the tests cover those cases. Recorded in ADR-0316, not changed:
  a file of UNOS whose first lines someone changed is replaced without a copy, where the
  supervisor would have kept its hand-made sections (ADR-0092). ADR-0281 keeps its remark on the
  server string, which ADR-0316 says no longer holds, as ADR-0281's decision of the values stands.
  `make check` passed.

### 2026-11-10: the certificate code keeps no fix-ups for files of older versions

- `security.no-legacy-certificate-fixups`, at the owner's word to go on ("Continue", in
  translation), under ADR-0207: `_write_private_key` no longer tightens an existing key file, the
  self-signed generation no longer chmods one before openssl, and the delete no longer takes any
  id inside `CERTS_DIR` for names that older versions stored: it takes only the names that an
  upload and a self-signed certificate store.
- Tests first (ADR-0186): the delete of `My NAS`, `*`, `a b.local` and `-x.local` answers 400
  and keeps the file, and the certificate code has no chmod; both failed before the change. The
  tests of 0644 keys and of the name `My NAS` are gone.
- The fresh-context review (ADR-0017) found no blocker and three things that are fixed: the
  removed tests were the only ones of a key file that a new upload replaces whole
  (`test_a_new_upload_replaces_the_whole_key_file`); the self-signed key was 0600 only because
  OpenSSL creates its key files so (LibreSSL's are 0644), and openssl wrote the new key over the
  stored one before it refused the subject, so openssl now prints the key and
  `_write_private_key` stores it after openssl succeeded; the listing showed each chain file
  `<name>.chain.crt` as a certificate, whose id the delete now refused for some names, so the
  chain is stored as `<name>.chain.pem` and the listing shows only the names that the delete
  takes (`test_every_listed_certificate_can_be_deleted`). Both new tests failed on the code
  before. Recorded, not changed: an IP address id in another form (`custom_0:0::1`) answers 400
  instead of 404, which the web UI never sends; older gaps of the certificate code (untested
  error paths, the unchecked organization and country, openssl on the event loop, symlinks
  followed) went into the notes of `security.custom-certificates`. `test_security.py` 119
  passed.
- `make e2e-local` on main f3347fb, which holds the change, passed on the stand-in with
  `E2E_CHROMIUM_PATH`, the cached Chromium that Now names (670 passed, 16 skips on listed
  conditions), so `passes` is true; the first record of this entry said wrongly that Chromium
  could not start. Not host-level.

### 2026-11-10: install.sh and update.sh start UNOS without a compose down first

- `deploy.no-legacy-network-recreate`, at the owner's word to go on ("Continue", in translation),
  under ADR-0207: `start_unos` of `deploy/install.sh` and `restart_services` of
  `deploy/update.sh` ran `docker compose down --remove-orphans` before `up`, kept for the network
  of releases without the fixed subnet (ADR-0048). Both start with `up --remove-orphans` alone
  now, which recreates the containers of new images and removes those of services that a release
  dropped or renamed, as the old `down --remove-orphans` did; their comments on older networks are
  gone, and `docs/INSTALL.md`, README.md and CHANGELOG.md describe the restart and the upgrade by
  hand so. A change of the subnet still needs a `docker compose down` by hand, as that guide says;
  the rollback of `update.sh` keeps its own.
- Tests first (ADR-0186): an update makes no `compose down` call, and `start_unos` makes none
  either, nor does either script mention the fixed subnet; both failed before the change. The
  docker stub of `test_deploy_scripts.py` interrupts the restart during its `up` now
  (`interrupt-at-up`), where it interrupted at the old `down`. 173 tests of the file passed. The
  entry is host-level (GLOSSARY.md: the host's containers), so `passes` stays false until a run of
  both scripts on a host with the reboot check (ADR-0018), like `deploy.install-script` and
  `deploy.update-script`; the feature-pass skill lists it among the checks by hand.
- The fresh-context review (ADR-0017) found seven things, all fixed: CHANGELOG.md still described
  a `down` before `up`; without `--remove-orphans`, the containers of a service that a release
  dropped or renamed kept running (a renamed `webui` would keep ports 80 and 443 and its address,
  and every update to that release would roll back), so both starts pass it now and the tests
  assert the exact `up`; `passes` was true with a reason that GLOSSARY.md does not give, and the
  Log entry had no results; the `on_interrupt` comment of `update.sh`, the guide's text on an
  interrupted update and the upgrades by hand of `docs/INSTALL.md` and README.md still named the
  old `down`; the stub's `interrupt_at down` was dead code. `make check` passed.

### 2026-11-09: storage.scrub passes on the scenario check scrub, before and after a reboot

- At the owner's word to work on through the features ("I allow everything", in translation),
  main eceead5 was deployed to the dev device at 21:07 UTC (39.270 MiB) and
  `scripts/dev/scenario.sh all`, with the area `scrub` of ADR-0314, ran after the deploy and
  after a reboot from the API at 21:12 UTC (the boot of 21:14:01 UTC), with the SD MiB of each
  step (Dev device). All seven areas passed both times and left the device as they found it, but
  for the scrub check's history: the pool's last scrub result and two runs in the Scheduler
  (ADR-0314).
- `storage.scrub` passes again, on what its notes record: the start's answer and the status right
  after it (ADR-0313), a scrub to its end with its progress, a cancel, and a scheduled scrub that
  starts, and one of a folder with nothing mounted on it that fails with the 409's text (0.152 and
  0.148 MiB), by which `storage.scrub-needs-mounted-pool` holds too. The Storage page itself is
  the E2E specs' (ADR-0215).
- Not checked on the device: whether the regular account `test` still signs in after ADR-0315
  (Open owner actions).
- A fresh-context review found every number and time in line with the logs and nothing that
  blocks the pass. Fixed from it: the owner action named a deploy that has happened, the notes
  of `storage.scrub` now record the scheduled scrub of a folder with nothing mounted and that the
  page was not looked at on the device, the step's MiB in the order of the runs, the history that
  the scrub check leaves, why the last scrub read idle (the smbconf check restarts the supervisor
  before it), and Now and Next name the pass.

### 2026-11-09: the stub checks of the SMB models' tests are gone

- `testing.remove-dead-stub-checks`, at the owner's word to work on through the features ("I
  allow everything", in translation), under ADR-0186 and ADR-0207: `test_smb_models.py` lost the
  test that skipped for each of the 13 functions whose NotImplementedError body real code had
  replaced, and its table, now `SIGNATURES`, lost the work packages' labels; `TestSignatures`
  checks the 13 signatures as before. `make test TESTS=tests/test_smb_models.py`: 174 passed and
  none skipped, where 13 skipped before. Not host-level.
- A fresh-context review found nothing that blocks; from its nit, the table is `SIGNATURES`, as
  `TestInterfaces` of the same file tests the types of the module `interfaces`. `make check`
  passed on the tree merged with main eceead5 (6066 backend tests, 108 skipped, 13 fewer than
  before, 1 xfailed; svelte-check without errors, the build).

### 2026-11-09: passwords are checked as given (ADR-0315)

- `auth.no-legacy-password-truncation`, at the owner's word to work on through the features ("I
  allow everything", in translation), under ADR-0207: `verify_password` no longer cuts a password
  to bcrypt's 72 bytes, which ADR-0026 kept for the hashes of the passlib code before Phase 0, so
  that a password of 72 bytes no longer signs in with anything appended to it. A password longer
  than 72 bytes matches no hash and fails like a wrong password, also at the sign-in (401). On
  the dev device the administrator's password was set through the API after the 72-byte limit;
  its regular account `test` kept its password of Phase 0 (ADR-0226), so whether it still signs
  in after the deploy is for the owner to check (Open owner actions). ADR-0315 supersedes
  ADR-0026 and restates the rest of it; the comments of `auth/schemas.py` and the changelog say
  so.
- Tests first (ADR-0186): `test_a_password_longer_than_72_bytes_matches_no_hash` (ASCII and two-byte
  characters) and `test_a_sign_in_with_a_password_longer_than_72_bytes_fails_like_a_wrong_one`
  failed on the old code, where the longer password verified and signed in. The tests of the
  passlib hashes of longer passwords are gone; a passlib hash of a shorter password still
  verifies. Not host-level.
- A fresh-context review found nothing that blocks; fixed from it: the ADR's premise about the
  device's passwords (the account `test` kept its own) and its citation of the sign-in's limits
  (ADR-0065, not ADR-0062). Not done: API tests of a change of one's own password and of turning
  one's SMB on with a current password longer than 72 bytes; both check it through
  `verify_password` before anything else and answer 400 like a wrong one.
- `make check` passed on the tree merged with main f3d20be (6066 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build), before the review's edits of the ADR.

### 2026-11-09: the scrub steps checked by hand become the scenario check scrub (ADR-0314)

- At the owner's word to work on through the features ("I allow everything", in translation),
  and as the review of that day's device record asked: `scripts/dev/scenario.sh scrub` runs the
  steps of `storage.scrub` and `storage.scrub-needs-mounted-pool` that a script of the session had
  checked by hand. Its first step names the pool's last scrub; a folder
  `<base>/unoscheck<6 hex digits>` with nothing mounted on it gets 409, and a scheduled scrub of
  that folder fails with the same text (ADR-0311); Start Scrub answers running, and so does the
  status right after it (ADR-0313); the scrub ends finished without errors, its bytes scrubbed
  growing on the way; a second scrub is cancelled once btrfs has recorded it and ends aborted; a
  disabled scheduled scrub task's Run now says "Scrub started", and its scrub ends finished; the
  task is deleted, its run stays in the Scheduler's history. On a pool with more than 32 GiB of
  data the scrubs are cancelled, each once btrfs has recorded it, instead of waited for.
  `REMOTE_POOL_FOLDER` makes and removes the folder on the root filesystem, only for a name of a
  check, and removes only an empty folder that is no mount point.
- The feature-pass skill's table names the new check for both entries, which leave the row of
  checks by hand; AGENTS.md, `deploy/AGENTS.md`, `docs/TESTING.md`, GLOSSARY.md and the
  device-checks skill name the area, the Scheduler task among what the checks make, and how to
  remove a leftover task or folder.
- `supervisor/tests/test_dev_scenarios.py`: the fake NAS records a scrub a few requests after its
  start, leaves no record for a cancel before that, and has the Scheduler's tasks and runs; the
  check passes on it, every call that fails in turn leaves the fake as it was, and the check fails
  on the defects it exists for: no mount check, Start Scrub answering idle, a status that reads
  idle before btrfs records the scrub, errors found, a cancel that leaves the scrub running, and
  runs deleted with their task. Without the wait for btrfs's record, the large pool's last cancel
  fails on the fake. The helper is tested against a temporary base.
- A fresh-context review found nothing that blocks. Fixed from it: the large pool's last cancel
  waited for no record, the leftover recipe lacked the folder and the task, the table did not say
  what the check leaves out of `storage.scrub`, the start's status accepted "finished", the
  listing of the base ran outside the read-only namespace, and the step that claimed one helper
  showed none (the scheduled scrub of the folder shows it now); the progress and the last scrub
  are now steps' facts; the ADR names the clean-up's cancel of another scrub, the smallest pool,
  the rate that the wait needs and the Scheduler's last 100 runs.
- `make check` passed on the tree merged with main 0b29a40 (6065 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build). The check runs on the device with the next
  deploy.

### 2026-11-09: the logs API has one entry endpoint for every source

- `system.no-legacy-log-endpoints`, at the owner's word to work on through the features ("I allow
  everything", in translation), under ADR-0207 and as ADR-0257 foresaw: `GET /api/v1/logs/dmesg`
  and `/logs/journal` are gone from `supervisor/src/logs/router.py`; `GET /logs/entries` with
  `source=dmesg` or `source=journal` serves what they did, and no page called them.
- Tests first (ADR-0186): `TestOneEntryEndpoint` of `test_logs_sources.py` replaces the tests of
  the old routes; its 404 test failed while they answered 200. The changelog says so. Not
  host-level.
- A fresh-context review found nothing that blocks; fixed from it: the tests' helper that only the
  old routes used is gone, and the notes of `system.logs-viewer` no longer name their test class.
- `make check` passed (6043 backend tests, 121 skipped, 1 xfailed; svelte-check without errors,
  the build), before the review's two edits of a test and a note, which `test_logs_sources.py`
  and `make check-fast` cover.

### 2026-11-09: the unused mock layer of the tests is gone

- `testing.remove-dead-mock-layer`, at the owner's word to work on through the features ("I
  allow everything", in translation), under ADR-0207: `supervisor/tests/mocks` (one file,
  `mock_data.py`, which nothing imported) is deleted, with its copy in
  `supervisor/Dockerfile.test` and the pytest flag `--ignore=tests/mocks` of the Makefile's test
  target and of the device's test runner (`scripts/dev/tree.py`); `UNOS_TEST_MODE`, which no code
  read, left `deploy/docker-compose.test.yml`, whose header now says that host commands run in
  the supervisor's container. `docs/TESTING.md` had described neither.
- Tests first (ADR-0186): `test_the_test_stack_has_no_mock_layer` of `test_deploy_scripts.py`
  and the test target's command in `test_repo_tooling.py` failed before the removal; the check
  that the build context keeps what the test images copy now looks for `tests/fixtures`, the one
  folder of `tests/` that `Dockerfile.test` still copies. Not host-level.
- A fresh-context review found nothing that blocks; fixed from it: `mocks` left the
  `norecursedirs` of `supervisor/pytest.ini`, the test also asserts that `docs/TESTING.md` and
  `pytest.ini` name neither, and the compose file's header says which data is test data.
- `make check` passed: 6037 backend tests, 121 skipped, 1 xfailed; svelte-check without errors, the
  build. Its first run, without `webui/node_modules` in the worktree, failed in its frontend part
  and skipped the 87 backend tests that need them.

### 2026-11-09: a scrub runs from its start, before btrfs records it (ADR-0313)

- The device check of `storage.scrub-needs-mounted-pool` met it again: for about 6 s after a
  start the API answered the scrub as idle, which the notes of `storage.scrub` had seen on
  2026-11-08 ("idle for a moment"). Measured on the dev device: Start Scrub's answer and the
  requests after it said idle for 5.9 s, until the process that runs the scrub first reported its
  progress (btrfs-progs does that every 5 s); `btrfs scrub status` in the supervisor's container
  printed "no stats available" 0.8 and 3.4 s after a start, followed by the "Time left" and "ETA"
  lines that it prints only for a scrub that runs. The Storage page follows a scrub only while an
  answer says running, so it stopped following a scrub that ran, and a second Start Scrub failed
  with "Scrub is already running".
- `get_scrub_status` answers a scrub whose output has those lines as running, also below "no stats
  available", and `start_scrub` answers running when the status read right after btrfs accepted
  the start says idle (ADR-0313, which superseded ADR-0272 and restates its rules). Tests first
  (ADR-0186): the status of a scrub that btrfs has not recorded yet, with the device's output, and
  `test_start_answers_running_before_btrfs_reports_the_scrub` failed on the old code. The page
  needs no change: it shows a running scrub without a bar until btrfs reports bytes scrubbed. A
  first version kept the time of each start in memory and answered "no stats available" as
  running for 15 s after it; btrfs's own lines made that unneeded, also for a scrub started
  outside UNOS.
- Two fresh-context reviews: the first, of the version with the times in memory, was stopped
  when btrfs's own lines were found. The second found nothing that blocks; fixed from it: the
  copy of a disk replace, which the kernel runs as a scrub of the source disk, shows as no scrub
  when no record shows it (`btrfs replace status -1`: Cancel Scrub would cancel the replace), a
  cancel that btrfs did answers aborted when the status then says idle, and the docs of the
  endpoints, the schema and the web UI's type. Recorded, not fixed: a replace while the container
  keeps the record of an earlier scrub still shows as a running scrub (ADR-0313); UNOS starts no
  replace. The replace's output is btrfs-progs' format, not seen on the dev device, which has no
  spare disk. `storage.scrub` passes again only after the fix's device check before and after a
  reboot.
- `make check` passed on the tree merged with main 5b55acd (6040 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build), and `webui/tests/storage.spec.ts` on the
  stand-in (41 passed).

### 2026-11-09: two host-level entries pass on the device checks of main 31ac73b

- At the owner's word to work on through the features ("I allow everything", in translation),
  main 31ac73b was deployed to the dev device at 18:25 UTC; `scripts/dev/scenario.sh all` and
  the scrub steps checked by hand ran after the deploy and again after a reboot from the API at
  18:41 UTC (the boot of 18:42:31 UTC), with the SD MiB of each step (Dev device). The scenario
  checks passed both times and left the device as they found it.
- `shares.samba-runtime-writes` passes: the smb check's step 3 read no lockout and a password
  history of 3, and its steps 19 (the replaced password) and 21 (a password the account never
  had) left passdb.tdb's time of change as it was, at 0.016 and 0.000 MiB, before and after the
  reboot (ADR-0310). Setting a previous password again through UNOS, which its notes still
  asked for, leaves the device check: smbpasswd as root does it without the history's check
  (ADR-0278), and neither the entry's steps nor the reviewed smb check name it.
- `storage.scrub-needs-mounted-pool` passes on the steps checked by hand (ADR-0311): POST
  .../scrub for a temporary folder /mnt/pools/unoscheck<hex> with nothing mounted on it answered
  409 with the text of ADR-0311, and the folder went again (0.078 MiB); Start Scrub of data and
  Run now of a disabled scheduled scrub task of data ("Scrub started") each started a scrub that
  btrfs reported running and that ran to its end after 18 to 19 s, Start Scrub's with 0 errors
  (0.043 and 0.113 MiB before the reboot, 0.035 and 0.125 after it); at 19:06 UTC no task of
  the check was left, and the runs of its four tasks stay in the Scheduler's history (Dev
  device). The same runs read GET /system/info: boot_time and no uptime (`system.boot-time-field`).
  These steps are a script of this session; they become an area of `scripts/dev/scenario.py`
  (Next).
- The scrub steps met again what the notes of `storage.scrub` had seen on 2026-11-08 ("idle for
  a moment"): Start Scrub answered idle each time, so the Storage page stops following a scrub
  that runs, and a second Start Scrub fails with btrfs's "Scrub is already running". The first
  run's Start Scrub step passed without seeing a scrub, and in the first two runs the start of
  the scheduled scrub was refused that way; the third waited until btrfs reported the scrub, and
  passed. Measured afterwards: the API answered idle for 5.9 s after a start (18:52 UTC, 0.031
  MiB), and `btrfs scrub status` in the supervisor's container printed "no stats available" 0.8
  and 3.4 s after a start (19:06 UTC). Step 2 of `storage.scrub` fails on the device, so that
  entry no longer passes (the feature-pass skill's gotchas) until a fix and its device check; the
  fix is a change of its own.
- A fresh-context review found every number and time in line with the logs and nothing that
  blocks the two entries. Fixed from it: ADR-0312 was named before main was merged into the
  branch; `storage.scrub` goes back to passes false, with the defect in its own notes; the claims
  that the logs did not show (the delete of the check's task, btrfs's own output, no errors for
  the Run now's scrub) were checked on the device or dropped; the Scheduler's runs that the check
  leaves; the scrub steps as an area of `scripts/dev/scenario.py`; the step of
  `shares.samba-runtime-writes` that never ran; and wording.
- The record changes only PROGRESS.md and the ledger: `make check-fast` passed with it.

### 2026-11-09: a WebSocket's re-check in progress runs to its end when the socket closes

- `make check` of the smb check's comparison of passdb.tdb, merged with main a718ba9, hung
  for more than two hours at the end of `test_rechecks_of_an_api_token_do_not_commit_its_last_use_again`
  of `supervisor/tests/test_ws_auth.py`. The Python stacks (an abort of the hung pytest, which
  pytest's faulthandler dumps) showed the TestClient's event loop in its shutdown, waiting for a
  task left over. That test alone, repeated in a loop with a dump of the asyncio tasks, hung after
  106 and after 21 runs, both times on SQLAlchemy's close of a discarded aiosqlite connection,
  waiting in aiosqlite's `close()` for a worker thread that had ended.
- The cause on UNOS's side: a socket that closes cancelled its credential watch (ADR-0031,
  `_finish`) also in the middle of a re-check's database query; SQLAlchemy then discards the
  connection and closes it in a task of its own, the event loop's shutdown cancels that close
  too, and aiosqlite 0.22.1 then waits for ever. `_watch_credential` of
  `supervisor/src/websocket/events.py` now waits for each check shielded, so a check in progress
  runs to its end and its answer is dropped (ADR-0312), for the events and the logs socket.
- Test first (ADR-0186): `test_a_socket_that_closes_lets_its_recheck_in_progress_run_to_its_end`
  holds a re-check in progress, closes the socket and lets the check go on once the watch has
  ended; on the old code the check ended with the cancellation. With the fix the whole of
  `test_ws_auth.py` passed, and the test that hung and the new one, 500 times each in one run,
  passed without a hang (1000 passed in 267 s). Not host-level.
- A fresh-context review found nothing that blocks: it made the hang outside the test suite
  with a slow query cancelled in its middle and then the event loop's shutdown (three hangs in
  three runs of the old shape, none in 120 runs of the new one). Fixed from it: ADR-0312 names
  the order of the two stops that makes the hang come only sometimes, uvicorn's shutdown, the
  longest a check runs on after its socket closed (up to the busy timeout of 15 s when its
  last-use commit waits, ADR-0252), and the handshake's query as what a test must not leave a
  socket in; a second test, `test_a_recheck_that_fails_after_its_socket_closed_is_dropped_quietly`,
  failed with asyncio's "Task exception was never retrieved" without `_consume_result`.
- `make check` passed on the tree merged with main 31ac73b (6035 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build), before the review's second test and ADR
  wording, which `test_ws_auth.py` (42 passed) and `make check-fast` cover.

### 2026-11-09: the smb check compares passdb.tdb at a wrong password

- For `shares.samba-runtime-writes`, at the owner's word to work on through the features ("I
  allow everything", in translation): the smb scenario check's step with a password the account
  never had compares passdb.tdb's modification time before and after it, and its first step reads
  Samba's "bad lockout attempt" beside the password history and expects 0, as UNOS leaves Samba
  (ADR-0280): a failed sign-in writes nothing to passdb.tdb while no lockout counts failures
  (ADR-0310). The feature-pass skill's table no longer leaves this out of the smb check.
- `supervisor/tests/test_dev_scenarios.py`: the stand-in's Samba writes passdb.tdb at a wrong
  password only while a lockout counts failures (and then not for the two previous passwords);
  new tests failed on the old check: a write for a password the account never had, and a lockout
  policy, each fail it now; `scenario.Device.passdb_entries` reads the lockout policy.
- The policy is read at the check's start, before anything is made: with a lockout the check's
  own wrong passwords would count against its temporary account, so the steps after them would
  not show what they claim. A device with a lockout stops the smb check there.
- The entry passes once this check has run on the device before and after a reboot; setting a
  previous password again through UNOS stays unchecked on the device, as its notes say.
- A fresh-context review found nothing that blocks. Fixed from it: `passdb_time` requires a
  timestamp, so an unreadable passdb.tdb fails the step instead of comparing two empty values;
  the device-checks skill, Now and the test's docstring name the compared step; the defects'
  failure messages, the steps' numbers, and the reason the lockout is read at the first step.
- `make check` passed on the tree merged with main a718ba9 (6034 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build). Its first run hung in
  `supervisor/tests/test_ws_auth.py`, which this change does not touch; a change of its own
  fixes that hang.

### 2026-11-09: GET /system/info names the host's boot time boot_time

- `system.boot-time-field`, at the owner's word to work on through the features ("I allow
  everything", in translation). The field `uptime` of GET /api/v1/system/info held
  `psutil.boot_time()`, the boot time in seconds since the epoch, which an API client would read
  as a duration; the pages computed the uptime from it. It is `boot_time` now, with no field
  `uptime` left (ADR-0207), and `webui/src/lib/api/system.ts`, the dashboard and System > General
  read it.
- Tests first (ADR-0186): `test_system.py` (the answer carries boot_time, close to
  `psutil.boot_time()`, and no uptime) failed on the old code; `webui/tests/api.spec.ts` asserts a
  boot_time in seconds since the epoch and no uptime against the stand-in, and failed with an
  uptime field put back; the fake system info
  of `mobile-layout.spec.ts` has the new field. The dashboard's and System > General's uptime are
  asserted by `dashboard.spec.ts` and `updates.spec.ts`, which passed with `api.spec.ts` on the
  stand-in (69 passed, 15 skipped for what the stand-in lacks). Not host-level.
  `CHANGELOG.md` names the rename. `supervisor/tests/mocks/mock_data.py` keeps an `uptime` of its
  own: nothing imports it, and `testing.remove-dead-mock-layer` removes that layer.
- A fresh-context review found one blocker, fixed: the ledger's notes quoted a Russian text,
  where the repository's text is English (ADR-0200). Fixed from it as well: the notes' "today"
  sentence, a lower bound in `api.spec.ts` so that a duration cannot pass for a time, and the
  changelog's line. `make e2e-local` passed (670 passed, 16 skipped; 11.7 minutes).
- `make check` passed on the tree merged with main cfed052 (6031 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build).

### 2026-11-09: a scrub of a pool that is not mounted answers 409, through one helper

- `storage.scrub-needs-mounted-pool`, at the owner's word to work on through the features ("I
  allow everything", in translation). The Storage page's Start Scrub ran `btrfs scrub start` on
  `<pools base>/<pool>` whether or not the pool was mounted there; not mounted, that path is a
  folder on the root filesystem, and btrfs would scrub that filesystem if it is btrfs. The
  Scheduler's scrub tasks checked the mount, in a helper of their own, and only whether anything
  was mounted at the path. Now `scrub_start` of `supervisor/src/storage/pools.py` is the one start
  of a scrub (ADR-0311, which supersedes ADR-0071 and closes its open item): it asks the host's
  mount table for a btrfs filesystem mounted at the pool's path, answers 409 without any btrfs
  otherwise ("Pool data is not mounted at ..."), and starts btrfs killed at its timeout
  (ADR-0290). The Storage page's start and the Scheduler's scrub tasks both call it.
- Tests first (ADR-0186): `test_storage.py` (TestScrubNeedsAMountedPool: the 409 and no btrfs
  with another pool mounted, and what counts as mounted on the fake host's mount table) and
  `test_scheduler_validation.py` (both starts go through `scrub_start`) failed on the old code;
  a check that took a mount at the parent or of another type failed them too. The tests of the
  scrub endpoints and of the scheduled scrubs count their test pools, plain folders, as mounted.
- A host-level change (GLOSSARY.md): the entry keeps `passes: false` until the device check and
  the re-check after a reboot (ADR-0018), with the next deploy.
- Found, and not part of this change: the status and the cancel of a scrub (GET and DELETE of the
  same path) still run btrfs on an unmounted pool's folder (ADR-0311, Consequences).
- A fresh-context review found nothing that blocks; fixed from it: no ADR recorded the decision
  (ADR-0311 does, superseding ADR-0071, whose open item this closes); the check asked only
  whether anything was mounted, in the container, so another filesystem mounted by hand or an
  unmounted btrfs subvolume passed it (it asks the host's mount table for btrfs now); the planned
  device check could not see "no btrfs run" and tested only a missing folder (it uses a folder
  with nothing mounted, and the 409's text); the notes claimed too much; `test_command_timeouts.py`
  left `verified_by`. Left: the Scheduler's snapshots keep their own mount check in the container.
- `make check` passed (6030 backend tests, 121 skipped, 1 xfailed; svelte-check without errors,
  the build).

### 2026-11-09: an SMB entry passes on the scenario checks, and passdb.tdb's writes measured

- At the owner's word to work on through the features ("I allow everything", in translation),
  `scripts/dev/scenario.sh all` ran at 13:58 UTC after the reboot of 12:22 UTC, with the runtime
  files of main 12483dd: every step of the six areas passed (78), 6.994 MiB. With the run of
  07:43 UTC, before that reboot and after the deploy of 12483dd, it is the device check and the
  re-check after a reboot (ADR-0018) of the entries that the scenario checks cover.
- `files.group-writable-entries-in-shares` passes: its open steps, an upload's 0660 in a share's
  folder and an SMB user's change there, are the smb check's steps 10 and 11, and its step 3 the
  files check's steps 3 and 4 (755 and 644 root:root outside share folders); the feature-pass
  skill's table names the smb check for it, and it had not been passed after these runs.
- `shares.samba-runtime-writes` stays open. Its step 2, that a failed sign-in writes nothing to
  passdb.tdb, looked out of reach: ADR-0159 and ADR-0278 took every wrong password but an
  account's two previous ones to write passdb.tdb once. The smb check's step 21 showed 0.000 MiB
  for a password the account never had, and a measurement at 14:24 UTC with a temporary account
  (bad lockout attempt 0, password history 3; 1.496 MiB in all) found that four sign-ins with
  passwords it never had and one with its replaced password each left passdb.tdb's modification
  time as it was, at 0.000 to 0.016 MiB each; the account was deleted again. ADR-0310 records it
  and supersedes ADR-0159: passdb.tdb stays on the system disk, as nothing writes it while no
  lockout counts failures; `docs/USER_GUIDE.md` no longer says that wrong passwords are written to
  the system disk. But step 21 does not look at passdb.tdb, so its pass at 07:43 UTC, before the
  reboot, shows nothing of step 2, and the measurement came after the reboot only: the entry
  passes once the smb check compares passdb.tdb's modification time at its wrong password and
  reads the lockout policy, before and after a reboot. `GET /audit/logs` with the search
  "password history" answered one entry, "Set Samba's password history to 3 (it was 0)" of
  2026-11-08 04:02 UTC: every start since read the policy without setting it.
- Fresh-context reviews (ADR-0017). The first found that the narrowing of step 2 that this change
  first made (by ADR-0310 then) rested on a claim the run contradicted: the measurement replaced
  it, and the ADR records the measurement. The second found that step 2 had no evidence from
  before the reboot, as step 21 does not compare passdb.tdb: the entry stays open; and that the
  ADR stated Samba's reason as fact, named not every statement it contradicts, and promised no
  write at all where the journal entry stays: fixed. Both entries' notes and this record carry
  the rest of their findings; the two entries are in one change as one run of the scenario
  checks shows both.
- `make check` passed on the tree merged with main a050256 (6027 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build), before these fixes of text.

### 2026-11-09: check.sh checks network discovery, and nmbd is disabled on the device

- `device.check-network-discovery`, at the owner's word to work on through the features ("I
  allow everything", in translation): `scripts/dev/check.sh`'s section "samba and network
  discovery" requires smbd, wsdd2 and avahi-daemon active and reports nmbd while it is active or
  enabled (ADR-0275), whatever smb.conf says: UNOS always renders NetBIOS off, so the branch for
  an smb.conf with NetBIOS on went (ADR-0207). `supervisor/tests/test_dev_scripts.py` gives
  check.sh a systemctl stub per unit; the old check.sh failed the new tests, as it checked
  neither wsdd2 nor avahi-daemon and ignored is-enabled (`assert "- wsdd2 is failed" in out`
  failed; it answered OK with nmbd active).
- Its first run on the device (about 14:01 UTC) found nmbd inactive but enabled: Debian's
  nmbd.service skips its start through `ExecCondition=/usr/share/samba/is-configured nmb` while
  NetBIOS is off, so nmbd did not run (the boot of 12:23 UTC: "Skipped due to
  'exec-condition'"), but `deploy/install.sh` disables it (`systemctl disable --now nmbd`,
  ADR-0275), and step 3 waits for the owner to have turned it off. Changing the device's services
  is the owner's (ADR-0211, ADR-0275): the session ran `systemctl disable nmbd` at 14:02 UTC on
  the owner's word "I allow everything", the end state of install.sh's line, as nmbd was not
  running; it removed its two links (0.680 MiB), and check.sh then answered check: OK (0.016 MiB;
  the run before it 0.055).
- `shares.smb-discovery`'s notes still describe check.sh before this change (the order of its
  device setup, nmbd turned off by the owner): its next pass updates them.
- A fresh-context review found nothing that blocks; fixed from it: the record of who disabled
  nmbd and on which word; the change of `shares.smb-discovery`'s notes taken back out (one entry
  per pass), with the line above instead; "enabled-runtime" no longer said to start at boot;
  tests for an nmbd that is activating or enabled-runtime, and for one that is not installed,
  masked or static (no problem); `docs/TESTING.md`'s description of check.sh.
- `make check` passed on the tree merged with main a8a1f53 (6027 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build).

### 2026-11-09: two entries pass on tests that were there, and a test of a 429 at sign-in

- At the owner's word to work on through the features ("I allow everything", in translation).
  `security.request-limits` and `auth.login-rate-limit` kept `passes: false` for a test that,
  their notes said, was missing; both tests were in the tree already: a declared and a chunked
  2 MiB body with a valid administrator token answer 413
  (`test_a_signed_in_client_gets_413_for_a_declared_and_a_chunked_body`, since 2026-11-07), and
  another client signs in with the right password, 200, while the first still gets 429 with
  it (`test_login_rate_limit_is_per_client_not_global`, in this form since 2026-11-07). Both
  notes came in the same commit as the tests they asked for (2e4306d): they were stale from the
  start. Every step of both is asserted now (the entries' notes map each step to its tests);
  neither is host-level, and both pass in one change, as one stale note made both open.
- `webui/tests/auth.spec.ts` gets 'a sign-in refused for too many attempts says so and keeps the
  form': a 429 at the password step shows "Too many attempts. Wait a minute and try again." and
  keeps the form, as the test of the code step already showed there. It failed with the 429
  message taken out of `webui/src/lib/api/client.ts` and passes with it; the whole spec passed
  on the stand-in (8 tests).
- A fresh-context review found nothing that blocks; fixed from it: the date of the strengthened
  rate-limit test and the history of both notes. Found, and not part of this change: the limiter
  keys the client by the address in X-Forwarded-For that the web UI's Caddy sets; nothing pins
  that `webui/Caddyfile` does not trust a client's own header (`trusted_proxies`), which would
  give a LAN client a new bucket per attempt: a test of the Caddyfile is a task of its own.
- `make check` passed (6017 backend tests, 121 skipped, 1 xfailed; svelte-check without errors,
  the build); of the E2E specs, `tests/auth.spec.ts`, the one changed, passed on the stand-in.

### 2026-11-09: the scenario check smbconf runs the SMB steps checked by hand (ADR-0309)

- Asked whether to move the checks by hand of the Log entry below into the scenario checks, as
  the feature-pass skill asks of a check by hand that is repeated, the owner answered "Yes, move
  them", and then "work on through the features, ask no questions; I allow everything" (in
  translation). `scripts/dev/scenario.sh smbconf`, also in `all`, runs them as an area of
  `scripts/dev/scenario.py`, with the device's regular user for an access entry and a temporary
  share: smb.conf
  edited by hand and named on the Shares page before an apply, the apply's copy byte for byte in
  `smb.conf.unos-replaced` and its problem, a comment with the expected version and a stale one
  refused, the share's folder replaced by a symbolic link and access refused without a new
  folder and saved with one, Delete keeping the folder with its files and smb.conf as found, and
  a restart of the supervisor that writes no file in `/etc/samba` once its startup reconcile
  has run. It refuses to start beside a copy, a section that UNOS did not write, an smb.conf
  that is not UNOS's or a problem.
- ADR-0309 records what ADR-0304 did not allow: the hand edit runs without the read-only
  namespace, and the check restarts the supervisor once (and again in the clean-up only while
  the Shares page names its section). The feature-pass skill's table names the new check for
  `shares.smb-conf-and-status` and `shares.edit-and-delete`; the smb row no longer lists them.
- `supervisor/tests/test_dev_scenarios.py`: the stand-in's smb.conf is a file of its own now,
  with UNOS's six fixed lines in each section, an apply that copies sections without them, links
  that are not served and a restart whose reconcile applies after the API answers; the new tests
  failed before the area existed. The area passes
  and leaves the stand-in as it was, also after a failure at any API call or an interruption;
  four defects fail it (a status that misses the hand-edited file, an apply without the copy,
  access granted to a share that is not served, a restart that writes smb.conf); the helpers
  for the hand edit and the link run here and refuse what is not a check's own.
- On the device at 13:22 UTC every step passed, 2.621 MiB, the restart healthy after about 6
  seconds; the clean-up removed the link, the share's folders and the temporary user, and the
  device was as the check found it. After the review's fixes, at 13:46 UTC, every step passed
  again with the regular user `test`, 2.391 MiB, and the device was as the check found it.
- A fresh-context review (ADR-0017) found nothing that blocks; fixed from it: a section that UNOS
  did not write under UNOS's header, which the apply would copy and the clean-up delete, now
  stops the check at its start, and the clean-up deletes `smb.conf.unos-replaced` only when it
  holds exactly the check's edited bytes; "healthy" did not mean that the startup reconcile had
  applied, so the check now waits for it (a PATCH of a share that does not exist, 404) before it
  reads `/etc/samba`, and the stand-in's reconcile runs after the API answers, as the device's;
  the stand-in's status names a file that is not UNOS's only once an apply has run; the hand
  edit fails as a whole when a part of it fails; the link has a clean-up of its own; the
  device's regular user replaces a temporary one, 0.27 MiB less per run; ADR-0309 names its
  exception to ADR-0183; the skills' texts. Mutations of the wait and of the refusal fail the
  tests. Left as it is: the comment and its 409 repeat a step of the smb check (0.18 MiB), so
  that one row of the feature-pass skill's table covers `shares.edit-and-delete`.
- `make check` passed (6017 backend tests, 121 skipped, 1 xfailed; svelte-check without errors,
  the build).

### 2026-11-09: two SMB entries pass the steps checked by hand

- Asked whether to check by hand on the device the steps of `shares.smb-conf-and-status` (4 and
  5) and `shares.edit-and-delete` (3) that `scripts/dev/scenario.sh smb` leaves out (the
  feature-pass skill's table), told that the checks change the device and need a reboot, the
  owner answered "Yes, check" (in translation). The device runs the runtime files of main
  (`deploy.sh status`). A script of the session ran each step through `scripts/dev/` under
  `sd.sh measure` and printed PASS or FAIL with its MiB; it removed all it made, also after a
  failed step.
- Step 4, as ADR-0092 decides it (copied before an apply, reported after it): smb.conf edited by
  hand (UNOS's header replaced by a comment, a share section `[unoscheck<hex>hand]` with
  `available = no` appended, so that Samba served nothing new). The create of a share through
  the API applied smb.conf: it copied the hand-edited file byte for byte to
  `smb.conf.unos-replaced` (root's, mode 600) and installed UNOS's file with its header,
  [global], [DATA] and the new share's section; GET /shares/smb-status then named the copied
  section, until the supervisor restarted. Before the apply the status named only the file as
  not UNOS's (ADR-0249), because its header was gone: with the header kept, nothing is reported
  before an apply.
- Step 5: the status answered no problem as found and after each clean-up, and named each
  problem on its own: the file that is not UNOS's, the copied section, and the share of step 3
  while it was not served. The Shares page prints each problem of this answer in its error
  alert, which `webui/tests/shares.spec.ts` asserts on the stand-in (ADR-0215); the panel itself
  was not opened on the device, whose web UI runs the panel code of main (`webui/` differs only
  in its Dockerfiles).
- Step 3: the share's folder replaced on the host by a symbolic link, so that UNOS did not serve
  the share ("Share path must not contain symbolic links (...)"; smb.conf kept its section until
  the next apply). A PATCH with the expected version and read access for the regular user `test`
  was refused with 400 and that reason and changed nothing (version 1, no access, smb.conf
  unchanged); the same PATCH with a new folder was saved as version 2, made the folder
  root:unos-smb 2770 and served the share there (`test`'s entry saved, not effective while its
  SMB is off: `valid users = root`). Then the share, the link and the folders went.
- Before the reboot (from 12:20:49 UTC) every step passed, 1.082 MiB. Rebooted from the API at
  12:22:52 UTC: smb.conf byte-identical and not written by the boot, the status without a
  problem. After the reboot (from 12:23:57 UTC) every step passed again, 2.308 MiB; a restart of
  the supervisor at the end (`docker restart`, healthy after about 8 seconds) left smb.conf
  unchanged (same bytes and mtime; step 3 of `shares.smb-conf-and-status`) and the status
  without a problem. smb.conf ends byte-identical to how the checks found it, rewritten at
  12:24:22 UTC by the last delete's apply. `check.sh` OK before and after. Both entries pass.
- The first two attempts stopped on errors of the session's script, not of UNOS: the first only
  read the device; the second edited smb.conf by hand, and its clean-up put the file back with
  the hash it had found.
- A fresh-context review (ADR-0017) found no step unmet. Fixed from it: "wrote no file" for the
  restart, which compared smb.conf only; step 4's reading of ADR-0092 and what the status names
  before an apply; that the panel was not opened on the device; the caveats of step 3; the MiB
  of every read; Next item 3. `make check` passed (5978 backend tests, 121 skipped, 1 xfailed;
  svelte-check without errors, the build).

### 2026-11-09: a sign-in writes at most 0.1 MiB in the middle of the log (ADR-0308)

- Asked whether an ADR rewords step 3 of `architecture.sqlite-write-cost` (a sign-in writes a
  few KiB) to the writes measured with the write-ahead log, the owner answered "Yes, through
  an ADR" (in translation). ADR-0308 sets at most 0.1 MiB for a sign-in in the middle of the
  log, against the 0.082 MiB measured on 2026-11-09 (the Log entry below), and the entry's
  description says the same; the first commit after a start or a checkpoint stays outside
  the bound. The entry passes. `scripts/dev/api.py`, the deploy-device skill and the
  device-checks skill quote a sign-in's writes as measured, in place of 0.16 MiB.
- A fresh-context review found no blocker: the numbers match the measurements, a new ADR
  that names the entry is right (ADR-0224 only handed the SQLite part to it), and the quotes
  are accurate. Its minor findings, fixed: the ADR and the notes say that each figure is one
  run, the ADR that the start itself made `unos.db-shm` again, the notes why no re-check after
  a reboot applies (not a host-level change), and a long line of the device-checks skill is
  wrapped. `make check` passed (5978 backend tests, 121 skipped, 1 xfailed; svelte-check
  without errors, the build).

### 2026-11-09: the deploy of main 12483dd and the SD writes of the write-ahead log

- At the owner's word ("do it", to the deploy of `architecture.sqlite-write-cost` that waited
  for their yes) deployed main 12483dd: the database's write-ahead log (ADR-0306) and the start
  order of ADR-0307. `make check` passed on that tree (5978 backend tests, 121 skipped, 1
  xfailed; svelte-check without errors, the build). `deploy.sh status`: 6 runtime files
  differed (the 4 of the supervisor that ADR-0306 changed, `deploy/update.sh` and a comment of
  `deploy/docker-compose.yml`); the sync wrote 27 files and deleted the ADR's old name.
- build-supervisor started from the pinned base on the device and took every step from the
  cache but `COPY src/`: deploy-supervisor:latest `a32d5759...`. up recreated the supervisor and
  kept the web UI, both healthy, post-up check OK. In the data volume `unos.db-wal` (0 bytes)
  and `unos.db-shm` (32 KiB) appeared beside `unos.db` at the start.
- Measured with `scripts/dev/sd.sh measure`, each sign-in after `scripts/dev/api.py
  --forget-token`: a sign-in right after the start, which starts the log, 0.145 MiB; a sign-in
  in the middle of the log 0.082 MiB, against 0.156 to 0.168 with the rollback journal; a call
  with a cached token 0.020 MiB, as before; 30 seconds idle 0 MiB before and after. The two
  sign-ins grew `unos.db-wal` to 24,752 bytes, 6 frames of 3 pages each, as ADR-0306 counted.
  Each measurement syncs the file system before and after, so it counts a request's writes at
  once; without the sync the kernel writes them out within about 35 seconds, together with those
  of other commits (ADR-0306).
- `docker restart unos-supervisor` up to healthy, about 8 seconds: 1.125 MiB in all. The stop's
  checkpoint rewrote `unos.db` and emptied `unos.db-wal`, and the start made `unos.db-shm`
  again; Docker's own writes of a restart are part of the number, so it does not isolate the
  0.05 MiB of ADR-0306's exception.
- `scripts/dev/scenario.sh all` after it, from 07:43 UTC: every step of the five areas passed
  (63), among them a plain and an encrypted backup of the database in the log; 4.606 MiB.
- `architecture.sqlite-write-cost` keeps `passes` false: its step 3 asks for a few KiB, and the
  owner's choice of ADR-0306 measures 0.082 MiB in the middle of the log. An ADR that rewords
  the step is the owner's call.

### 2026-11-09: the reboot of 07:17 UTC: the web UI waited for the API at boot

- At the owner's word ("permission granted"), each step measured with `sd.sh`: `check.sh` OK
  before (0.039 MiB); `docker image prune -f` deleted the 11 dangling images and reclaimed
  134.9 kB (5.371 MiB); the reboot from the API at 07:16:57 UTC (the boot of 07:17:13 UTC; ssh
  answered by 07:17:34); the RAM rootfs of `scripts/dev/linux-tests.sh` made again at 07:21:13
  (1.148 MiB); `check.sh` OK after it (0.023 MiB).
- The re-check of `deploy.health-checks-and-start-order` after the reboot (ADR-0018), with 78bb5b8
  on the device: dockerd started both containers at once again (07:17:05 by the clock before
  timesyncd set it at 07:17:28). The web UI's command logged one wait, `waiting for the
  supervisor's API: wget: can't connect to remote host (172.31.254.3): Connection refused`, and
  Caddy's first line came at 07:17:34.27 UTC, 1.5 s after the supervisor's `Application startup
  complete` (07:17:32.78). Both containers healthy with no restart, Caddy the web UI's PID 1, the
  health checks without credentials, `check.sh` OK: the entry passes (ADR-0307).
- The old boot wrote 36.0 MiB in its 8.3 hours; the new one 9.5 MiB by 07:21:37 UTC, the RAM
  rootfs's 1.148 among them; the re-check's reads 0 to 0.141 MiB.
- `scripts/dev/linux-tests.sh` on the tree of 195f7cb, 07:27 to 07:33 UTC (0.039 MiB): 5266
  passed, 324 skipped. Its 29 failures and 456 errors all come from the chroot of the supervisor
  image, which has no git (466), no make (18) and no pty device (1): the tests of the guard and
  of the repository's tooling, and two of `deploy/reset-admin.sh`. No other test failed.

### 2026-11-09: the web UI waits for the API also at boot (ADR-0307)

- The re-check of 2026-11-08 after the reboot left step 2 of
  `deploy.health-checks-and-start-order` open: the dev device has no `unos` unit (systemd finds
  none), and at boot dockerd started both containers by their restart policy at once, the web UI
  first. On a host of `install.sh` the unit's `docker compose down` at shutdown leaves dockerd
  nothing to start after a clean shutdown, but not after a power cut. The owner left the choice
  to the agent ("do it").
- The web UI's `command` in both compose files now waits until
  `http://supervisor:8080/api/v1/health` answers (busybox wget without a proxy and without a
  file, an error printed only when it changes) and then execs the image's CMD (ADR-0307).
  `test_webui_waits_for_the_api_whoever_starts_it` failed first (no `command`), then passed, and
  fails for a loop that prints each try or a single `$`. In the running web UI on the device
  (busybox 1.37, `caddy` left out) the loop waited on a closed port and on an unknown name,
  printing each error once, and passed at once on the API (0 MiB).
- Deployed at 01:18 UTC: sync 0.812 MiB, `up webui` 2.453 MiB (only the web UI recreated,
  healthy after 6 s, post-up check OK). Its PID 1 is `caddy run --config /etc/caddy/Caddyfile`,
  and its log has no waiting line, as the API answered at the first try; `check.sh` OK.
  `make check` passed before the deploy (5966 tests).
- A fresh-context review found no blocker; its findings, all fixed: the CHANGELOG spoke of every
  reboot; the silent loop hid a cause that stays (now its error is printed once); the test ran
  the command without compose's `$$` (now through `_compose_string`); the test stack's comment
  and other wording; the dev device's missing unit and the owner's decision were unrecorded; and
  the ADR lacked the option of Caddy answering while the supervisor starts.
- Open: the re-check after a reboot (ADR-0018): Caddy's first log line after the supervisor's
  startup, at boot.

### 2026-11-08: the testparm test of Samba's logging lines

- `test_samba_takes_the_logging_lines` of `supervisor/tests/test_smbconf_testparm.py`, which
  skips without testparm, failed against the device's testparm (Samba 4.22.6): it expected a
  `log level` line and `debug timestamp = no`. Probed through the shim: the dump of
  `testparm -s` shows no `log level` line, not even for a debug class that Samba lacks, and
  names `debug timestamp` `timestamp logs`; only a misspelt parameter name draws a warning. So
  of `log level` testparm checks only the parameter's name, never its classes or levels.
- With the owner's yes ("yourself", in translation, asked for that yes) the test now asserts
  `timestamp logs = no` beside the log file, its size limit and the syslog level; that Samba
  knows the name `log level` is what `testparm()` asserts for every line. All 11 tests pass
  against the device's testparm (0 MiB, measured with `sd.sh`); with `debug timestamp = yes` in
  the renderer the logging test fails. The level of auth_audit rests on `test_smbconf.py`.
- At work after the reboot, from the journal of the smb check's run at 23:03 UTC: the account's
  two wrong passwords each added one notice of smbd.service with `Auth:`,
  `NT_STATUS_WRONG_PASSWORD`, the account and `remote host [ipv4:127.0.0.1:`, and its successful
  sign-ins none, so auth_audit logs at level 2, not 3; no smbd message had a header line, and
  `GET /logs/entries?source=samba&search=<account>` listed both entries. The notes of
  `shares.smb-auth-audit-logging` record it as the entry's re-check after a reboot.
- A fresh-context review found the test right and as strong as testparm allows, and five
  problems of wording and record: an overclaim of what the device check had seen, the owner's
  yes not recorded, words wider than the probes, stale notes and missing backticks; all fixed.

### 2026-11-08: the re-check of the host-level entries after a reboot (ADR-0018)

- The owner rebooted the device at about 22:57 UTC; it answered again at 23:00 (the boot of
  22:59:48 UTC). Read before the reboot and again after it: the API's pools, shares, Samba
  status, NFS exports, users, installed apps, RAID monitor, `health/full` and Prometheus metrics;
  the sha256 of `/etc/fstab`, `smb.conf`, the export file and the IPv6 filter's rules; the modes
  of the import backup and of the share DATA's folder; 8 services, the pool's mount and the
  containers; the HTTPS headers, the redirect and the answers without a token. After the reboot
  all of it was the same but for times, memory and load, and `check.sh` was OK once the web UI
  turned healthy, a minute after the boot. Each read wrote 0 to 0.031 MiB.
- `scripts/dev/scenario.sh all`, 23:02 to 23:05 UTC: every step of the five areas passed again,
  with the NT_STATUS answers of the runs before; files 0.441 MiB, volumes 0.734, smart 0.105,
  backups 0.449 and smb 3.664, 5.393 MiB in all. By hand: Delete and Delete for good of a folder
  with a bind mount below it answered 409 and deleted nothing (the mount and both folders were
  removed afterwards); the boot's restart of the supervisor changed no file (smb.conf
  byte-identical, fstab, the export file and the import backup untouched, no apply in its log).
- 12 entries passed, each with its re-check in its notes: `device.scenario-checks-in-repo`,
  `files.protects-volumes-and-mounts`, `shares.smb-accounts`, `shares.smb-share`,
  `shares.per-user-access`, `shares.guest-off-by-default`, `shares.password-follows-unos`,
  `security.https-local-ca`, `shares.smb-conf-import`, `apps.install-on-a-pool`,
  `apps.transmission-login` and `system.health-details-and-metrics`.
- Not passed: `storage.pool-health`, whose step 4 (a degraded RAID1 test pool) needs spare disks
  and was never checked on the device; `deploy.health-checks-and-start-order`: at boot dockerd's
  restart policy starts both containers at once, the web UI 34 ms before the supervisor, and the
  web UI's first health check failed before it turned healthy, so step 2 holds for
  `docker compose up` only (the fix: ADR-0307, 2026-11-09).
- Not passed either: `shares.smb-conf-and-status` and `shares.edit-and-delete`, first recorded
  as passed. The re-check did not check by hand the steps of theirs that the smb scenario check
  leaves out (the feature-pass skill's table): step 4 of the first (a share section that UNOS
  did not write, copied to `smb.conf.unos-replaced` and reported before an apply) and its
  step 5 (a problem shown as an alert of the status panel), and step 3 of the second (a share
  that is not served gets access only with a new folder). A fresh-context review of this record
  found that on 2026-11-09, and both went back to `passes: false` with notes saying what is
  missing.
- The boot wrote 9.7 MiB by 23:00:29 UTC. Docker records that boot's container starts as
  22:56:57, before the clock was set. The RAM rootfs of `scripts/dev/linux-tests.sh` is gone
  again (made again on 2026-11-09).

### 2026-11-08: the deploy of main 78769b4

- At the owner's request ("Yes, deploy" and "do it all yourself", in translation) deployed main
  78769b4, with #79 (`device.scenario-checks-in-repo`) and #80
  (`deploy.digest-pinned-base-images`), from the worktree of the scenario checks: `make check`
  passed on it (5964 backend tests, 121 Linux-only skipped, 1 xfailed; svelte-check without
  errors; the build), and `make smoke`. `scripts/dev/deploy.sh status`: of the runtime files only
  `supervisor/Dockerfile` and `webui/Dockerfile` differed, besides 28 docs, tests and tools.
- Read on the device before the builds, as build-supervisor does: python:3.11-slim
  `sha256:65bd3d9f...` is no image, and the build cache holds layers pulled from it;
  caddy:2-alpine `sha256:f2b257f2...` is an image (0.129 MiB, with `docker buildx du`).
- SD writes: backup 0 MiB; sync 1.527 MiB (30 files, 1043.5 KiB); build-supervisor 6.094 MiB:
  `base python:3.11-slim@sha256:65bd3d9f...: on the device`, then `COPY requirements.txt`,
  `pip install` and `COPY src/` CACHED, nothing pulled, deploy-supervisor:latest `97728ea0...`;
  build-webui 18.539 MiB (18.555 MiB that morning): the final stage from the pinned Caddy on the
  device with `--pull=false`, nothing downloaded, deploy-webui:latest `d77b0aa7...`; up
  5.676 MiB: both containers recreated, healthy after 7 s, post-up check OK (the pins of
  `supervisor/requirements.txt` installed, Caddy v2.10.2, the content security policy of
  `/srv/index.html`); 31.836 MiB in all.
- After it: `scripts/dev/check.sh` OK (no ERROR line in the supervisor's log, the IPv6 filter
  loaded); `GET /system/stats` answered 200 (0.027 MiB); `scripts/dev/scenario.sh all` passed
  every step of the five areas again, 22:32 to 22:35 UTC, with the NT_STATUS answers of the run
  at 17:15 UTC: files 0.426 MiB, volumes 0.641, smart 0.125, backups 0.430 and smb 3.637,
  5.259 MiB in all. The pool holds no `unoscheck` name and its trash is empty.
- `tests/test_smbconf_testparm.py` against the device's testparm: 10 passed, and
  `test_samba_takes_the_logging_lines` failed (0 MiB). It expects `log level = ...auth_audit:2`
  and `debug timestamp = no` in testparm's output, and Samba 4.22.6's testparm prints no
  `log level` line and the second as `timestamp logs = No`. The rendered lines are those of
  a641c0e, this deploy changed no Samba code, and at the device check of
  `shares.smb-auth-audit-logging` the journal held a failed sign-in that auth_audit logged: the
  test's expectations are wrong, a fix of its own.
- `scripts/dev/linux-tests.sh`: the RAM rootfs is gone since the morning's reboots, and making it
  again creates a container, an owner action (made again on 2026-11-09).
- `deploy.digest-pinned-base-images` keeps `passes` false: its supervisor build reused the
  cached base, and step 3 asks for that once the tag's arm64 image has moved upstream (that
  morning only riscv64 had moved), step 2 for Dependabot's first digest pull request.

### 2026-11-08: the database uses SQLite's write-ahead log (`architecture.sqlite-write-cost`)

- The cause of a sign-in's 0.156 to 0.168 MiB on the SD card: `unos.db` kept SQLite's defaults,
  the rollback journal with synchronous FULL. Counted with a VFS that counts SQLite's own file
  operations, one login-history row's commit created, synced twice and deleted
  `unos.db-journal`, synced its folder, and wrote and synced 4 pages of `unos.db`; every sync
  makes ext4 commit its own journal. With the write-ahead log and synchronous NORMAL the same
  commit, in the middle of the log, appends 3 pages (12,360 bytes) to `unos.db-wal`, changes 3
  pages of `unos.db-shm` and syncs nothing.
- The owner chose "WAL + NORMAL" out of three options, with its costs (ADR-0306, superseding
  ADR-0078): a power cut can roll back the commits of its last seconds, security changes among
  them; the first connection after every start makes `unos.db-shm` again, about 0.05 MiB, which
  ADR-0214 now names as its one accepted exception ("Yes, an exception"). Synchronous FULL for
  security changes only was offered and not chosen.
- Backups stay one file with the rollback journal (a copy of a database in the log came out
  marked for the log, and the restore refused it with 400); `update.sh` keeps `unos.db-wal`
  beside its copy of a supervisor that was not running; a restore refuses a backup with pages of
  another size before it changes anything (it failed with 500 after the copy kept before a
  restore); at the stop a checkpoint copies the log into `unos.db` and keeps `unos.db-wal` and
  `unos.db-shm`; a switch to the log that SQLite refuses leaves the connection in the rollback
  journal with FULL, which reads as before (ADR-0251); `docs/RECOVERY.md` copies the database's
  files as root and reads the copy, and `docs/INSTALL.md` says to delete `unos.db-wal` and
  `unos.db-shm` before a `unos.db` is put back by hand.
- Tests first: 12 new tests. Eight failed on the code before (the engine in `delete` and 2, pages
  0 to 3 of `unos.db` written by a sign-in, no log, both backup copies marked for the log, the
  restore's 400 and 500, the runbook's command on the mount), the backup of a stopped supervisor
  failed before its fix, and the others caught their named mutations (no checkpoint at the stop,
  or closing the pool there; no warning; a refused switch that raises, or sets NORMAL).
- Reviewed in a fresh context (ADR-0017): no blocker, 2 major and 8 minor findings and 3 nits,
  all fixed but one recorded. Fixed: a start on a full `/data` after a clean stop could not read
  the database, as closing the pool deleted `unos.db-shm` (now the stop's checkpoint keeps it);
  the runbook's `unos.db*` was expanded by the user's shell, which cannot enter Docker's folders
  (now root's shell does); "syncs nothing" (the commit that starts the log again syncs it once);
  the power-cut window, up to about 155 seconds while the log grows, not 120; the log's size
  after a restore; NORMAL on the rollback journal after a refused switch; `update.sh`'s copy of a
  stopped supervisor; a test docstring's reason, and the rule for a `unos.db` put back by hand;
  ADR-0214's new line, moved from its Decision to its Consequences (the owner asked that ADR-0214
  name the exception; its decision text is unchanged); the restore test's check of the file's
  header; `make e2e-local`. Recorded: the in-app updater copies `unos.db` with `shutil.copy2`,
  wrong in the log; it starts nothing today (`system.in-app-updater`).
- `make check` passed (5874 backend tests, 121 skipped, 1 xfailed; svelte-check without errors,
  the build), and `make e2e-local` alone (669 passed, 16 skipped): the stand-in's real supervisor
  ran its database in the log, its restores kept copies with the rollback journal, and its stop
  left an empty `unos.db-wal` and `unos.db-shm` beside `unos.db`. (A run beside `make check`
  failed from its 386th test on: that build replaced `webui/build` while the stand-in served it.)
- Committed as da7bb46, which names the decision ADR-0304. main took ADR-0304 for the scenario
  checks (#79) and ADR-0305 for the base images (#80) first, so the merge of main renumbered this
  branch's ADR to ADR-0306 (the adr skill). After the merge `make check` passed (5976 backend
  tests, 121 skipped, 1 xfailed), and `make e2e-local` alone (669 passed, 16 skipped).
- Not deployed. After the owner's deploy of the supervisor (no Dockerfile or requirement
  changed), twice: `scripts/dev/api.py --forget-token`, then
  `scripts/dev/sd.sh measure sign-in -- scripts/dev/api.py GET /auth/me` (the second sign-in is
  in the middle of the log), against the 0.156 to 0.168 MiB of before; and the writes of a
  supervisor start against the exception's 0.05 MiB.
- Merged into main after the deploy record of main 78769b4 and the testparm test, each by a
  merge commit pushed over SSH without a pull request: no client on the workstation was signed
  in to GitHub's API, and the owner said "YOU CAN DO IT BY YOURSELF PERMISSION GRANTED". The
  merge of main joined only PROGRESS.md by hand; `make check` passed on the tree of all three
  (5976 backend tests, 121 skipped, 1 xfailed; svelte-check without errors, the build).

### 2026-11-08: the base images pinned by tag and digest

- `deploy.digest-pinned-base-images`, on its branch (ADR-0305): every `FROM` line names
  `name:tag@sha256:...`. The pins are what the dev device holds: python:3.11-slim
  `sha256:65bd3d9f...` in BuildKit's build cache and caddy:2-alpine `sha256:f2b257f2...`;
  node:22-alpine and the Playwright image take the registry's digests of the day. Read on the
  device in its read-only namespace: the first layers of deploy-supervisor:latest and
  deploy-webui:latest are those bases'; each read wrote 0 to 0.023 MiB. The registry's
  python:3.11-slim had moved to `sha256:07d48240...` that morning, but only for riscv64: its
  linux/arm64 image is still the cached one, which BuildKit would have reused.
- The tag stays in the `FROM` line instead of a comment, as the entry first said: dependabot-core
  reads the tag only there, and for a digest without a tag proposes the digest of `latest`. Its
  cooldown counts from the tag's last push, and its experiment
  `docker_digest_only_update_suppression` can stop digest-only pull requests, so the monthly pass
  compares the pins as well (`docs/maintenance.md`, item 11).
- `deploy.sh build-supervisor` refuses a base without a whole digest and says before the build
  whether a layer of the build cache comes from the pinned digest; run by hand on the device,
  read-only, that check found `65bd3d9f...` and not `07d48240...` (0.016 MiB).
- Tests: `TestBaseImages`, the digest in the three tests that read `FROM` lines, and
  build-supervisor's base check against a docker stub; each failed before the change. `make
  check` and `make e2e-local` passed. A fresh-context review found the false claim that the
  07d48240 move would have cost the device a rebuild, a note of build-supervisor that said "pulls
  it" where BuildKit reuses an unchanged arm64 image, Dependabot's cooldown, a digest without
  hex that passed the check, and a test blind to the order of the refusal: all fixed. Kept by
  design: the `FROM` check of the test treats a line that starts with `from` as an instruction,
  also inside a heredoc, and build-supervisor reads the second word of a `FROM` line.
- Committed as dbb8df7, which names the decision ADR-0304. main took ADR-0304 for the scenario
  checks first (#79), so the merge of main renumbered this branch's ADR to ADR-0305 (the adr
  skill).
- Next, the owner's: the pull request. Step 3 of the entry needs a deploy after python:3.11-slim
  names an arm64 image other than `sha256:31afb5c0...`: build-supervisor then says "base
  python:3.11-slim@sha256:65bd3d9f...: on the device" and shows every step CACHED, with the SD
  writes in single MiB. Step 2 waits for Dependabot's first digest pull request. The pinned Caddy
  2.10.2 is older than the registry's caddy:2-alpine (`sha256:78bd3502...`): moving it needs that
  image pulled onto the device first (an owner action) before build-webui.

### 2026-11-08: the scenario checks of the dev device, in the repository

- Built `device.scenario-checks-in-repo` (ADR-0304) in its worktree:
  `scripts/dev/scenario.sh [--pool NAME] files|volumes|smart|backups|smb|all` holds the device
  lock, runs `scripts/dev/scenario.py` once per area and prints `SD writes scenario <area>`.
  Each check reads the device's state, makes a temporary user, share, volume and folders named
  `unoscheck<6 hex digits>` and two backups through the API, prints PASS or FAIL with each
  step's SD MiB, removes what it made (also after a FAIL, a lost answer or a signal) and compares
  the device with the state it read. The smb check runs the slice-2 flows of ADR-0185 with
  smbclient on the device, one session held open while the API lowers and removes the access and
  changes the password. `scripts/dev/api.py`'s relay now uploads files. The feature-pass skill's
  table names the check of each host-level entry, and what each scenario check leaves out.
- Tests: `supervisor/tests/test_dev_scenarios.py` (81, in `make test-fast`) runs every area
  against a stand-in of the device in memory, with a 500 at each API call before and after the
  call changed something, and checks that every call is a route of the supervisor with a body its
  model accepts; `make check`: 5953 backend tests passed (121 Linux-only skipped, 1 xfailed),
  svelte-check without errors, the build passed.
- This worktree's `supervisor/.venv`, `.venv-lint` and `webui/node_modules` were copied from
  `../unos-shares.nfs-exports-pass` with their stamps; the venv holds the pins of before #25, as
  the main checkout's, so `setup.sh --check` reports it outdated (Open owner actions, 2).
  `make smoke` passed before the change.
- The first fresh-context review found 4 major and 6 minor problems and some nits, all fixed:
  writing to a closed terminal stopped the clean-up; the quota step read a field that the API's
  list of volumes does not have (now the quota group's limit is read with btrfs); backups are not
  named `unoscheck`, and their clean-up, like the user's and the share's, was registered after
  the call that made them (now before, and a backup whose answer was lost is named, never
  deleted); the skill's table missed `shares.nfs-exports`, `device.ipv6-inbound-filter` and
  `device.key-only-ssh` and hid what the checks leave out; the clean-up caught fewer errors than
  a step; the docs understated the SD writes; an unreadable log counted as clean; several steps
  took any failure, and the anonymous attempt was no null session and required signing on the
  client; the advice for leftovers was incomplete; digests in the output, an interrupted check
  without its SD line, untested helpers, and `scenario.py` running without the lock.
- A second fresh-context review of the fixes found no major problem and 6 minor ones and 4 nits,
  all fixed: a HUP or TERM to the process group ended the session that holds the device lock while
  a check still cleaned up (`dev_lock` of `scripts/dev/env.sh` now starts it with both ignored and
  ends it with SIGKILL at the release, for every script that takes the lock); a Ctrl-C during the
  SD measurement let the next check start; a lost output let the steps go on unseen and turned
  the exit status into 120; with a guest share the null session's refusal was expected; the
  "partition" refused was no partition on the device; any 409 naming a quota passed as quotas
  being off; a signal during the clean-up was dropped instead of waiting; `client ipc signing`
  was left to its default; and the leftover advice, the ADR's wording and the lock's check of
  its holder.
- Left out by design, in the skill's table: a restore, a supervisor restart, a pool mounted
  read-only, a bind mount below a folder, guest shares, Empty trash, scrubs, the Scheduler's
  tasks, and what survives a reboot (each check removes what it makes): by hand.
- Committed as 2c15597 and pushed to its branch at the owner's word; the pull request is the
  owner's. With the owner's go for the rest of the feature ("bypass all permissions"), the first
  run of `scripts/dev/scenario.sh all` on the device (the pool `data`, at about 17:15 UTC)
  passed every step, and each check left the device as it found it: files 16 steps, 0.418 MiB on
  the SD card; volumes 7, 0.938 MiB; smart 5, 0.098 MiB; backups 8, 0.512 MiB; smb 27,
  3.980 MiB, of which 0.957 MiB made the account and 0.785 MiB deleted it; 5.946 MiB in all.
  Samba answered as ADR-0103 and ADR-0104 expect: NT_STATUS_NETWORK_NAME_DELETED for the
  session's next write once its access was lowered and for its tree connect once the access was
  removed, NT_STATUS_ACCESS_DENIED for a connect without access and for the null session,
  NT_STATUS_CONNECTION_DISCONNECTED for the open session at the password change, and
  NT_STATUS_LOGON_FAILURE for the replaced and for a wrong password; the replaced one left
  passdb.tdb as it was (ADR-0278). Quotas are off on `data`, so the volumes check saw the
  refusal; sda has no partition, so the smart check refused the system disk and an absent name
  only, and its short self-test of sda completed without error. `scripts/dev/check.sh` before
  and after: OK, no ERROR line in the supervisor's log. No step failed: the scripts needed no fix.
  Open: the same run after the owner's reboot (ADR-0018), then `passes`.

### 2026-11-08: the NFS server on the dev device, and `shares.nfs-exports` on it

- At the owner's request ("Enable NFS") nfs-server, rpcbind.socket and rpcbind are enabled and
  run on the device (ADR-0303), 0.348 MiB. Over IPv6, 111 and 2049 answer the workstation on the
  LAN and are closed to the network outside (the namespace probe of the IPv6 filter); over IPv4
  the workstation's showmount answers.
- `shares.nfs-exports` passes: through the API, a read-write export for the LAN's /24 network went into
  UNOS's file and exportfs; a line written by hand into /etc/exports was listed as not managed
  and kept its bytes; a client (the device itself, through its LAN address: an NFS mount on the
  workstation needs root) wrote with root squashed to nobody, and could not write once the export
  was read-only; after a reboot the export was back with the pool mounted; Delete removed it.
  An add or a delete writes 0.30 to 0.32 MiB, a client mount 0.21 to 0.24 MiB. The probe folders
  and the hand line were removed afterwards.

### 2026-11-08: the web UI on a phone, on the dev device

- Merged #76 (`webui.mobile-layout`, ADR-0302): below 768 px a menu button in the top bar opens
  the navigation as a drawer, and every page, tab and dialog fits a 375 px screen without
  scrolling sideways; only a table scrolls, inside its `.table-frame`.
  `webui/tests/mobile-layout.spec.ts` checks it in English and Russian at 375 x 812, sideways at
  667 x 375, and from 768 px up; the whole E2E suite passed on the stand-in (631 passed, 16
  skipped). A fresh-context review found six problems (the New Folder row, a long folder cut
  off, Back to a hash leaving the drawer open, a tap beside the drawer on iOS, dialogs that did
  not scroll, notes that said more than the spec checks); all are fixed, with three more
  overflows found on the way. Not checked: a phone's own browser.
- Deployed the web UI only (no supervisor file changed): sync 2.105 MiB, build-webui
  18.555 MiB, up 2.969 MiB; check.sh OK, the IPv6 filter loaded.

### 2026-11-08: the inbound IPv6 filter on the dev device

- At the owner's request ("Yes, turn it on") the device admits inbound IPv6 to its services only
  from the LAN (ADR-0301, superseding ADR-0227): `scripts/dev/ipv6-filter.sh install` put the
  table `ip6 unos_ipv6_inbound` (`/etc/unos-dev/ipv6-inbound.nft`) and
  `unos-ipv6-inbound.service` on the device, with the LAN's global prefix read there, so it stays
  out of the repository. The first install wrote 0.164 MiB, the reviewed one 0.133 MiB and a
  rerun 0 MiB; deleting the first install's copy under `/etc/unos` 0.098 MiB.
- Before: from a network outside the LAN (a network namespace on the device with the source
  2001:db8:6::2, routed to the device's global address) every service port answered. After, and
  again after two reboots from the API: 22, 80, 443, 445, 5355 and 9091 closed, 51413 open, ping
  answers. From the workstation 22, 80, 443, 445, 9091 and 51413 answer over both global and
  both unique-local addresses and the link-local one, and 22, 443 and 445 over IPv4; Bonjour,
  the router over link-local and outbound IPv6 work. The unit is active before systemd-networkd,
  no unit failed, and check.sh, which now reports the filter, is OK. The probes wrote 0 to
  0.023 MiB each.
- Reviewed twice in a fresh context, the second time by a workflow of four lenses (netfilter,
  systemd, shell, the repository's rules) with a skeptic per finding: 16 of 22 findings held and
  are fixed, among them check.sh's system-disk line, install's unchecked writes and a SIGPIPE
  race in its refusal, `remove --help` removing the filter, remove's leftovers, multipath
  routes, the file's place under `/etc/unos` (which `deploy/uninstall.sh` deletes) and the
  docs' ICMPv6 and NFS claims. Kept by design: every on-link global route counts as LAN (a VPN or
  Docker network served by the device).
- `device.ipv6-inbound-filter` passes. Not probed: the router's own inbound IPv6 filtering from
  the internet. The filter decides by source address, so a datagram from outside that forges a
  unique-local or LAN source is stopped only by the router's ingress filtering (the UDP services;
  a forged source cannot complete a TCP handshake).

### 2026-11-08: NFS, the command timeouts and the Russian web UI, on the dev device

- Merged: NFS exports on the host (#65), the command timeouts (#62), and the web UI's translation
  into Russian in nine branches (#59, #63, #64, #66 to #73): 1782 keys in English and Russian, and
  no text outside the catalogs. Deployed main ebb1856: the supervisor 12.4 MiB, the web UI 18.6
  MiB, up 5.5 MiB; 41.2 MiB in all.
- NFS on the device (nfs-kernel-server installed, 27 MiB): an export written to UNOS's own file,
  listed by exportfs and by the workstation's showmount, and deleted again; then nfs-server and
  rpcbind stopped and disabled, as inbound IPv6 is not filtered.

### 2026-11-08: the third feature batch and unmounting, on the dev device

- Deployed main 533668a (#53 to #60): sync, the supervisor 13.3 MiB, the web UI 17.5 MiB, up
  5.7 MiB; 41.4 MiB in all. Network discovery set up with install.sh's own steps: avahi-daemon and
  wsdd2, 16 MiB.
- Passed on the device: unmounting the pool data (refused while transmission ran; with it stopped,
  the supervisor unmounted a service's copy of the mount, and the host was clean), the share taken
  out of smb.conf and served again, an app refused to start on the unmounted pool, mounting with
  the marker and health back, a New Folder in a share at 2770 with the group unos-smb, Samba's log
  file in /run/samba and a failed sign-in found in System > Logs, and Bonjour listing the NAS on
  the workstation. A reboot from the API brought it all back; check.sh no longer counts the
  stopped nmbd as a problem, since NetBIOS is off (ADR-0275).

### 2026-11-08: the second feature batch, on the dev device

- Nine groups built in parallel as in the first batch; merged as #43 to #51 with their ADRs
  renumbered (ADR-0248 to ADR-0268). Deployed main 1fdf802: sync 4.0 MiB, the supervisor 12.6
  MiB, the web UI 17.4 MiB, up 5.5 MiB.
- Passed on the device: the trash on the pool and in a share (with the veto line and testparm),
  the host's logs from six sources newest first, a custom task's output and exit status,
  Containers' stop and start and the Images list, a scrub to the end and a cancelled one, and
  the scheduler following the host's time zone (set to Europe/Moscow and back to UTC; that change
  wrote 9.7 MiB).
- Found: unmounting a pool is refused on the device, because systemd services' own mount
  namespaces keep copies of the pool's mount that the host's umount does not reach. UNOS mounts
  the pool again, so nothing is lost; the fix is on its way for `storage.mount-and-unmount`.

### 2026-11-07: the first feature batch on the dev device

- Deployed main cce0def with `scripts/dev/deploy.sh all`: sync 3.9 MiB, the supervisor build
  333.7 MiB (the pip layer of #25), the web UI 16.6 MiB, up 5.4 MiB; 359.7 MiB in all. Then
  `deploy.sh` passed the tree's version to the build (5.4 MiB), so System > Updates names it.
- Checked through the API, each check cleaning up after itself: volumes and snapshots on the
  pool data, a snapshot task with keep count 3, the network revert on a VLAN added for the check,
  Wake-on-LAN, a cancelled reboot, and a reboot from the API that served as the reboot re-check of
  ADR-0018 (back after 114 s: pool, Samba, share, containers; the boot wrote 9.8 MiB). The
  Linux-only backend tests of files and uploads passed in the device's RAM.

### 2026-11-07: the first feature batch

- The owner asked to work on features. A read-only triage of the 139 unfinished product entries
  of `feature-list.json` against the code found 73 missing, 47 partial and 19 implemented but
  not yet checked. Eight groups of the most valuable ones that this machine can test were built
  in parallel, one worktree each: tests first, `make check` and the E2E specs on the stand-in,
  a fresh-context review of each branch and the fixes of every finding.
- Merged as #32 to #39; the branches' ADRs were renumbered at the merge (ADR-0232 to
  ADR-0246). Passing now: `storage.smart-replace-soon`, `webui.audit-log-page`, `security.audit-log`, `auth.recovery-codes`, `backup.encrypted-scheduled-backups`, `system.scheduler-fixes`. The others need the device check after the
  next deploy. `make check` and every E2E spec (415 passed, 16 skipped where the stand-in lacks
  the host) passed on main before the last merge.

### 2026-11-07: pull requests merged, CI off, Dependabot's rules

- The owner asked to merge every pull request and to turn the CI checks off. Merged through the
  API: #28, #27, #23 and #25. CI's backend tests had passed with #25's pip versions except for
  the one test below; psutil, croniter, pyotp and slowapi are used only through calls that the
  new versions keep.
- Closed unmerged, with the reason on each (ADR-0231): #26, a group of major versions of the web
  UI's toolchain on which `npm ci` failed (now `webui.svelte-5` and
  `webui.toolchain-major-versions`), and #24, the Playwright image without its npm package, let
  through by an ignore rule that named the image with its registry.
- Every CI run since the conversion had failed on
  `test_a_folder_removed_before_the_file_arrives_is_refused_before_any_of_it_either_way[unnamed]`:
  ext4 refuses an unnamed file in a removed folder with EPERM, which read as 403. Fixed for
  `files.upload` in #29, with a test that fakes ext4's answer: it failed on the
  device's Linux before the fix and passes after it, with 0 MiB written to the SD card.
- The CI workflow was disabled on GitHub (ADR-0230); its file stays, and the documents that said
  CI checks every pull request now say who runs `make check`.
- Fresh-context reviews: #29's found no bug; the order of its checks and three wordings were
  fixed, and a deleted btrfs subvolume keeps a link, so an upload into one is refused only at the
  link (`_removed`'s docstring). This change's review: the stale CI statements, the audit's reach
  and the test's registry check were fixed. ADR-0230 names ADR-0216 and ADR-0229 instead of
  superseding them: the workflow is off, not replaced, and both hold again once it is on.

### 2026-11-07: append-only audit log, device security, flash facts

- The owner merged pull request #22 and handed over the open owner actions.
- The audit log is append-only JSON lines with rotation (ADR-0224). 14 tests; seven mutations of
  the code (rewriting in place, the shift order, an early rotation, a reader without the lock,
  clearing that merges, reads on the event loop, no newline repair) each fail them. A
  fresh-context review found data loss in a failed clearing and a test that could not see a
  rewrite; both were fixed. Deployed and measured on the device (Dev device above).
- The dev device: SSH by key only, root's and the UNOS administrator's passwords rotated
  (ADR-0226); the rollback images and files of slice 2 deleted (0.57 MiB); the device's flash
  checked (ADR-0225); IPv6 exposure reviewed (ADR-0227); Docker's data root stays (ADR-0228);
  the base image's digest checked before the build (`deploy.digest-pinned-base-images`).
- The workspace's local Claude settings lost their password and push-to-main rules; the 21
  branches merged into main were deleted on GitHub; the main checkout was set up offline, with
  the git hooks on.
- The ledger gained the audit plan's missing entries and two from today's measurements
  (`architecture.sqlite-write-cost`, `device.ipv6-inbound-filter`).

### 2026-11-07: slice 2 on the device, device cleanup, transmission login, ADRs and the agentic conversion

- Slice 2 deployed to the device and verified there: the first start 12/12; a restart of the
  supervisor changed no file; the SMB flows with a temporary account and share 30/30 (signed
  sessions, read and write, a downgrade and a revocation during open sessions, a password change,
  a wrong password, anonymous sign-in refused, a new folder below the 0777 pool root refused); the
  final comparison 3/3. The device's testparm (Samba 4.22.6) accepted the rendered smb.conf.
- The device keeps no legacy state (ADR-0220): pool root 755, DATA moved to its own folder with
  the two guest-era files, transmission's data moved from the SD card to the pool, old data and
  images deleted with the owner's permission.
- transmission requires a web login (ADR-0219): reinstalled with a generated login kept in
  `dev.env`; its RPC answers 401 without it.
- Every decision is recorded as an ADR in `docs/adr/` (ADR-0001), and the repository follows the
  agentic patterns: the AGENTS.md files, GLOSSARY.md, CONTRIBUTING.md, `feature-list.json`, this
  journal, the skills in `.agents/skills/`, the guard hook, `make check`, `scripts/dev/` and
  `scripts/standin/`. docs/IMPROVEMENTS.md moved into `feature-list.json`; no backward
  compatibility (ADR-0207).
- The device tooling is `scripts/dev/` (ADR-0221 to ADR-0223). Its read-only checks that day
  wrote 0.953 MiB to the SD card in all, background included; its steps that change the device
  ran only against fixture trees. A read-only check found smbd unconfined by AppArmor
  (ADR-0162).
- The stand-in E2E runner is `scripts/standin/` (ADR-0215): the full run passed 354 tests,
  skipped 16 for what the stand-in lacks and failed none, in 6.8 minutes; with the two tests
  that the review asked for, 356 passed (the final run of the committed tree: 356 passed, 16
  skipped, 0 failed, 6.9 minutes). `make check` of that tree: 4320 backend tests passed, 118
  Linux-only skipped, 1 xfailed; svelte-check without errors; the build passed.
- With the owner's go, slice 2, the transmission fix and the conversion were committed as three
  commits on top of slice 1 and pushed; the slice-2 rollback images and files on the device were
  deleted (0.574 MiB written).
- After reviews by independent agents (ADR-0017) the ledger has 194 entries, 15 of them
  passing. `backup.restore` went back to false: a restore is a host-level change that has not
  run on the device. So did `security.request-limits` and `auth.login-rate-limit`: their tests
  assert step 2 only in a weaker form, and their notes say which test is missing. The steps
  that no test asserted got E2E tests: the sign-out of `auth.sign-in-and-out` and the download
  with an expired session of `files.browse-and-download`. `supervisor/tests/test_feature_list.py`
  lets an entry be dropped or reworded only with an ADR added since the branch's base that
  names it, and tests that rule on fixture ledgers in every run.

### 2026-11-06: Phase 1 slice 1, broken user flows and no needless system-disk writes

- Commit 9ac7b40, pushed: the file manager's download, delete, copy and move with keyboard access;
  streaming uploads; volumes; scrubs off the event loop; SMART on whole host disks; backup restore
  and encrypted uploads; temporary files in RAM; request limits; CI with ruff, pip-audit and the
  web UI checks.
- Deployed to the device: smoke 18/18 and the slice checks passed (files, volumes, SMART, backups,
  scheduled backups, request limits). The deploy wrote 38 MiB to the SD card.

### 2026-11-05: audit and Phase 0, security and robustness hardening

- An audit of the 1.0.0 code, then Phase 0, merged as pull request #21 (afd9c8e): HTTPS from a
  local CA, a JWT secret per installation, first-run setup instead of default credentials,
  administrator-only routers, WebSocket authentication with the first message, pools mounted by
  UUID, host commands through `src/host.py`.
- Deployed to the device: smoke 18/18, unmount and mount of the pool, and a reboot (the pool was
  mounted before Docker started). The owner delegated security decisions to the agent (ADR-0013).

### 2026-01-23 to 2026-02-09: initial build and release 1.0.0

- Built in cloud sessions merged as pull requests #1 to #20; 1.0.0 released on 2026-02-05 with
  the roadmap docs/IMPROVEMENTS.md (ADR-0008, superseded by ADR-0014); RAID5 and RAID6 replaced by
  RAID1C3 and RAID1C4 (ADR-0011).

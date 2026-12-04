---
status: accepted
date: 2026-12-02
area: storage
decided-by: owner
---

# ADR-0514: On a SpacemiT K1 a reboot is a power cycle that the PMIC's clock ends, so that a hung NVMe drive comes back

## Context

The owner's BPI-F3 (Armbian kernel 6.18.45-current-spacemit, systemd 257) keeps its pool `data`,
and with it Docker's data (ADR-0486), on a Kingston A1000 (SA1000M8240G, Phison E8) on PCIe Gen2
x2. In about 27 warm reboots from 2026-11-19 to 2026-12-02 the drive failed twice at the boot that
followed: "I/O tag N QID 0 timeout, disable controller", then "probe with driver nvme failed with
error -4", so the pool was not mounted and Docker, which requires its mount, started no container.
On 2026-11-24 the next warm reboot brought the drive back; on 2026-12-02 a PCI remove and rescan
did not ("Identify Controller failed"), and a cold power cycle did. The K1's PCIe driver can
neither switch the slot's power nor drive its reset ("has no power on gpio": the device tree gives
the slot neither GPIO), so a reboot leaves the drive powered, and the udev rule of ADR-0370 acts
only after a probe succeeded. ADR-0370's Patriot P300 did not come back even after 30 seconds
without power, but it also hung under load and was replaced; the A1000 never hung while it ran.
The board's PMIC clock (`rtc0`, named `spacemit-pmic-rtc spacemit-rtc@spm8821`, in UTC) powers it
on at an alarm: after `rtcwake -u -m no -s 180 && systemctl poweroff` on 2026-12-02 the board came
back by itself, and the drive's SMART Power Cycles went from 1,560 to 1,561 while its Unsafe
Shutdowns stayed at 108. The owner chose the margin, the hosts and the uninstall below.

## Decision

- `configure_spacemit_k1` of `deploy/install.sh` also writes the hook
  `/usr/lib/systemd/system-shutdown/unos-k1-power-cycle.shutdown` (mode 755): systemd-shutdown
  runs the programs of that folder, and only of it, with the action as their argument, all at
  once as children of one process, after the services have stopped and the file systems are
  unmounted or read-only.
- On `reboot`, on a host whose device tree's compatible names the K1 (`spacemit,k1-x` or
  `spacemit,k1`, as `is_spacemit_k1` of `install.sh`), the hook takes the RTC whose `name` starts
  with `spacemit-pmic-rtc `; waits while another hook still runs, at most 30 seconds (the other
  children of its parent in `/proc/<parent>/task/<parent>/children`, a zombie counting as ended,
  since the parent reaps them one by one); runs `sync`; writes 0 and then the clock's
  `since_epoch` plus 120 to its `wakealarm`; and, when the writes succeeded and `wakealarm` reads
  back as that value, that is when the kernel took the alarm, runs `systemctl poweroff --force
  --force`: a sync and reboot(2) with `RB_POWER_OFF`, without the service manager.
- The reboot stays a warm reboot for every other action (`poweroff`, `halt`, `kexec`), on another
  board, without that clock, when `since_epoch` is not a number and when the kernel does not take
  the alarm: the board powers off only with an alarm set. When the power-off returns, the hook
  writes 0 to `wakealarm` and the reboot goes on. A `sync` that hangs on a disk keeps the hook
  from setting the alarm, and systemd-shutdown reboots without it after its 90 seconds for the
  hooks.
- 120 seconds of margin: from the alarm's write to the power-off the kernel shuts the devices down,
  in seconds as a rule; an NVMe drive that stops answering just then holds the shutdown for about
  65 seconds (the driver's admin timeout of 60 seconds for deleting the I/O queues, then
  `nvme_core.shutdown_timeout`, 5 seconds, since the A1000's RTD3E is 1.5 s). An alarm that passes
  before the power is off would leave the board off.
- Every K1 gets the hook, with or without an NVMe drive: the K1 resets no device of its PCIe slots
  at a reboot, a drive added later is covered, and so is a drive that hung so early that it no
  longer shows on the bus; a K1 without one pays the two minutes.
- `deploy/uninstall.sh` keeps the hook, as it keeps the udev rule and the pools, and its
  completion names it and the `rm` that removes it. `docs/INSTALL.md` says it in the BPI-F3's
  section and in the manual installation.

Tests: `supervisor/tests/test_deploy_scripts.py` (`TestInstallScript`: the hook on a K1 and none
elsewhere; `TestK1PowerCycleHook`: the hook against a sysfs and a `/proc` in a temporary folder,
under the `sh` that runs it, dash on Linux; `TestUninstallScript`: the completion names it).

## Consequences

- Every reboot of a K1 through systemd (System > Power, `systemctl reboot`, `shutdown -r`, the SD
  standby's own reboots) takes two minutes longer and is a cold boot of the drive, whose Power
  Cycles count each one; the SD standby's chooser counts the boot as any other (ADR-0489).
- Reboots that do not pass systemd-shutdown stay warm: a kernel panic's `panic=10`, the hardware
  watchdog (ADR-0471), `reboot --force --force` and SysRq. A drive that hangs after one of them
  stays hung until the next reboot through systemd or a power cut.
- The board stays off until its power is plugged in again if the PMIC does not power it on at the
  alarm, or if the device shutdown outlasts the margin. The read-back shows only that the kernel
  took the alarm and passed it to the clock's driver, not what the PMIC holds.
- A wake time of the power schedule (ADR-0407), which keeps its alarm in the same `rtc0`, is
  replaced at each K1 reboot, also when the reboot stays warm; the supervisor sets it again at its
  first pass after the start.
- Another kernel's driver names the PMIC's clock otherwise (the mainline one, for instance): there
  the reboot stays warm until a new ADR adds that name after a test.
- `update.sh` does not write the hook: a host installed before this change, or a changed hook,
  needs `configure_spacemit_k1` of `install.sh` again, as for the udev rule.
- The hook skips what systemd-shutdown would do after its hooks: its own sync (the hook and
  systemctl sync) and the switch back to an initramfs, which Debian's initramfs-tools does not set
  up. The file lies under `/usr/lib`, which no package owns.
- On the owner's BPI-F3 on 2026-12-02, with the hook written by `configure_spacemit_k1` (0.129 and
  0.082 MiB to the eMMC), three `systemctl reboot`s in a row each powered the board off and on by
  itself: the A1000's Power Cycles went from 1,561 to 1,562, 1,563 and 1,564 while its Unsafe
  Shutdowns stayed at 108, the drive answered its probe, the pool was mounted, Docker and UNOS ran
  and `scripts/dev/check.sh` passed. The kernel started 115 s after the request with the first
  hook (60 s of margin, before the zombies counted as ended) and 146 and 145 s after it with this
  one; SSH answered about 6 minutes after it. The test reboots powered the A1000 off while it
  worked, never while it hung: that a hung drive comes back rests on the cold power cycle of
  2026-12-02. A drive that still hangs is replaced (`docs/INSTALL.md`).

## Considered options

- Switch or reset the slot's power from Linux: the device tree has no GPIO for it, and a PCI
  remove and rescan did not help. The kernel's reboot is already the SBI's cold one
  (`/sys/kernel/reboot/mode` is `cold`).
- A drop-in of `systemd-reboot.service` that sets the alarm and powers off: the alarm would be
  set before systemd-shutdown stops the remaining processes and unmounts, which can take minutes,
  so the margin would have to cover them, and `systemctl reboot --force` does not start the
  service.
- The hook only on hosts that have an NVMe drive at install time or at the reboot: a drive added
  later, or one no longer on the bus, would stay hung.
- 60 seconds of margin: shorter reboots, but a drive that stops answering during the shutdown
  would leave the board off.

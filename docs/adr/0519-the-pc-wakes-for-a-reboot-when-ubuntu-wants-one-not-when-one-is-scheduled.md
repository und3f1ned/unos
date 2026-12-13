---
status: accepted
date: 2026-12-13
area: device
decided-by: agent
---

# ADR-0519: The PC wakes for a reboot when Ubuntu wants one, not when one is scheduled

## Context

By ADR-0513 the kitchen's PC reboots at 04:00 when an update needs it, and `tv/pc/k1-tv-reboot-wake`, a hook of systemd's system-sleep, set the RTC to wake the PC 2 minutes before a reboot that it read from `/run/systemd/shutdown/scheduled`. On 2026-12-13 the PC did not wake for such a reboot. systemd's logind (255, Ubuntu 24.04) drops a scheduled reboot when `systemctl suspend` asks it for a suspend, as the kiosk's sleep timer does, before the hooks run: the file was gone, no alarm was set and the reboot never came. unattended-upgrades had scheduled three reboots since 2026-12-04, and the PC's list of boots has none at 04:00.

## Decision

`tv/pc/k1-tv-reboot-wake` goes by `/run/reboot-required`, the file with which Ubuntu's packages ask for a reboot.

- Before a suspend it clears the RTC's alarm and, when the file is there, sets it to the next 03:58, or the one after that when the next is less than a minute away.
- After a wake, when the file is there, it schedules the reboot at 04:00 again (`shutdown -r 04:00`).

This replaces the hook's rule in ADR-0513 (Updates); the rest of that decision stands. `supervisor/tests/test_tv_kiosk.py` runs the hook with a stand-in of the clock, the RTC and `shutdown`.

## Consequences

- Checked on the PC on 2026-12-13, with `/run/reboot-required` made by hand: the alarm was set to 03:58 of the next day; with the hook's two times moved a few minutes ahead, the PC slept, woke by the RTC and rebooted on time.
- Not checked: a reboot that a real update asks for at 04:00.
- The hour is in two files, the hook and `tv/pc/52k1-tv-unattended-upgrades`; the test ties them.
- A reboot that someone schedules by hand for another reason is dropped by such a suspend, and the PC does not wake for it. Someone logged in keeps the PC awake (ADR-0513).
- A reboot cancelled with `shutdown -c` comes back after the next wake, as long as Ubuntu wants one.

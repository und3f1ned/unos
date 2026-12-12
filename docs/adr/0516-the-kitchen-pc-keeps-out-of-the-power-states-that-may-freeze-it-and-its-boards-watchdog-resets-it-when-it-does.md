---
status: accepted
date: 2026-12-12
area: device
decided-by: agent
---

# ADR-0516: The kitchen PC keeps out of the power states that may freeze it, and its board's watchdog resets it when it does

## Context

The kiosk's PC of ADR-0513 (a Beelink Mini S: Celeron N5095, Wi-Fi card RTL8821CE, Linux 7.0.0-44) froze whole three times: on 2026-12-11 and twice on 2026-12-12, the last time while it was being examined, with the menu idle. No key worked, only pulling the plug helped, and the journal stopped without a panic, a lockup report or a record in pstore. Its journal also ended abruptly in March and June, under the desktop it ran before. The owner asked for the cause to be found, and for a PC that sleeps and uses as little energy as it can.

The cause is not proven: the steps that came before the third freeze, repeated for 5.5 minutes, did not freeze it. Two known causes fit. Small PCs with Intel's low-power CPUs freeze in their deep idle states. An RTL8821CE with PCIe ASPM and its deep power saving froze another PC, for which alone Linux turns both off (b2bf9d61e14a). The third freeze speaks for the idle states: the card's deep power saving was off, and its link's ASPM had been switched off by hand seconds before, unless that switch itself caused it.

## Decision

- **Both suspects are off.**
  - `tv/pc/k1-tv-grub.cfg` adds `intel_idle.max_cstate=1 processor.max_cstate=1`, so that the CPU idles in its shallowest state only, and `pcie_aspm.policy=performance`, which turns the links' ASPM off.
  - `tv/pc/k1-tv-rtw88.conf` turns off ASPM and the deep power saving in the card's driver. Its ASPM option alone left the link's ASPM on.
- **The watchdog.** `tv/pc/k1-tv-watchdog.service` loads `it87_wdt`, the watchdog of the board's Super I/O (IT8613), and has systemd ping it (`RuntimeWatchdogUSec`, 60 s), so that a PC that freezes whole should reset itself within about a minute. The service fails when the watchdog that systemd would ping is another one. The Super I/O may count on while the PC sleeps, so `tv/pc/k1-tv-watchdog`, a hook of systemd's system-sleep, turns it off before a suspend and on again after the wake.
- **A trace.** `tv/pc/90-k1-tv-panic.conf` makes a CPU's hard lockup a panic, which pstore should keep, and restarts the PC 10 s after a panic.
- **An earlier sleep.** `K1_TV_IDLE_SLEEP` in `tv/pc/k1-tv-local.conf` is 600 s instead of the 1800 s of ADR-0513: deep sleep (S3) is where the PC saves energy.
- `supervisor/tests/test_tv_kiosk.py` checks the kernel's arguments, the driver's options, the hook's calls and where each file is installed.

## Consequences

- Checked on the PC on 2026-12-12: after a reboot only the shallowest idle state is left, ASPM is off at both ends of the card's link, and the watchdog is active; left without pings, set to 10 s, it reset the PC; a `systemctl suspend` of 2.5 minutes, ended by an alarm of the RTC, with the watchdog on again; 9 minutes of YouTube with sound; and the PC leaving the network after 10 idle minutes.
- Not checked: a wake by the remote with these files, the watchdog on a real freeze, a reset by it after a wake, the panic with its trace and restart, the service's refusal of another watchdog, which the PC's copy lacks, and whether the freezes are gone, which only weeks of use can show. A freeze between the hook's two calls, while the PC falls asleep or wakes, is not covered.
- The shallowest idle state alone costs about 1.4 W while the PC is awake and idle (the CPU package took 3.96 W instead of 2.5 W, by turbostat). From 2026-12-04 to 2026-12-12 it was awake for 5.8 hours and asleep for 194, so that is about 0.4 kWh a year. ASPM made no measurable difference.
- The card's PCIe receiver errors, thousands before, have been 0 to 5 a boot since a restart on 2026-12-12, with the deep idle states too. What stopped them is not known, so they are no sign that the freezes are gone.
- A video paused for 10 minutes puts the PC to sleep. The next key of the remote wakes it.
- If it freezes again, the suspects are cleared, and the idle states can come back.

## Considered options

- The chipset's watchdog (`iTCO_wdt`): it loads and takes its pings, but its timer never counts on this board, so it did not reset the PC in the third freeze.
- `intel_idle.max_cstate=2`, for the energy: the CPU package still enters PC2, and the 1.4 W are not worth a freeze whose cause is not known.

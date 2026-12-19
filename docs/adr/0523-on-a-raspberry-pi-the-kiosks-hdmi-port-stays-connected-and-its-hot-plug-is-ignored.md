---
status: accepted
date: 2026-12-19
area: device
decided-by: agent
---

# ADR-0523: On a Raspberry Pi, the kiosk's HDMI port stays connected and its hot plug is ignored

## Context

On 2026-12-19 the owner reported that the sound was gone on the Raspberry Pi 400 (ADR-0521). The player played to the port's card (`vc4hdmi0`), and the remote's volume was at 100 % and not muted. But the HDMI controller was in DVI mode, which carries no sound: `HDMI_SCHEDULER_CONTROL` had `MODE_HDMI` clear, and no AVI infoframe was sent. The screen had been turned on with Power just before. During the blank before that, the TV had sent an HDMI event.

The cause is in the Raspberry Pi kernel's `vc4_hdmi.c` (6.18):
- A detect that reads the hot plug low clears the connector's EDID, and with it `display_info.is_hdmi`. A detect runs on the hot plug's interrupt, and on the probe Cog makes as it starts.
- `vc4_hdmi_encoder_post_crtc_enable` picks HDMI or DVI from `is_hdmi`.
- When the hot plug comes back, the EDID is read again, but nothing redoes the modeset. The port stays in DVI until the next one.

A screen off and on, which is a new modeset, brought the sound back. Two such cycles with the TV left alone stayed HDMI. The owner: "whatever switches there, I want this not to happen again".

## Decision

`start()` in `tv/k1-tv-host.sh`, on a Raspberry Pi, sets the bit of the display's port in vc4's module parameter `force_hotplug` (`/sys/module/vc4/parameters/force_hotplug`):
- HDMI-A-1 is bit 0. The bits already set stay.
- From then until a boot, vc4 reports that port as connected and ignores its hot plug interrupts. Each detect reads the EDID again, so `is_hdmi` holds at every modeset.
- Right after the write, `start()` writes `detect` to the port's status file. A hot plug that came back between `watch`'s check and the write would otherwise be ignored and leave the port disconnected.
- With no port found connected, no port is kept connected.
- A kernel without the parameter is left alone. A write that fails is logged.

`supervisor/tests/test_tv_kiosk.py` checks:
- the bit for either port, next to a bit set before, and the probe after;
- that nothing is kept when no port is found, when there is no parameter, or when the write fails.

## Consequences

- **On a Pi, the port the kiosk started on stays connected until a boot.**
  - Unplugging the display no longer stops the container (ADR-0510): the kiosk keeps drawing to the port.
  - Moving the display from HDMI-A-1 to HDMI-A-2 needs a boot. The other way, the kiosk follows, since `connected()` takes HDMI-A-1 first.
  - Before the first start, the kiosk starts as a display comes, as before (ADR-0521).
- **A TV's EDID is still read at each detect**, such as Cog's probe as it starts. It is no longer read when the TV signals a change through the hot plug. A different TV plugged in is read at the next start of Cog: the screen turned on, or the way back to the menu.
- **Each modeset gets the HDMI mode only if the EDID was read.**
  - The owner's Pi loads its EDID from a file (`drm.edid_firmware`, ADR-0521), so its reads cannot fail.
  - Elsewhere the read goes to the TV. HDMI keeps a TV's EDID readable on the Pi's own 5 V, even while the TV is off.
  - A TV that does not answer at a probe gets DVI mode and 1024x768, until a later probe that reads its EDID: the screen turned on again.

## Considered options

- **`vc4.force_hotplug=1` on the kernel's command line.** It is a setting of one host, outside the repository, and fixed to one port.
- **A watch for DVI mode in debugfs that turns the screen off and on.** It repairs the fault after it shows: the screen blinks and goes back to the menu. Also, debugfs's register dump is no interface.

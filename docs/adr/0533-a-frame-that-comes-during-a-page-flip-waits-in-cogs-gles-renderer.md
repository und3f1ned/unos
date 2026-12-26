---
status: accepted
date: 2026-12-26
area: device
decided-by: agent
---

# ADR-0533: A frame that comes during a page flip waits in Cog's GLES renderer

## Context

On 2026-12-26 the owner reported that YouTube on the Raspberry Pi 400's kiosk (ADR-0521) goes to a black screen after some time and stays there, while the sound plays on, and asked that the screen never goes off while a video plays. The kiosk had not turned it off: that ends Cog, and the sound with it. The kiosk's log has Cog's `Cannot schedule page flip (Device or resource busy)` exactly 30 minutes after YouTube was opened, in both sessions of that night that lasted so long.

- **The 30 minutes.** WebKit keeps the page before, the kiosk's menu, in its page cache and drops it after 30 minutes. WPEBackend-fdo then sees the menu's surface go and sends the frame callbacks of the page that is left (`ViewBackend::unregisterSurface`), also while a page flip is in flight. WebKit answers with a frame out of turn.
- **The black screen.** Cog's GLES renderer takes one frame at a time for granted. It puts the new frame in `next_bo`, in place of the buffer that is going on the screen. From then on it counts one flip ahead, and the event of the next flip makes it remove the frame buffer that is on the screen. The kernel then turns the plane off: black, with HDMI and its sound on. It refuses every later flip as busy, and Cog, which waits for the event of a flip that never was, asks WebKit for no frame again.
- **How often.** It is a race of a few milliseconds, so not every video of 30 minutes ends so. An extra frame callback every 500 ms (`tv/test-tools/early-frame.c`) turned the Pi's display black within seconds of a video's start, with the two failed flips 30 ms apart that the owner's log has.

## Decision

- `tv/cog-drm-gles-flips.patch` changes Cog's GLES renderer. A frame that comes while a page flip is in flight waits for the flip's event and is drawn then; a newer one takes its place.
- A frame that the kernel refuses, at its frame buffer, at the mode or at the page flip, no longer ends the picture: its buffer is given back, and after a second Cog asks WebKit for the next frame and sets the display's mode with it again.
- `tv/Dockerfile.bcm2711`, `tv/Dockerfile.rk3588` and `tv/Dockerfile.x86` apply it after the other patches: the Pi, the BPI-W3 and an Intel GPU before Skylake (ADR-0525) draw with this renderer.
- `supervisor/tests/test_tv_kiosk.py` checks that the three recipes apply the patch and that it fits the lines it names. No test here sees a display: `tv/test-tools/early-frame.c` is the check on a host.

## Consequences

- An out-of-turn frame is shown one refresh later, and no frame is lost but one that a newer one replaced.
- Each host gets the fix when its image is built or pulled again. The BPI-F3 and the PCs with a newer Intel GPU draw with Cog's modeset renderer, which keeps each flip's buffer with the flip. From its code, a frame out of turn that the kernel refuses is lost there and the picture goes on, but its buffer is not given back to WebKit; that was not tried on a host, and the renderer is not changed.
- A new version of Cog has to be checked against one more patch.

## Considered options

- WebKit's page cache off (`cog --enable-page-cache=false`): it moves the menu's end, and the race, from 30 minutes later to the opening of YouTube, and leaves Cog's fault in place.
- A watch that starts Cog again when the display's plane is off: the video would still stop.

---
status: accepted
date: 2026-12-13
area: device
decided-by: agent
---

# ADR-0518: The remote's volume stays out of playbin's reach, and a crash of Cog leaves no process holding the display

## Context

On 2026-12-13 the owner reported two faults of the HDMI kiosk (ADR-0510) on the kitchen's PC (ADR-0513): the sound jumps to its maximum, mostly at the first video after a wake and once in the middle of one, until the remote's volume key is pressed; and YouTube stopped on a black screen that only Home ended.

- The volume: GStreamer's playbin takes an element with the interface GstStreamVolume inside its audio sink as its own volume. `tv/k1audiosink.c` kept the remote's level in a `volume` element, which has it, so WebKit wrote the page's volume over the level: 1 at the first video, and again whenever YouTube set `video.volume`.
- The black screen, the crash: the modeset renderer of Cog's DRM platform, which the PC and the BPI-F3 use, keeps a pointer to itself in the user data of a frame buffer's Wayland resource, which belongs to WPEBackend-fdo. When Mesa drops a spare buffer in the middle of a video, WPEBackend-fdo reads Cog's value there and crashes. The PC's journal has two such crashes that day, and a third at Home, where the renderer releases a frame through WebKit's exportable after that is gone.
- The black screen, what follows: Cog opens the display's device without close-on-exec, so WebKit's page process inherits it. A page process that outlives the crash keeps the display's DRM master, and the Cog that the loop starts next may not draw.

Cog's main branch had both faults of its DRM platform on 2026-12-13.

## Decision

- **The volume.** `tv/k1audiosink.c` applies the remote's level with an `audioamplify` element, which has no GstStreamVolume. The page's volume is then playbin's own, before the sink, and the two multiply.
- **Cog.** `tv/cog-drm-buffers.patch`, applied after the other patches in `tv/Dockerfile.x86` and `tv/Dockerfile.rk3588`, keeps the renderer in Cog's own buffer object, forgets a pending page flip's buffer when that buffer is destroyed, releases nothing when Cog exits, and opens the display's device close-on-exec. The BPI-W3 runs Cog's GLES renderer, so only the last of these matters there.
- **The loop.** `tv/k1-tv.sh` kills a `WPEWebProcess` left over from the last Cog before it starts the next, and runs Cog with `--webprocess-failure=exit`, so that a page process that dies ends in the menu and not on an error page.
- `supervisor/tests/test_tv_kiosk.py` checks the sink's elements, read as text, that the patch applies to the lines it names, and the loop's order with a stand-in of Cog.

## Consequences

- Checked on the PC on 2026-12-13, with YouTube's sound recorded from a loopback card: at a level of 35% the old image played the first video at -21.1 dB and the new one at -48.5 dB, the 27.4 dB of the cubic scale. With the drop of a buffer forced, the old image crashed 7 times out of 7 and the new one not once in 38 drops. With the page process held back after a crash of Cog, the old image's next Cog could not draw and the new one's could. When the page process was killed, the old image's Cog crashed as it exited and the new one's did not.
- Not checked: the jump in the middle of a video, which the cause explains but no log shows, and the sound by ear on the PC's USB adapter. No test sees a display or hears a sound.
- The boards have the fault of the volume too, until their images are built again (`device.hdmi-kiosk`). The BPI-F3's image runs Debian's Cog, without the patch, so it can crash there; the loop's kill is then to free the display, which nobody has tried. The loop leaves WebKit's network process alone, which writes the cookies and ends by itself when Cog is gone.
- A new version of Cog has to be checked against one more patch.

## Considered options

- The level on the sound card's own mixer: the PC's USB adapter and the three hosts' HDMI outputs do not all have one.
- Only the loop's kill, without the patch: the video would still stop at the menu, two times in one day.

---
status: accepted
date: 2026-12-26
area: device
decided-by: owner
---

# ADR-0530: A pause in the kiosk stops the sound card's stream instead of pausing it in the card

## Context

On the kitchen PC the kiosk now and then could not leave a YouTube video: the picture stood with "Loading...", Back did nothing, and only Home helped, which starts Cog anew. The PC suspends itself after ten idle minutes (ADR-0513, ADR-0516), so a video left on pause is suspended with it.

Reproduced on 2026-12-26 in 2 of 2 runs: a video on pause, a suspend, a wake, OK, Back twice. GStreamer's alsasink, inside `kioskaudiosink`, pauses in the card where the card says that it can (`snd_pcm_pause`), as the PC's USB card does.

- The suspend takes the paused stream away. After the wake and OK the stream is RUNNING again, but the card takes one full buffer (9600 frames) and plays none of it (`hw_ptr` stays 0). The video waits for the card's clock.
- The next pause, which YouTube makes on Back, pauses that full buffer. alsasink's thread waits in `gst_alsasink_write` for room that never comes: `snd_pcm_wait` times out, the write answers EAGAIN, and the loop goes on. WebKit's main thread then waits for that thread as it closes the player (`g_thread_join` in `gst_audio_ring_buffer_activate`, read with gdb), and the page hangs.

GStreamer's main branch ends that loop when the sink is paused or stopped (commit ca2949c3, 2026-08-14), but no release has it: neither Debian's 1.26 nor 1.28.10 of 2026-12-10. It still pauses in the card, so by its code the video would still not go on after a wake.

## Decision

- `tv/kioskaudiosink.c` replaces alsasink's `pause` with its `stop`, and drops its `resume`: a pause stops the stream and drops what the card has not played, up to 200 ms. alsasink does the same itself with a card that cannot pause. The stream is then PREPARED during a suspend, and after the wake alsasink prepares it anew and plays.
- It applies to every host of the kiosk, not to the PC alone: the four recipes build the same files.
- The recipes' build stage installs `libgstreamer-plugins-base1.0-dev` for `GstAudioSinkClass`; the final images stay as they are.
- `supervisor/tests/test_tv_kiosk.py` holds both: `test_a_pause_stops_the_sound_cards_stream` and `test_every_image_builds_the_sound_element_with_the_headers_it_includes`.

The owner chose this over an own build of GStreamer's ALSA plugin with the upstream commit: it needs no patch to keep, and it covers both halves of the fault.

## Consequences

- With the change, the same run played 48 kHz after the wake and Back closed the video.
- Every pause skips up to 200 ms of the video: the card drops that sound, its clock jumps by as much, and the picture goes with it, so the two stay together.
- Only the kitchen PC is checked. A board or a Raspberry Pi whose HDMI card can pause now starts its stream anew at each play, and a TV may take a moment to give sound: that is to be heard on them.
- When a GStreamer with the upstream commit reaches Debian, the run above without `stop_on_pause` tells whether it is still needed.

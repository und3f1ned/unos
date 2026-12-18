---
status: accepted
date: 2026-12-19
area: device
decided-by: agent
---

# ADR-0522: On a Raspberry Pi, a seek in YouTube lands on a keyframe

## Context

On 2026-12-19 the owner reported that on the Raspberry Pi 400 (ADR-0521) YouTube did not play "videos that I try to finish, which played earlier on other devices"; videos from their start played. Such a video resumes at the time the other device left it, so its first act is a seek. On the Pi:
- **WebKit 2.48's MSE player seeks GStreamer to the exact time.** `MediaPlayerPrivateGStreamerMSE::doSeek` has no keyframe seek: its comment leaves `fastSeek` for later (webkit.org/b/260607). The decoder then decodes every frame from the keyframe before the time, showing none of them.
- **YouTube's H.264 fragments are a GOP each**, about 3 to 7 s. The Pi's decoder (`bcm2835-codec`) decodes about 60 frames of 1080p a second, so a resume 5.7 s into a fragment of a 1080p50 video takes about 5 s.
- **YouTube appends the fragment again.** While the seek is pending, it appends the fragment under the playhead again every one or two seconds. WebKit then drops the dependent frames and feeds the decoder from the keyframe again. The seek never ends: a black screen, the sound card prepared and not running, and at times YouTube went back to its home screen.
- **A seek close after a keyframe ended.** For example 0.6 s after one. So did the same resume with GStreamer's debug log at its highest level, which slowed YouTube's appends.

## Decision

`tv/yt-seek.js` moves a seek of a MediaSource's video to a keyframe. It does this when the seek is more than 0.5 s after the keyframe before it:
- **Where it goes.** A seek forward goes on to the next keyframe, a seek back to the keyframe before. A resume is a seek forward from 0.
- **When.** As soon as that keyframe is buffered in the sound and the picture, at the end of an append.
- **The keyframes.** They are the starts of the video SourceBuffers' fMP4 fragments, read from the boxes the page appends:
  - each fragment's `tfdt`, plus the first sample's composition offset from `trun`;
  - in the track's timescale, from the init segment's `mdhd`;
  - moved by the SourceBuffer's `timestampOffset`.
- **What it leaves alone.**
  - The sound's fragments.
  - The keyframes of a MediaSource that closed.
  - A seek that ended by itself.
  - A video that is no MediaSource, such as the kiosk's own player.

`tv/k1ext.c` loads it only when `K1_TV_KEYFRAME_SEEK` is `1`, and runs it in YouTube's main frame. `tv/Dockerfile.bcm2711` alone sets that variable. All four recipes copy the file, as they copy every kiosk file (`tv/AGENTS.md`).

`supervisor/tests/test_tv_kiosk.py` runs the script with node in a stand-in of a media element and its MediaSource, fed fMP4 boxes that the test makes. It also reads from `k1ext.c` and the recipes that only the Pi's image runs it.

## Consequences

- **The owner's video resumed and played on the Pi.** It started at 2974 s and went on at the next keyframe, 2975.34 s. Scrubbing forward and back during playback played on too.
- **A seek on the Pi lands up to one fragment from its time**, about 3 to 7 s:
  - a resume starts a little later than where the other device stopped;
  - a seek back starts a little earlier;
  - a SponsorBlock skip (`yt-noads.js`) ends a little after the segment it skips.
- **The boards and the PC seek as before.** Their decoders keep up.
- **The script depends on YouTube's packaging**: fMP4 fragments, each appended starting with its `moof`. With another packaging it finds no keyframes and changes nothing.
- **A quality change.** The keyframes of the representation before stay in the list. A seek to one that is no keyframe of the new representation decodes from that representation's keyframe, as without the script.
- **Other stalls are not fixed.** YouTube also appends a fragment again during playback. On the Pi that may still make the picture stall for a moment.

## Considered options

- **`HTMLMediaElement.fastSeek`.** WebKit's GStreamer MSE player seeks to the exact time all the same; tried on the Pi, the seek stalled.
- **30 frames a second at most** (`yt-keys.js`'s answers). This halves the decode of a 50 or 60 fps video and its quality with it, and a 1080p30 video's resume 32 s in failed once all the same.
- **A patched WebKit** with a keyframe seek in its MSE player. This means building WPE WebKit for the Pi's image, hours on the Pi and a patch to carry, for what the page can do itself.

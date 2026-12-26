---
status: accepted
date: 2026-12-16
area: device
decided-by: agent
---

# ADR-0531: The kiosk keeps a video file's own subtitle streams from WebKit and streams a film without WebKit's disk buffer

## Context

On 2026-12-16 the owner reported that a film of a network share (ADR-0512) does not play on the kitchen PC's kiosk (ADR-0513): a Matroska file of 18.6 GB, one H.264 video, four audio and four subtitle tracks. The player stayed at 0:00 on a black screen. GStreamer's own `playbin` played the file in the same container, from the same URL. WebKit (2.48.3, Debian's) had two faults, one behind the other.

**The subtitle streams.** WebKit joins the subtitle streams of a `<video>` in a `concat` element (`TextCombinerGStreamer.cpp`, in main on that day too), which passes its first input alone and holds every other until the first one ends. In the stuck films the first subtitle stream has no line in the file's first seconds and a later one has. playsink held the pictures and the sound until its subtitle pad got data; the first stream's gaps waited in decodebin's queue behind the pictures and the sound; nothing moved again. Three films stopped so in a headless WebKit in the PC's container (four audio and four subtitle tracks, five and six, ten and fourteen), two others played (three and two, one and three). `playbin` without WebKit takes whichever subtitle stream brings data first. The PC's three kiosk images had the same WebKit and GStreamer: the fault was always there.

**The disk buffer.** With the first fault out of the way, the film still stood on the TV. WebKit buffers a file in a temporary file as large as the film, in the container's `/var/tmp`, and pauses the pipeline until enough of it is there. When the buffer fills while a change of the pipeline's state is pending, `MediaPlayerPrivateGStreamer::updateStates` puts its "buffering" back, and the timer that would look again has stopped: the film stays paused for good. The film's own log showed the pause for buffering and no restart; that this branch of the code was the reason is read from the source, not traced. A film is also up to its whole size, here 18.6 GB, of writes to the host's disk, against ADR-0527.

Other ways out, and why not:

- `WEBKIT_GST_USE_PLAYBIN3=1`: in the headless WebKit no file played with it, the good ones neither.
- Clearing `playbin`'s text flag: playsink still waits for its subtitle pad, which playbin requests whatever the flags.
- Patching WebKit: the images install Debian's packages, and both faults are upstream's.

## Decision

- **WebKit gets no raw subtitle stream of a file.** `tv/kiosksubs.c`, a GStreamer tracer, sets the caps of each new `uridecodebin` (the decoder of `playbin`, the player of a file) to `video/x-raw(ANY); audio/x-raw(ANY)`: decodebin leaves the file's subtitle streams, with a warning that it has no decoder for them. YouTube's MSE runs in `playbin3`, whose `uridecodebin3` the tracer does not touch. The four recipes build it, and `unos-kiosk.sh` loads it with `GST_TRACERS=kiosksubs`.
- **WebKit streams a film from memory.** `unos-kiosk.sh` exports `WPE_SHELL_DISABLE_MEDIA_DISK_CACHE=1`, WPE's own switch: `playbin` then makes no temporary file, and what is read ahead stays in memory: 2 MB in `playbin`, and in WebKit's source of the file (`WebKitWebSourceGStreamer.cpp`) up to 2 % of the file's size.
- `supervisor/tests/test_tv_kiosk.py` holds both: the loop's environment, the tracer's name and caps, and every image's build.

## Consequences

- The film plays: on the kitchen PC's TV for more than 6 minutes with both changes, without a wait, and with no temporary file of WebKit's open. The other two stuck films started and played on in the headless WebKit with the tracer; they were not played on the TV.
- A file's own subtitles can no longer be turned on. By the player's code, the remote's menu key could turn them on in a film that played; now it finds only the `.srt` beside the video. Bringing them back needs `kiosk-media.py` to read them out of the file as it reads an `.srt`.
- A WebVTT stream inside an MP4 file comes to WebKit as before, by its caps. No such file was tried.
- The permanent pause is less likely, not impossible: the same branch runs while a film is streamed. Should `playbin`'s 2 MB fill again while the pause for them is still pending, the film would stay paused until the next pause and play, or seek. It was not met in 38 traced seeks.
- The player takes more memory: the film of 18.6 GB was read at the Wi-Fi's full speed until WebKit held 2 % of it, about 370 MB and two minutes of film, then not at all until most of that was played. Its web process had 444 MB at the most on the PC of 8 GB. A film of 80 GB may take 1.6 GB, which a Raspberry Pi 4 of 4 GB has not been tried with.
- A seek drops what was read ahead, and WebKit then pauses and plays the film many times a second until `playbin`'s 2 MB no longer run empty: on the kitchen PC, over Wi-Fi, 0.7 to 5 s after a jump, 1.4 s in the middle of 29, with the sound off for most of it. Once, in a run without the trace, the sound was still off 7 s after a jump. The start of a film that goes on where it was left has the same (`www/videos.html`).
- `GST_TRACERS` puts GStreamer's tracing hooks in every pad push of Cog's processes: a lookup per call.
- The boards and the Raspberry Pi get both with their next kiosk image; they are not checked there.

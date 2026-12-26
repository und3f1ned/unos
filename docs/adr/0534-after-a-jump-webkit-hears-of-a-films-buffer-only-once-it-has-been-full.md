---
status: accepted
date: 2026-12-26
area: device
decided-by: agent
---

# ADR-0534: After a jump WebKit hears of a film's buffer only once it has been full

## Context

ADR-0531 has WebKit stream a film from memory, and names what is left: after a jump the film is paused and played many times a second, and a pause for good is "less likely, not impossible". On the kitchen PC (ADR-0513) with that image, 6 of 24 jumps in a 1080p film of a network share left it without sound for as long as it was watched, 5 to 42 s; the longest stood until a key was pressed.

A trace of WebKit 2.48.3's player there, 10 jumps in the same film, 3 of them stuck, shows how. `uridecodebin` puts a `queue2` of 2 MB before the demuxer and reports its level. WebKit pauses the film at a level below 20 % and plays it from 80 % on. After a jump the demuxer empties the queue as fast as it fills, until the decoder has its share: 3 to 29 plays per jump, and about as many pauses. When the pipeline's state is looked at again while such a pause is still being made, `MediaPlayerPrivateGStreamer::updateStates` takes back that it is waiting for the buffer. The pause gets done all the same; the next report, a full queue, then plays nothing, and a full queue reports nothing more.

The reports are right when the network stops: the film waits, and goes on where it stood.

## Decision

`tv/kiosksubs.c`, the tracer of ADR-0531, changes what WebKit hears of the buffer of `playbin`, the player of a file:

- **From a jump on, the queue does not report that it is empty until it has been full once.** The tracer turns `use-buffering` off on the `queue2` that a `uridecodebin` adds and at each flush of it, and on when data comes and the queue is at 80 % or more. A queue that was low when its reports go off says 100 % once, which does no harm: the preroll is still to come.
- **Full is 2 MB, for every film.** The tracer turns the queue's `use-rate-estimate` off: with it the queue also stops at 2 s of the film, less than 80 % of its 2 MB in a film below 6.7 Mbit/s, whose queue would never report again.
- **When a preroll is done, `playbin` tells the level again**, right before its `ASYNC_DONE`: 100 % after a jump. WebKit marks itself as waiting for the buffer at each jump, until it hears of a full one; the first picture and sound of the new place are there by then.
- **If the queue told a level below 20 % since the last preroll, `playbin` tells 0 % first.** WebKit then knows again that it waits, and the full buffer, already there or still to come, plays the film.
- YouTube's MSE runs in `playbin3`, which none of this touches.
- `supervisor/tests/test_tv_kiosk.py` runs the tracer's hooks, compiled with a stand-in of GStreamer's calls.

## Consequences

- Checked on the kitchen PC's TV on 2026-12-26: 50 of 50 jumps in the film that had hung, single ones and up to four in a row, had the sound back at the first look, 0.4 s after the key, and 8 of 8 in a second film within 1.8 s. When WebKit's loading was stopped for 14 s right after a jump, the film waited and went on from where it stood, 5 times of 5, and so did a clip of 3 Mbit/s stopped for 28 s.
- From a jump until the queue is full, an empty queue does not pause the film: if the network stops in that time, the picture stands, the sound is silent, and the film goes on as far ahead as it stood. On the PC over Wi-Fi the queue is full within seconds. On a network slower than the film it may never be, and such a film skips where it paused again and again before.
- A share that stops answering for more than 5 s (`SMB_TIMEOUT_MS` of `tv/kiosk-media.py`) still ends the film as if it were over, with its remembered place lost, with this fix and without it: `kiosk-media.py` breaks the file off, and WebKit takes that for its end. It is a fault of its own (`device.kiosk-share-gap`).
- The boards and the Raspberry Pi get it with their next kiosk image; it is not checked there.

## Considered options

- The queue reports nothing at all, and `playbin` 100 % after each preroll: jumps were as good, but when the loading stopped the film's time went on without a picture, and what it covered was lost.
- `playbin` tells the last level again after a preroll, and the queue reports as before: the pauses and plays after a jump would stay, with the sound off for up to 5 s.
- The level of `decodebin`'s `multiqueue` instead: it counts as full while one of its streams is not used, which is so in every film with a second sound track.
- Patching WebKit: the images install Debian's packages (ADR-0531). 2.50.4 has the same lines, and WebKit's main branch on 2026-12-26 still takes back the change that hangs here, from not waiting to waiting.

---
status: accepted
date: 2026-12-26
area: device
decided-by: agent
---

# ADR-0535: A film waits for a share that stops answering, and the page asks why a film ended

## Context

`tv/kiosk-media.py` reads a film of a network share through libsmbclient, which waits 5 s for an answer (ADR-0512). When a read failed, it broke its HTTP answer off. WebKit takes that for the end of the film: it stands at the film's whole length and fires `ended`, and the page removed the film's remembered place and started the next video, or left the player. It was seen on the kitchen PC's TV on 2026-12-26 with `kiosk-media.py` stopped for 14 s.

How libsmbclient fails was measured the same day in the PC's container, with a proxy between it and the share, without the TV. When the share was silent for 10 s, the read failed after 5.0 s, and closing the file took 5.0 s more. When the connection was cut, the read failed at once. In both cases the same context opened the file again as soon as the host accepted, and read the same bytes.

## Decision

- **The server waits, not the player.** In `kiosk-media.py`, `Film` is a video of a share. A call that fails does not end the HTTP answer: the file is closed, and opened again where the film stood, every second (`NET_RETRY`), until the share answers, the player closes its connection, or 5 minutes are over (`NET_PATIENCE`). WebKit gets no data meanwhile, and waits as it does for a slow network (ADR-0534).
- **A new request waits too,** since a jump during the silence asks for the film anew. A share that answers that it has no such file, or not for a guest, still gives a 404 at once, unless it is the film that was last read: a NAS that is starting may have its share before its files. After 5 minutes the answer is a 503.
- **Only the same file goes on.** A file whose size has changed, or that ends before its size, counts as a share that does not answer.
- **The page asks before it believes an end.** `GET /api/film` says how the share of the last network film stands: `answers`, `waiting` or `lost`. At `ended` and at `error` the page asks it. Only with `answers` is the film over: its place goes, and the next video starts. Otherwise, and when `kiosk-media.py` itself does not answer, the page puts the place back, says "The network folder does not answer", and stays in the player: OK opens the film again at its place, Back goes to the list.
- **The page says that it waits.** A network film that stands for 2 s with nobody having paused it makes the page ask `/api/film`; while that says `waiting`, or gives no answer for 1 s, the screen says so.
- A jump is remembered at once, not at the next save up to 5 s later, so that a film lost during a jump goes on where it jumped to.
- `supervisor/tests/test_tv_kiosk.py` runs the server over a share that falls silent, comes back, stays away or comes back with another file, and the player's page with node.

## Consequences

- A share's silence costs a film nothing but the wait: a drive that spins up, a Wi-Fi gap, a restart of the NAS within 5 minutes, a connection that died while the PC slept or the film was paused.
- pysmbc keeps Python's lock through each call. While a host accepts connections and does not answer, each try holds `kiosk-media.py` for 5 to 10 s, and so does the first failed read of a host that is gone. The page's question waits as long, which is why no answer counts as `waiting`. A host whose port does not accept holds nothing.
- A film deleted while it plays counts as a share that does not answer, for 5 minutes.
- The videos of the pools are as before: a read error of a local disk still ends such a film as if it were over.
- Once it is lost, a film does not go on by itself when the share comes back later: OK does it. The kitchen PC suspends then as it does with nothing played (ADR-0513).

## Considered options

- A longer `SMB_TIMEOUT_MS`: rejected. It holds every request of the server for as long, and does not help when the connection is cut.
- The page compares the place with the film's length: rejected. At a false end WebKit gives the film's whole length as its place, and the length in a file's header can be wrong, so that a film that is over would count as broken off.
- The page alone opens the film again after a false end: rejected. The picture would go for each silence, and with it what WebKit had read ahead.
- Waiting without a limit: rejected. The screen would say for hours that it waits.

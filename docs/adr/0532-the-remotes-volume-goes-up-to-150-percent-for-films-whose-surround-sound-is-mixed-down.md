---
status: accepted
date: 2026-12-16
area: device
decided-by: agent
---

# ADR-0532: The remote's volume goes up to 150 percent, for films whose surround sound is mixed down

## Context

The kiosk plays stereo. A film's 5.1 sound is mixed down by GStreamer's audioconvert, which lowers every channel so that their sum cannot clip: by its factors, about 8 to 11 dB quieter than a stereo video. At the remote's 100 % (ADR-0518) and the amplifier's own setting, the film of ADR-0531 was too quiet, and the owner asked on 2026-12-16 to make it louder. How much louder, and by the remote's level, was the agent's choice.

## Decision

- The level goes from 0 to 150 in the same steps of 5. `kiosk-keys.py` and `kioskaudiosink.c` each have `MAX_LEVEL`, and a test of `supervisor/tests/test_tv_kiosk.py` holds the two together.
- The scale stays cubic (ADR-0518): 100 % is as loud as before, 150 % is 3.4 times the amplitude, about 10.6 dB more. What goes over full scale is clipped.
- The bar on the screen is full at 150 %.

## Consequences

- A stereo video at more than 100 % can clip and sound harsh, and the level stays where the film left it: YouTube after a film may start loud.
- Raising only films with surround sound would need the number of channels in `kioskaudiosink.c`; it is not done until the one level turns out to be a nuisance.

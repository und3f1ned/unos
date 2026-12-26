---
status: accepted
date: 2026-12-26
area: device
decided-by: agent
---

# ADR-0536: A video may start with sound however long after the key that chose it

## Context

On the kitchen PC (ADR-0513) about half of the starts of a YouTube video had no sound for up to a minute. A trace of the page there on 2026-12-26 found two causes. The network: every new TCP connection took 2 to 5.5 s, on another computer of the LAN too, and YouTube opens several before a video plays. And WebKit: in some of these starts the video was loaded and ready, and stood paused until the next key, with no `pause()` called by the page.

WebKit gives a page the autoplay policy "allow without sound" unless the application sets another one. Cog 0.18.4, Debian's, has no option for it, and the policy overrides Cog's `--media-playback-requires-user-gesture`. Under it WebKit frees a video element for sound, for good, when the page acts on it within 5 s of a key, such as by `load()` or `play()`. Later, `play()` is still let through while the video has no sound track yet, and when the track arrives WebKit pauses the video. In the traces YouTube called `load()` within 4.4 s of OK in every start that played, and after 6.3 to 7.7 s in three that stood paused.

## Decision

`tv/unos-kiosk.sh` starts Cog with `--features=MediaUserGestureInheritsFromDocument`, and no longer with `--media-playback-requires-user-gesture=false`, which did nothing. With the feature WebKit counts any key pressed in the page before, however long ago, so a video that a key chose starts whenever its data comes. The four images get it, for YouTube and for the kiosk's own player.

Cog exits at once with a feature that WebKit does not know, and the images take Debian's WebKit of the day they are built. So each recipe looks for the feature in `cog --features=help`, and its build fails without it. `supervisor/tests/test_tv_kiosk.py` checks the call and the recipes.

## Consequences

- Checked on the kitchen PC's TV on 2026-12-26, with OK handed to the page 7 s late, as by a page slow to act on it: without the feature WebKit paused 4 starts of 4. With the image built from this change it paused none of 4, and the sound came 13 to 20 s after OK. Pause and play by OK work as before.
- A key that is not a choice counts too, such as Back, so a page may start a video with sound later on. YouTube's home page did not: no sound in 160 s there, 40 of them after Back from a video.
- The network's share of the wait stays: a start takes as long as YouTube's connections take.
- A page in which no key was pressed yet still starts no video with sound.
- The feature is one that WebKit keeps for applications, with no promise to stay: WebKit 2.50.4 and its main branch on 2026-12-26 have it.

## Considered options

- Cog's own `--autoplay-policy=allow`: Cog 0.19.1 has it, Debian 13's 0.18.4 does not. It is the plainer way once the images install such a Cog.
- The policy set by a patch of Cog's DRM platform or a rebuilt launcher: the K1's image builds neither, and three images build only the platform.
- A page script that calls `play()` again: WebKit refuses it by the same rule, now that the sound track is known.

---
status: accepted
date: 2026-12-28
area: architecture
decided-by: agent
---

# ADR-0538: A time limit that a background loop waits under is asyncio.timeout, not wait_for

## Context

The hang at the lifespan's shutdown that kept FastAPI at 0.165.1 (ADR-0528) also came with 0.165.1, in 4 of 60 runs of the lifespan tests on a loaded workstation. The loop that reads the use of the apps' containers was still asleep after its cancel: `asyncio.wait_for` of Python 3.11 returns the result and swallows a cancel that arrives together with it. `stop_app_resources` then waited for a loop that never ends, so a stop of the supervisor at that moment lasted until Docker killed it, before the database's last commits went into `unos.db` (ADR-0306).

## Decision

- A wait with a time limit that a background loop or a copy in the background can reach is `async with asyncio.timeout(<seconds>):`, which lets a cancel through. These change to it: `sample_once` of `src/apps/usage.py`; `_deliver_alert` of `src/health/router.py`, which every loop with a problem to report calls, and `host_name` of `src/notifications/router.py` below it; `run` of `src/offsite/restic.py` and `_unreachable` of `src/offsite/service.py`, after which a stopped off-device copy went on with its next step. `_within` of `src/updates/updater.py` had it already.
- The other uses of `asyncio.wait_for` stay: they are in requests and WebSockets, at the end of a command or a stream, before the first request, and in the one-off task of the SD standby's switch, where a swallowed cancel ends with the work itself.

## Consequences

- Tests cancel at that very moment and fail with `wait_for`: those named `test_a_stop_that_comes_...` in `test_app_limits.py`, `test_storage.py` and `test_offsite.py`. The lifespan tests then passed 130 runs of 130 under the same load.
- The hang with FastAPI 0.168.0 was probably this one, met more often by another timing. ADR-0528 stays in force until `architecture.fastapi-lifespan-hang` has moved FastAPI and checked it.
- No test looks for a new `wait_for` in a loop: review does, with the line in `supervisor/AGENTS.md`. Python 3.12 has the fix in `wait_for` itself.

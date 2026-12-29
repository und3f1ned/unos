---
status: accepted
date: 2026-12-29
area: architecture
decided-by: agent
supersedes: [ADR-0528]
---

# ADR-0539: FastAPI moves again with the other updates: the hang at the shutdown was UNOS's own

## Context

ADR-0528 kept FastAPI at 0.165.1 because the supervisor's lifespan hung now and then at its shutdown with 0.168.0. ADR-0538 found a loop of UNOS that lost its stop to `asyncio.wait_for`, and fixed it. With FastAPI 0.168.4, the lifespan tests, ten runs at a time, hung in 7 of 80 runs with the old `sample_once` of `src/apps/usage.py`, and in none of 120 with the fix. FastAPI's own wrapper of the lifespan does nothing in UNOS, which declares no lifespan dependency.

## Decision

- `supervisor/requirements.txt` names `fastapi==0.168.4`, the newest release that was a week old on 2026-12-29, as Dependabot's cooldown would choose (`.github/dependabot.yml`).
- Later versions come with Dependabot's updates like any other package. Nothing holds FastAPI back any more.

## Consequences

- The entry `architecture.fastapi-lifespan-hang` is done.
- FastAPI 0.170 answers `HEAD` on every `GET` route by itself. It does not name `HEAD` in a route's methods, so the tests that walk the routes for roles and scopes would not see it. `test_no_get_route_answers_head_by_itself` of `tests/test_authz.py` fails with it: that update decides first whether UNOS answers `HEAD`, and checks roles, scopes, audit entries and file streams for it.

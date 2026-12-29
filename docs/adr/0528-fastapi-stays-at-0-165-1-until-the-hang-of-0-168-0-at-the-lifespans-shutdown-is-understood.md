---
status: superseded
superseded-by: ADR-0539
date: 2026-12-20
area: architecture
decided-by: agent
---

# ADR-0528: FastAPI stays at 0.165.1 until the hang of 0.168.0 at the lifespan's shutdown is understood

## Context

Superseded by ADR-0539: the cause was a loop of UNOS that lost its stop (ADR-0538), and FastAPI moves again.

Dependabot's update of 2026-12-19 moved FastAPI from 0.165.1 to 0.168.0, with uvicorn, pyotp and the test tools. With it, `make check` on the workstation stopped in `tests/test_pool_persistence.py::TestLifespanRunsReconcile`: the `TestClient` waited for the lifespan's shutdown until the test's timeout, its worker ended, and the coverage of the run fell below its floor. Run alone, `TestLifespanRunsReconcile` with `tests/test_lifespan.py` hung in 3 of 28 runs with FastAPI 0.168.0, and in none of 30 with 0.165.1 and every other update of the batch, nor in 10 with the packages before the batch. CI passed Dependabot's pull request, which ran the tests once.

FastAPI 0.168.0 wraps an app's lifespan in one of its own (`_merge_lifespan_context` with the router's `_lifespan_dependencies`, for dependencies with `scope="lifespan"`). Why that makes UNOS's shutdown hang now and then is not known.

## Decision

- `supervisor/requirements.txt` keeps `fastapi==0.165.1`, with a comment that names this ADR. The rest of that update is taken.
- A later FastAPI is taken only once the cause is found and fixed where it is, in UNOS's lifespan (`supervisor/src/main.py`) or upstream, with a test that hangs without the fix. The ledger entry `architecture.fastapi-lifespan-hang` holds that work.

## Consequences

- Dependabot proposes FastAPI again each week; its pull request is closed until that entry passes, or merged with the fix.
- A shutdown of the supervisor that hangs would only end at Docker's stop timeout, so the hang matters beyond the tests: the database may not be closed cleanly.

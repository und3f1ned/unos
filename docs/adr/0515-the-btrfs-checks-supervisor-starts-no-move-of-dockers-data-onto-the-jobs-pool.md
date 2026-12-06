---
status: accepted
date: 2026-12-06
area: ci
decided-by: agent
---

# ADR-0515: The btrfs check's supervisor starts no move of Docker's data onto the job's pool, the runner's first

## Context

Since ADR-0487 (2026-11-23), Create Pool of a host's first managed pool moves Docker's data onto
it. On the GitHub-hosted runner of the btrfs check (ADR-0464), the job's pool is the first, so its
Create Pool started the move of the runner's own Docker. With that Docker stopped, Delete of the
restored copy answered 503, because that delete asks Docker which running containers use the copy
(ADR-0358), and the clean-up's Forget answered 409 for a pool that holds the move of Docker's data.
The job runs only for pull requests that change storage, and no such pull request was merged after
that. Its failures went unread: on the pip updates of pull request #126 (2026-11-28) and #133,
and on a run by hand on main (2026-12-04), each time with 10 steps passed and 4 failed.

## Decision

- `scripts/ci/btrfs_loop.py serve` also replaces `after_pool_created` of
  `supervisor/src/system/docker_data.py` (`leave_dockers_data`). The replacement answers None, as
  when no move is due. This follows the two functions of `src.storage.disks` that ADR-0464 replaces,
  and the stand-in's rule (ADR-0419): a function is replaced, and no constant or setting changes, so
  nothing changes on a NAS.
- Step 5 of the check (Create Pool) expects the answer's `docker_move` to be null, so a run whose
  supervisor started a move fails there, before the runner's Docker matters.
- `serve` reads the function before it replaces it, so a rename stops `serve` at its start, and
  step 5 also fails when the answer has no `docker_move`.
- The move itself stays covered by `supervisor/tests/test_docker_data.py` and by the checks in a VM
  that the ledger entry `system.docker-root-on-pool` records.

## Consequences

- The runner's Docker answers through the whole check, so the deletes and Forget ask it as on a NAS.
- The check does not cover the move of Docker's data onto a first pool.
- `supervisor/tests/test_btrfs_ci.py` covers the replacement, its refusal of a renamed function, its
  call in `serve`, and the failure of step 5 for an answer that says `started` or has no
  `docker_move`.

## Considered options

- The check runs the move and checks it. Rejected: Docker's data would stay on the job's pool, whose
  Forget then answers 409, so the check could not leave the runner as it found it. Each run would
  also copy the runner's Docker data.
- The check stops the move's unit after Create Pool, which restores Docker. Rejected: this races the
  move, which can end first on a runner with little Docker data.
- A setting that turns the move off. Rejected: it would be a switch on every NAS that only CI needs.

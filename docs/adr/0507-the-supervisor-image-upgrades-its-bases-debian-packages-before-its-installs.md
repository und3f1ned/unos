---
status: accepted
date: 2026-11-28
area: deploy
decided-by: agent
---

# ADR-0507: The supervisor's image upgrades its base's Debian packages before its installs

## Context

The supervisor's image starts from `python:3.11-slim` pinned by digest (ADR-0305), which holds
the Debian 13 packages of the day its digest was built. The release run of v0.1.3 stopped at the
scan of its riscv64 image (ADR-0446, ADR-0458), before anything was pushed: libzstd1
1.5.7+dfsg-1 of the base had a fixable high finding, CVE-2026-124851, fixed in
1.5.7+dfsg-1+deb13u1 of trixie-security, for amd64, arm64 and riscv64 alike. `apt-get install`
installs the day's version of the packages it names, but not of the ones the base already holds,
and no newer digest of the base was published.

## Decision

- The first instruction of the `system` stage of `supervisor/Dockerfile`, from which every
  architecture's image is built, runs `apt-get update && apt-get upgrade -y` before its
  `apt-get install`: a build takes the base's packages at their versions of the day, the
  security fixes of trixie-security included.
- The base keeps its pin. A new digest still comes through Dependabot (ADR-0305).
- `test_the_supervisor_image_takes_debians_updates_over_its_bases_packages` of
  `supervisor/tests/test_deploy_scripts.py` checks the instruction for each architecture's chain
  of stages.
- v0.1.3's tag stays, without a release (`docs/maintenance.md`: a tag is never moved); the
  release with this change is v0.1.4.

## Consequences

- A fix published in Debian after the base's build reaches the next build without waiting for a
  new digest: the release's and the weekly scan's builds, which run without the build cache.
- The changed instruction rebuilds the `system` layer and every layer after it once on a host
  that builds the image, the dev device included: Docker's data is on its pool (ADR-0486), not on
  the eMMC.
- A build depends on the versions of Debian's archive of its day, as its `apt-get install`
  already did.

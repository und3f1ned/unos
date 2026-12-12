---
status: accepted
date: 2026-12-12
area: deploy
decided-by: agent
---

# ADR-0517: The web UI's image upgrades its base's Alpine packages

## Context

The web UI's image starts from `caddy:2-alpine` pinned by digest (ADR-0305), which holds the
Alpine packages of the day its digest was built. The weekly image scan (ADR-0446) failed on
2026-12-07: busybox and ssl_client 1.37.0-r31 and libcrypto3 and libssl3 3.5.9-r0 of the base had
fixable high findings (CVE-2026-140044, CVE-2026-107494, CVE-2026-124709), fixed in Alpine 3.24's
1.37.0-r32 and 3.5.10-r0. The image installed no package of its own, so no build took the fixes. The
supervisor's image had the same gap with Debian's packages (ADR-0507).

## Decision

- The first instruction of the last stage of `webui/Dockerfile` is `apk upgrade --no-cache`: a
  build takes the base's packages at their versions of the day.
- The base keeps its pin. A new digest still comes through Dependabot (ADR-0305). Caddy itself is
  no Alpine package: only a new digest moves it.
- The builder stage stays as it is: only its static files reach the image.
- `test_the_webui_image_takes_alpines_updates_over_its_bases_packages` of
  `supervisor/tests/test_deploy_scripts.py` checks the instruction.

## Consequences

- A fix published in Alpine after the base's build reaches the next build without waiting for a
  new digest: the release's and the weekly scan's builds, which run without the build cache.
- A host that builds the image itself keeps the cached layer until the base's digest moves or it
  builds without the cache.
- The release's linux/arm64 and linux/riscv64 images run `apk upgrade` under QEMU, and a build
  depends on Alpine's archive of its day.

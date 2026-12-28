---
status: accepted
date: 2026-12-28
area: deploy
decided-by: agent
---

# ADR-0537: The web UI's image builds Caddy's release with the current Go and modules

## Context

The web UI's image took Caddy from `caddy:2-alpine`, whose binary keeps the Go and the Go modules of
its release's day; only a new release of Caddy changes them. The weekly scan (ADR-0446) failed from
2026-12-21 on with seven fixable high findings, six vulnerabilities, in Caddy 2.11.9 of 2026-11-05: Go 1.27.3 (fixed in
1.27.5) and golang.org/x/net 0.60.0 (0.62.0 and 0.64.0). No newer release exists. Five of them are
out of reach with `webui/Caddyfile`. CVE-2026-97044, which costs CPU time, can be reached without a
sign-in, as a probe in a VM of the workstation showed. An entry in `.trivyignore.yaml` would have
hidden it.

## Decision

- `webui/caddy/` is a Go module of a `main.go` with Caddy's command and its standard modules.
  `go.mod` names Caddy's release (2.11.9), golang.org/x/net 0.65.0 and klauspost/compress 1.20.3,
  which are newer than the release's own, and golang.org/x/crypto, sync, sys, term and text, which
  x/net raises with it; `go.sum` holds every module's hash.
- The stage `caddy` of `webui/Dockerfile` builds it from `golang:1.27-alpine`, pinned by digest
  (ADR-0305), with the build tags of the published binary (`nobadger,nomysql,nopgx`). It runs on
  the platform that builds, as the builder stage does, and Go compiles for the image's platform.
- The last stage starts from `alpine:3.24`, the base of `caddy:2-alpine`, and sets up what that image
  does: `ca-certificates`, `mailcap` (`/etc/mime.types`), `/config` and `/data`. On top of
  `caddy:2-alpine` the published binary would stay in the layers below: 63 MB more per image.
- Dependabot's `gomod` group proposes Caddy's releases and newer golang.org/x modules and
  klauspost/compress for `/webui/caddy` weekly, and its `docker` group new digests of the Go image.
  A new minor version of Go, and of the last stage's Alpine, moves by hand (`docs/maintenance.md`).
- `scripts/dev/deploy.sh build-webui` builds the stage with the Docker of the workstation and uploads
  the binary with the static files: the device still builds the last stage only (ADR-0184).
- `.trivyignore.yaml` loses its three entries for Caddy.
- Tests: `TestWebuiCaddy` of `supervisor/tests/test_deploy_scripts.py`, the build of the web UI in
  `test_dev_scripts.py`, and Dependabot's groups in `test_repo_tooling.py`.

## Consequences

- A fix in Go or in one of Caddy's modules reaches the image with a pin of ours, on the day it is
  published, instead of with Caddy's next release.
- UNOS answers for a Caddy that its authors did not test with these module versions: a change of
  `go.mod` is built and tried by hand before its merge, since no pull-request job compiles it.
- A build of the image also pulls the Go image and compiles Caddy: 42 s in a VM with 4 cores.
  Installed hosts pull a release's images and notice nothing.
- `build-webui` needs a running Docker on the workstation, and the dev device needs the new base.

## Considered options

- Entries in `.trivyignore.yaml` until Caddy's next release: right for the five, not for CVE-2026-97044.
- Alpine's own `caddy` package: it is built with the release's modules too.
- A limit in the Caddyfile: Caddy has no option for it.

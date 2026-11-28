---
status: accepted
date: 2026-11-28
area: device
decided-by: owner
---

# ADR-0508: Both boards run a release from a git checkout that update.sh moves

## Context

Until 2026-11-28 the BPI-W3 and the BPI-F3 ran what `scripts/dev/deploy.sh` synced into
`/opt/unos` file by file, a checkout that was no git workspace of GitHub's repository, with both
images built on the board (ADR-0223): System > Updates refused to install there ("an image built
on this host"), and `deploy/update.sh` had no place there. Asked whether both boards ran a full
production, and told they did not, the owner answered "Yes, switch them" to moving both to the
install of a release, v0.1.4 (ADR-0507).

## Decision

- Each board's `/opt/unos` is a git checkout of `https://github.com/und3f1ned/unos.git`, the
  `UNOS_REPO` of `deploy/install.sh`, at a release. It was made one without changing a file: its
  origin set to that address (the W3's named GitHub over SSH, the F3's a bundle), the commit its
  deploy ran (8038359d) fetched and checked out with `git checkout -f`, so that `git status`
  listed no change.
- Then `deploy/update.sh v0.1.4`, as on any host installed from a release: the release's images
  from GHCR, the backup in `/var/lib/unos/backups/update-<time>`, the images that ran tagged
  `:previous`, the checkout moved to the tag, the restart and the health check with its rollback.
- From then on a board gets UNOS through releases, from System > Updates or `update.sh`, like
  any user's host.
- `deploy.sh` is unchanged. A deploy of unreleased code makes the board a dev build again: its
  sync changes files of the checkout, which `update.sh` refuses as local changes, and its builds
  carry no `UNOS_RELEASE`, so System > Updates refuses them too. The way back is
  `git checkout -f` of the commit the checkout names, then `update.sh` to the next release.

## Consequences

- System > Updates, its automatic install included, works on the two boards that the owner's
  own data and apps run on, so a release reaches them with no deploy.
- Testing a change on a board before its release is the dev build above, with the way back
  that the last rule names.
- The checkout's git objects take about 40 MiB of each board's system disk; the first fetch
  wrote 44.1 MiB on the W3's eMMC and 41.7 MiB on the F3's.
- The W3 still has no `unos` unit: it starts its containers by their restart policy at boot
  (ADR-0307), as before; the F3 has the unit that its `install.sh` made on 2026-11-13.

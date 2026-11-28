---
status: accepted
date: 2026-11-28
area: device
decided-by: owner
---

# ADR-0509: The W3 starts UNOS with the unit of install.sh

## Context

After both boards moved to the release v0.1.4 (ADR-0508), the BPI-F3 had the `unos` unit that
its `install.sh` made on 2026-11-13, and the BPI-W3 had none: dockerd started its containers by
their restart policy at boot (ADR-0307), and nothing ran `docker compose down` at a shutdown. The
owner asked: "add the unos unit on the W3".

## Decision

- The W3's `/etc/systemd/system/unos.service` and `/etc/unos/secrets.env` are those of
  `deploy/install.sh`, made by its own functions `check_compose_wait`, `generate_secrets` and
  `create_systemd_service`, run from the release's `install.sh` in the W3's checkout without its
  `main`: no package, Samba, discovery or image step ran. The unit is the F3's line for line
  (`docker compose up -d --wait-timeout 680` at the start, `docker compose down` at the stop);
  the secrets file holds only install.sh's comments.
- `systemctl enable --now unos` found the containers that ran and recreated none.

## Consequences

- Both boards start and stop UNOS as every host installed from a release does: after a reboot
  from the API on 2026-11-28 the unit's `docker compose up` started both containers (Result
  success) and `scripts/dev/check.sh` passed.
- `systemctl stop unos` on the W3 now takes UNOS down, as on the F3.
- The step wrote 0.461 MiB to the W3's eMMC.

# Maintenance calendar

Scheduled passes that catch drift between the code, the documents and settings that agents rely
on, the dependencies and the dev device (ADR-0218). Every pass ends in a change: a small pull
request, or an entry of `feature-list.json` for what needs more work. A report that changes
nothing is not a result.

## Weekly, automatic

| Pass | Who runs it | What it checks | What follows |
| --- | --- | --- | --- |
| Dependency audit | GitHub Actions: `.github/workflows/audit.yml`, every week and on demand (`workflow_dispatch`) | `scripts/audit-python.sh` (pip-audit of `supervisor/requirements.txt`, resolved in the audit environment, ADR-0423), and `npm audit --omit=dev --audit-level=high` in `webui/` | A failed run: the owner updates the dependency, or a feature-list entry when the update needs work |
| Dependency updates | Dependabot: `.github/dependabot.yml` | New versions for pip, npm, the Go modules of the web UI's Caddy (ADR-0537), GitHub Actions (the commit of a newer release and its version comment, ADR-0423) and the Docker base images, grouped, after a cooldown, with Conventional Commit prefixes; no new major npm versions and no Playwright (ADR-0427), no ESLint or Prettier (ADR-0449) | Pull requests that the owner reviews and merges by hand after `make check` passes in a checkout set up from the pull request's branch, since CI is off (ADR-0230): never automatically, because the supervisor runs privileged with the Docker socket |
| Image vulnerabilities | GitHub Actions: the `images` job of `audit.yml` | `make image-scan`: both images built as a release builds them, then trivy, pinned by digest, without the network: fixable HIGH and CRITICAL vulnerabilities of their OS packages and libraries, minus `.trivyignore.yaml` (ADR-0446) | A failed run names the package and its fixed version: the owner moves the base image's digest or the package, or adds an entry with its reason and expiry to `.trivyignore.yaml`; an expired entry fails the run again |
| Catalog image platforms | GitHub Actions: the `platforms` job of `audit.yml` | `scripts/catalog-platforms.py check`: the platforms recorded for every pinned image of the app catalog against the registries' manifests of its index (ADR-0403, ADR-0410) | A failed run: a pin whose record was not rewritten, or an index that its registry no longer serves; the owner runs `make catalog-platforms`, then `scripts/catalog-platforms.py record` and reviews the diff |
| Catalog image tags | GitHub Actions: the `tags` job of `audit.yml` | `scripts/catalog-platforms.py tags`: the tag of every pinned image of the app catalog against the index its registry names now (ADR-0410) | A failed run: a publisher pushed a pinned version again or a line tag (Traefik's `v3.7`) moved on (`MOVED`, with the templates and both digests), or a pinned index is gone; the owner reviews the new index and pins it in `supervisor/src/apps/catalog.py` with its `VOLUME`s and size, then runs `scripts/catalog-platforms.py record`, or keeps the pin. Immich's five pins move only together with an Immich release: a re-pin offers the dev device's Immich an update |
| Bootstrap | GitHub Actions: the `bootstrap` job of `audit.yml` | `make setup` on a fresh ubuntu-latest runner with Python 3.11 and Node.js 22 and no cache, as a new checkout is set up, and its baseline, `make check-fast` and then `make smoke` (ADR-0451) | A failed run: its last lines name the prerequisite, the install or the target that failed; the owner fixes `scripts/setup.sh`, the pin or the test, or a feature-list entry when it needs work. "Playwright does not support chromium on ubuntu<version>-x64": ubuntu-latest moved to an Ubuntu that the pinned Playwright does not know, and Playwright moves (the monthly pass "Playwright", ADR-0461) |

`make audit` runs the same audit locally; it needs the network. The hashed lint tools of
`.github/lint-requirements.txt` are regenerated as `docs/TESTING.md` describes; the monthly pass
"The pinned check tools" moves them with the tools of the audit environment.

## Monthly, local

The owner starts an agent session in the repository and picks the passes; the agent runs them
and proposes the changes, and the owner reviews them.

1. **AGENTS.md and the nested files against the code.** For every line, name the mistake it
   prevents; delete lines that change nothing and lines that repeat what the code or a command
   shows. Every command and path still exists (`make help`, `ls`). Each AGENTS.md has a CLAUDE.md
   beside it that holds only the line `@AGENTS.md`: Claude Code reads CLAUDE.md files, a nested
   one when it works in that folder, and no AGENTS.md in a project that has a CLAUDE.md. Tool:
   mattpocock-skills:writing-for-agents.
2. **The skills against the scripts.** Each step of `.agents/skills/*/SKILL.md` still matches the
   script it calls (`--help`; for the device, `scripts/dev/deploy.sh status` and
   `scripts/dev/deploy.sh sync --dry-run`, which only read). Tool:
   mattpocock-skills:writing-for-agents.
3. **ADR statuses.** Each accepted ADR still describes the code; a proposed ADR that was done or
   dropped gets its new status, or a new ADR that supersedes it. `make test-fast` checks the
   format and the supersession links (`supervisor/tests/test_adrs.py`). Tool:
   mattpocock-skills:domain-modeling (its CONTEXT.md is GLOSSARY.md here).
4. **GLOSSARY.md.** The terms against the code and the month's changes
   (`git log --since="1 month ago" --stat`): new concepts, renamed ones, and synonyms that crept
   into code, docs or the web UI. A definition says what a word means: code pointers go to the
   AGENTS.md files, values and rules to the ADRs. Tool: mattpocock-skills:domain-modeling.
5. **feature-list.json against the tests.** Every `verified_by` file exists and its tests pass
   (`make test-fast` runs `supervisor/tests/test_feature_list.py`, `make check` the tests); an
   entry with `passes: true` still passes its steps; each entry for removing a legacy code path
   (ADR-0207) shows whether that path is still in the code.
6. **The dev device's system disk: writes and wear.** `scripts/dev/check.sh` prints the writes
   since boot and the eMMC's wear estimate (`life_time`, `pre_eol_info`, ADR-0470); compare
   them with the totals in the Dev device section of `PROGRESS.md`. A rise that nothing explains
   becomes a feature-list entry (ADR-0214).
7. **The agent setup.** The guard's denials of the month, one line each in the git-ignored
   `tmp/guard/denials.log` (the time in UTC, the rule and the tool, never the command): a false
   block gets a fix and a case in `supervisor/tests/test_agent_guard.py`. The permission rules of
   `.claude/settings.json` stay narrow, auto memory stays off, `tmp/handoff/` loses the handoffs
   whose goal is done, and the Log of `PROGRESS.md` keeps older phases to a few lines each.
8. **The device backups.** `scripts/dev/deploy.sh backup`, also the first step of `up`, copies the
   dev device's fstab, smb.conf and data volume into the main checkout's git-ignored
   `tmp/dev/backup`, one folder per backup, and deletes all but the newest 3 (ADR-0223). They
   hold the device's JWT secret, password hashes and database, so the pass looks only at names
   and modes (`ls -lR tmp/dev/backup`), never at the contents (ADR-0212): at most 3 backup
   folders, each with mode 700 and its files with mode 600. Anything else is a bug of
   `deploy.sh`, fixed with a test in `supervisor/tests/test_dev_scripts.py`.
9. **Playwright.** Dependabot leaves it alone (ADR-0427). Move `@playwright/test` in
   `webui/package.json` and `webui/package-lock.json` to its newest release, together with the
   tag of the image in `webui/Dockerfile.test` and the digest that tag names (ADR-0305;
   `test_image_has_the_playwright_version_of_package_lock` checks that they match), then
   `make setup` for the browsers (the network: the owner's machine) and `make e2e-local`. The
   version is exact, and the lock is written by the npm of `webui/Dockerfile`'s builder:
   `npm install --package-lock-only --save-exact @playwright/test@<version>` in `webui/`, inside
   that `FROM` line's Alpine image after `apk add nodejs~22 npm`; `docker build --target builder
   webui` checks it. The release must know the Ubuntu of ubuntu-latest (`UBUNTU_LATEST` of
   `supervisor/tests/test_repo_tooling.py`, ADR-0461).
10. **Outdated majors and the dev dependencies.** `npm outdated` in `webui/` names the new major
    versions that Dependabot leaves out (ADR-0427), and `npm audit --audit-level=high` there
    covers the dev dependencies that the weekly audit skips. Each finding becomes, or updates, an
    entry of `feature-list.json` (such as `webui.toolchain-major-versions`).
11. **The base images.** Every `FROM` line names its tag and a digest (ADR-0305). Dependabot
    proposes a tag's newer digest only after the tag has not moved for its cooldown of 7 days,
    which `python:3.11-slim` seldom does. Compare each pin with the digest its tag names now (for
    example `docker buildx imagetools inspect python:3.11-slim`); a pin that is older and that no
    open Dependabot pull request moves gets a pull request of its own. When the new digest's
    linux/arm64 image differs, the dev device's next supervisor build pulls the base and runs
    apt-get and pip again: say so in the pull request. A new digest of `python:3.11-slim`,
    `alpine:3.24` or `alpine:3.22` must still list linux/riscv64 in that output, or the next
    release fails (ADR-0458); a new minor version of Go moves the tag of `golang:1.27-alpine` and
    the `go` line of `webui/caddy/go.mod` by hand, and a new Alpine release the tag of the web UI's
    last stage, at the latest when Alpine ends the support of the old one; every change of
    `webui/caddy/go.mod`, Dependabot's too, is built and tried before its merge (`docker build webui`,
    then the web UI over HTTPS and its live updates), since no pull-request job compiles it (ADR-0537); a new `python:3.11-slim` digest moves
    `supervisor/Dockerfile.riscv64-wheels` too, so the next release builds the riscv64 wheels
    again. Dependabot does not read the HDMI kiosk's recipes in `tv/`: move their pins by hand
    in the same pass, which is also how WebKit's fixes reach the kiosk. The next release then
    builds and publishes each kiosk image in full (ADR-0527), so each is first built and looked at
    on its host's display, from a clone of the branch (`tv/AGENTS.md`).
12. **The pinned check tools.** Dependabot leaves `.github/lint-requirements.txt` and
    `.github/audit-env-requirements.txt` alone (ADR-0423). Regenerate the first with `--upgrade`
    (docs/TESTING.md, "Updating the lint tools"), then move the second to the same pip and
    packaging and to the newest setuptools and wheel that are a week old ("Updating the audit
    environment"); `make test` compares pip's and packaging's hashes with those of the first,
    `make setup` installs the first and `make audit` the second on the owner's machine, and pip
    checks every hash there. The gitleaks image of `scripts/secret-scan.sh` moves to the digest
    of a newer release's index, then `make secret-scan` runs (ADR-0445). The trivy image of `scripts/image-scan.sh`
    moves to the digest of a newer release's index that is a week old, then `make image-scan` runs
    (ADR-0446). ESLint, Prettier and their plugins in `webui/package.json` move to their newest
    releases that are a week old, with what the new ESLint finds fixed and the new Prettier's
    format written in the same change (docs/TESTING.md, "Updating the lint tools"; ADR-0449). The
    BuildKit image of `.github/workflows/release.yml` (`driver-opts`), which Dependabot does not
    move, goes to the tag and index digest of a newer release that is a week old, and so does the
    QEMU image of `.github/workflows/release.yml` (`tonistiigi/binfmt`), in both of its "Set up
    QEMU" steps (ADR-0458).

## Once the repository is public

The repository is public since 2026-11-24 (ADR-0498). These settings are on since that day, turned on
in its **Settings** at the owner's word; check them when a setting's page changes:

1. **Branch protection of `main`**, as `ci.branch-protection` in `feature-list.json` gives it: a
   pull request required, with every job of `.github/workflows/test.yml` as a required check
   (Unit Tests, Lint and Audit (Python), Frontend Checks, Docs and Ledger, Commit Messages, Secret
   Scan, Build Check; GitHub counts a job that its condition skipped, ADR-0467, as passed), and
   force pushes and deletion refused. GitHub's Free plan allows it for a public repository only
   (ADR-0229).
2. **Advanced Security**: Secret scanning, with Push protection; Dependabot alerts and Dependabot
   security updates (Dependabot's version updates run already, `.github/dependabot.yml`); Private
   vulnerability reporting, the channel of [SECURITY.md](../SECURITY.md), which the issue chooser
   and [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) link.
3. **Actions, General**: "Approval for running fork pull request workflows from contributors" set
   to "Require approval for all external contributors" (the outside collaborators of older
   versions of the page), so that no workflow of a fork runs before the owner has read it; and
   "Require actions to be pinned to a full-length commit SHA", which the workflows already do
   (ADR-0423).
4. **General, Features**: Wikis off; the docs live in the repository (ADR-0201). Discussions
   stay off, and the issue chooser links none.

The history stays as it is (ADR-0208): it still holds the two passwords that an old CLAUDE.md
published, the dev device's root password and the UNOS administrator's. Both were rotated on
2026-11-07 and are used nowhere (ADR-0226), and `make secret-scan` lets exactly their commits pass
(`.gitleaks.toml`). A rewrite would change every commit that the ADRs, the ledger and the journal
cite, and would not reach the copies made before it. The current tree holds no address of the
owner's LAN and no hardware identifier of the dev device, which
`supervisor/tests/test_repo_tooling.py` checks (ADR-0498).

## At each release

The owner releases (ADR-0050, ADR-0455):

1. **Tag and push.** On the commit of `main` to release, `git tag v<x.y.z>` and `git push origin
   v<x.y.z>`, after `make check` and the device checks of its changes. The tag runs
   `.github/workflows/release.yml`: it builds both images for linux/amd64, linux/arm64 and
   linux/riscv64 and pushes them as `ghcr.io/<owner>/unos-supervisor:<x.y.z>` and
   `unos-webui:<x.y.z>`, then publishes the GitHub release, which System > Updates offers. A failed
   run publishes no release; a tag is never moved: a fix gets the next version. `install.sh` and
   `update.sh` take the newest tag, so between the push and the end of the run (up to three hours,
   and up to about eight and a half when its job wheels builds the riscv64 wheels of a changed
   `supervisor/requirements.txt` under QEMU) they find no images for it and stop without a change;
   push a tag only when its run can follow (ADR-0458).
2. **Only at the first release: make both packages public.** A NAS pulls them without
   credentials. On GitHub, the owner's (or organization's) **Packages**, `unos-supervisor` and
   then `unos-webui`, **Package settings**, **Change visibility**, **Public**. Until then
   `install.sh` and `update.sh` fail to pull ("are its packages public?"). The same at the first
   release with the HDMI kiosk's images: `unos-kiosk-x86`, `unos-kiosk-rk3588` and
   `unos-kiosk-bcm2711` (ADR-0527), which could be read without credentials right after the run of
   v0.1.6; while they cannot, a PC, an RK3588 board and a Raspberry Pi keep their
   old kiosk, and a new install warns that it has none. While the repository
   is private, the release check of System > Updates and the one-line install answer 404 as
   well (ADR-0050).
3. **The riscv64 wheels** stay in the package `unos-riscv64-wheels`, private as GHCR makes a new
   package, which only the workflow reads: leave it private. It holds one tagged version for each
   key (the sha256 of `supervisor/Dockerfile.riscv64-wheels` and `supervisor/requirements.txt`).
   A version whose tag no current key names may be deleted in the package's settings; a release
   whose key it was builds it again. ARMv7 gets no
   images: an ARMv7 host loads the web UI image of the new tag from another machine before
   `update.sh` (`docs/INSTALL.md`, ARMv7).

## After a session that went badly

Right after it, while the details are fresh: what would have prevented the trouble (a check, a
line in an AGENTS.md file, a skill step) goes into a change in that same session.

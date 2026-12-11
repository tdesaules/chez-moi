# CI and source releases

## Events and qualification

- `main.yml`: branch pushes; `check`, `lint`, empty `build`, `test`.
- `release.yml`: manual preparation on `main`, or stable annotated tag pushes;
  independent `check`, `lint`, empty `build`, `test`, `release`.
- `maintenance.yml`: daily at 04:00 UTC, or manual on `main`; only `maintenance`.

The repository distributes chezmoi sources, not application binaries or images.
`has_images` is always false. Native development tests run on AMD64; preparation
and tag publication qualify the complete source on AMD64 and ARM64. Template
fixtures additionally exercise both architectures, absent tools and path handling.
No development artifact is reused as release qualification.

Start preparation using **Run workflow** on `release.yml`, selecting `main`.
The manual entrypoint has no version or source inputs: the workflow captures the
checked-out revision and computes the next version from its history.
Development CI does not trigger preparation and needs only source-read permissions.
Release and maintenance retain separate manual entrypoints, both restricted to
`main`, as required by the shared three-workflow contract.

Preparation renders `.build/CHANGELOG.md` in `check` and uploads it with the
plan. The Markdown lint job checks this candidate. After the native tests,
preparation verifies the receipts and candidate SHA-256, installs those bytes as `CHANGELOG.md`, and
atomically pushes the changelog commit and a new annotated tag using a bot App
installation token. A lease rejects concurrent changes to `main`. The resulting
tag run requalifies the full source and publishes the GitHub Release. Releases
are never inferred from a green development run or skipped selected tests.
Tag publication never rebuilds a distributed artifact.

## Version policy

The initial `1.0.0` release exists. Preparation requires an existing reachable
stable tag. The trigger is manual; version calculation is automatic:

- `feat`: minor;
- `fix` or `perf`: patch;
- `!` or `BREAKING CHANGE:` on any commit type: major after 1.0.0, minor before it;
- other changes alone: no release.

The selector checks whether the history contains release-worthy changes.
Pinned git-cliff 2.14.2 computes the next version automatically with
`--bumped-version`, without an explicit bump or initial-version override, and
generates Keep a Changelog notes. Do not use `no_increment_regex` to exclude
routine types: it also suppresses their breaking changes. The commit parsers
retain breaking changes of every type.
Tags have no `v` prefix. Deployment from a branch versus a release tag remains a
separate chezmoi operational choice.

## Credentials and activation

Use the existing `BOT_APP_ID` variable and `BOT_APP_PRIVATE_KEY` secret.
Install the shared App on this repository with Contents, Pull requests, Issues
and Workflows write access and Actions read access, plus Renovate's documented
platform permissions. Each preparation/maintenance job creates its own
repository-scoped token. No personal access token is used.

Disable duplicate execution by the hosted Renovate App before enabling this
self-hosted schedule. Presence of App credentials alone does not prove installation
or permissions. Confirm those in the first hosted execution.

Only the CI preparation action pushes release metadata. Local development agents
still never push. Branches may be pushed directly to `main`; force-push protection
is configured in repository settings.

## Native chezmoi tests

Run with chezmoi 2.73.0, Python, jq and git-cliff 2.14.2 available:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 .github/scripts/qualify_dotfiles.py
```

The fixtures create a separate source, destination, config, cache and persistent
state. They substitute a fake gopass and never read real credentials. External
archives are omitted from offline round trips and checked separately through
bounded HTTP requests. Native `apply --exclude=scripts`, `verify` and `diff`
check convergence and detect deliberate target drift.

The rendering linter also checks the bootstrap/external TOML templates, Nushell
0.117.0, Niri 26.04, desktop entries and offline-generated Quadlet/systemd units.
The distro's older Nushell is not used: the upstream native archives are pinned
by checksum for both architectures.

Lifecycle tests use a separate minimal source. Regression tests mock commands
for systemd, Beszel, AGE locking and Hugging Face. They do not start desktop
services. Actual graphical, USB and privileged service integration still requires
qualification on the target host or a dedicated VM.

Functional reports and receipts live under `.build/`. Source SBOMs and Grype
reports are advisory, including tool failures. They do not qualify or scan the
host's installed Quadlet images. GitHub artifact retention uses the repository
default; receipts from expired runs cannot authorize publication.

## Action catalog

The three workflows use `tdesaules/github-actions` at
`be037a8ee89b4431dde66fe72c482b5e9c66d137` (1.9.0). Each custom action
references a GHCR image by digest. The catalog owns the wrappers, Go tests and
container recipes; this repository owns the dotfiles-specific Python helpers.
Changes to workflow references select rendered asset checks on branch pushes.

Before upgrading the pin, verify both native platforms in the image indexes
and run the rendering and qualification helpers in the candidate images.
The MIME defaults modifier uses only the Python standard library: offline
round trips do not require PyGObject or a running desktop session.

## Adding checks

Keep repository-only helpers under `.github/scripts/` and tests named `test_*.py`.
Declare new operations as explicit `uses:` steps. Do not add host-script or
generic operation-dispatch steps. Extend the planner's known static selections
and tests together. A skipped selected phase must never authorize release.

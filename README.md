# CHEZ-MOI

Dotfiles for a Fedora Atomic (rpm-ostree) desktop — Kinoite, nushell + mise + gopass + niri.

## Prerequisites

- `mise` on `$PATH`
- AGE USB key (`/dev/disk/by-label/AGE`) with gopass age identity

## Bootstrap

```bash
ujust update
rpm-ostree install chezmoi
```

Reboot to apply the rpm-ostree layer.

## Init

```bash
chezmoi init --apply https://github.com/tdesaules/chez-moi.git
```

**Interactive** — generates SSH key, does GitHub OAuth (QR code), mounts AGE USB
key, asks for gopass age passphrase, clones gopass store, installs mise tools,
and sets up systemd services + containers. Some scripts need **sudo**.

## Update

Pull and apply from the remote:

```bash
chezmoi update
```

Or apply changes from the repo clone:

```bash
chezmoi apply --source ~/repository/github.com/tdesaules/chez-moi
```

Insert the AGE key before applies that read secrets. If an affected gopass
version is stuck unlocked-but-empty, prepare its normal recovery path:

```bash
gopass-age-selfheal
```

The agent caches the unlocked identity for 2h idle (`age.agent-timeout`); the
cache is purged at boot, on AGE USB key removal, and on agent restart. See
`AGENTS.md` for the full caching lifecycle.

DMS externals use pinned release URLs; applying them does not resolve latest
releases through the GitHub API.

### Renovate

Global mise tools (`dot_config/mise/private_config.toml.tmpl`), ten Distrobox
apps (`.chezmoidata/apps.yaml`) and two DMS plugins (`.chezmoidata/plugins.yaml`)
receive update PRs from daily maintenance (04:00 UTC). Renovate's mise manager
reads the source template directly; OpenCode follows `@opencode/cli` on npm.
The workflow also supports manual dispatch on `main`. Merge is manual; CI validates the
Renovate configuration and verifies release assets from rendered templates.
If an upstream filename changes (for example FreeCAD's Python suffix), update
the template in the same PR. The pinentry binary is pinned separately in mise:
check its compatibility with the pinned plugin on upgrades.

Maintenance uses the repository's `BOT_APP_ID` variable and
`BOT_APP_PRIVATE_KEY` secret to mint a short-lived installation token.
Install the shared bot App on this repository and disable duplicate execution
by the hosted Renovate App. Dependency rules live in `renovate.json`.

After merging a PR, `chezmoi update` deploys the changes. Global mise tools use
exact versions in `dot_config/mise/private_config.toml.tmpl`. DNF/OS, OpenSCAD snapshots, branch externals and model
downloads retain their existing update strategies.

### CI and releases

Work happens on `main`. The three workflows separate development checks,
release qualification and maintenance. Start release preparation manually with
**Run workflow** on `release.yml`, selecting `main`. Since the initial `1.0.0`,
there is no bootstrap or version-selection option: git-cliff computes the next
version from the commit history. Development CI does not trigger preparation.

`feat` increments minor, `fix`/`perf` increment patch, and breaking changes
increment major after 1.0.0. Other changes alone do not release.
The CI creates annotated tags without `v` and GitHub Releases with git-cliff notes.
Choosing `main` or a tag for deployment is a separate later change.

The isolated test suite exercises native chezmoi `apply`, `verify` and convergence,
plus failure/retry regressions. See [CI operations and bootstrap action status](.github/CI.md).

### Quadlet updates

The five Quadlet images keep `latest`. Topgrade uses Podman to pull updated
images, but does not restart running containers. Restart the corresponding
services manually to use the new images, for example:

```bash
systemctl --user restart beszel.service beszel-agent.service
```

Podman automatic updates are disabled. The systemd onchange script stops and
disables the previously managed `podman-auto-update.timer` on apply.

## Zen Browser

The three profiles share a **Nord Dark** theme: Polar Night surfaces, Snow Storm
text and Frost controls. Small Aurora accents distinguish Perso (green), Devoteam
(orange, existing `work` profile) and Thales (purple).

Geist Sans (`Geist`) is used for the interface, Geist Mono for addresses/code,
and Comfortaa 600 for headings. Fonts are already available inside the Zen box.
Palette and profile accents live in `.chezmoidata/zen.yaml`.

See [theme sources, deployment and browser verification](.github/ZEN-THEME.md).
After applying, close and reopen each profile to load the CSS and dark preferences.

## OpenSCAD

OpenSCAD runs in `openscad-distrobox` using a pinned official snapshot AppImage
(x86_64), with a desktop launcher and an exported `openscad` command.
The launcher uses XWayland (`QT_QPA_PLATFORM=xcb`): this AppImage bundles Qt
without its Wayland platform plugin. For GUI launches from the terminal, use
`env QT_QPA_PLATFORM=xcb openscad`.

To update, change the version, AppImage URL and SHA256 in
`.chezmoidata/openscad.yaml` using <https://openscad.org/downloads.html#snapshots>.
The Distrobox onchange script tracks this file. Keep the previous values to
roll back to an earlier snapshot.

After previewing the changes, deploy only the relevant files and assemble OpenSCAD:

```bash
chezmoi apply --source ~/repository/github.com/tdesaules/chez-moi --exclude scripts \
  ~/.config/distrobox/distrobox.ini ~/.config/distrobox/openscad.desktop \
  ~/.local/share/icons/openscad.svg
distrobox assemble create --file ~/.config/distrobox/distrobox.ini --name openscad-distrobox
update-desktop-database ~/.local/share/applications
```

A full `chezmoi apply` runs the shared assembly script for all declared Distroboxes.

## Niri Tonic Files and Viewers

Files and Viewers share `niri-tonic-files-distrobox` on AMD64.
Files opens PDFs, Markdown and supported images (including camera RAW) in
Viewers by default. The Files launcher loads these defaults from the Viewers
desktop entry through GIO. Explicit associations in `~/.config/niri-tonic-files/config.yaml`
take precedence. The host's default applications are independent.

Since 2.0.0, use `niri-tonic-viewers` and `~/.config/niri-tonic-viewers/`.
If you customized the 1.x viewer, move your settings from `~/.config/niri-tonic-viewer/`
and update any explicit `niri-tonic-viewer` commands in Files.

## Steam

Steam runs in `steam-distrobox` with PipeWire capture enabled.
The main application launcher opens Big Picture by default.
RPM Fusion Free supplies VAAPI H.264/HEVC codecs
for both architectures; 32-bit EGL enables Steam's PipeWire DMA-BUF capture.
These packages are installed automatically when the Distrobox is rebuilt.

Check hardware encoding support inside the container with:

```bash
distrobox enter --name steam-distrobox -- vainfo --display drm --device /dev/dri/renderD128
```

### Launch options

Pour les jeux clavier/souris (gamescope active le fullscreen + cursor grab) :

```bash
gamescope -f -w 2880 -h 1800 -W 2880 -H 1800 --force-grab-cursor -- mangohud %command%
```

Pour les jeux à la manette — **ne pas utiliser gamescope** (bug connu :
ValveSoftware/gamescope#1180, #1687, #2080 — gamescope en mode nested ne
forward pas les events gamepad via Steam Input) :

```bash
mangohud %command%
```

# AGENTS.md

Chezmoi dotfiles source repo for a Fedora Atomic (rpm-ostree) desktop.
Target machine: Kinoite, nushell + mise + gopass + niri.

## Response style

- Keep responses **short and concise**. Only essential information, no fluff.
- No preamble, no postamble, no unnecessary explanations.

## Where to edit

- **Edit only files in this project repo** (`~/repository/github.com/tdesaules/chez-moi`).
  `chezmoi source-path` returns `~/.local/share/chezmoi`, a *separate clone* with the
  same remote — editing there is lost work. To apply changes from this repo:
  `chezmoi apply --source ~/repository/github.com/tdesaules/chez-moi`
- Paths map `dot_<X>` → `~/.<X>` (e.g. `dot_config/mise/...` → `~/.config/mise/...`).
- `README.md`, `AGENTS.md`, `LICENSE`, `.chezmoiversion`, `.chezmoitemplates` are in
  `.chezmoiignore` and never deployed.
- If a deployed file was modified outside chezmoi (e.g. `mise settings set`), apply with
  `--force` to overwrite: `chezmoi apply --force --source <repo> <path>`.

## Git workflow

- Git targets live in `.chezmoidata/git.yaml`; `dot_gitconfig.tmpl` selects
  `.gitconfig-<target>` by HTTPS, scp-style SSH, or `ssh://` remote URL.
  Target files share `.chezmoitemplates/git-target.tmpl` and define identity
  plus URL-scoped HTTPS credentials. Each helper reads its explicit gopass
  entry at runtime; no token is rendered into Git configuration.
  `credential.useHttpPath` isolates the 15-minute Git cache by repository.
  SSH authentication continues to use SSH keys. New targets need a wrapper
  `dot_gitconfig-<target>.tmpl` as well as a data entry.

- **Commit changes locally** using [conventional commits](https://www.conventionalcommits.org/)
  (e.g. `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`).
- **Local agents do not push**; the sole ticket-worker exception is the Sortie
  publisher in its managed checkout, fast-forward only to the current issue's
  `sortie/<number>` branch. Never publish directly to main, tags or other branches.
  The authorized CI release preparation creates and atomically pushes its own
  changelog commit and annotated SemVer tag after complete qualification.

## Chezmoi template facts

- CI uses chezmoi 2.73.0. Functions and `{{ }}` syntax are chezmoi's, not mise's.
- **Two data sources for templates:**
  - `.chezmoi.toml.tmpl` computes runtime booleans: `is_linux`, `is_fedora`,
    `is_mise`, `is_nushell`, `is_ssh`, `is_systemd`, and `is_distrobox`. Use
    `.chezmoi.osRelease.versionID` directly for the Fedora release and these
    booleans for OS/tool gating: `{{ if .is_linux }} ... {{ end }}`.
  - `.chezmoidata/*.yaml` provides structured config (paths, ports, key names, etc.)
    accessed as `{{ .systemd.user_dir }}`, `{{ .gopass.age.device }}`,
    `{{ .dms.service }}`, etc. Add new config values here, not inline in templates.
- Scripts in `.chezmoiscripts/` use lifecycle prefixes with numeric ordering:
  - `run_once_before_*` — bootstrap (once per rendered content, before files).
    Interactive setup must guard against rerunning on initialized desktops.
  - `run_once_after_*` — once per rendered content, after file deployment.
  - `run_onchange_*` — re-runs only when one of its `{{ include "<path>" | sha256sum }}`
    comment-hashes changes. Add a hash line for every file that should trigger it.
- `run_after_99-bootstrap-complete.sh.tmpl` writes the success marker consumed by
  the image's Topgrade service. Keep it last and idempotent.
- **DMS plugins are chezmoi externals**. Their release tags are pinned in
  `.chezmoidata/plugins.yaml` and updated together by Renovate. The externals and
  `run_onchange_after_03-dms-plugins.sh.tmpl` both use these tags. The pinentry
  binary is pinned in mise; check binary/plugin compatibility on upgrades.
- Shared logging helper: every script does
  `{{ include ".chezmoitemplates/functions.tmpl" }}`
  then calls `_log "<level>" "<msg>"` (levels: info/success/error/warning/...).
  Use it for consistency; do not hand-roll `echo`.

## Secrets (gopass)

- **Never hardcode tokens.** Use the chezmoi `gopass` template function:
  `{{ gopass "perso/token/<host>/<uuid>" | trim }}`
  (a rendered configuration example lives in
  `dot_config/containers/systemd/private_beszel.container.tmpl`).
  Executable scripts may instead read gopass at runtime, avoiding secret
  interpolation into shell source.
- For paths needing special chars, use backtick strings:
  `` {{ gopass `perso/token/.../uuid` | trim }} ``
- gopass store layout: `perso/<category>/<host>/<uuid>` (token UUIDs are real entries;
  see `gopass ls` on the host).
- gopass uses the **age backend**. The age identity lives on a USB key
  (`/dev/disk/by-label/AGE`), symlinked to `~/.config/gopass/age/identities`.
  The store is a git repo cloned from `git@github.com:tdesaules/gopass.git` to
  `~/.local/share/gopass/stores/root`.
- The age agent is **not** locked at boot anymore: a fresh agent holds no
  identities, so the former `ExecStartPost` lock was a no-op security-wise, and
  any pre-insertion `gopass` call would unlock-and-fail during recovery,
  leaving the agent stuck unlocked-but-empty. Note `gopass age agent unlock`
  on ≤ 1.16.1 is itself buggy (sets `locked=false` without loading identities,
  gopasspw/gopass#3430) — avoid calling it. On AGE key insertion the
  `gopass-age-usb-handler` runs `~/.local/bin/gopass-age-selfheal`, which
  locks the agent if it is unlocked-but-empty so the next access takes the
  working recovery path. If prompts repeat on every call, run
  `gopass-age-selfheal` (or `gopass age agent lock`) once.
- **Passphrase caching**: the agent caches the *unlocked identity* in memory
  (not the passphrase). `age.agent-timeout` (in `dot_config/gopass/config.tmpl`,
  7200s = 2h) is an **idle** timeout — each successful `gopass show` resets the
  timer, so regular use keeps the cache alive indefinitely. The cache is purged
  by: **AGE USB key removal** (the `gopass-age-usb-handler` polls the device
  in-process and locks the agent + removes the identity symlink), the idle
  timeout, and agent restart / host shutdown (a fresh agent starts empty).
  Screen
  lock and suspend do **not** purge the cache in this setup. Do **not** enable
  `age.usekeychain` (would persist the passphrase across reboots via the OS
  keyring).
- Changing `agent-timeout` takes effect on the next agent unlock (the value is
  pushed to the running agent via `set-timeout`); run `gopass age agent lock`
  once after the change to activate it immediately.
- **Expected cache behavior (spec)**: one pinentry prompt after each lock, then
  the agent serves every decrypt until the idle timeout or a lock event.
  Prompts on *every* `gopass` call = bug, not design.
- **gopass ≤ 1.16.1 is buggy** (fixed upstream, unreleased): gopasspw/gopass#3509
  (SSH identities from `~/.ssh` are included in `SendIdentities`, can't be
  re-parsed by the agent, and Go map iteration order makes it a coin flip) +
  #3488 (an empty-but-unlocked agent never self-heals → prompt on every call,
  even with the correct passphrase). **Workaround 1**: `GOPASS_SSH_DIR` in mise
  `[env]` points to `~/.config/gopass/no-ssh` (contains an empty `.ssh/`, see
  `dot_config/gopass/no-ssh/`) so gopass scans zero SSH identities and only the
  native identity reaches the agent. **Workaround 2**: `gopass-age-selfheal`
  (`dot_local/bin/executable_gopass-age-selfheal.tmpl`) probes the agent and
  locks it when it is unlocked-but-empty, so the next access recovers; it is
  invoked by the USB handler on key insertion. **Remove both once a gopass
  release ships #3488 + #3509** (check release notes > v1.16.1 / v1.17.0-rc.2).
- gopass binaries run through mise shims:
  `~/.local/share/mise/shims/gopass`. All systemd unit `ExecStart` lines use this path.

## GitHub API rate limits

- DMS externals use pinned tags, so applying them no longer resolves latest
  releases through the GitHub API. CI checks release assets with a GitHub token.
- Exporting `GITHUB_TOKEN` for a command also covers `mise ls-remote` and
  `github:` backend calls. The current mise template does not provision it.
- The `usage-specs` external uses a static archive URL and doesn't hit
  the rate limit.

## mise

- Global tool list: `dot_config/mise/private_config.toml.tmpl`. Almost every CLI is a `github:*`
  backend tool. Add new tools there with an exact release version.
- `[settings.github]` has `github_attestations = false` — disables GitHub artifact
  attestation verification (sigstore TSA bug in mise, causes install failures for `github:*` tools).
- `minimum_release_age_excludes = ["github:tdesaules/pinentry-dms"]` — exempts that tool
  from the minimum release age gate.
- Scripts to run after tool changes:
  - `run_once_after_01-mise.sh.tmpl` — runs `mise install --yes` once.
  - If a tool needs systemd/shim refresh, add a `run_onchange_*` script with the file hash.
- Env vars for mise live under `[env]` in the same config. Use `redact = true` on secrets
  so `mise env` doesn't leak them. Example pattern if adding one:
  `GITHUB_TOKEN = { value = "{{ gopass \"...\" | trim }}", redact = true }`

## systemd / containers

- User units: `dot_config/systemd/user/*.service.tmpl` → `~/.config/systemd/user/`.
  `run_onchange_after_01-systemd.sh.tmpl` derives its inventory from this source
  tree and never enables unrelated user units. Failed operations fail apply.
- The inventory covers `.service`, `.socket`, `.path`, and `.timer` sources.
  Extend the template predicate before adding `.mount` units.
- Quadlet containers: `dot_config/containers/systemd/*.container.tmpl` + `ai.network`.
  Containers targeting `default.target` are explicitly enabled and restarted.
  For `graphical-session.target`, Quadlet generates the link and apply starts
  the service only in an active desktop session. No `[Install]` means reload only.
- Unit and Quadlet hashes are generated with their inventories. Add explicit
  hashes for shared templates, networks and data dependencies.
- Quadlet images follow `latest` and are pulled by Topgrade using Podman.
  Restart their services manually to use new images. No `AutoUpdate=registry`:
  the systemd onchange script disables the previously managed
  `podman-auto-update.timer` on apply.

## Renovate

- Ten Distrobox apps and two DMS plugins are pinned in `.chezmoidata/apps.yaml`
  and `plugins.yaml`. Preserve the `# renovate: depName=...` annotations.
- `renovate.json` is repo config; the shared catalog action provides runner settings.
- Daily maintenance uses `BOT_APP_ID` and `BOT_APP_PRIVATE_KEY`, generating its
  own repository-scoped installation token. No PAT or automerge.
- Branch-push CI validates Renovate and checks assets using rendered chezmoi templates.
  If upstream changes an asset naming convention, update the template too.
- Renovate's mise manager tracks exact versions in `dot_config/mise/private_config.toml.tmpl`.
  DNF/OS, OpenSCAD snapshots, branch externals and models
  retain their existing update strategies.

## CI and release contract

- `.github/workflows/{main,release,maintenance}.yml` own the three event chains.
- `main` works from changed files; release qualifies the complete source independently.
- This source-only repository declares image builds empty. Qualification uses
  native AMD64/ARM64 runners for releases; development runs on AMD64.
- The initial `1.0.0` exists. Release preparation is manual through
  `workflow_dispatch` on `main`, with no inputs or initial-version override.
  Git-cliff computes the version automatically; the tag triggers publication.
  Development CI never dispatches release preparation.
- Helpers and regression tests live in `.github/scripts/`. Custom operations
  use SHA-pinned Docker actions from `tdesaules/github-actions`; do not recreate
  action wrappers here. `.github/CI.md` documents the pins and event gates.
- Security findings/tool errors remain advisory; functional failures and missing
  qualification receipts block release.

## distrobox

- Zen Devoteam reuses the former Work profile at `~/.zen/work` to preserve
  browsing data. Zen Thales uses `~/.zen/thales`; both launch with `--no-remote`
  and distinct window classes in the shared `zen-distrobox` container.
- All three Zen profiles share `.chezmoitemplates/zen/` and `.chezmoidata/zen.yaml`:
  fixed Nord Dark surfaces, Frost controls, and small Aurora accents (Perso green,
  Devoteam orange, Thales purple). Fonts are Geist (the registered name of Geist
  Sans), Geist Mono and Comfortaa 600. Do not restore separate copied stylesheets.
  Scope content CSS to browser-owned pages, excluding web `about:blank`/`srcdoc`
  frames. See `.github/ZEN-THEME.md` for sources and isolated browser verification.

- Niri Tonic Files uses a dedicated Fedora 45 box (runtime pinned in
  `.chezmoidata/apps.yaml`), with GTK 4, Node.js and both cloud adapters.
  Its release archive is SHA-256 checked and extracted to `/opt/niri-tonic-files` inside
  the container; Filen dependencies use `npm ci --omit=dev --ignore-scripts`.
  Distrobox exports the upstream desktop entry, icon and CLI wrapper. The
  container launcher prioritizes system binaries over host mise runtimes.
  The shared `~/.config/niri-tonic-files/config.yaml` is never seeded or overwritten.
- Niri Tonic Viewer shares the Files box, with Poppler and ImageMagick.
  The upstream repo is plural (`niri-tonic-viewers`), the archive and binary singular.
  `niri-tonic-viewer-associations` derives private GIO defaults from the desktop
  entry. Only the Files launcher adds those XDG directories to the search path.
- `dot_config/distrobox/distrobox.ini.tmpl` assembles containers via
  `distrobox assemble create --file ...` in `run_onchange_after_04-distrobox.sh.tmpl`.
  Add a hash line in that script for every new `.desktop.tmpl`, `distrobox.ini.tmpl`,
  or `dot_config/containers/containers.conf`.

## Scripts needing sudo or interaction

- `run_once_before_01-ssh-keygen.sh.tmpl` — generates ed25519 SSH key (gated on `is_ssh`).
- `run_once_before_02-gopass-bootstrap.sh.tmpl` — **interactive**: installs gopass+gh via
  mise, does GitHub OAuth (QR code on terminal), mounts AGE USB key, clones gopass store,
  prepares the age agent's locked recovery path. Reads passphrase from `/dev/tty`.
  Runs only on first init.
- `run_onchange_after_02-age-usb.sh.tmpl` — deploys udisks2 mount_options.conf to system
  path (**needs sudo**).
- `run_onchange_after_05-qemu-bridge.sh.tmpl` — deploys QEMU bridge network config +
  firewall rules (**needs sudo**).
- `run_onchange_after_06-beszel-agent.sh.tmpl` — sets up Beszel monitoring agent via API
  calls to local hub (`localhost:8090`).
- `run_onchange_after_09-orcaslicer-udev.sh.tmpl` — deploys the 3D-printer serial udev
  rule (`90-orcaslicer-3dprinter.rules`, `/dev/ttyACM*` + `/dev/ttyUSB*` access) to
  `/etc/udev/rules.d/` and reloads udev (**needs sudo**). Driven by
  `dot_config/udev/rules.d/90-orcaslicer-3dprinter.rules` + `.chezmoidata/udev.yaml`.

## Pi and OpenCode

- Skills are deployed from the root of `tdesaules/skills` into
  `~/.agents/skills` by an exact archive external (24h refresh).
  Repository documentation is excluded; skill resources are preserved.
  Pi and OpenCode discover this directory automatically. Use `chezmoi apply -R` to
  fetch changes immediately. The old `~/.local/share/skills` clone is unmanaged.
- Both clients' global `AGENTS.md` files use `.chezmoitemplates/agent-instructions.md`.
  Keep client-specific preferences and authentication separate.
- Provider config: `dot_config/opencode/private_opencode.json.tmpl`. Native V2
  policies allow only `openai`; credentials are managed externally.
- GPT-6.3 Astra has explicit model limits. V2 ignores the old `whitelist`
  fields: model overrides are not an allowlist. Hide individual unwanted models with the
  documented `disabled` field; do not invent a model policy or wildcard field.
- Terminal defaults are merged by `dot_config/opencode/modify_private_cli.json`,
  preserving other UI preferences. `.chezmoiremove` retires the old `tui.json`.
- The `opencode-claude-auth` plugin (removed in OpenCode 1.3.0) is no longer
  referenced. Anthropic Pro/Max OAuth routing is not supported per Anthropic ToS.

## Local model downloads

- `dot_local/bin/private_executable_pull-hf-models.tmpl` downloads Hugging Face
  models listed in `dot_config/models/config.kcl.tmpl` to
  `~/.local/share/huggingface/models`, using the mise-provided `hf`, `kcl`, and `jq`.
- Topgrade runs `pull-hf-models`. This downloader is independent of the retired
  Lemonade / Open WebUI / Open Terminal stack.
- It reads its HF token from gopass at runtime, serializes downloads, links the
  actual returned snapshot and preserves old models after any download failure.
  Do not prune snapshots inside retained repositories: deployed links may still
  reference them.
- `.chezmoiremove` removes the retired stack's deployed configuration and launchers;
  `run_once_before_03-retire-lemonade.sh.tmpl` stops its user services first.
  Existing Podman volumes and downloaded models are preserved.

## llama.cpp

- `.chezmoidata/llama.yaml` defines five AtomicChat models on one digest-pinned
  Vulkan server image, with independent services and five slots per service:
  - Nanbeige4.3 33B: AD-Q4_K_M, localhost 50501, 64K per slot.
  - Qwen4 35B A3B Uncensored: AD-Q4_K_M, localhost 50502, 32K per slot.
    Keep both shards together and pass only shard 1 to `--model`.
  - Ripple 65B Preview: AD-Q4_K_M, localhost 50503, 128K per slot.
  - Inkling2 Mini Uncensored: AD-Q4_K, localhost 50504, 32K per slot.
  - Nanbeige4.3 3B: AD-Q4_K_M, localhost 50505, 8K per slot.
  All use Q8 KV cache and flash attention to reduce cache memory use.
- Model wrappers merge their overrides with `llama` defaults using a deep copy.
  Shared implementations live in `.chezmoitemplates/llama-*` and `llama.desktop.tmpl`.
  Each model has a distinct launcher, toggle lock, tray ID, port and container name.
- `dot_config/models/config.kcl.tmpl` downloads Nanbeige, Qwen, Ripple and Inkling.
  Qwen and Inkling have vision projectors;
  Nanbeige and Ripple are text-only. The downloader removes the retired Ornith,
  Unsloth Qwen and Muse files and caches during orphan cleanup.
  `run_once_before_04-replace-llama-models.sh.tmpl` stops the old services;
  `.chezmoiremove` removes their launchers, trays, icons and Quadlets.
- The shared Quadlet mounts the whole models directory read-only,
  including `.hf-cache` so the downloader's relative symlinks resolve.
- No `[Install]`: start/stop on demand through each model's Dank launcher.
  The toggle checks model/projector files and waits for `/health` silently on startup
  (errors still notify); it does not download models.
- Each `*-tray.service` is wanted by its server and stops with it (`BindsTo`/`PartOf`).
  Left-click does nothing. Right-click shows the model's connection address,
  `Open Chat` and `Stop`. The tray makes no health requests. The former standalone
  Quickshell health panel is removed.
  The tray uses `/usr/bin/python3`, system PyGObject/Gio and GdkPixbuf,
  not mise Python. It re-registers when the tray watcher restarts.
- Launchers, notifications and trays use each model's Nord color from `llama.yaml`;
  all five icons share the outline in `.chezmoitemplates/llama-icon.svg.tmpl`.
- Context fitting is disabled to prevent silently reducing the requested capacity.
  Vulkan reports about 79 GiB accessible on this Strix Halo host, including shared
  memory (the kernel reports 32 GiB dedicated VRAM). Keep KV offloading enabled;
  Nanbeige 33B's dense attention requires about 34 GiB of Q8 KV for five 64K slots,
  in addition to weights; its advertised 512K context is not the deployed capacity.
  Validate memory use and `/props` after changing context, parallelism, or backend.

## Verify before commit

- `chezmoi diff --source <repo>` — preview rendered changes against `$HOME`.
- `GITHUB_TOKEN="$(gopass show -o ...)" chezmoi apply --source <repo>` — apply
  (unlocks gopass+rate limit).
- Do NOT run `gsub`/`sed` over templates expecting rendered output — they contain
  chezmoi `{{ }}` directives that must be preserved.

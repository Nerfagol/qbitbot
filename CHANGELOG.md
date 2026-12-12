# Changelog

## Unreleased

## 0.5.1 — 2026-12-12

- Refresh the Alpine OpenSSL pins in all four source-built images and the Python
  package pins in the qBittorrent image after Alpine retired the previous revisions.
- Update BusyBox in the bot, qBittorrent, and Jackett images, and SQLite in the bot image.

## 0.5.0 — 2026-12-01

- Allow authorized users to send a `.torrent` attachment to the bot in a private
  Telegram chat and confirm it for download in qBittorrent.
- Refresh pinned Alpine packages in the qBittorrent and FlareSolverr images.
- Refresh the OpenSSL pins to Alpine `3.5.9-r2` in all four images.

## 0.4.2 — 2026-11-22

- Update the OpenSSL libraries in all four container images to Alpine
  `3.5.9-r1`. The bot uses the fixed libraries during wheel builds and at runtime.
- Update FlareSolverr's `libfontenc`, `libxml2`, and GnuTLS packages. Encode
  proxy strings as JSON literals in the Chromium extension to address
  [GHSA-c52x-qhrp-8qqp](https://github.com/FlareSolverr/FlareSolverr/security/advisories/GHSA-c52x-qhrp-8qqp).
  The image smoke test now verifies credential round-tripping alongside browser
  JavaScript rendering and strict TLS.

## 0.4.1 — 2026-11-17

- Update the bot's build/runtime Kerberos libraries to1.22.3-r0 and Jackett to
  0.24.3078 with bundled .NET/ASP.NET9.0.23 and WebUtilities2.3.14 after new
  vulnerability findings in the scheduled image scan.

- Give detached Chromium streams durable `/dev/null` endpoints instead of pipes
  whose readers exit with the launch helper. Add a real-process regression for
  `SIGPIPE` and blocked startup output while retaining browser JavaScript and
  strict TLS checks. Chromium and its matching driver remain inside the image;
  no host Chrome installation is required.

- Group runtime images under one GHCR package with component-prefixed companion
  tags. Add digest-preserving consolidation of0.4.0 and guarded, explicitly
  approved legacy cleanup; keep separate containers, state and service isolation.

- Keep generated disposable integration credentials in explicit Compose subprocess
  environments; fixture env/override files no longer store their values.

## 0.4.0 — 2026-11-07

- Add tag-triggered, exact-commit CI-gated GHCR publishing for the bot and patched
  qBittorrent/Jackett/FlareSolverr images on Linux amd64, with version/source
  labels, immutable version tags, pre-upload scans and registry Compose overlays.

- Warm configured Jackett sources with one empty API-key search per container
  start, before bot readiness. No periodic warm-up, helper retries or bot-restart
  trigger. Keep full-source user searches and dashboard authentication unchanged.

- Make repeated `/health` commands visibly acknowledge the refreshed card and
  reply to its message, including after a restart. Retain one durable card,
  hourly updates, explicit pinning and English/Russian acknowledgements.

- Refresh the README quick start and CI badges, align English/Russian source-build
  upgrades, and document version/tag preparation for the next release.

- Add CodeQL Python analysis, redacted full-history/source secret scans, PR
  dependency review and weekly GitHub Actions updates through Dependabot.
  Keep the existing complete Python lock and four-image vulnerability gates.

- Patch image-build Expat, Python and zlib vulnerabilities; update Jackett to
  0.24.3025 with bundled .NET 9.0.22. Pin patched zlib in both bot build stages
  and Expat/zlib in FlareSolverr, including cached-build invalidation. See
  [image inputs and verification](docs/deployment/images.md).

- Patch curl/libcurl to8.23.0-r0 in qBittorrent/Jackett image builds after the
  recurring audit detected new advisory records. Report every image scan even
  when one fails, retaining the strict failing exit status and no suppressions.

- Extract independently configured qBittorrent/Jackett clients and shared search
  results. Separate explicit environment/startup/application construction from
  inert handler imports, preserving commands, access checks and HTTP protections.

- Install the bot as a wheel from src/qbitbot/, with standard project metadata,
  explicit locale/license inclusion and version ownership in pyproject.toml.
  Add offline wheel/sdist/private-file checks and editable development setup;
  keep the build backend outside the final runtime image.

- Consolidate image recipes/optional Compose files under deploy/, templates under
  config/, dependency locks under requirements/, and historical/agent/license docs
  under their owning folders. Preserve root Compose behavior; bot-only commands
  now require --project-directory . with deploy/compose.bot-only.yaml. Tighten
  build-context exclusions and verify private descendant rejection with synthetic
  directory-context canaries.

- Add an optional hardened FlareSolverr build/Compose overlay, strict TLS/error-page
  checks, isolated browser smoke verification and recurring vulnerability scans.

- Support an optional validated qBittorrent Host header for existing installations
  whose allowed Web UI host differs from their reachable Docker service address.
  Authentication/redirect protections and HTTPS certificate verification remain.

- Harden the public container stack: non-root/read-only bot on a minimal Alpine
  base, resource/capability restrictions, explicit offline state-permission
  migration, and patched derived service images. Add DNS-pinned HTTP destination/
  redirect checks, decoded response limits and recurring security CI.

- Refresh Python dependencies and pin Python 3.12.15; exclude build-only pip from
  the runtime image. Update bundled qBittorrent to 5.3.0.
  Support their HTTP 204 authentication/add responses alongside older 5.x APIs.
  Local verification and residual configuration limits are recorded in
  [the current hardening review](docs/archive/security/security-hardening-2026-10-24.md).

- Organize runtime code and catalogs under `src/qbitbot/`, with maintenance commands in
  `src/qbitbot/cli/`. After installing the package, start with `python -m qbitbot`; setup and
  backup commands now use `python -m qbitbot.cli.setup_check` and
  `python -m qbitbot.cli.backup_state`. Compose starts the new entry point automatically.
  Bot behavior, environment settings and persistent state formats remain unchanged.

## 0.3.0 — 2026-09-27

First public release, with independent source history and no deployment configuration.

- Bundled bot/qBittorrent/Jackett Compose installation and bot-only mode; pinned images, validated settings and safe bilingual setup checks. Controls require qBittorrent 5.x; tested with 5.1.2.
- English/Russian menus, search/filter/release details, numbered Downloads controls, progress/completion messages and hourly health cards. Language choices persist separately from watch state.
- Explicit download and torrent-plus-files deletion confirmation, owner-bound callbacks and allowlisted shared-library access.
- Restart-safe subscriptions and queued notices, online SQLite backups, retained-state code rollback and deliberate snapshot restore.
- Bilingual setup, troubleshooting and recovery guides; synthetic previews and pinned CI.

Verified: 539 offline tests, Compose credential/path checks, isolated real service APIs,
fresh installs, both-language handler flows, outages, restart, rollback and new-volume
restore on Linux amd64. Independent review findings were fixed and regression-tested.
Public history/source and image layers passed privacy scans with only a reviewed
upstream public signing fingerprint exception in the artifact audit.

Post-release verification (2026-09-27): operator-confirmed live Telegram acceptance
on a Linux amd64 NAS covers both languages, search/download controls, completion
messages, restart recovery and health-card interaction. See
[acceptance scope](docs/archive/acceptance-v0.3.0.md).

Limits: other architectures are not verified. Notifications may repeat after a crash. No
prebuilt registry image, Telegram torrent-file upload or media-app integration is included.

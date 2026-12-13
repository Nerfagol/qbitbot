# Container inputs

## v0.5.1 source-build snapshot

These Linux amd64 inputs correspond to the [v0.5.1 release source at
`f58ed12`](https://github.com/Nerfagol/qbitbot/tree/f58ed12ce7acf28cc5a1cc1eba193cb4544af8e3/deploy/docker).
The linked recipes show the full upstream digests in their `FROM` lines.

| Component | Upstream version and recipe |
| --- | --- |
| Bot | [Python 3.12.15 on Alpine 3.24](../../deploy/docker/bot.Dockerfile) |
| qBittorrent | [LinuxServer 5.3.0](../../deploy/docker/qbittorrent.Dockerfile) |
| Jackett | [LinuxServer 0.24.3078](../../deploy/docker/jackett.Dockerfile), with .NET 9.0.23 and WebUtilities 2.3.14 |
| FlareSolverr | [FlareSolverr 3.5.2 and Python 3.11.17 on Alpine 3.24](../../deploy/docker/flaresolverr.Dockerfile) |

Explicit Alpine package pins in those recipes:

- All four use `libcrypto3` and `libssl3` at `3.5.10-r0`.
- The bot, qBittorrent, and Jackett use `busybox`, `busybox-binsh`, and
  `ssl_client` at `1.37.0-r32`. The bot also uses `krb5-libs` at `1.22.3-r0`
  and `sqlite-libs` at `3.54.1-r0` in both build stages.
- qBittorrent and Jackett use `brotli-libs` at `1.2.1-r0`, `musl` and
  `musl-utils` at `1.2.6-r3`, and `curl` and `libcurl` at `8.23.0-r0`.
- qBittorrent uses `python3`, `pyc`, `python3-pyc`, and
  `python3-pycache-pyc0` at `3.14.11-r0`.
- The bot, qBittorrent, and FlareSolverr use `zlib` at `1.4-r0`.
  qBittorrent and FlareSolverr use `libexpat` at `2.11.0-r0`.
- FlareSolverr uses `libfontenc` at `1.1.10-r0`, `libxml2` at
  `2.13.9-r5`, and `gnutls` at `3.8.14-r0`. Its recipe upgrades
  Alpine packages at build time and installs Chromium and its matching driver.

On 2026-12-12, the [v0.5.1 publisher run](https://github.com/Nerfagol/qbitbot/actions/runs/49030919047)
passed vulnerability and secret scan gates on the four release images. The
[release manifest](https://github.com/Nerfagol/qbitbot/releases/tag/v0.5.1)
records their image digests. Source rebuilds resolve packages against Alpine's
then-current indexes. Rebuild and rescan to verify new images.

## Service image behavior

Both service images contain `/usr/bin/curl`, verified in network-disabled temporary
containers. Readiness checks use that client without credentials. Jackett in-container
updates are disabled. Record full-stack verification separately; image selection is
not evidence that every supported platform has been tested.

The derived Jackett image also includes an opt-in native s6 startup oneshot
(`JACKETT_WARMUP_ON_START=1`, enabled by bundled Compose). It waits for the
service's readiness notification, privately reads the existing local API key and
makes one empty API-key search across configured indexers within a bounded budget. It installs no
packages or schedules at runtime. Its health helper gates on completion for the
current container boot, then probes only the Dashboard. See [operation and
limits](../troubleshooting.en.md#slow-first-search). Verify native startup and
restart behavior with `python integration/jackett_startup.py --image <image>`;
this uses synthetic loopback HTTP in a network-disabled namespace.

Re-resolve and test deliberately before changing these pins. Upstream image/platform
availability does not establish qbitbot support on that platform.

The bot uses UID/GID 1000:1000. See [runtime restrictions and offline migration](container-hardening.md)
and the [dated security review](../archive/security/security-2026-10-24.md) for verification and scope.
See the [FlareSolverr guide](flaresolverr.md) for its build, setup, and security limits.

## Historical scan and maintenance records

Package versions and scan results below describe the builds reviewed on those dates.

### curl security maintenance — 2026-10-26

Both LinuxServer-derived service recipes additionally pin curl/libcurl8.23.0-r0.
The scheduled scan on unchanged source e66c5b8 began reporting48 curl/libcurl
records (two high; package duplicates included) in the qBittorrent image. curl
upstream lists8.23.0 as fixing the affected range, including CVE-2026-92392.
Application versions/upstream digests remain unchanged. Fresh Trivy scans of all4
candidate images report zero findings with the2026-10-26 database, no ignores.
The scan loop now continues after findings to report every image, then fails if
any scan failed. Existing deployments require a separate image update; changing
these recipes does not mutate already running containers.

References: [failed scheduled run](https://github.com/Nerfagol/qbitbot/actions/runs/40329899239),
[curl advisory](https://curl.se/docs/CVE-2026-92392.html).

### Expat, Python and .NET security maintenance — 2026-11-07

The [security run on 0515b13](https://github.com/Nerfagol/qbitbot/actions/runs/42314915135)
passed bot/FlareSolverr scans and browser smoke checks, but reported 16 qBittorrent
OS records and two Jackett .NET records (one each in server/updater manifests).
The workflow itself was correctly enforcing the existing vulnerability gate.

The qBittorrent recipe now additionally pins libexpat2.10.0-r0 and the complete
Python3/pyc package family at3.14.10-r1. A fresh local baseline scan also reported
a zlib record, addressed by the explicit zlib1.4-r0 pin. These are image-build
updates; no package installation or state migration runs at application startup.
The bot's Python3.12 runtime and reviewed Python dependency locks are unchanged.

Jackett's old self-contained .NET9.0.21 runtime cannot be repaired by updating
Alpine's Brotli library. The upstream image is now digest-pinned to Jackett
0.24.3025-ls29, which bundles .NET9.0.22 in the server and updater. See the
[Microsoft advisory](https://github.com/advisories/GHSA-p3jp-9v83-76w9).
The full existing scan gate remains enabled without ignores or severity changes.
Updating these build inputs does not update an existing deployment automatically.

The newer2026-11-07 database additionally flags zlib in the pinned bot base and
Expat/zlib in an existing cached FlareSolverr build. Both bot build stages now
pin zlib1.4-r0; FlareSolverr explicitly pins libexpat2.10.0-r0 and zlib1.4-r0.
These declared inputs also invalidate the affected old cached build layers.

Local verification with checksum-pinned Trivy0.76.1 and database updated
2026-11-07T12:52Z reports zero records in all four rebuilt images, without
suppression. All633 offline tests/checks, disposable API/restart/rollback checks,
fresh EN/RU stacks, outage/bot-only/backup recovery and browser JavaScript/invalid
TLS tests passed. Hosted results for the repair commit must be verified separately.

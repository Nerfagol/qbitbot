# Project Memory

## Architecture

Watch subscriptions and pending notices use SQLite schema v1; health cards use a
separate sibling database. Search and dashboard action sessions are ephemeral.
Control handlers are sequential; slow search/add work runs once per user in background.
Manual `.torrent` attachments are accepted in private chats from allowlisted users.
The latest prompt per user keeps only Telegram file metadata and expires after 15
minutes. Fetch only after consuming its owner/chat/message-bound confirmation.
Manual and Jackett additions share qBittorrent hash checks and watch enrollment.

## Conventions

Verify additions by metainfo hash, not title/list position. Only completed data in a
seeding/upload state counts as finished. Notice delivery is at least once across crashes.
Test tokens and fixture IDs are deliberately synthetic. Preserve required attribution.
File completed implementation plans under `docs/archive/plans/` and link them
from the archive index. Preserve their original commands and results.

## Environment

Use Python 3.12 and the pinned development lock. Container tests create their own
internal networks/volumes; they never connect to a personal deployment.

## Language persistence

Preferences live in a separate `.preferences.sqlite3` sibling of the watch DB.
Detected language and explicit overrides are persisted separately. Resolve the owner
when rendering; never translate a queued notice again during delivery retries.
See `docs/development/localization.md` for rendering boundaries.

## Recovery

`qbitbot.cli.backup_state` snapshots SQLite through its online API and rejects existing
destinations. Each DB is individually consistent; stop the bot for a quiet point
across all three. Ordinary code rollback retains current state. Snapshot restore
is separate and may replay notices. See bilingual backup guides for name mapping.

For bundled GHCR upgrades and rollbacks, stop the bot, select/pull the images,
and start and wait for the service containers before running the authenticated
setup check. Run that check with `--no-deps` and start the bot only on success.
Keep all overlays and the project name consistent across the entire sequence.

## Public security reporting

Use the repository's GitHub private vulnerability-reporting form linked from
`SECURITY.md`. GitHub's repository API confirmed that private reporting was
enabled on 2026-12-13.

## Public release baseline

`v0.3.0` is the first public release; qBittorrent 5.x is required for controls
(v0.3.0 bundled 5.1.2; the current local candidate bundles 5.3.0). Release CI accepts Linux amd64 and uses only
synthetic Telegram transport. The operator confirmed live acceptance of the exact
v0.3.0 release on Linux amd64 on 2026-09-27, including completion delivery and normal
restart recovery; see `docs/archive/acceptance-v0.3.0.md`. This does not certify ARM or later
source revisions. Crash-time notification duplicates remain an expected limitation.

## Source layout and rollback fixtures

Runtime and catalogs live together in `src/qbitbot/`; see the layout guide for commands.
`bot.env` and relative state paths still resolve from the working directory, not the
package directory. The Docker working directory remains `/app` with state in `/state`.
The public recovery harness deliberately loads top-level `watch_store` only for its
historical `7267bcd` reader; current code uses `qbitbot.watch_store`. Keep that distinction
when editing rollback tests.

## Current local security candidate

- Runtime dependencies retain the reviewed 2026-10-24 pins (anyio 4.14.2,
  certifi 2026.10.19, idna 3.15, requests 2.33.0, urllib3 2.8.0); pytest 9.0.3
  includes Pygments 2.21.0. Fresh pip-audit/dependency checks report no findings.
- Docker/CI Python is 3.12.15; the current bot base is digest-pinned Alpine3.24.
  Build-only pip is removed. Bot UID/GID1000, read-only app, temporary scratch,
  no capabilities/privilege escalation and resource limits apply in both modes.
- Existing state needs explicit offline backed-up UID1000 migration, never a
  startup chown. See docs/deployment/container-hardening.md. Old root rollback
  images can create root-owned journals: recheck permissions before upgrading.
- Bundled qBittorrent5.3.0/Jackettv0.24.3078 use derived images with pinned Alpine
  package fixes during build. Upstream init privileges are retained.
  Runtime/setup support both HTTP204 empty and legacy200/Ok. responses.
- http_safety.py pins connections to validated DNS answers, with only configured
  Jackett origin allowed private addresses; rejects private mappings/site-local/
  multicast and unsafe redirects, disables proxy/netrc/eager redirect buffering,
  and caps decoded search/capability bodies. qBit auth redirects are disabled too.
- Initial hardening verification: 609 offline tests/checks, all609 also under
  non-root/read-only/network-disabled Alpine, plus API/recovery/fresh EN/RU checks.
  The subsequent existing-service connection fix passes621 offline checks and
  actual authorized amd64 NAS readiness/native-menu/restart/state checks.
- Optional QBIT_HOST_HEADER retains an existing service's allowed Host while
  QBIT_URL uses a reachable Docker route. Runtime/setup share validated authority
  handling; never disable Host/CSRF/authentication or TLS verification to connect.
  This changes HTTP Host only; TLS verifies the hostname in QBIT_URL.
- Trivy0.76.1 DB2026-10-24: all3 current candidate images have zero vulnerability
  records. LSIO root-init and absent Dockerfile HEALTHCHECK remain configuration
  findings; no dummy liveness check or vulnerability suppressions are used.
  HTTP timeouts remain per-operation, not a total deadline. See the dated
  docs/archive/security/security-hardening-2026-10-24.md for scope and limits.
- Security CI now audits dependencies and the3 base images plus optional FlareSolverr on changes/weekly, using a
  checksum-pinned scanner. Published in commit2cfd466; actual GitHub CI results
  have not been verified by the structural review.

## Optional FlareSolverr

The bundled-stack overlay builds official3.5.2 source on pinned Python3.11.17/
Alpine3.24 with matching Chromium/driver, updated CA/urllib3 and no installer.
Asserted patches preserve strict TLS and reject Chromium internal error pages.
API is unpublished on a Jackett-only network; UID1000/read-only/caps/NNP/limits
apply. Browser upstream no-sandbox remains a limitation; document this openly.
Synthetic browser JavaScript and selfsigned-TLS negative checks pass on amd64;
public-source rebuild scan reports zero records with the2026-10-24 database.
See docs/deployment/flaresolverr.md. No private deployment data belongs here.

## Alpine package pins

When a pinned package disappears, check all exact image pins against Alpine's
current v3.24 main and community indexes for x86_64 and aarch64. Fixing the
first package error can expose another unavailable revision. qBittorrent pins `python3`, `pyc`, `python3-pyc`, and
`python3-pycache-pyc0` to the same revision. Keep the `libexpat` pin aligned
across qBittorrent and FlareSolverr. A base image digest freezes the image,
while `apk add --no-cache` resolves packages against the current index.

## Container security updates, 2026-11-22

All four image recipes pin Alpine `libcrypto3` and `libssl3` to `3.5.9-r1`,
including the bot wheel-build stage. The FlareSolverr recipe also pins
`libfontenc=1.1.10-r0`, `libxml2=2.13.9-r3` and `gnutls=3.8.14-r0`.
The derivative addresses GHSA-c52x-qhrp-8qqp with an asserted build patch
that JSON-encodes proxy strings before inserting them into the extension
script. Keep the port numeric and use the image smoke test to verify literal
credential round-tripping alongside browser startup and strict TLS.

QNAP Compose 2.29.1-qnap2 accepts `--pull never` on `up` and rejects `--pull`
on `run`.
Use `run --rm --no-deps -T` with a verified local tag and closed stdin for the
one-off readiness probe.

## Detached Chromium launch maintenance, 2026-11-17

Post-merge security44173994627 failed twice on Chromium startup despite clean
scans; PR checks passed. Chrome/driver156.0.8078.79 are already inside the image;
host Chrome is irrelevant. Bundled UC defaults to detached launch with PIPE
streams whose reader dies with its helper. A deterministic installed-launcher
test reproduces SIGPIPE(-13) on synthetic startup output; exact-anchor build
patch browser_process.py switches all3 streams to DEVNULL. Regression and real
JavaScript/TLS smoke pass on the patched image. This proves the stream-lifetime
defect, not Chromium's unobserved original CI exit signal. Retain that distinction;
do not replace missing diagnostics with repeated retries or loosen runtime/TLS
restrictions. Hosted verification status belongs in progress.md/the linked PR.

## Contributor documentation placement

Agent notes live in docs/development/agent/memory.md and docs/development/agent/progress.md;
root AGENTS.md points to them. Pytest and Ruff share pyproject.toml. Preserve
root default Compose/tool entry points. All Dockerfiles/variants are in deploy/,
configuration templates in config/ and reviewed locks in requirements/.

## Structural review

The2026-10-24 report in docs/archive/reviews/structure-2026-10-24.md led to the
owner-approved deployment/documentation consolidation. The package/src and service-client/startup migrations are implemented. Preserve Compose project/volume
identity, root-relative inputs, restricted build contexts and rollback fixtures.

## Applied deployment/documentation layout

Root has8 visible entry files. deploy/docker owns all image recipes, deploy/ the
optional Compose variants, config/ templates, requirements/ unchanged lock closures,
docs/licenses/ notices, development/agent notes and archive/ historical evidence.
Use repository-root build contexts and `--project-directory .` for standalone
bot-only Compose; preserve checkout or explicit project name and existing volumes.
All3 migrated Compose configurations were compared against old resolved settings;
only intended Dockerfile path differences remain. See deploy/README.md for upgrades.
Runtime source lives under src/qbitbot with wheel installation and separate
service clients/explicit startup. The8-root count above describes phase1; packaging
retires VERSION, leaving7 visible root files.

Dockerignore parent exceptions can admit descendants: re-exclude children before
allowing exact runtime inputs. compose-check exercises actual directory filtering
with synthetic private/required files. Raw stdin tar contexts bypass Docker CLI
filtering; integration archives must retain their explicit input allowlist.

## Installed package migration (local, 2026-10-24)

Phase1 e9413e9 and packaging071c192 are published; all3 workflows passed
on071c192.
pyproject.toml is the single version source (still0.3.0) and declares the existing
exact direct requirements/Python3.12 series. src/qbitbot preserves runtime bytes
apart from the inert installed __version__ export. VERSION was removed.
Setuptools84.2.1 is pinned in metadata/build.lock/dev.lock and lives only in the
package build stage. Docker installs a wheel; no /app source or pip/setuptools.
Development requires make install-dev; existing python -m module commands remain.
Do not reintroduce checkout PYTHONPATH; historical rollback has explicit exceptions.
625 offline/artifact checks, Compose/context, real API/restart/rollback and fresh
EN/RU/bot-only/backup/recovery passed. New runtime Trivy and updated dev/build pip-audit
report zero known findings. Service clients/startup are now separately implemented.

## Service clients and startup

clients/qbittorrent.py owns narrow secret-safe config, authentication/session cache,
info/control/add protocols; clients/jackett.py owns bounded trusted-origin search/
parsing. search_results.py owns shared coverage data, reexported from search_ui.
app.py retains handlers/feature I/O boundaries and no longer reads configuration at
import. startup.load_runtime/configure_handlers/build_application explicitly load
and wire settings/clients/hooks; __main__ owns polling through startup.main.
Preserve one configured handler module per poller/process; no hot reconfiguration.
Input env is copied, injected values retain precedence, and unconfigured access
is denied. Keep client and metadata-origin settings aligned in synthetic fixtures.
631 checks, actual API/thread/controls/restart/rollback and fresh EN/RU/history/
bot-only/backup/recovery pass; runtime scan0, no changed dependency pins. No NAS or
production poller was touched. Publication status is tracked by Git/GitHub Actions.

## Kerberos and Jackett advisory maintenance, 2026-11-17

Scheduled security run43904459727 failed on unchanged8123fef: bot krb5-libs
1.22.2-r1 had21 findings; Jackett's application/updater manifests had7 records
across6 distinct CVEs. The local candidate pins krb5-libs1.22.3-r0 in both bot
stages and Jackett0.24.3078 at upstream digest6ff71f9c754a64190874851b726461b16e18b7680f237fd6eb9225a0622ec193,
with .NET/ASP.NET9.0.23 and WebUtilities2.3.14. Both rebuilt amd64 images scan
with0 records using Trivy0.76.1/DB2026-11-17;675 checks and compose-check pass.
The owner subsequently authorized publishing source, checking CI and merging.
Image publication was outside that package-update request; the owner later
authorized the NAS rollout recorded below. Published0.4.0 images remain unchanged.
Hosted verification is tracked in progress.md; no claim about current
exploitability is made.

## Authorized NAS security rollout, 2026-11-17

Owner authorized deploying the verified source3331911 after all4 main workflows
passed. Built/scanned3 labelled amd64 images and transferred them directly;
the public GHCR0.4.0 release was not overwritten or republished. Bot, Jackett and
FlareSolverr now run those candidates. qBittorrent's existing reviewed package
versions matched and its container/start time remained unchanged.
Offline verified SQLite/config backups and old images support rollback. Existing
state ownership, private bot configuration, project/mount/network identity and
security/resource limits are preserved. Exact image configs/layers/revisions,
installed source/catalog hashes, all3 database integrity/table counts, existing
torrent identities, authenticated readiness, Telegram identity/EN/RU menus and
absence of startup/polling-conflict markers passed. Live search/download/completion
acceptance remains manual. Private artifacts stay on NAS or /tmp, outside Git.

Docker inspect arrays can reorder environment entries and mounts without changing
values. Compare environment entries independently of ordering and mounts by
destination; optional HostConfig keys may be absent. A conservative first attempt
rolled back on an order-only comparison; the corrected verifier passed captured
settings and a fresh-backup retry completed. Jackett runs its configured one-time
warm-up on each container restart; no periodic warm-up or test torrent was added.

## curl advisory maintenance, 2026-10-26

Scheduled security run40329899239 on unchanged e66c5b8 found48 curl/libcurl records
in pinned qBit input8.22.0-r0, fixed in8.23.0-r0. Both service recipes now patch
curl/libcurl at build time without application/digest changes. Fresh all4 image
scans report0 with current DB. Loop scans all components despite findings and
retains failure status. No NAS rollout occurs as part of this repo/CI fix.

Solver3.5.2 executable startup only creates Chromium/reads user-agent; the old
README TEST_URL flag is unused. On readiness failures, retain sanitized startup/
resource diagnostics before cleanup. CI must scan images even if smoke fails,
but both smoke and advisory gates remain required. Timeout cause is not assumed.

## Additive CI security checks, 2026-11-06

Local workflows add checksum-pinned Gitleaks8.30.1 full-public-history and tracked
export scans (redacted output), PR dependency review across all scopes at low+
severity, Python CodeQL security-extended and weekly Actions-only Dependabot.
Only CodeQL's job grants security-events write; exclude Dependabot branch pushes
from CodeQL because uploads need its PR-event allowance. No automatic merges.
GitHub dependency graph/advanced CodeQL settings and merge protection need hosted
verification; custom requirements/*.lock remain covered by pip-audit. Direct
scanner downloads still need manual version/checksum upkeep. See releases.md.
Docker image publication is the owner's next separate phase, not implemented here.

## Image advisory maintenance, 2026-11-07

Hosted0515b13 checks/containers/CodeQL/secrets/Python audit passed; security correctly
failed on qBit Expat/Python and Jackett bundled.NET vulnerabilities. No solver
startup issue occurred in this run. The patched qBit recipe retains5.3.0 and
pins libexpat2.10.0-r0, zlib1.4-r0, Python3/pyc family3.14.10-r1 (r0 is no longer
in the Alpine index). Jackett upstream digestf235901dce0b… is0.24.3025-ls29 with
.NET9.0.22 in server/updater; Alpine Brotli updates cannot fix its bundled runtime.
New DB findings also require zlib1.4-r0 in both bot stages and explicit
libexpat2.10.0-r0/zlib1.4-r0 in FlareSolverr to invalidate vulnerable cached builds.
Keep build-only fixes, full scan severity gates and existing runtime restrictions.
See deployment/images.md for exact inputs; dated local/hosted evidence is in progress.md.

## GitHub Actions maintenance, 2026-11-07

Dependabot PR dependency review initially failed because Dependency graph was
disabled, independently of the image findings. Enabling repository vulnerability
alerts through GitHub's API also enabled the graph; its SBOM endpoint and real PR
dependency-review jobs then passed. Automatic security-update merging remains off.
Reviewed action updates use checkout7.0.1, setup-python7.1.0 and dependency-review5.0.0,
all full-commit pinned, with persist-credentials false and unchanged token scopes.
Merge commits preserve history and avoid Dependabot-authored squash/SARIF issues.
An intermittent solver Chrome-not-reachable startup failure occurred in a push
run while the same head's PR run passed. A single targeted job rerun passed;
do not treat that as a root-cause fix or weaken browser/TLS/scanner requirements.

## Authorized QNAP candidate rollout, 2026-11-07

Owner authorized deploying verified public9307ad8 before GHCR work. All4 candidate
images were scanned, transferred, verified and started with existing private
configuration, original projects/mounts and nonroot/read-only restrictions.
Offline SQLite/config backups and retained old images support rollback. Automated
NAS readiness, installed-source/catalog hashes, torrent identity retention,
database integrity, EN/RU native menus and controlled bot restart passed. Manual
Telegram search/download/completion/hourly acceptance remains separate and pending.
Keep private deployment artifacts on NAS or /tmp, never in Git.

Cross-engine image identity: newer Docker's local image ID may be an OCI manifest
ID while QNAP reports the image-config digest. Compare exported archive config
digest, rootfs layer diff IDs and revision labels instead of assuming IDs match.
After stopping a poller, QNAP's running-container listing can briefly lag its
stopped state. Boundedly wait for no state-volume writers, then also verify the
specific container's Running=false; never bypass this backup safety condition.
For bot-only NAS rollouts, verify the resolved Compose diff changes only the bot
image and retain the prior image and private configuration. Compare the companion
container IDs and start times after replacement to confirm their continuity.

## Health acknowledgement and search acceptance, 2026-11-07

Manual NAS testing exposed silent `/health` reopening: editing a saved older card
creates no current reply. Reopening now replies with localized acknowledgement
targeting that same card; durable ownership/token, hourly updates and pins persist.
PTB21.11.1 Message.reply_text converts legacy reply_to_message_id into
ReplyParameters, then rejects a separate allow_sending_without_reply. Pass one
explicit ReplyParameters object containing both; the real PTB transport regression
must remain because the small Message fake does not exercise that validation.

Owner explicitly chose waiting for complete source coverage. Preserve indexers,
timeouts and coverage reporting. Private search history had a30.334s upstream
outlier; a repeated cached query was50ms HTTP and an uncached variation564ms with
both indexers responding. The manual API path is unchanged by client extraction.
No persistent30s application slowdown or exact upstream cause was established;
do not claim a speed fix or silently drop slow sources. Keep raw history private.

## Restart-only Jackett warm-up, 2026-11-07

Owner explicitly rejects periodic tracker warm-up traffic. The derived Jackett
image now has an opt-in native s6 oneshot, enabled by bundled Compose through
JACKETT_WARMUP_ON_START=1. After svc-jackett readiness it makes one empty search
across configured indexers through the normal API-key search endpoint, with a
110s wait budget. No helper retries, scheduling or bot-startup trigger. Jackett
can itself make several HTTP requests per tracker. Completion is best effort,
tied to host boot ID
and PID1 start ticks; health waits for it, then probes only the local Dashboard.
Internal service-process restarts do not rerun this container-start hook.
Do not implement this as custom-services.d: its longruns restart after exit.
Never promise warm-up prevents later cookie expiry or all30s outliers.
Native s6/real curl/jq verification uses integration/jackett_startup.py against
synthetic HTTP in a network-disabled namespace, including partial-source failure
and container restart. A real Jackett fixture
with a synthetic admin password verifies management APIs stay protected while
the API-key search succeeds. Test/list management routes require a dashboard
cookie even with the API key; do not use them or weaken dashboard protection.
Offline helper tests require host jq, declared in README. With cap-drop ALL,
root has no DAC override: private service configuration backups must run as the
existing config owner, without changing state ownership or broadening permissions.

## Published GHCR0.4.1, 2026-11-17

Owner approved a new public patch release after the NAS update. Immutablev0.4.1
targets10eee0f; publisher44190061144 passed on first attempt. All4 public amd64
version/source tags, manifest/config hashes and empty-auth NAS pulls/probes match
the release digest asset. Old0.4.0 tags/digests are unchanged. Package0.4.1 adds
the Kerberos/Jackett and detached-browser fixes plus the post0.4.0 registry and
credential-flow maintenance. Current guides/default overlays select0.4.1 only
after the new aliases were verified. Tagged0.4.1 source still defaults to0.4.0;
its release notes require explicit QBITBOT_VERSION=0.4.1 with registry overlays.

Publication did not restart any NAS service; its verified3331911 direct candidate
remains running. A registry-based replacement is a separate rollout, not an
implicit consequence of publishing. Full source/history/layer audits and independent
review passed with only reviewed upstream nonsecret scanner matches. Private
match lists and raw reports stay outside Git; see progress.md for dated evidence.

## GHCR release preparation, 2026-11-07

Owner authorized implementing/publishing registry release0.4.0 and QNAP pull tests.
Keep default Compose source builds; registry overlays require Compose2.24.4+ and
remove only builds/add version images, preserving projects/state/security. Publish
bot plus three patched companions, Linux amd64 only, with version and full SHA
tags. No mutable latest tag. Existingv0.3.0 and version images must not be replaced.
integration/registry_release.py requires a stable tag, matching package/changelog,
exact main-push checks and absent image version tags; only upload job gets
packages:write. If a partial upload leaves version tags, use a new version rather
than overwriting artifacts. Source linking inherits permissions, not GHCR visibility:
new personal packages may require owner Package settings UI for public access;
supported REST/GraphQL provides no visibility mutation. Check actual anonymous
access before requesting any owner UI action. Do not claim
public pulls before anonymous verification or require production PATs for users.
Current all-layer privacy audit found only public Python signing fingerprints
and libmagic5.47-r2 format recognizers. Verify exact pinned-base/package equality
before applying anchored artifact-only exceptions; never weaken source scanning.

Release0.4.0 is now public, tag/sourcee342894, all4 registry images anonymously
readable and pulled/checked on QNAP. Default-private documentation did not establish
their actual visibility: verify anonymous access before requesting owner UI work.
Live bot now uses its GHCR manifest digest; companion containers were not restarted.
Retained old images and fresh verified offline state/config backup support rollback.
The publisher hit one known intermittent Chromium startup failure before upload;
one targeted rerun passed unchanged gates. Do not call this a browser root-cause fix.
CodeQL#1 cleartext storage at integration/public_stack.py:148 is reviewed test-only:
generated disposable credentials, private temp dir,0600 file, internal owned services,
no production inputs. Administrative dismissal was blocked by automatic approval
review for lack of explicit permission; asynchronous approval requested, no answer
yet. Keep alert open unless owner explicitly authorizes that scoped dismissal.

Owner subsequently requested a source fix for CodeQL#1. public_stack.py now keeps
generated service credentials in an explicit child Compose environment using
dedicated QBITBOT_TEST_ names. The bundled test overlay and generated bot-only
override contain variable references only; bot.env stays empty/0600. Ambient app
settings remain filtered and no os.environ mutation is used. Do not reintroduce
the old generated-credential env-file write. Source4966021 passed hosted CodeQL;
GitHub marked#1 fixed at2026-11-07T20:47:04Z, with0 open main alerts. No dismissal
or scanner suppression was used. The earlier blocked-dismissal approval request
is obsolete. Regression and full660 checks plus real public-stack acceptance pass.

## Single-package registry transition, 2026-11-07

Owner chose one GHCR package with separate containers. Canonical bot tags remain
0.4.0/sha-<revision>; companions use <component>-0.4.0 and <component>-sha-<revision>
inside ghcr.io/nerfagol/qbitbot. Copy existing released manifests without rebuilding
or changing their digests/labels. Published0.4.0 Git tag/artifacts stay immutable.
Consolidation uses a reviewed public release lock and checksum-pinned regctl0.11.7.
Keep normal version/SHA overwrite guards. New overlay references are published
only after aliases are verified anonymously, so current pull commands stay valid.
Legacy package deletion requires a separate explicit approval after migration:
it breaks old public URLs. Cleanup must remain owner/main-only and reject unknown
versions/tags or a canonical digest mismatch before deleting any package.

Consolidationd143846/run42415347375 has now copied all4 released images into the
canonical package; anonymous digests and QNAP pulls match original0.4.0 content,
and no running containers were restarted. Current registry overlays/guides use
the new tags. The added images-0.4.0-single-package.json release asset records
canonical locations; retain the original manifest/tag as historical evidence.
Owner subsequently explicitly approved deleting all3 legacy companion packages
including versions. Cleanup run42416363560 succeeded on67617b3 after all4 current
CI workflows passed; it validated canonical tags and all legacy versions before
deleting only qbitbot-qbittorrent, qbitbot-jackett and qbitbot-flaresolverr.
Post-cleanup all8 canonical version/source tags match original release digests,
all4 config digests are unchanged and anonymous legacy pulls are unavailable.
Old pull URLs and original tagged companion overlays no longer work; use current
overlays or the additional canonical release manifest. No live service restart.

# GHCR images

The release workflow publishes Linux **amd64** images from stable version tags
after the four existing workflows pass on that exact main commit. All components
use **one package**, `ghcr.io/nerfagol/qbitbot`, with separate image tags/containers:

| Service | Image |
| --- | --- |
| Bot | `ghcr.io/nerfagol/qbitbot:0.5.1` |
| qBittorrent | `ghcr.io/nerfagol/qbitbot:qbittorrent-0.5.1` |
| Jackett | `ghcr.io/nerfagol/qbitbot:jackett-0.5.1` |
| Optional FlareSolverr | `ghcr.io/nerfagol/qbitbot:flaresolverr-0.5.1` |

The public `v0.5.1` release provides an image digest manifest and checksum.
These images can be pulled without a registry login. [Release and image manifest](https://github.com/Nerfagol/qbitbot/releases/tag/v0.5.1)

For future packages, check actual visibility after publication. If a package is
private, the owner can make it public in GitHub package settings. A successful upload or repository
link alone does not prove anonymous availability. See [GitHub's visibility instructions](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).

## Use release images

Registry overlays require **Docker Compose 2.24.4+**. Run from the repository root.
Prepare private settings using the [English](../setup.en.md) or
[Russian](../setup.ru.md) guide. For a new bundled stack, prepare the settings
files and download directory first. Start qBittorrent and Jackett below, then
configure credentials and indexers in their web interfaces.
Default Compose still builds from source. The overlays remove builds and preserve service settings,
project and volume names; keep any existing explicit project name on every command.
The current overlays and `.env.example` select `0.5.1`. In an existing checkout
or a checkout of the `v0.5.1` tag, set `QBITBOT_VERSION=0.5.1` in Compose's `.env`
to select the new images. Choose the desired version explicitly for rollback.
There is no mutable `latest` tag. Version images must never be overwritten; full-source-SHA
tags and OCI source/revision/version labels identify their build inputs. Bot
source tags use `sha-<revision>`; companion source tags use
`<component>-sha-<revision>`, preventing component collisions in the same package.
Each image retains its upstream licenses and service isolation.

The0.4.0 companion images were copied into component-prefixed0.4.0 tags in the
canonical package without rebuilding or changing their digests. The published
v0.4.0 Git tag is unchanged, so its original registry
overlays show the former package names. Use the current overlays/guide for the
single-package layout. The release's additional `images-0.4.0-single-package.json`
asset records current references; its original manifest remains historical evidence.
The three former companion packages were deleted after verified migration and
explicit owner approval. Their old pull URLs no longer work.

Copy the function for your deployment mode into a POSIX shell such as Bash.
Run the remaining commands in that same shell. If you already use an explicit
Compose project name, add its `-p` option to the function.

### Bundled services

```sh
compose_release() {
  docker compose -f compose.yaml \
    -f deploy/compose.ghcr.yaml "$@"
}
```

### Bot only

```sh
compose_release() {
  docker compose --project-directory . \
    -f deploy/compose.bot-only.yaml \
    -f deploy/compose.bot-only.ghcr.yaml "$@"
}
```

### Bundled services with FlareSolverr

```sh
compose_release() {
  docker compose -f compose.yaml \
    -f deploy/compose.flaresolverr.yaml \
    -f deploy/compose.ghcr.yaml \
    -f deploy/compose.flaresolverr.ghcr.yaml "$@"
}
```

### First start

For either bundled mode, pull the images and wait for the services to be healthy.
With FlareSolverr enabled, add `flaresolverr` to the service list after `jackett`.

```sh
compose_release pull &&
  compose_release up -d --no-build --wait --wait-timeout 150 \
    qbittorrent jackett
```

Once that succeeds, configure the bundled services and fill `bot.env` as described
in the [setup guide](../setup.en.md#bundled-bot-qbittorrent-and-jackett). For the
solver, set its [API URL in Jackett](flaresolverr.md#bundled-stack). In bot-only
mode, leave your existing service containers running, configure `bot.env`, and
run `compose_release pull` before continuing.

Run the authenticated setup check and start the bot only if it succeeds.

```sh
compose_release run --rm --no-deps bot \
  python -m qbitbot.cli.setup_check &&
  compose_release up -d --no-build --no-deps bot
```

Open `/start` in Telegram and verify Search, Downloads, and Health.

## Upgrade and rollback

Back up private service configuration and all three bot databases using the
[offline/verified backup procedure](../backup.en.md) first. Keep the same Compose
project, volumes, networks, and download directory. Retain the previous images and
set `QBITBOT_VERSION` to the desired version in `.env`.

For either bundled mode, use the function above for that mode. Compose recreates
services whose image or configuration changed. Wait for those containers to be
healthy before authenticating to them. With FlareSolverr enabled, add
`flaresolverr` to the service list after `jackett` and before `&&`.

```sh
compose_release stop bot &&
  compose_release pull &&
  compose_release up -d --no-build --wait --wait-timeout 150 \
    qbittorrent jackett &&
  compose_release run --rm --no-deps bot \
    python -m qbitbot.cli.setup_check &&
  compose_release up -d --no-build --no-deps bot
```

In bot-only mode the existing qBittorrent and Jackett services stay running.

```sh
compose_release stop bot &&
  compose_release pull &&
  compose_release run --rm --no-deps bot \
    python -m qbitbot.cli.setup_check &&
  compose_release up -d --no-build --no-deps bot
```

If any step fails, resolve it before starting the bot. Verify Search, Downloads,
and Health in Telegram after the upgrade. A recreated Jackett container runs its
startup warm-up once. Retain the named volumes and existing ownership.
`docker compose down -v` deletes named volumes.

For rollback, set `QBITBOT_VERSION` to the previous version. If you use digest
overrides, restore the previous overrides. Keep the same mounts and repeat the
sequence. If the previous images are already available locally, omit the pull
line. Restoring a database snapshot is a separate operation.

For a private custom deployment, image references can be pinned to the published
manifest digest (`image@sha256:...`) instead of a version tag. Verify the pulled
image's OCI revision/version labels and installed bot package version. Automated
API/browser tests do not establish real Telegram or live tracker acceptance.

## Release operator

Update pyproject.toml and the dated changelog first; keep the existingv0.3.0 tag
unchanged. Push the reviewed source, wait for check/containers/security/codeql
success on that exact main commit, then create its new stable version tag.
`publish.yml` validates this gate, refuses existing version image tags, builds all
four images, runs synthetic startup/browser checks and scans vulnerabilities and
secrets before upload. It uses only a job-scoped ephemeral `GITHUB_TOKEN` for
packages:write. No production credentials, build secrets or personal PAT is needed.

If an upload fails after some version tags exist, do not overwrite them. Inspect
the partial release and choose a new version for a new publication attempt.
Before marking the GitHub release published, verify anonymous pulls, manifests,
source/version labels and QNAP compatibility. Record any live acceptance still
pending. A successful scan is dated evidence, not a blanket security guarantee.

The manual `consolidate.yml` workflow verifies exact main CI and the public0.4.0
digest lock, then uses checksum-pinned regctl0.11.7 to copy manifests. Existing
equal tags are preserved; conflicts stop before writes. Its default `copy` mode
deletes nothing. A separately approved, owner-only `cleanup` mode can remove the
three former companion packages after validating all canonical tags and every
legacy version/tag. Deletion breaks old public pull URLs; obtain explicit owner
approval after migration verification before selecting cleanup. Unknown legacy
data stops the whole cleanup before any deletion.

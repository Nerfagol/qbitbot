# Installation

qBittorrent **5.x** is required for Pause/Resume; the bundled and tested version is **5.3.0**. Setup checks reject other major versions.
Install Docker Engine/Desktop with Compose v2. Use a Linux amd64 host for the
verified target. Download this repository and work from its root directory.

## NAS installation

Public v0.3.0 was tested on a **QNAP NAS with Container Station**, using Docker
Compose on Linux amd64 (x86_64). Other NAS platforms and ARM are unverified.

- Use the bundled stack below for a new setup, or bot-only mode if qBittorrent and
  Jackett already run on your NAS.
- For the bundled stack, set `DOWNLOADS_DIR` to your chosen writable NAS share and
  set `PUID`/`PGID` for the account that owns it. Choose ports that existing apps do
  not already use.
- For existing services, check connectivity from inside the bot container. If the
  NAS host address is unreachable, connect the bot to the service's Docker network
  and use its service name. This was the working route for Jackett during acceptance.
- Keep configuration and state volumes when restarting/upgrading. Follow the
  [backup guide](backup.en.md) before replacing an installation.

## Bundled bot, qBittorrent and Jackett

```sh
cp .env.example .env
cp config/bot.env.example bot.env
chmod 600 .env bot.env
mkdir -p downloads
```

Set `.env`'s `PUID`/`PGID` to the owner of your download folder (`id -u`, `id -g`).
Set `DOWNLOADS_DIR` to that writable directory. Set alternate WebUI/peer ports if
already occupied. Relative paths resolve from this project directory.

Start the two services first; bot credentials may still be blank:

```sh
docker compose build qbittorrent jackett &&
  docker compose up -d qbittorrent jackett
```

1. Open qBittorrent at `http://localhost:8080`. Its first-run `admin` password is
   in `docker compose logs qbittorrent`; read it locally and never paste raw logs
   into a public issue. Change the password in WebUI settings and retain authentication.
2. Open Jackett at `http://localhost:9117`. Configure your chosen indexers and copy
   its API key into `bot.env`. Private tracker accounts belong only in your installation.
3. Create your Telegram bot through BotFather. Put its token, your numeric Telegram
   user ID(s), qBittorrent username/password and Jackett key into `bot.env`.
   Allowed IDs are comma-separated; everyone allowed controls the shared torrent library.
4. Single-quote values containing `$`, `#` or spaces. Escape an inner single quote
   as `\'`. No credentials are shipped as defaults. Never commit `.env` or `bot.env`.

```sh
docker compose build bot &&
  docker compose run --rm --no-deps bot \
    python -m qbitbot.cli.setup_check &&
  docker compose up -d bot
```

The check authenticates to the APIs and probes state-directory access without
starting Telegram polling or adding torrents. If it reports a failure, fix that
setting first. Do not share `docker compose config` output: it resolves credentials.
Open `/start` in Telegram, then verify Search, Downloads and Health. The bot detects English/Russian from Telegram. Use `/language` to save a preference.

Web interfaces bind to localhost by default. For a headless host, forward ports
through SSH or set `WEB_BIND_ADDRESS` to the host's specific LAN address and secure
access there. Setting `0.0.0.0` exposes them on all host interfaces; do not expose
them directly to the Internet. Peer ports are separate TCP/UDP mappings.

## Add a .torrent file from Telegram

In v0.5.0 or later, send a `.torrent` file as an attachment in your
private chat with the bot and press **Download**. Your Telegram account must be
allowlisted. You can do this away from home as long as the bot can reach Telegram
and qBittorrent. The qBittorrent Web UI can stay on your local network.

The bot checks qBittorrent for the same torrent before adding it and can notify
you when the download completes. The file size limit is
`TORRENT_FETCH_MAX_BYTES` (8 MiB by default). Confirm the latest file you sent
within 15 minutes, or send it again for a new confirmation.

## Existing qBittorrent and Jackett

Copy only `config/bot.env.example` to `bot.env`, fill the credentials/allowlist and set
reachable `QBIT_URL` and `JACKETT_TORZNAB_URL` values. `localhost` inside the bot
means that container, not your host. `QBIT_SAVEPATH` is a path inside qBittorrent.

```sh
docker compose --project-directory . \
  -f deploy/compose.bot-only.yaml build &&
  docker compose --project-directory . \
    -f deploy/compose.bot-only.yaml run --rm --no-deps bot \
    python -m qbitbot.cli.setup_check &&
  docker compose --project-directory . \
    -f deploy/compose.bot-only.yaml up -d bot
```

This starts only the bot. Do not run both entry points with the same Telegram token.

## Prebuilt GHCR images

For Linux amd64 and Compose 2.24.4+, use the [registry overlays and commands](deployment/registry.md)
after filling the same private settings described above. They support the bundled
stack, bot-only mode and optional FlareSolverr, preserving project/volume/security
settings. All images share one `ghcr.io/nerfagol/qbitbot` package; companions use
component-prefixed tags while remaining separate containers. Set
`QBITBOT_VERSION=0.5.1` in `.env`, pull the versioned images and
use `--no-build`. The `0.5.1` images are public and require no registry login.
The default commands above remain source builds.

## Upgrading

For registry upgrades, follow the [registry procedure](deployment/registry.md#upgrade-and-rollback).
Upgrade a source-build installation from the same checkout and Compose project. First follow the
[backup guide](backup.en.md), record the current Git commit, and check out the
reviewed release or commit you intend to run. Preserve `.env`, `bot.env`, volume
names, download paths and any explicit Compose project name. For an older
root-running installation, complete the [offline ownership migration](deployment/container-hardening.md)
before starting the new bot image.

For the bundled stack:

```sh
docker compose stop bot &&
  docker compose build --pull bot qbittorrent jackett &&
  docker compose up -d qbittorrent jackett &&
  docker compose run --rm --no-deps bot \
    python -m qbitbot.cli.setup_check &&
  docker compose up -d bot
```

For bot-only mode, leave the existing services running and use:

```sh
docker compose --project-directory . \
  -f deploy/compose.bot-only.yaml stop bot &&
  docker compose --project-directory . \
    -f deploy/compose.bot-only.yaml build --pull &&
  docker compose --project-directory . \
    -f deploy/compose.bot-only.yaml run --rm --no-deps bot \
    python -m qbitbot.cli.setup_check &&
  docker compose --project-directory . \
    -f deploy/compose.bot-only.yaml up -d bot
```

If any step fails, resolve it before starting the bot.
Verify Search, Downloads and Health in Telegram. For rollback, follow the
[retained-state recovery procedure](backup.en.md); restoring a database snapshot
is a separate operation. If you use FlareSolverr, rebuild/recreate it with the
same [overlay](deployment/flaresolverr.md) used for installation.

## Persistence

Normal `docker compose down` keeps named configuration/state volumes. Recreate
containers to upgrade while retaining those volumes. **`down -v` deletes named
state/config volumes**; it is not an upgrade command. Downloaded files live in the
configured host directory. Back up bot settings, each service's configuration and
all bot databases privately. Do not copy live SQLite files as an ordinary file backup.

[Container restrictions and existing-volume migration](deployment/container-hardening.md): the bot now runs as UID/GID 1000:1000.

For an existing qBittorrent with a strict Web UI domain allowlist, set
`QBIT_HOST_HEADER` to its already allowed hostname/IP and optional port while
`QBIT_URL` uses the reachable Docker service address. This changes only the HTTP
Host header: authentication and redirects remain protected, and HTTPS certificate
verification still uses the hostname in `QBIT_URL`. Do not disable host validation.

[Optional FlareSolverr setup and security](deployment/flaresolverr.md) — for indexers requiring browser challenges.

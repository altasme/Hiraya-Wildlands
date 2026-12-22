# Permanent staging host (ENG, D-ENG-069)

Status 2026-12-22: **the host package is built and verified on a Docker engine in the ENG container; no permanent host exists yet** because ENG has no server to put it on (see "What is needed from the director"). The temporary relay URL (`documentation/runbooks/web_preview.md`) is NOT this.

## Arrangement (existing architecture, nothing new)
One machine running `compose.yaml`: `postgres` (data in the `pgdata` volume, no published port), `migrate` (one-shot, runs migrations as the owner), `api`, `realtime`, and `proxy` (Caddy: automatic HTTPS, serves the Godot Web build, routes `/api/*` to the API and `/ws` to the realtime gateway on the SAME origin, so the build needs no configuration). Every long-running service has a health check and `restart: unless-stopped`. Payments stay off: `payments_enabled` and the other feature flags are false by default and only the database owner can change them; nobody should. Staging and production are separate machines (or at least separate `COMPOSE_PROJECT_NAME`, `.env` and volumes); they never share a database.

Sizing guess (PROPOSED, not measured): 2 vCPU, 2 GB RAM, 20 GB disk, Ubuntu 24.04, public IPv4, ports 80 and 443 open, a DNS name pointing at it.

## First deployment (on the host, as a user in the `docker` group)
```bash
git clone https://github.com/altasme/Hiraya-Wildlands.git && cd Hiraya-Wildlands
sh deploy/make_env.sh staging.example.com            # writes .env with generated secrets (0600, git-ignored); save a copy privately
```
Get a Godot Web export into `./web` (either build it on the host or copy it from the machine that built it):
```bash
sh tools/setup_godot.sh && cd client && ../.tools/Godot_v4.8-stable_linux.x86_64 --headless --import && ../.tools/Godot_v4.8-stable_linux.x86_64 --headless --export-release "Web Preview" ../build/web/index.html && cd ..
sh deploy/stage_web.sh build/web ./web
```
```bash
docker compose up -d --build                          # builds the server image, migrates, starts everything
docker compose ps                                     # all services "healthy" (migrate exits 0)
curl -s https://staging.example.com/health ; curl -s https://staging.example.com/api/health
```
Caddy obtains the HTTPS certificate on first request once DNS points at the host and ports 80/443 are reachable. If the host sits behind Cloudflare's proxy, add Cloudflare's ranges to Caddy `trusted_proxies` (see the comment in `deploy/Caddyfile`), otherwise per-visitor rate limits see only Cloudflare.

Restart after a reboot: automatic (`restart: unless-stopped`; make sure Docker starts at boot: `systemctl enable docker`).

## Updating
```bash
git pull --ff-only && docker compose up -d --build     # migrations run first; api/realtime restart (a few seconds, players reconnect)
sh deploy/stage_web.sh <new-export-dir> ./web          # new web build: no restart, picked up on next page load
```
Data-only changes (DES) and art (ART) arrive through the normal repo: the server image copies `data/`, the web build packs client art. After a merge, an update as above ships them.

## Backups and recovery
Schedule (host crontab, `crontab -e`, in the repository directory; keeps 14 days; copy `backups/` off the machine too):
```
17 3 * * * cd /path/to/Hiraya-Wildlands && sh deploy/backup.sh ./backups 14 >> backups/backup.log 2>&1
```
Restore (REPLACES the database; stops api/realtime, rebuilds from the dump, starts them): `sh deploy/restore.sh backups/hiraya-<stamp>.dump --yes`.
Lose the host: new machine, first deployment steps, copy the dump and `.env` over (the OLD `.env` keeps existing logins valid; a new `ACCESS_TOKEN_SECRET` just signs everyone out), `restore.sh`.
The persistent volume survives `docker compose down` and reboots; `docker compose down -v` DELETES it (do not use `-v`).

## Guest accounts
Guest entry stays on by default in the shell. Limits (not weakened): 20 registrations per hour per address (IPv6 by /64), 200 per hour overall. Every guest holds an append-only starter-kit record, so guests cannot be deleted one by one (KI-ENG-061); cleanup for staging = restore/recreate the database (stop services, `docker compose down`, remove the `pgdata` volume, `up -d`) with the operator's agreement. `docker compose run --rm migrate node server/db/prune_guests.ts --days 14` reports what it could remove (dry run).

## Browser end-to-end test
`BASE_URL=https://staging.example.com node tools/web_e2e/journey.mjs --out documentation/review/web_e2e` (needs Playwright + Chromium; creates one throwaway guest). 13 steps: guest entry, world, movement, encounter, confirmation, battle, capture, server state, Collection, refresh/session recovery.

## Verified in the ENG container (2026-12-22, Docker 29.9, images pinned as in compose.yaml)
Image build; `docker compose up` from empty: migrations 0001-0020 applied, all services healthy, `/health` and `/api/health` through Caddy, Web build served (wasm `application/wasm`, compressed); all feature flags false; the E2E journey 13/13 through Caddy; data survives `down`/`up`; a killed API process restarted by Docker (RestartCount 1); backup, then restore into a database with an extra row (row gone, grants intact). NOT verified: automatic HTTPS (needs a real DNS name), behaviour on a real VPS, Cloudflare in front, load.

## What is needed from the director
A host. ENG's container has no inbound network and no SSH; ENG cannot provision or reach a server. Provide ONE of: (a) a small VPS (any provider) plus a hostname, and someone to run the "First deployment" commands once (about 10 minutes), after which ENG verifies the public URL with the E2E test; (b) a provider account and API credential that ENG may use through the secure credential form, if you prefer ENG to provision it (name the provider and monthly budget). Choosing a provider is a spend decision and is not made by ENG.

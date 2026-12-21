# Runbook — dev edge (Cloudflare Worker → Tunnel → Compose)

Status: **written, not yet run end to end.** The ENG container has no Docker and cannot run `cloudflared`
(KI-ENG-006, KI-ENG-008). Treat every step as unverified until someone has done it once, then fix this file.
Decision: D-ENG-017 (PROPOSED). Dev only.

```
Godot client ──HTTPS──▶ Worker "hiraya-dev-edge" ──HTTPS──▶ Cloudflare Tunnel ──▶ Caddy :80 ──▶ api / realtime
```

Worker paths: `/health` (answered by the Worker), `/api/*` → origin `/api/*` (Caddy strips `/api`), `/ws*` → origin `/ws*`.

## 0. Prerequisites (a machine with Docker, e.g. the director's PC or the VPS)
- Docker with Compose v2, and `cloudflared` ([install](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)).
- This repo on `main`. No Cloudflare secret is needed on that machine for the quick tunnel.

## 1. Start the stack
```bash
cp .env.example .env
# edit .env: set POSTGRES_PASSWORD and HIRAYA_APP_PASSWORD (letters and digits only, KI-ENG-007)
docker compose up --build -d
docker compose ps
curl -s localhost/health            # Caddy answers: ok
curl -s localhost/api/health        # {"service":"api","status":"ok","db":"ok"}
```
If `migrate` exited non-zero: `docker compose logs migrate`. Report the first real run's result in
`known_issues.md` (close or update KI-ENG-006).

## 2. Open a tunnel
**Quick tunnel (no domain needed; the URL changes every time cloudflared restarts):**
```bash
cloudflared tunnel --url http://localhost:80
```
It prints `https://<random>.trycloudflare.com`. Quick tunnels have no uptime guarantee and no SSE; WebSockets are
believed to work (verify with the realtime service once it has a real endpoint).

**Named tunnel (stable hostname; needs a domain whose DNS is on Cloudflare)** — preferred once a dev domain exists:
`cloudflared tunnel login`, `cloudflared tunnel create hiraya-dev`, route a hostname with
`cloudflared tunnel route dns hiraya-dev dev-origin.<your-domain>`, run it with
`cloudflared tunnel run --url http://localhost:80 hiraya-dev`.

## 3. Point the Worker at the tunnel
From any session that has the Cloudflare credential (the ENG session does), with the tunnel URL from step 2:
```bash
CF_ACCOUNT_ID=<account id> ORIGIN_URL=https://<tunnel-host> sh deploy/cloudflare/deploy.sh
```
Quick tunnels need this redeploy on every restart; a named tunnel needs it once.

## 4. Check
```bash
curl -s https://hiraya-dev-edge.<workers-subdomain>.workers.dev/health        # origin_configured: true
curl -s https://hiraya-dev-edge.<workers-subdomain>.workers.dev/api/health    # {"service":"api","status":"ok","db":"ok"}
```
The Godot client's base URL for development is the Worker URL (client networking arrives with ENG-006).

## 5. Stop / tear down
`Ctrl+C` the `cloudflared` process; `docker compose down` (add `-v` only to wipe the database volume).
To disconnect the origin, redeploy without `ORIGIN_URL` (the Worker then answers 503 `origin_not_configured`).

## Notes
- The Worker is public; it forwards anything under `/api/` and `/ws`. Dev data only. Add an access check before any
  real player data goes through it.
- Never put the Cloudflare token, `.env` or tunnel credentials in the repo.
- The account also holds a Worker `ahmcs-website` that is not part of this project: do not touch it.

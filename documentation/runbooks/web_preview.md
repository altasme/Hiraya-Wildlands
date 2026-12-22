# Runbook: Web (HTML5) preview build

Status: **built and exercised in a desktop Chromium (Playwright) inside the ENG container, 2026-12-21.** The Web build is a development PREVIEW. It is separate from the native Android build and is **not** physical-device evidence (D-ENG-038). No game feature was removed or replaced for it.

## Build and run locally
```bash
tools/setup_godot.sh --templates
tools/export_builds.sh web                       # also web_vfx, web_device
# game server (optional, for login/register/Tamer creation): Postgres + `node server/db/migrate.ts`, then
#   PORT=3000 node server/apps/api/src/main.ts ; PORT=3001 node server/apps/realtime/src/main.ts   (env as in .env.example)
node tools/web_preview/serve.ts --port 8080      # static build/web + same-origin proxy /api -> :3000, /ws -> :3001
```
Open `http://localhost:8080/?api=http://localhost:8080/api&ws=ws://localhost:8080/ws`. Without `api`/`ws` the build uses the normal defaults (`http://localhost/api`). Add `&density=1.625` to scale the UI like the Redmi 14C (1640x720 at 260 PPI). Serve `build/web_vfx` (`--dir build/web_vfx --port 8081`) for the VFX demo and `build/web_device` for the device-capture scene.
Staging URL: any static host works (the export is single-threaded, so **no COOP/COEP headers are needed**), provided `/api` and `/ws` are proxied to the server on the same origin or `?api=`/`?ws=` point at a CORS-enabled server (the API sends no CORS headers today, so use the same-origin proxy). Not set up: no staging host or credentials were used; the existing Cloudflare dev-edge Worker (dev_edge.md) could front it.

## How the build differs from the production client
- Only addition: `client/src/net/web_config.gd` reads `window.HIRAYA_CONFIG` (filled from the query string by `client/web/shell.html`) because a browser has no process environment. On every non-Web platform it returns "" and nothing changes. Used by the API client, realtime client and `UiScale` (density preview).
- `run/main_scene.vfx_preview` / `.device_preview` project settings select the demo scenes for the extra Web presets only.
- Official templates reject a scene path on the command line, so a `?scene=` switch is impossible; hence the extra presets.

## Test results (what was actually run)
| Test | Kind | Result |
|---|---|---|
| Web export builds (4.8-stable templates, single-thread, 12.6 MB pck, 32 MB wasm) | build | pass |
| Boot, login screen, register, `POST /api/auth/register` 201, `GET /api/me` 200, Tamer-creation screen | DESKTOP BROWSER (Chromium, 1640x720 viewport, software GL) + local server | pass; the screens are the existing left-aligned placeholders |
| WebSocket through the proxy (`/ws`), bad token | DESKTOP BROWSER | server answered and closed with 4003 (auth refused): transport works; no authenticated realtime session or battle over the browser was run because the client has no world scene yet (boot ends at "world arrives later") |
| Battle presentation, VFX, status strip, inspection UI (recorded real-engine battles, `vfx_demo`/`device_capture`) | DESKTOP BROWSER at 1640x720, density 1.625 = **EMULATION of the Redmi 14C layout, not the phone** | renders and plays through all 7 battles; layout at that size matches the native emulated shots; HUD fonts show a tofu box instead of the `▶` and `▼` glyphs (below) |
| Frame time, 180 s run at 1640x720 | CONTAINER software WebGL (SwiftShader) + screenshots every 10 s | avg 49.4 ms, p95 91 ms, p99 131 ms, worst 150 ms, 58 draw calls, peak 13 effect nodes; JS heap about 23 MB. **Not a performance measurement of any browser on real hardware or of the phone** |
Screenshots: `documentation/review/web_preview/` (file names say desktop-browser vs emulated).

## Differences between Web and native (observed)
1. Missing glyphs: `▶` (turn order) and `▼` (target marker) render as a tofu box in the Web build; the native Linux build showed them through system font fallback. Not fixed (would need a bundled font; ART/ENG decision). Android has system font fallback, so likely fine there, UNVERIFIED.
2. No process environment: `HIRAYA_*` variables do not exist on Web (hence `web_config.gd`); `DisplayServer.screen_get_dpi()` is 96 in the browser, so density must be passed as `?density=`.
3. Window size equals the canvas size; the browser's own zoom, address bar and safe areas differ from a phone (no safe-area insets, `DisplayServer.get_display_safe_area` is the full window).
4. Software GL in the container is far slower than a phone GPU or a desktop browser GPU; the numbers above must not be compared with native or device runs.

## Browser-specific limitations
- **Threads:** the preview is single-threaded (templates `web_nothreads`) so it works on any static host; threaded builds need cross-origin-isolation headers. Nothing in the client needs threads.
- **Networking:** only HTTP(S) fetch and WebSocket are available; the browser enforces same-origin/CORS and, on an https page, requires `wss://`/https (mixed content is blocked). TCP/UDP sockets do not exist. Multiplayer here means the existing WebSocket gateway only.
- **Audio:** no audio exists in the client yet; browsers also require a user gesture before audio starts. Untested.
- **Persistence/storage:** `user://` is browser IndexedDB (cleared by the browser); the capture report and screenshots written by the demo are not easily retrievable.
- **Input:** touch and virtual keyboard behave differently from Android; text fields rely on the browser's keyboard. Not tested on a phone browser.
- **Performance:** browser performance depends on the browser/GPU; the wasm download is about 12 MB gzip-able, startup took about 10 s on the container.

## Recommendation
Use the Web build as a **fast development preview** for layout, UI flow, server connectivity (login, Tamer creation, same-origin proxy) and VFX timing/logic, and as the vehicle for the DES/ART review links. It should **not** be the primary preview for readability, touch, safe-area or performance decisions: those must come from the Redmi 14C (R-ENG-012). Re-assess when the client has a world scene.

## Staging relay and smoke test (ENG, H-ENG-0084)
Staging stack (temporary, KI-ENG-058): `TRUST_FORWARDED=1 node tools/web_preview/serve.ts --port 8080 --host 127.0.0.1`, then `RELAY_URL=wss://<worker-host>/__relay/connect RELAY_KEY=... node deploy/relay/agent.mjs`, then `CF_ACCOUNT_ID=... RELAY_KEY=... deploy/relay/deploy.sh` after a Web export. Without `TRUST_FORWARDED=1`, `serve.ts` drops visitor-supplied address headers and uses the socket address, so the API's per-address limits cannot be dodged by someone who reaches it directly. Builds are versioned (`b<hash>/index.*`, immutable); `index.html` is uploaded last with no-cache; old build folders are kept for open tabs and rollback.

Human smoke test (desktop Chrome, then a phone; record the result of each step; the QA review that proposed it is the ENG subagent report of 2026-12-22, not a run):
1. Fresh profile, open the URL. Expect the logo, then the world, no console errors. Note the load time.
2. Do not log in. Expect to land in the world as a guest. A login screen means registration was refused (20 per hour per address): record it.
3. Walk (arrows or WASD; on a phone the Up/Down/Left/Right buttons). Expect movement, art without streaks, NPCs and props.
4. Walk into the forest until an encounter. Expect the confirmation (first fight is the guided one).
5. Refresh. Expect the same confirmation.
6. Fight, then Leaf Dart. Expect damage and no frozen UI.
7. Use Capsule. Expect "Captured!", then Continue.
8. Open Collection. Expect the starter and the captured Beast with portraits and cards.
9. Phone: rotate and resize. Expect the layout to stay inside the screen.
10. Mid-battle, airplane mode for 10 s, then restore. Expect reconnect and resume, or a clear message.
11. Close the tab, reopen. Expect the same guest.
Severity guide: blocker = offline with no explanation, first load never finishes, capture impossible; critical = refresh or reconnect loses the battle, guest stuck at login, touch unusable; major = layout breaks on rotation, guest lost on refresh, crash on a low-RAM phone; minor = card placement, missing ambient effects, no audio.

### Guest accounts, registration limits and cleanup (D-ENG-067)
Guest registrations send `guest: true` and must use `@guest.hiraya.test`; a normal signup cannot use that domain (`email_reserved`). Registration allowance: 20 per hour per address (IPv6 counted by /64) and 200 per hour for the whole server (PROPOSED numbers; `createApp` option `registerLimits`). The visitor address is `CF-Connecting-IP` when `TRUST_PROXY=1`, otherwise the connection address; `X-Forwarded-For` is never read. Caddy sets `CF-Connecting-IP` from `{client_ip}` (behind Cloudflare, add its ranges to Caddy's `trusted_proxies`). Cleanup, from the host's scheduler (not scheduled here): `DATABASE_URL=<owner url> node server/db/prune_guests.ts --days 14` (dry run), then `--apply`. It deletes only `is_guest` accounts idle for 14+ days and keeps any that have history the database protects (append-only battle settlements, ledgers, grants, harvests, purchases). On a copy of the staging data: 15 of 22 guests removed, the 7 who had finished a battle kept.

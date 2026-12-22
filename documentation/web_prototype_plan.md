# Browser-first VS-1 prototype: feasibility, blockers, technical changes, estimate (ENG, 2026-12-22)

Director decision: the first playable prototype is delivered through a web browser. This revises M2 (see `vs1_playable_roadmap.md` 0e). The architecture is NOT replaced: Godot 4.x client, server-authoritative TypeScript rules in `server/packages/core`, PostgreSQL, HTTP + WebSocket gateway. Android APK validation becomes the next milestone. No physical-device approval is claimed anywhere in this file.

## 1. Feasibility verdict: YES, no architecture change needed
Facts checked on current `main` (2026-12-22, container, desktop Chromium + software WebGL, i.e. NOT real hardware):
| Check | Result |
|---|---|
| Export presets | `Web Preview` (single-threaded, custom shell `client/web/shell.html`) already exists and exports in about 7 s (`tools/export_builds.sh web`). Needs an `--import` pass first on a clean checkout (otherwise `ui_fonts.gd` fails to compile once) |
| Renderer | `gl_compatibility` = WebGL2. WebGL2 context obtained at desktop 1280x720 and a phone-sized emulation (820x360 CSS px at DPR 2, canvas 1640x720) |
| Native-only features in the client | none found: no GDExtension, no threads, no raw sockets, no `OS.execute`; networking is HTTPRequest/WebSocketPeer, both work in browsers |
| Dependencies | GdUnit4 is test-only and excluded from the export; the rules engine lives on the server, so no TypeScript/Node dependency reaches the browser |
| Size | wasm 32.2 MB (9.6 MB gzip), pck 15.2 MB (14.6 MB gzip; PNG already compressed): about 24 MB first load, cacheable. Brotli would help the wasm only |
| Boot | 8.2 s to a drawn login screen with software GL in the container (not a hardware or phone number). No console errors; only a GPU-stall performance notice from software GL; JS heap 42-45 MB |
| Layout | phone-size emulation renders the 2460x1080-class layout path (canvas 1640x720). Screenshots: `documentation/review/web_m2/boot_desktop.png`, `boot_phone.png` (emulation, not the Redmi 14C) |
| Existing evidence | `documentation/runbooks/web_preview.md`: register/login/Tamer creation over the same-origin proxy, battle and VFX demos played in a browser, ▶ ▼ ▲ glyph fix (D-ENG-044) |

## 2. Limitations and blockers (each with an owner; none is a design change)
| # | Item | Why it matters | Owner / action |
|---|---|---|---|
| B1 | **Hosting and URL.** The build must be reachable by URL over HTTPS; the game server must then be reached over HTTPS/WSS (mixed content is blocked) | "opens through a URL" | DIRECTOR: choose the host (existing Cloudflare dev-edge Worker/Tunnel, runbook `dev_edge.md`, can front the server; a static host for the build is needed) and approve any CI deploy step; any Cloudflare token only through the secure credential form, never chat or repo |
| B2 | **Same origin or CORS.** The API sends no CORS headers; the preview uses a same-origin proxy | browser blocks cross-origin calls | ENG: keep the same-origin proxy (`tools/web_preview/serve.ts`, Caddy/Worker equivalent) or add an allow-listed CORS policy (server change, small) |
| B3 | **Session persistence on refresh.** The refresh token is stored in `user://session.cfg`, which in a browser is IndexedDB; whether it survives a refresh, a closed tab and private mode is UNVERIFIED | reload and "stay signed in" | ENG: test and, if needed, add an explicit sync/fallback (still a server-validated refresh token, nothing trusted client-side) |
| B4 | **Reconnect.** Mobile browsers suspend background tabs and drop WebSockets; a refresh mid-encounter or mid-battle must resume the same encounter/battle | persistence rule U1, idempotent resolution | ENG: the server already resumes (`world_resume`, `battle_resume`, tested); the client path must be exercised in a browser |
| B5 | **Text input on phone browsers.** Godot Web does not always raise the on-screen keyboard for `LineEdit` (`html/experimental_virtual_keyboard` is off); login, register and Tamer name need it | Redmi 14C browser | ENG: test; if it fails, add an HTML overlay input bridge in the shell |
| B6 | **Audio.** No audio exists in the client; browsers need a user gesture before sound | "validate audio" | DES/ART: sound list and assets are not specified; ENG can wire a gesture-unlock and a bus only after that. Reported as absent, not faked |
| B7 | **Viewport, fullscreen and safe area.** Browser chrome, notch and address bar change the visible area; landscape lock needs a user gesture; `get_display_safe_area` is the full window on Web | scaling checks | ENG: CSS `env(safe-area-inset-*)` into `HIRAYA_CONFIG`, fullscreen button, rotate hint; verify on a real phone browser |
| B8 | **Memory and textures.** Web export ships uncompressed textures (`vram_texture_compression/for_mobile=false`); `assets/` is 24 MB on disk, Beast sheets are large | low-RAM phone browsers | ART + ENG: measure peak memory on the Redmi 14C browser; the size classes (L = 480 px) stay |
| B9 | **Performance on a phone browser.** Only software-GL numbers exist (avg 49 ms frame in the container) | playability | needs the real device browser (Redmi 14C) and a person; cannot be claimed from here |
| B10 | **Content gates (unchanged by the platform change):** the 96x64 region layout as tile data (DES), Tamer Center spec (DES), taming currency and payment-off behaviour (DIRECTOR/DES, R-ENG-023), starter kit (R-ENG-019), NPC/discovery rewards and BC economy (HOLD), art for world/NPCs/Tamer Center (ART, concept stage, budget approval pending), UI wording (56 PROPOSED strings) | "complete VS-1 loop with all required content" | DES, ART, DIRECTOR per `dependency_register.md` |
| B11 | **Real-device browser validation** (Redmi 14C Chrome/Xiaomi browser) needs the phone and a person | item 8 of the directive | DIRECTOR/devices |

## 3. Required technical changes (what ENG will build)
| # | Change | Depends on |
|---|---|---|
| T1 | Make `Web Preview` the primary build: rename to a release-style "Web VS-1" preset; strip test scenes; keep debug export until acceptance; loading screen with progress bar and an error page for WebGL2/"no WebAssembly" | none |
| T2 | In-browser end-to-end drivers (like `tools/starter_e2e.sh`, but run by Playwright against the exported build and the real server): register, Tamer, free starter, world step, guided encounter, battle, capture, collection, refresh at each stage, reconnect (drop the socket), sign-out/in | none; payments stay off |
| T3 | Session persistence and refresh test (B3) and fix if required | none |
| T4 | Viewport/safe-area/fullscreen/orientation bridge in `shell.html` and `web_config.gd` (B7); text-input check (B5) | none |
| T5 | Client path for the rest of the loop: capture result -> Collection -> Beast details -> Add to party (server route exists); Taming screen **only** when DR-03 is answered (until then the player sees the DES-worded "taming is not available yet" message, payments off) | DR-03 for taming; DES wording |
| T6 | World scene with the 96x64 layout from DES, three habitats, 4 NPCs (incl. the Warden), 2 discovery points, Cave Gate; placeholder art tracked in the register until ART delivers | DR-01 (DES tile data), ART |
| T7 | Tamer Center screens on existing recovery/items/wallet services | DR-02 (DES spec), ART |
| T8 | String loader and validator for the 67 D-6 keys; player-facing errors and first-session onboarding hints | DES wording |
| T9 | Hosting package: `tools/web_preview/serve.ts` proxy as the reference, static deploy recipe, https/wss config, cache headers (hashed file names or `no-store` during testing), brotli | B1 (DIRECTOR) |
| T10 | Mobile-browser pass: desktop first (Chromium, Firefox), then phone-size emulation (labelled emulation), then the Redmi 14C browser with a person (B11) | devices |

## 4. Estimate (ENG working sessions; effort only, not a date, and excludes waiting for other departments)
| Work | Sessions |
|---|---|
| T1 + T3 + T4 (build, persistence, viewport) | 2 |
| T2 (browser e2e drivers and refresh/reconnect cases) | 2-3 |
| T5 (Collection -> Add to party client; Taming client after DR-03) | 2 (+1 for Taming) |
| T6 (world scene on real layout; encounters, NPCs, POIs in browser) | 3-4 after DES layout data |
| T7 (Tamer Center screens) | 3 after DES spec |
| T8 (strings, errors, onboarding) | 1-2 |
| T9 (hosting package) | 1, plus the director's host decision |
| T10 (mobile pass, fixes) | 2, plus a device session with a person |
Roughly 17-22 ENG sessions of work in total, of which about 6 can start now (T1-T4, T8 loader, T5 party part) and the rest are gated by the register rows. A complete browser-playable VS-1 with ALL required content also depends on DES and ART deliveries; ENG cannot shorten those.

## 5. What does not change
Server-authoritative rules, PostgreSQL, ledgers, payment flags (no payment activation, no bypass, no new taming currency, no BC/BE conversion invented), the free non-harvestable starter, normal harvest for later Beasts, R-ENG-015 stays separate and unapproved, handoff migration on hold, the frozen VFX fixture untouched.

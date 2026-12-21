# Implementation Status — Hiraya Wildlands

Owned by ENG. ART and DES request changes via their handoff files.
Status: NOT STARTED · IN PROGRESS · BUILT (code exists) · DONE (built + tested + verified in game/device)

| System | Milestone | Status | Tests | Task |
|---|---|---|---|---|
| Monorepo skeleton + CI | M0 | DONE — CI green on GitHub (run 50735520573) | client: 2 GdUnit4 (engine pin, D-19 display); server: 6 Vitest (core purity guard); both pass locally on the pinned toolchain | ENG-001a/b/c |
| Schemas + data validator | M0 | DONE — all schemas (shared, element table, economy, beast, card, status, habitat, item, sku, combat params), validator, CLIENT-APPROVED value guard, cross-file checks, CI step. POI/NPC/region/quest schemas not written. CI green on `main` (63ea777). DONE for ENG-002 scope | 30 Vitest for validator | ENG-002 |
| Handoff CI check | M0 | DONE — CI job `handoff` green on GitHub (d4ce2b0) | 40 Vitest (ownership table, rules, real git repos via the CLI) | ENG-003 |
| Compose + DB migrations | M0 | BUILT (004a, 004b); compose NOT STARTED anywhere — 004a: migrations 0001–0004 (accounts, sessions, Tamers, Beasts, inventory, ledger_txn/BC/BE, balances, app role), runner, CI Postgres service. 004b: `compose.yaml` (postgres 16.16, migrate, api, realtime, Caddy), Dockerfile, health stubs; parsed with `docker compose config` and its steps replayed by hand, never run in Docker (KI-ENG-006). party_slots, formation, quest_progress, world_flags, recovery_jobs, capture_log, harvests, withdrawals, referral and battle tables come with their features (purchases: migration 0005, ENG-007) | 29 Vitest integration tests on real Postgres 16 (26 DB + 3 health) | ENG-004 |
| BC/BE ledgers | M0 | DONE (package + reconciliation); referral/commission, withdrawal-hold and purchase flows come with their features | 17 Vitest integration tests on real Postgres 16, run as the app role: idempotent replay, key reuse, rollback on insufficient funds, 10 parallel retries, no overdraw under parallel spends, no deadlock on opposite-order fan-out, seeded random run reconciles, tampering and entry gaps detected | ENG-005 |
| Accounts + Tamer creation | M0 | DONE (placeholder UI) — 006a server API (register, login, refresh, logout, me, Tamer create, name check); 006b Godot Login/Register/TamerCreation screens, ApiClient, Session autoload, boot scene; default Godot theme, placeholder option ids, no art | 23 Vitest tests (units + API integration on real Postgres); 19 GdUnit4 tests (ApiClient with a fake transport, the three screens, session restore); manual end-to-end: the real Godot ApiClient registered, created a Tamer, hit a wrong login and auto-refreshed against the real API and Postgres | ENG-006 |
| Payments (sandbox) | M0 | DONE for Beast Candy (the only item that can be sold today); starter Beast and taming are built but refuse with `not_configured` until Beast data exists (R-ENG-006). Sandbox provider only, `payments_enabled` off | 23 new Vitest integration tests on real Postgres 16 (service 18, API 5): server-side pricing, idempotent create, signed webhooks stored as received, exactly-once fulfilment (5 parallel webhooks), amount mismatch, late payment, refund, reconcile, append-only history. Real API process smoke-run: disabled -> enabled -> pay -> fulfilled | ENG-007 |
| Asset validator | M1 | DONE (ENG-012a/b): `npm run validate:assets` — names, PNG sizes and padding, licenses, placeholders, rig scenes, import settings (+ `--fix-imports`). Never run on real art yet (KI-ENG-020); not in CI | 21 Vitest incl. a rig saved by Godot 4.8 | ENG-012 |
| Art pipeline proof (1 Beast) | M0 | NOT STARTED | — | ART-004 |
| Combat engine | M1 | DONE for ENG-008 scope: pure engine (create, legal actions, apply command), RNG streams, formulas, turn order, AP, cards and targeting, statuses, cooldowns, Defend, Switch, Reposition, replacement, capture, flee, rewards, JSON-safe state. NOT done: AI (ENG-009), player-choice replacement, loader from `/data`, round limit, PvP timers (KI-ENG-014…016) | 87 new Vitest tests in `server/packages/core/test` (DES vectors D1–D7, T-ORD, T-AP, T-STS, T-CAP, T-EXP incl. X1–X9, T-CD, T-HEAL, T-LVL, replay and JSON round trip) | ENG-008 |
| Battle AI profiles | M1 | DONE (ENG-009a): aggressive, defensive, elemental; legal-only, `ai` stream, deterministic | 10 Vitest (choices per profile, never flee/switch, 81 AI-vs-AI games with zero rejected commands, replay) | ENG-009a |
| Balance simulator | M1 | DONE (ENG-009b/c): `loadCombatData` + `tools/balance_sim` CLI (duel, team, mirror, roster); not yet: element-edge study, challenger preset, per-card usage stats, parallel runs | 10 Vitest (loader 4, sim 6) | ENG-009 |
| Battle rooms + snapshots | M1 | DONE for wild/NPC battles (ENG-010a/b): battle service, snapshot + append-only log per action, resume, 10-min wild idle rule, WebSocket gateway with auth, replacement of old connection, rate limit. NOT done: PvP rooms and timers, applying results to Beasts, Godot client (KI-ENG-017/018) | 23 new Vitest (battle service 11 incl. concurrency and log replay; gateway + protocol 13) on real Postgres 16; real realtime process smoke-run | ENG-010 |
| Battle scene | M1 | DONE (placeholder rigs, ENG-011): RealtimeClient (auth, resume, reconnect), BattleEventPlayer, BattleScreen + `battle.tscn`; played a real server battle to Victory end to end. NOT done: art/animation/sound, names and card costs (no client content DB), entry from the game flow, phone layout check (KI-ENG-019) | 18 new GdUnit4 (37 total), recorded real-battle fixture replay | ENG-011 |
| Overworld + encounters | M2 | NOT STARTED | — | ENG-013 |
| POIs + NPC Tamers | M2 | NOT STARTED | — | ENG-014 |
| Capture + taming + initial Beast | M2 | NOT STARTED | — | ENG-015 |
| Progression + harvest | M2 | NOT STARTED | — | ENG-016 |
| Recovery + wallet | M2 | NOT STARTED | — | ENG-017 |
| Multiplayer presence | M3 | NOT STARTED | — | ENG-019 |
| HIRAYA NETWORK | M4 | NOT STARTED | — | ENG-020 |
| Withdrawals | M4 | NOT STARTED | — | ENG-021 |
| Live payments + history + admin | M4 | NOT STARTED | — | ENG-022 |
| PvP | M5 | NOT STARTED | — | ENG-023 |

**Not done (2026-12-21):** everything except the ENG-001 skeleton (no gameplay, scenes or services yet). Pinned toolchain: Godot 4.8-stable + GdUnit4 v6.2.3 (`tools/godot_pins.env`),
Node 26.15.1 (`.nvmrc`). Architecture corrections recorded (ledger idempotency D-ENG-006, withdrawal
fee in config D-ENG-007, provisional damage rounding D-ENG-004) — documents only, no code yet.

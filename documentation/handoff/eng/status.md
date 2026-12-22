# ENG status — DRAFT for director review (not committed, not authoritative until the migration is approved)

Owner: ENG. Baseline: `main` = `91eaa98`, GitHub Actions run 337: server, client, handoff all success (checked 2026-12-22). Tests: server 439 passed + 1 todo; GdUnit4 167 cases, 0 failures.
Rule: approval status (CLIENT-APPROVED / DIRECTOR-APPROVED FOR VS-1 / PROPOSED / TBD) is kept separate from implementation, integration and verification. Evidence = commit or document; "device" means a physical Android device, which has NOT happened yet.

Columns: **Built** = code exists. **Tested** = automated tests pass in CI. **Integrated** = reachable by a player in the running client from `boot.tscn` (login → Tamer creation → `WorldScene`). **Device** = run on the Redmi 14C or any physical device (none yet).

| Capability | Built | Tested | Integrated | Device | Evidence / note |
|---|---|---|---|---|---|
| Accounts, login, Tamer creation (placeholder UI) | yes | yes | **yes** | no | ENG-006 (`87a2f1a`,`356d954`); option ids are placeholders (R-ENG-005) |
| World scene: movement, encounters, NPC, POI | yes (placeholder map, no art) | yes + real-server e2e | **yes** | no | D-ENG-043, `decf6d1`; e2e evidence `documentation/review/world_flow/` |
| Pre-battle formation, confirmation, cancel/reopen (U1) | yes | yes | **yes** (via WorldScene) | no | D-ENG-039..043; reason texts D-ENG-047 `941d8fd` |
| Battle: turn play, cards, defend/switch/flee, Use Capsule | yes | yes | **yes** (from encounters) | no | ENG-008/010/011; battle screen is placeholder art for 6 of 8 species |
| Battle result / return to world | partial | partly | **yes** | no | verified in code: end text in the log, world shows "Battle over." (`world_scene.gd:226-231`); NO result screen (EXP, level-up, captured Beast, rewards) |
| Static battler art: Mudhorn (02), Sprigdeer (01) | yes | yes | **yes** | no | `BATTLER_SPECIES` limited to these two (D-ENG-034) |
| Static battler art: 03–08 | no | no | **no** (coloured boxes) | no | PNGs exist in `client/assets/beasts/`, never imported or wired; needs director lift of the D-ENG-034 limit |
| Capture (battle action) | yes (engine + Use Capsule button) | yes | partly | no | capsule look is Q-V1 (TBD); capture creates a `captured` Beast server-side |
| Starter Beast pick + taming purchase (sandbox) | server only | server tests | **no** | no | `GET /starters`, `POST /purchases`, `/sandbox/pay` have no client call or screen. A new account has no party → world returns `no_beasts` (`world/service.ts:160,184`) |
| Collection / Beast list screen | `ApiClient.beasts()` only | no | **no** | no | no screen |
| Progression: EXP, level-up, card unlock | server | yes | **no UI** | no | server saves after battle; no level-up or result presentation; equip cards has `ApiClient.equip_cards`, no screen |
| Harvest preview + confirm | server + `HarvestScreen` | yes | **no** (screen never instantiated) | no | no feature flag (KI-ENG-027) |
| Tamer Center (recovery), healing potion, Candy | server + `ApiClient` calls | yes | **no screen** | no | KI-ENG-028 |
| Wallet (BC/BE) | server + `WalletScreen` | yes | **no** (never instantiated) | no | |
| Ledgers (BC, BE), reconciliation | yes | yes (17 integration) | server-side | n/a | invariants tested on real Postgres |
| Realtime battle rooms, reconnect | yes | yes | yes | no | |
| Phone layout | emulated | 3 layout tests | yes | **no** | D-ENG-045; 1.2 cm Back-row target NOT measured |
| Android capture APK | built, signature-verified | n/a | n/a | **no** | `1577371`; SHA-256 in `BUILD_RECORD.md` |
| VFX prototype | yes | yes | yes | no | provisionally accepted; expansion not approved |
| Asset validator | yes | yes | not in CI | n/a | 0 errors, 8 warnings (rig/parts rule is obsolete, see plan) |

Not claimed: Android approval, any device result, any real art beyond the two battlers, any playtest. Out of VS-1 for now (NOT STARTED): presence/zones, referral, withdrawals, live payments, PvP.

Open ENG items: see `eng_to_des.md`, `eng_to_art.md` and the reconciliation report. Frozen review evidence: `client/test/fixtures/vfx_sequence.json` (D-ENG-048/049).

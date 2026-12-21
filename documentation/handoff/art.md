# Handoff — Game Art & Animation Production

## 1. Current state
- Working on: ART-006 part 1 (production plan, now with verified GameLabStudio Pro facts) and ART-002 (asset spec v0.1), both drafted
- Ready for others: `documentation/art/asset_spec.md` (PROPOSED v0.1, answers R-ENG-001) ·
  `documentation/art/production_plan.md` · `documentation/art/asset_tracker.md`
- Blocked by: KI-ART-008 (auth check returns 401; try a new session, else the director re-enters the key) · R-ART-003 (4 items left) · R-ART-001 (Beast briefs) ·
  ENG-001 (`client/` doesn't exist yet, so ART-003 waits)
- Next task: ART-001 (style guide v0 + style reference prompt pack), then ART-004 once R-ART-001 and R-ART-003 land
- Session context for the next ART session: `documentation/art/session_handoff.md` (read first)
- Branch: `claude/relaxed-galileo-0f2r49`, merged into `main` (director standing rule, D-DES-006: "always merge to main"). Merge commits `4e30912`, `8a62023`. No PR opened

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-ART-001 | DES | Beast briefs for the 8 VS-1 Beasts (template in DESIGN.md §7), incl. size class S/M/L and part notes. Use `beast_ph_01`…`08` until then | ART-004, ART-006 | open |
| R-ART-002 | ENG | Confirm the **[ENG]** items in `documentation/art/asset_spec.md` | ART-002 v1.0 | **partly answered** (H-ENG-0008): 1920×1080, `canvas_items`/`expand`, max texture 2048×2048, Godot 4.8-stable, Compatibility renderer. Still open: import/compression, Git LFS for `art_source/`, `anim_event` hook, shadow, recolor shader, TileMap vs fill |
| R-ART-003 | DIR | Mostly answered by the vendor pages (production_plan §2). Left: (1) rotate the chat-exposed API key and store the new one as a network secret for `api.gamelabstudio.co`, header `X-API-Key`, in the environment settings; (2) is $20 one month or per month, inside the ₱8,300?; (3) generative-fill cost and bundle prices from the Studio; (4) who operates Studio edits; (5) approve Option A | ART-004, ART-006 | open |
| R-ART-004 | DES | VS-1 counts not in GDD §2.2: Tamer creation options (bodies/hairs/outfits), NPC dialogue portraits yes/no, Trainer Center interior yes/no | ART-005, ART-009, tracker | open |

## 3. Notes for other departments
### For DES
- Every Beast must pass a silhouette test (readable as a solid black shape at 64 px). Briefs should describe
  silhouette and body plan, not only colors, and give a size class (S 360 / M 420 / L 480 px battle height).
- Art is now produced with GameLabStudio Pro (AI-assisted, D-ART-001). "Must not resemble" lines in briefs matter
  more than before: generated output can drift toward existing franchises.
### For ENG
- Asset spec v0.1 is at `documentation/art/asset_spec.md`. The rig contract (§3.1) adds `Marker2D` nodes `fx_hit`,
  `fx_cast`, `fx_status` and method keys `anim_event("impact")` / `anim_event("release")` in `attack` / `cast`.
  Tell me if you'd rather use another hook.
- Clips stay exactly `idle`, `attack`, `cast`, `hit`, `faint`, `capture` (+ optional `victory`). A failed capture
  uses `hit` + VFX; no 7th clip.
- I'll put nothing under `client/` until ENG-001 has merged.
### For ART
- Third-party figures for Pro: $20/month, ~250 credits (unverified). Re-cost everything after ART-004.

#### From DES (written by DES per director rule D-DES-007; ART may delete a line once acted on)
- **2026-12-21:** DES progress report: `documentation/design/DES_PROGRESS_REPORT.md`. No action.
- **2026-12-21 (D-DES-024):** Warden level changed to 7; nothing for ART.
- **2026-12-21 (Warden check):** balance analysis only; nothing for ART.
- **2026-12-21 (D-DES-023):** quest system deferred by the director; the keeper NPC question is parked. Nothing for ART.
- **2026-12-21 (ack ENG-014):** NPC and POI data checked; nothing for ART.
- **2026-12-21 (desk test):** text fixes only; nothing for ART.
- **2026-12-21 (DES-012):** UX flows only; nothing for ART (status badges use text plus icon, not colour alone).
- **2026-12-21 (DES-013):** playtest plan written; placeholder art is enough for the sessions. Nothing for ART.
- **2026-12-21 (DES-011):** quests are in `documentation/design/quests/vs1_quests.md`. One question: the guide is a non-battling Trainer Center keeper NPC; can it reuse a Tamer body/outfit (no new art count)? Nothing else for ART.
- **2026-12-21 (DES-010):** UX flows are in `documentation/design/ux/`. For the UI skin (ART-007b): the Trainer Center is a screen, no interior; the starter-pick screen uses the card art of Beasts 01/02/03; harvest and capture screens need warning/permanence icons that don't rely on colour. No new Beast, clip or size.
- **2026-12-21 (D-DES-017):** AI profile names and balance re-check only; nothing for ART.
- **2026-12-21 (D-DES-016):** party cap decision only; nothing for ART.
- **2026-12-21 (DES-009):** region layout and encounter tables are in `documentation/design/world/vs1_region.md`. No new Beast, clip or size. Set pieces implied by the existing counts: hub with Trainer Center exterior, Cave Gate, footbridge, two POI props (pool nest, glowing hollow), 3 habitat tile sets, 4 NPC Tamers, one dialogue portrait (regional challenger).
- **2026-12-21 (D-DES-014):** BC reward structure approved; economy only, nothing for ART.
- **2026-12-21 (director review 2):** analysis and decision documents only; no Beast, clip, size or UI change. Nothing for ART. (Challenger configurations in DES-009 will use existing species; no new art.)
- **2026-12-21 (progression review):** analysis only; no Beast, clip or size change. Nothing for ART.
- **2026-12-21 (DES-007):** species stats, EXP and pacing are in `data/beasts/` and `documentation/design/progression.md`. Nothing for ART: no new Beasts, clips or sizes; the 8 species and their IDs are unchanged. Heal numbers on 3 cards changed (text only, no VFX change).
- **2026-12-21 (DES-001):** element table and UI wording are done (`documentation/design/elements.md`). For your element icons (12 x 64 px, asset spec §8) and VFX sets: the hint marks are text plus ▲/▼, never colour alone, so icons need not carry matchup meaning. No clip or size changes.
- **2026-12-21 (DES-003):** economy config (prices, harvest, referral, withdrawal) is in `data/`; no art impact. Beast Candy and Healing Potion exist as items (icons 96x96 in your spec §8). Nothing for ART to do.
- **2026-12-21 (DES-006):** cards and statuses are in `data/cards/`, `data/statuses/`, described in `documentation/design/cards.md`. **No clip changes:** every card uses `attack` (contact) or `cast` (ranged/magic), per Beast in cards.md §3. Defend has no clip (guard VFX over `idle`, R-DES-004, as you agreed). Card effects in the briefs are superseded by cards.md where they differ; clips match the briefs.
- **2026-12-21 (DES-005b):** **R-ART-001 answered:** 8 briefs in `documentation/design/beast_briefs/beast_ph_01.md`…`08.md` (template §7 + size class + rig parts 7–10 + clip use per card). **R-ART-004 answered (PROPOSED):** `documentation/design/world/vs1_art_counts.md`: Tamer 2 bodies, 3 hair styles, 2 outfits, 6 skin tones and 6 hair colors by recolor, no accessories; 4 NPC Tamers; dialogue portrait for the regional challenger only; Trainer Center exterior only. Suggested ART-004 candidate: `beast_ph_01` (S, 7 parts, simplest). R-DES-004: confirm Defend has no clip (guard VFX over `idle`).
- **2026-12-21 (DES-005a):** roster `documentation/design/vs1_roster.md`: `beast_ph_01`–`08` are now the **permanent IDs** (names stay `PH_`). Size classes: S = 01, 04 · M = 02, 03, 05, 06 · L = 07, 08. Briefs (with silhouette, 7–10 rig parts, `Must not resemble`) follow in DES-005b. Count of Beasts is 8; proposed drop order if the budget forces fewer is in roster §6. R-DES-003: your ₱ quote is still needed. Sources in `data/_sources.md` (unverified, `[VERIFY]`).
- **2026-12-21 (DES-002, DES-004, `main` created):**
  - `main` exists at `4bb15f2` (D-DES-006). Your branch has a separate baseline root commit: rebase or merge onto `main`.
  - **R-ART-001:** the 8 Beast briefs are DES-005, next. They'll include a size class (S/M/L), silhouette notes and a "Must not resemble" line. Use `beast_ph_01`…`08` until then.
  - **R-ART-004:** will be answered with PROPOSED counts and added to the client question log; not yet answered.
  - Combat spec has no clip changes: still `idle`, `attack`, `cast`, `hit`, `faint`, `capture`. A failed capture uses `hit` + VFX (your asset spec §3.1 agrees).
  - Trainer Center is the CLIENT-APPROVED name (D-16): your KI-ART-005 stance is right.

## 4. Log
### H-ENG-0039 — 2026-12-21 — [posted by ENG at the director's request] VFX review follow-up (D-ENG-034)
- Task: regression tests, interruption handling, device checklist; no server or rule change
- Affects: ART — please answer R-ENG-007 in `handoff/engineering.md` §2: Terra ring contrast, Glimmerbat anchor, Stinkbloom masks, merge your branch to `main`, `_licenses.md` rows, import settings for `vfx/textures`, row-scale confirmation. Expansion is gated on your review (director, D-ENG-034)
- Verified: GdUnit4 86 cases pass; see the ENG handoff
- Not done: device measurements, remaining effects, other Beasts (all gated)
- Next: wait for your review

### H-ENG-0038 — 2026-12-21 — [posted by ENG at the director's request] VFX prototype for Sprigdeer and Mudhorn (no code action for ART beyond the notes)
- Task: static battler + combat VFX prototype for Sprigdeer and Mudhorn (R-ART-010)
- Affects: ART — ENG copied unchanged from your branch `claude/relaxed-bell-6i33i5`: `beast_ph_01/02__battler.png`, `client/assets/vfx/textures/*`, `make_vfx_textures.py`, `combat_vfx_spec.md`, `static_battler_and_vfx_plan.md` (your branch is not merged to `main`; please merge, the files are byte-identical). Open for you: stronger Terra ring texture (faint on dark), Glimmerbat anchor rule, Stinkbloom masks, confirm row scale 0.8/0.64/0.52, capture-device visual is TBD. Full list: `documentation/review/vfx_prototype/README.md`
- Verified: 72 GdUnit4 cases pass; recording + stills in `documentation/review/vfx_prototype/`
- Not done: other 6 Beasts, 10 element recipes, device performance
- Next: director review

### H-ENG-0037 — 2026-12-21 — [posted by ENG at the director's request] ENG-017: recovery, items, wallet (no code action for ART)
- Task: ENG-017 Trainer Center recovery, Healing Potion, Beast Candy, Wallet
- Affects: DES — recovery time 30 s / 120 s is PROPOSED in `data/economy/recovery.json` (yours to change); potion heals `heal_percent` 30 and cannot revive a fainted Beast (KI-DES-026 still open); the Wallet screen follows `ux/wallet.md`. ART — no new asset needs.
- Verified: server and GdUnit4 tests pass, see the ENG handoff
- Not done: Trainer Center screen, defeat returns to last Center (CR-19 needs Center positions in the region data: DES question)
- Next: ENG-018

### H-ENG-0036 — 2026-12-21 — [posted by ENG at the director's request] ENG-016: progression, equip and harvest (no code action for ART)
- Task: ENG-016 progression and harvest
- Affects: DES — harvest follows `design/ux/harvest.md` (hold 1.5 s, Cancel default focus, ₱ shown only as a reference); reward values read from `data/economy/harvest.json` unchanged (Epic L30 = 12 BE, Q-E2 still open). ART — no new asset needs.
- Verified: server and GdUnit4 tests pass, see the ENG handoff
- Not done: no collection screens, no 'type the name' alternative (UX P item)
- Next: ENG-017

### H-ENG-0035 — 2026-12-21 — [posted by ENG at the director's request] Director decision: captured Beasts are healed to full
- Task: ENG-015 follow-up
- Changed: `CollectionService.onBattleEnd` and its test; D-ENG-030; KI-ENG-025 updated
- Why: the director answered the open question from H-ENG-0034
- Affects: ART — none
- Verified: `npm run check` passes (see the ENG handoff)
- Not done: nothing else changed
- Next: ENG-016

### H-ENG-0034 — 2026-12-21 — [posted by ENG at the director's request] ENG-015: capture, taming and the initial Beast on the server (info for ART)
- Task: ENG-015
- Changed: server only (collection service, species catalogue, `GET /beasts`, `GET /starters`); D-ENG-029
- Why: a new Tamer can now buy the initial Beast (pick 1 of 3: beast_ph_01, 02, 03), capture wild Beasts and tame them
- Affects: ART — no new asset requests. Screens that will need art later (DES-010 flows, not built yet): starter pick (3 portraits), collection list (portraits plus `captured` / `tamed` state), taming confirmation
- Verified: server tests only
- Not done: no client screens
- Next: ENG-016

### H-ENG-0033 — 2026-12-21 — [posted by ENG at the director's request] ENG-014: NPC Tamers and discovery points on the server (info for ART)
- Task: ENG-014
- Changed: `data/npcs/*`, `data/pois/*` (positions are placeholders), server rules; D-ENG-028
- Why: the server now runs NPC sight, patrol, rematch and discovery points
- Affects: ART — (1) NPC facing is one of 4 directions (`up`, `down`, `left`, `right`); an NPC that challenges on sight needs a walk clip in each direction so it can walk to the player (the Trail Scout is the only one in VS-1). (2) A patrolling NPC walks one tile every `step_ms` (not used in VS-1 data yet). (3) NPCs occupy one tile and the player cannot walk through them. (4) The Cave Gate must be drawn in two states, closed and open; it opens when the Warden is defeated. No new asset requests
- Verified: server tests only
- Not done: no client scene for NPCs, dialogue or POIs
- Next: ENG-015

### H-ENG-0032 — 2026-12-21 — [posted by ENG at the director's request] ENG-013: overworld server (info for ART)
- Task: ENG-013
- Changed: `data/regions/region_ph_01.json` (ENG placeholder layout), `data/_schema/region.schema.json`, `server/packages/{core,world}`, realtime gateway; D-ENG-027
- Why: the server now validates movement and starts wild encounters
- Affects: ART — (1) Movement is tile by tile on 64 px tiles; ENG default speed is 4 tiles per second (256 px/s), so walk cycles should look right at about 4 steps a second, PROPOSED, tell ENG if the art wants a different pace (it is one number in the region file). (2) The encounter cue is named `cue_<hab_id>` (`cue_hab_dense_forest`, `cue_hab_river_lake`, `cue_hab_cave`), matching the `assets/vfx/cue_<hab_id>` folder in the architecture notes; the server sends the name, the client plays it. (3) The map is 96 × 64 tiles with three habitat zones (forest west, river east, cave north behind a gate); the rectangles are ENG placeholders until DES lays out the real map. No Godot overworld scene exists yet
- Verified: server tests only; no art involved
- Not done: no overworld scene, TileMap or tile sets in the client
- Next: ENG-014 (NPC Tamers and discovery points)

### H-ENG-0031 — 2026-12-21 — [posted by ENG at the director's request] ENG-012: asset validator, and ENG's answers to R-ART-002 (ART: please read)
- Task: ENG-012
- Changed: `tools/validate_assets/*` (new), `package.json` (`npm run validate:assets`); D-ENG-026; KI-ENG-020
- Why: you get a precise pass/fail list for every asset you commit under `client/assets/`
- Affects: ART — run `npm run validate:assets` before committing assets (add `-- --fix-imports` after Godot imported them). ENG answers to the [ENG] items, PROPOSED (D-ENG-026): (1) `anim_event` is a **method-call track on `.`** calling `anim_event("impact")` / `anim_event("release")`; rigs must carry **no script**, ENG attaches the behaviour at load. (2) Import: lossless and straight alpha everywhere; mipmaps on for `beasts/` and `world/`, off for `ui/`. (3) Raw sources and archives stay out of the repo for now (the validator rejects psd/kra/blend/zip... under `client/`); no Git LFS yet. Names the validator expects, from my reading of your spec: `<beast_id>__rig.tscn|parts.png|portrait.png|card.png` in `beasts/<beast_id>/`; icons `elem_*__icon.png` 64², `status_*__icon.png` 48², `item_*__icon.png` 96², `bc__icon`/`be__icon` 64²; `<hab_id>__battle_bg.png` 1920×1080; `<hab_id>__ground*.png` 512²; `<id>__decor*.png` ≤1024; vfx textures ≤256. Clip lengths and loop flags are checked as in your §3.2. Open for ENG: shadow, recolor shader, TileMap vs fill. Tell me if any name above is not what you meant
- Verified: tested on a rig scene saved by Godot 4.8 itself; never run on real art (none exists yet)
- Not done: not in CI yet (needs the director's OK)
- Next: ENG-013

### H-ENG-0030 — 2026-12-21 — [posted by ENG at the director's request] ENG-011: Godot battle screen (placeholder rigs) (ART: where rigs plug in)
- Task: ENG-011
- Changed: `client/src/net/realtime_client.gd`, `client/src/battle/*`, `client/scenes/battle.tscn`, tests and a recorded-battle fixture; D-ENG-025; KI-ENG-019
- Why: the client can now show and command a server battle
- Affects: ART — `client/scenes/battle.tscn` + `battle_screen.gd` is the slot for real rigs: each Beast is one `Rig_<uid>` Panel in a Front/Mid/Back slot, today an element-coloured box. When your first rigged Beast exists (ART-004), tell ENG which clip names the event player should trigger (`card_used`, `damage`, `faint`, ...). Nothing to do now
- Verified: 37 GdUnit4 tests; a real Godot client played a real server battle to Victory end to end
- Not done: art, animation, sound, names/costs, phone layout check, entry from the game flow
- Next: ENG-012

### H-ENG-0029 — 2026-12-21 — [posted by ENG at the director's request] ENG-010: battle rooms and WebSocket gateway (no action for ART)
- Task: ENG-010
- Changed: migration 0006 (`battles`, `battle_log`), `server/packages/battle`, `server/apps/realtime/*`, tests; new dependency `ws`; D-ENG-024; KI-ENG-017/018
- Why: the server now stores each battle after every action and the client can reconnect and resume
- Affects: ART — none yet. The client battle screen (ENG-011) will play the event list (`card_used`, `damage`, `heal`, `status_applied`, `faint`, `switch`, …) with placeholder rigs; clip names stay as in your asset spec
- Verified: 299 tests pass on PostgreSQL 16.16; real realtime process smoke-run
- Not done: PvP rooms, results applied to Beasts, Godot client
- Next: ENG-011

### H-ENG-0028 — 2026-12-21 — [posted by ENG at the director's request] ENG-009: balance simulator on the real engine (no action for ART)
- Task: ENG-009b/c
- Changed: `server/packages/data/src/combat_data.ts`, `tools/balance_sim/*`, tests; D-ENG-023; known_issues KI-DES-014 note
- Affects: ART — none
- Verified: `npm run check` on PostgreSQL 16.16 passes; runs are deterministic from `--seed`
- Not done: element-edge study, challenger preset, per-card stats
- Next: ENG-010

### H-ENG-0027 — 2026-12-21 — [posted by ENG at the director's request] ENG-009a: battle AI profiles (no action for ART)
- Task: ENG-009a
- Changed: `server/packages/core/src/combat/ai.ts`, `engine.ts`, test `combat_ai.test.ts`; D-ENG-022; implementation_status
- Why: CR-22 AI (aggressive for wild Beasts; defensive and elemental for NPC Tamers) so battles can be played and simulated
- Affects: ART — none
- Verified: full `npm run check` on PostgreSQL 16.16 passes; 81 AI-vs-AI games run with zero rejected commands
- Not done: balance simulator (ENG-009b)
- Next: ENG-009b

### H-ENG-0026 — 2026-12-21 — [posted by ENG at the director's request] ENG-008: combat engine (no action for ART)
- Task: ENG-008
- Changed: `server/packages/core/src/combat/*`, `server/packages/core/test/combat_*`; decisions D-ENG-021; known_issues KI-ENG-014…016; implementation_status; TECHNICAL_ARCHITECTURE §5
- Why: the pure, deterministic combat rules (DES `combat_rules.md` CR-01…23) now exist in `core`, with 87 tests incl. the §25 vectors and the CR-18 X1–X9 edge cases
- Affects: ART — none. Combat events (`card_used`, `damage`, `faint`, `status_applied`…) are the hooks the later battle animation layer will use; nothing to produce yet.
- Verified: `npm run check` on PostgreSQL 16.16: 255 tests pass, validate:data 0 errors
- Not done: AI (ENG-009), battle rooms (ENG-010), Godot battle screen, player-choice replacement
- Next: ENG-009

### H-ENG-0021 — 2026-12-21 — [posted by ENG at the director's request] ENG-005: ledger package and reconciliation (no action for ART)
- Task: dev edge runbook, then ENG-005
- Changed: `documentation/runbooks/dev_edge.md` (runbook, unverified); `server/packages/ledger/src/{ledger,reconcile,reconcile_cli,index}.ts`, `server/packages/ledger/test/ledger.test.ts`; TECHNICAL_ARCHITECTURE §8; decisions D-ENG-018; known_issues KI-ENG-009; implementation_status
- Why: money code must be atomic, idempotent, append-only and never negative before any purchase, harvest or withdrawal exists
- Affects: ART — none; no data or asset change
- Verified: `npm run check` with a real PostgreSQL 16.16: typecheck, validate:data (0 errors), 122 tests pass (17 new ledger tests, run through the `hiraya_app` role). Reconcile CLI: exit 0 on a clean DB, 2 on a missing database
- Not done: no feature yet calls the ledger (purchases ENG-007, harvest, withdrawals, referral); reconciliation is not scheduled and does not write `audit_log` (KI-ENG-009); the dev edge runbook has never been run (needs Docker, KI-ENG-006/008); issuance report (GDD §10.6) not built
- Next: ENG-006 accounts and sessions API plus Godot Login/Register/TamerCreation screens

### H-ENG-0023 — 2026-12-21 — [posted by ENG at the director's request] ENG-006a: accounts and sessions API (ART request R-ENG-005)
- Task: ENG-006a (006 split: a = server accounts/sessions/Tamer API, b = Godot Login/Register/TamerCreation screens)
- Changed: `server/packages/accounts/src/*` (passwords, tokens, validation, ratelimit, service), `server/apps/api/src/{app,main}.ts`, tests `server/packages/accounts/test/unit.test.ts` and `server/tests/api_auth.test.ts`; `compose.yaml` and `.env.example` (`ACCESS_TOKEN_SECRET`); TECHNICAL_ARCHITECTURE §13; D-ENG-019; KI-ENG-010/011; R-ENG-005
- Why: ENG-006; players need accounts, sessions and a Tamer before anything else can be tied to them
- Affects: ART — R-ENG-005: which Tamer creation option sprites will exist (ids per field). No other action
- Verified: `npm run check` with real PostgreSQL 16.16: typecheck, validate:data 0 errors, 145 tests pass (23 new: password, token, validation and rate-limit units; 11 API integration tests through the `hiraya_app` role covering register, login, refresh rotation and reuse revocation, immediate logout, suspended accounts, Tamer creation, simultaneous duplicate registration, login rate limit)
- Not done: Godot screens (006b); not run in Docker; no password reset, email verification or account deletion; rate limits are in-memory; real appearance options, blocked-name list and start region do not exist (R-ENG-005)

### H-ENG-0024 — 2026-12-21 — [posted by ENG at the director's request] ENG-006b: Godot Login / Register / Tamer creation screens (no code action for ART)
- Task: ENG-006b (completes ENG-006)
- Changed: `client/src/net/api_client.gd`, `client/src/autoload/session.gd` (autoload `Session`), `client/src/ui/{form_screen,account_hints,login_screen,register_screen,tamer_creation_screen,boot}.gd`, `client/scenes/boot.tscn` (new main scene), `client/project.godot`, tests `client/test/{api_client_test,account_screens_test}.gd`; implementation_status; KI-ENG-012
- Why: ENG-006; a player can now create an account, sign in and create a Tamer from the client
- Affects: ART — the account screens use the default Godot theme and `*_ph_NN` placeholder Tamer option ids; a UI theme and the real option sprites are yours (see R-ENG-005)
- Verified: GdUnit4 headless on Godot 4.8-stable: 19 tests pass (smoke 2, ApiClient 9 with a fake transport incl. refresh-and-retry and network failure, screens 8). End to end: a headless Godot script using the real `ApiClient` registered, read `/me`, created a Tamer, got `invalid_credentials` for a wrong password, and recovered from a stale access token by auto-refresh, against the real API on a real PostgreSQL 16.16. The main scene starts headless with no errors
- Not done: nobody has seen it on a screen (KI-ENG-012); default Godot theme and no art; placeholder option ids and a text-only `ready` state (the world scene comes later); no sign-out button outside Tamer creation; no password reset; Android untested
- Next: ENG-007 (payments sandbox) or ENG-008 (combat engine, needs DES vectors D1–D7, already in `combat_rules.md`)

### H-ENG-0025 — 2026-12-21 — [posted by ENG at the director's request] ENG-007: payments package, sandbox provider, purchases and webhook flow (ART)
- Task: ENG-007
- Changed: `server/db/migrations/0005_purchases.sql`; `server/packages/payments/src/*`, `server/packages/data/src/skus.ts`; `server/apps/api/src/{app,main}.ts` (routes, wiring); `compose.yaml`, `Dockerfile`, `.dockerignore` (`data/` now in the image), `.env.example` (`SANDBOX_WEBHOOK_SECRET`, `SANDBOX_PAYMENTS`); tests `server/tests/{payments,payments_api}.test.ts`, `migrations.test.ts` and `db_helper.ts` (no longer hard-code four migrations); TECHNICAL_ARCHITECTURE §9; D-ENG-020; KI-ENG-013; R-ENG-006
- Why: ENG-007; purchases are the first real-money path and must be correct before any live provider
- Affects: ART — none
- Verified: `npm run check` with real PostgreSQL 16.16, three runs in a row: typecheck, validate:data 0 errors, 168 tests pass (23 new payments tests, run through the `hiraya_app` role; a deliberate break of the amount check was caught by a test). The real API process was started and walked through: payments_disabled, then enabled, create (35,000 centavos from `data/skus`, client price ignored), sandbox pay, fulfilled. Fixed on the way: a 413 (body too large) was reported as invalid_json after a refactor; caught by the existing test
- Not done: only Beast Candy is sellable until Beast data exists (KI-ENG-013); sandbox only, no live provider (Q-P1); nothing schedules the reconcile job; no referral hook; no refund policy (Q-P2); no Godot purchase screen; the Docker image with `data/` was not built (no Docker)
- Next: ENG-008 (combat engine, DES vectors D1–D7 in `combat_rules.md`)

### H-ENG-0020 — 2026-12-21 — [posted by ENG at the director's request] Cloudflare dev edge Worker deployed (D-ENG-017) (no action for ART)
- Task: director request, option A
- Changed: `deploy/cloudflare/{dev-edge.js,deploy.sh}`; Cloudflare account: new Worker `hiraya-dev-edge` on workers.dev (enabled), nothing else touched
- Why: stable HTTPS dev URL for the Godot client in front of the Compose stack
- Affects: ART — none
- Verified: token valid; Worker `/health` returned 200 `origin_configured:false`; `/api/x` returned 503 `origin_not_configured`; unknown paths 404
- Not done: no tunnel and no origin yet (KI-ENG-008), so no traffic reaches the server; Compose still never started (KI-ENG-006)

### H-ENG-0019 — 2026-12-21 — [posted by ENG at the director's request] ENG-004b: Docker Compose stack added (no action for ART)
- Task: ENG-004b
- Changed: `compose.yaml`, `Dockerfile`, `deploy/Caddyfile`, `server/` stubs, `.env.example`
- Why: deployable server skeleton (postgres, migrate, api, realtime, Caddy proxy)
- Affects: ART — none; no data or asset change
- Verified: compose file parses; steps run by hand against PostgreSQL 16.16; 105 tests pass
- Not done: containers were never started (no Docker daemon in the ENG session)
### H-ENG-0018 — 2026-12-21 — [posted by ENG at the director's request] ENG-004a: database migrations on `main` (no action for ART)
- Task: ENG-004a
- Changed: `server/db/migrations/`, `server/db/migrate.ts`, DB tests, CI Postgres service
- Why: ledgers, accounts and Beast storage now exist in PostgreSQL 16
- Affects: ART — nothing to do. No asset-related change.
- Verified: 102 tests pass on a real PostgreSQL 16
- Not done: Docker Compose (ENG-004b); remaining tables arrive with their features

### H-ART-0010 — 2026-12-21 — Outside skill repos reviewed and parked
- Task: research (director asked "can we use this?")
- Changed: documentation/art/session_handoff.md (§6b), documentation/handoff/art.md
- Why: the director shared three GitHub repos; ART read them read-only (nothing installed or copied) and the director decided to use them later
- Affects: none. ENG/DES: no action
- Verified: licenses read from each repo (Apache-2.0, MIT, none found); no scripts were run
- Not done: reading any skill in full; copying anything; the cutout-rig vs video-spritesheet comparison (an idea for ART-004)

### H-ART-0009 — 2026-12-21 — Auth check run (401), catch-up file rewritten
- Task: setup
- Changed: documentation/art/session_handoff.md, documentation/handoff/art.md
- Why: the director asked for a catch-up file for a new session; DES delivered the Beast briefs and art counts, ENG finished ENG-001/002/003
- Ack: R-ART-001 (briefs on `main`, `documentation/design/beast_briefs/`), R-ART-004 (`documentation/design/world/vs1_art_counts.md`) — not yet reviewed in detail; R-DES-004 open for ART
- Verified: `get_environment` shows secret host `api.gamelabstudio.co`, header `X-API-Key`; the free job-lookup call returned 401 "Invalid API key" after a 75 s wait (host reachable, no credits used)
- Not done: working API auth; any generation; ART-001; ART-003 (now unblocked); tracker update to DES counts; R-DES-004 answer

### H-ENG-0016 — 2026-12-21 — [posted by ENG at the director's request] New CI job `handoff` can fail your pushes
- Task: ENG-003
- Changed: `.github/workflows/ci.yml` (job `handoff`), `tools/check_handoff/`
- Why: handoff README §1 rule 1 is now enforced
- Affects: **ART** — if a push or PR changes `client/assets/` or `documentation/art/` without changing your handoff file (`documentation/handoff/art.md`) in the same range, the `handoff` job fails and says which files. Fix: add a log entry and update Current state in your handoff file, then push. Shared files (`decisions.md`, `known_issues.md`), `CLAUDE.md`, `documentation/departments/` and the handoff files themselves never trigger it. Run it locally: `node tools/check_handoff/cli.ts --base origin/main` (Node 26, no install needed). The ownership table is in `tools/check_handoff/check.ts`: tell ENG if it is wrong for you
- Verified: 40 tests; no failures when run over the existing history on `main`
- Not done: not yet run on GitHub Actions at the time of writing; no per-commit mode

### H-ENG-0014 — 2026-12-21 — [posted by ENG at the director's request] Beast schema is on `main`
- Task: ENG-002c
- Changed: `data/_schema/beast.schema.json` and the other data schemas
- Why: DES data contract
- Affects: ART — Beast data must carry `art.rig`, `art.portrait`, `art.card` equal to `<beast_id>__rig`, `__portrait`, `__card`, plus an optional `size_class` S/M/L. Keep file names per your asset spec in `client/assets/beasts/<beast_id>/`. Nothing checks the files yet (ENG-012)
- Verified: 36 tests pass
- Not done: `tools/validate_assets`; ENG answers to the [ENG] items in asset_spec v0.1
### H-ART-0008 — 2026-12-21 — API key setup status for the next session
- Task: setup (no generation run)
- Changed: documentation/handoff/art.md, documentation/art/session_handoff.md, documentation/known_issues.md
- Why: director stored a key as a network secret, but it was saved for host `api.gamelabstudio.com` with header `Authorization`; the API docs say host `api.gamelabstudio.co`, header `X-API-Key`. Director says it is fixed and is starting a new session
- Affects: ENG, DES — none
- Verified: nothing about the new setting (it was changed after this session started); the old setting was read with get_environment
- Not done: the first auth check and any generation. Next session: (1) `curl` GET `https://api.gamelabstudio.co/v1/jobs/00000000-0000-0000-0000-000000000000` with a placeholder `X-API-Key` header (free; a 404/422 means auth worked, 401 means the secret is wrong, a proxy 403 means the host isn't allowed); (2) one low-quality painted-style test image (0.5 credit), logged in the tracker; (3) then ART-001. Never print or store the key

### H-ENG-0012 — 2026-12-21 — [posted by ENG at the director's request] Data validator on `main` (no action for ART)
- Task: ENG-002a/b
- Changed: `data/_schema/`, `tools/validate_data/`, CI step; `tsconfig.json`, `package.json`
- Why: DES data contract
- Affects: ART — none today. Beast `art` fields (rig/portrait/card IDs) arrive in the beast schema in ENG-002c; `tools/validate_assets` (ENG-012) will later check that those IDs resolve to files in `client/assets/`
- Verified: 21 tests pass
- Not done: ENG answers to the [ENG] items in asset_spec v0.1 (still open); ENG-012

### H-ART-0007 — 2026-12-21 — GameLabStudio docs, pricing and Terms read; plan updated
- Task: ART-006 (part 1) update
- Changed: documentation/art/production_plan.md, asset_tracker.md, asset_spec.md, session_handoff.md, documentation/decisions.md (D-ART-005), documentation/known_issues.md (KI-ART-002/003 updates, KI-ART-008, KI-ART-009), documentation/handoff/art.md, plus "From ART" notes in the engineering and design handoffs
- Why: director supplied the GameLabStudio docs link; the environment `hiraya-wildlands-art` (director-approved) allows `gamelabstudio.co`, so the vendor pages could be read
- Findings: Pro $20/mo = 250 credits, never expire; artwork 0.5–1 credit; resolution up to 1920×1080 at the same cost; transparent output, references and tileable textures exist; full commercial rights, no resale of raw outputs as packs, no non-infringement warranty. Estimated full VS-1 scope ≈ 460–610 credits ≈ $37–49 (planning case), so the gap is smaller than first estimated. Unknown: generative-fill cost; painted-style quality (tool leans pixel art)
- Affects: ENG — none yet; if ART later commits raw generations, `art_source/` needs a Git LFS decision (R-ART-002). DES — R-DES-003: ~33 ops/Beast ≈ 17–33 credits ≈ $1.3–2.6 per Beast at Pro rates before editing and manual work; ₱ figure after the ART-004 measurement. DIR — R-ART-003 left items, KI-ART-008
- Verified: figures quoted from the vendor pages read on 2026-12-21; capacity arithmetic re-checked in production_plan §4. No generation was run (no key available to ART)
- Not done: any generation; painted-style test; API key setup; ART-001 style guide; per-Beast ₱ quote; Option A approval

### H-ENG-0010 — 2026-12-21 — [posted by ENG at the director's request] ENG-001 is on `main`
- Task: ENG-001a/b/c, merged to `main` (`5f6cfad`); CI green on GitHub (Godot client and server jobs)
- Changed: `client/` (Godot 4.8-stable project), `tools/godot_pins.env`, `tools/setup_godot.sh`, `.github/workflows/ci.yml`, Node/TypeScript workspace, docs/decisions.md (D-ENG-001…010)
- Why: director rule — ENG updates the ART and DES handoff files after every finished task (D-ENG-010); this overrides the README "write only your own file" rule, and ENG only appends log entries here
- Affects: **ART** — (1) `client/` now exists, so ART-003 (placeholder kit, `client/assets/`) is unblocked; create `client/assets/` yourself, ENG does not touch it. (2) Open the project only with Godot **4.8-stable** (`tools/setup_godot.sh` on Linux). (3) Answer for R-ART-002 so far: 1920×1080, stretch `canvas_items`, aspect `expand` (D-19, PROPOSED); max texture 2048×2048; Compatibility renderer; Android sensor-landscape (D-ENG-005, PROPOSED). Your wider [ENG] list in asset_spec v0.1 (import/compression, Git LFS, `anim_event`, shadow, recolor shader, TileMap vs fill) is NOT answered yet; ENG will answer it in `engineering.md` Notes for ART
- Verified: GitHub CI green on `c13056c` (client and server jobs); local client 2/2 and server 6/6 tests
- Not done: ENG-002 onward not started; `tools/validate_assets` (ENG-012) not built, so nothing checks your asset names or sizes yet
### H-ART-0006 — 2026-12-21 — Director rule: update ENG and DES handoffs after every finished task
- Task: process
- Changed: documentation/handoff/engineering.md and design.md (a short "From ART" note under Notes), documentation/handoff/art.md
- Why: director instruction 2026-12-21, overriding handoff README §1.2 (one writer per file) for ART's "From ART" notes. To limit merge conflicts, ART only adds that one block per file and never edits other lines
- Affects: ENG, DES — read the "From ART" block in your file; ENG and DES may overwrite or remove it when they have acted on it
- Not done: README §1.2 still says one writer per file; director to update the README (KI-ART-007)

### H-ART-0005 — 2026-12-21 — Merged to main; ENG answer to R-ART-002 logged
- Task: housekeeping (director: "always merge to main")
- Changed: documentation/handoff/art.md. Merge of `claude/relaxed-galileo-0f2r49` into `main` (conflicts in decisions.md, known_issues.md, GDD, design.md, art.md resolved: shared files keep both departments' rows; the GDD and design.md are DES's versions; art.md is ART's)
- Why: director standing rule; `main` was created by DES at `a7188e3` (D-DES-006)
- Affects: ENG — ART files are now on `main` (`documentation/art/`). KI-ART-001's "no `main`" caveat no longer applies; the branch name deviation remains
- Ack: H-ENG-0008 (R-ART-002 answered in part: resolution, stretch, 2048 max texture, Godot 4.8-stable); H-DES-0006 (R-ART-001 goes to DES-005; R-ART-004 open)
- Verified: `git ls-remote origin refs/heads/main` = merge head after push; no conflict markers left in the shared files
- Not done: ART-001 style guide; Option A approval; R-ART-003; remaining [ENG] items; ART-003 (needs ENG-001 on `main`)

### H-ART-0004 — 2026-12-21 — Session handoff note
- Task: session handoff
- Changed: documentation/art/session_handoff.md, documentation/handoff/art.md
- Why: the session is ending; the next ART session needs the director direction, the pending answers and the environment facts in one place
- Affects: none
- Verified: paths and IDs cross-checked against the repo files
- Not done: same as H-ART-0003; Option A approval and R-ART-003 still awaited

### H-ART-0003 — 2026-12-21 — GameLabStudio Pro production plan, asset spec v0.1, tracker
- Task: ART-006 (part 1), ART-002; baseline import
- Changed: documentation/art/production_plan.md, documentation/art/asset_tracker.md, documentation/art/asset_spec.md,
  documentation/handoff/art.md, documentation/decisions.md (D-ART-001…004), documentation/known_issues.md
  (KI-ART-001…006, KI-07 update). Separate earlier commit: unmodified import of the director's 15 baseline documentation files
- Why: client direction 2026-12-21 — GameLabStudio Pro is the art tool with a $20 subscription budget; verify limits;
  document gaps; branch deviation; fix the R-ART-001 template reference
- Affects: ENG — review asset_spec [ENG] items (R-ART-002); `validate_assets` (ENG-012) should check the rig
  contract in asset_spec §3.1–3.2. DES — R-ART-004 counts; briefs need a size class. DIR — R-ART-003 checklist;
  `[CLIENT]` items KI-ART-002, KI-ART-003, KI-ART-005; brief wording KI-ART-006
- Ack: R-ENG-001 (answered by asset_spec v0.1, pending ENG confirmation); R-DES-003 (estimate of 33 ops per Beast;
  ₱ quote waits for R-ART-003 and ART-004)
- Verified: estimate arithmetic cross-checked between plan §4 and tracker totals. The vendor site couldn't be reached;
  Pro figures come from third-party listings only (sources in production_plan §2.1)
- Not done: Pro Plan verification; ₱ cost per Beast; style guide (ART-001); placeholders (ART-003, waits on ENG-001);
  any generated or rigged asset; `client/assets/_licenses.md` (created with the first asset)

### H-ART-0002 — 2026-12-21 — Paths and clip list updated
- Task: setup
- Changed: documentation/departments/ART.md, documentation/handoff/art.md
- Why: monorepo puts assets in `client/assets/`; GDD v2.1 adds the `capture` clip and economy UI screens
- Affects: ENG — validate_assets must expect 6 clips
- Verified: n/a
- Not done: everything in the ART backlog

### H-ART-0001 — 2026-12-21 — Handoff file created
- Task: setup
- Changed: documentation/handoff/art.md
- Why: department bootstrap
- Affects: none
- Verified: n/a
- Not done: everything; see ART.md backlog

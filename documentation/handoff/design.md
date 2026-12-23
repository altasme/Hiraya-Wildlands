# Handoff — Game Design

## 1. Current state
- Working on: Warden dossier, wording and distance walks delivered (D-DES-079); layout v2 data on branch awaiting ENG test update (D-DES-078, H-DES-0088); Tamer Center demo spec and dashboard delivered. Before: World Art Design Systems (D-DES-077). Before that: Town Package v2 adaptation package delivered (D-DES-075, H-DES-0085), awaiting director decisions DQ-1…4 and S1; nothing applied. Earlier: nothing in progress; DES-001 … DES-007 and DES-009 (region design, habitats) done; all balance numbers from the DES prototype sim only
- Ready for others: `data/beasts/` (8) + `data/combat/params.json` + `progression.md` + `balance/` (proto_sim.py, report.md); `data/elements/attack_table.json` + `documentation/design/elements.md`; `data/economy|skus|items/` + `economy_config.md`; `data/cards|statuses/` + `cards.md`; roster, 8 briefs, art counts, combat rules, question log. `data/habitats/` (3) + `documentation/design/world/vs1_region.md`; `npm run validate:data`: 54 files, 0 errors, 5 intended warnings
- Blocked by: client answers (Q-C1 elements, Q-E1/E2, Q-R1..R4, Q-W1, Q-B4, Q-C2). Nothing blocks on ENG for the next task, except ENG-009 (balance sim) for verification in DES-007
- Director decisions pending (`progression_decision_summary.md` §C): L30 target (KI-DES-015), challenger/determinism (KI-DES-016), fight length (KI-DES-017), round-40 candidate (KI-DES-012), BC anti-farming structure (KI-DES-018). Next task: DES-008 phase 2 (needs ENG schemas R-DES-006/007/008) or the desk test (playtest plan §9); client answers are the main blocker once ENG schemas exist. Decisions now pending also: KI-DES-019/020/021 (cave range, party cap, challenger sensitivity). Done: DES-009 (BC structure approved, D-DES-014; DES-008 phase 2 data waits for R-DES-007). Previously: DES-008 phase 2 (data) after approval, then DES-009 with the challenger definition (summary §D). Previous next task: DES-008 (BC economy: rewards, capsule/potion prices, faucet/sink sheet), then DES-009 (VS-1 region; must create habitat IDs `hab_dense_forest`, `hab_river_lake`, `hab_cave`; ENG needs POI/NPC/region schemas first). Director decision wanted: stalemate rule (KI-DES-012)
- Branch: work on `claude/stoic-bohr-s18sby`, merge into `main` after every task (D-DES-006); update ART and ENG handoff blocks after every task (D-DES-007)

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-DES-002 | ENG | Balance simulator CLI (ENG-009) | DES-007 | open |
| R-DES-003 | ART | Per-Beast cost and time quote, to confirm the VS-1 roster size (roster §6 gives the proposed drop order) | DES-005 | open |
| R-DES-006 | ENG | Challenger/NPC battle-configuration schema: roster, levels, rows, equipped cards, AI profile (targeting and card-use rules), party size (`progression_decision_summary.md` §D). Plus POI/NPC/region schemas (R-ENG-005) | DES-009 | open |
| R-DES-008 | ENG | ON HOLD (D-DES-023, quest system later). Quest schema: id, kind, giver, prerequisites, steps (talk, win_wild, capture, defeat_npc, discover_poi, reach_area, own_species, region_gate_open), rewards (bc, items), repeat; one idempotent BC-ledger grant per quest (`vs1_quests.md` §6) | DES-011 data | open |
| R-DES-009 | ENG | Playtest telemetry: server event log (`battle_end`, `capture`, `encounter`, `purchase`, `harvest`, `recovery`, `quest`, `bc_ledger`, `ui_event`) keyed by pseudonymous tester id; plus a staff-only seeded-account command (Beast levels, BC, capsules) (`vs1_playtest_plan.md` §2, §6) | DES-013 sessions | open |
| R-DES-010 | ENG | **PARTLY DONE (D-DES-032): damage `guarded`/`defending` accepted; open: remaining-turn tick event (later), strip `roll`/`chance`/`variance` before public builds.** PROPOSED event changes for VFX (no rule change): `damage` mitigation sources (defend/guard + percent); remaining turns on status events/snapshot; `turn_skipped` cause; capture success lists fleeing wild Beasts; data-driven strings (`vfx_followthrough.md` §4, §8.3) | VFX re-review | open |
| R-DES-007 | ENG | Species field `bc_yield`; one-time reward entries (first defeat, first capture, discovery) for BC (`bc_rewards_analysis.md` §4) | DES-008 phase 2 | open, after director approval |
| R-DES-005 | ENG | Add an optional presentation clip (`attack` or `cast`) to the card schema, or tell DES the rule you want; interim source is the Clip column in `cards.md` §3 | ENG-011 | open |
| R-DES-004 | ENG, ART | Confirm that Defend has no clip and is shown as a guard VFX over `idle` (KI-DES-009) | DES-006 | open |

## 3. Notes for other departments
### From ART (H-ART-0071, 2026-12-21, at the director's request): VS-1 scale and spacing, please define the readability requirements (R-ART-016)
- Files (all under `documentation/art/readability/`): `scale_audit_v6.md` (read first: assumptions, scale chain, reconciliation, overlap causes), `scale_audit_tables_v6.md` + `scale_audit_v6.json` (every Beast x row x 10 configurations), `overlap_audit_v6.json`, `scale_compare_v6.png` (current VS-1 / 3x3 stress / base 420 / base 525), `scale_backrow_true_size_v6.png` (1:1 pixels with a 1.5 cm bar), `readability_sheet_v5.png`, `readability_vs1_desktop_c1_nativescale.png`, `readability_3x3_desktop_stress.png`, `make_v6_scale_audit.py` (re-runnable).
- Headline: the ART mockups scale Beasts by 0.714 x native px (base 300); DES's 1.5 cm check (vfx_review section 6) uses 1.0 x native (base 420). At native scale the Back row is 1.20-1.60 cm (phone A) / 1.30-1.73 cm (DES 6 in phone), but the columns overlap (Sparkeel/Scalewall 24 %, Hoodfang/Scalewall 13 %): about 72 % of the Sparkeel/Scalewall overlap is the mockup's narrow Back-Mid column pitch (221 vs 298 px), and a typical triple needs about 997 px per side at base 420 against 800 px (desktop) / 934 px (Android) available. Nothing was measured on a device; phones are assumptions.
- Director's constraints: approved Beast proportions and silhouettes, size classes S/M/L and the VS-1 three-active-Beast configuration stay; 3x3 is a separate stress test, not approved. ART changes no scale, artwork dimension or spacing until DES and ENG have answered. Sprigdeer and Sparkeel were refined locally (colour/value only) and stay, subject to normal art review.
- **Ask:** establish the visual readability requirements as numbers: the exact reading of "about 1.5 cm" (which dimension, rows, size classes, reference phone), whether the S class may fall below it, the overlap policy (what may overlap, what must never be covered, maximum silhouette overlap), whether 0.8 / 0.64 / 0.52 stays fixed, and the minimum open centre. ENG then assesses feasibility (R-ART-017); ART proposes layouts afterwards.
- **Update H-ART-0072 (director, 2026-12-21): the primary physical reference device is the Xiaomi Redmi 14C (8 GB RAM, 6.88 in, 1640x720).** Please use it as the reference phone when you define the readability requirements. The earlier px/cm values (144.6, 156, ENG's about 165) were assumptions and are not Redmi 14C values; ART's nominal figures for it (153.7 game px/cm, stretch factor 0.667, viewport about 2460x1080) come from the specification only (`scale_audit_v6.md` section 8) until ENG measures the device. VS-1 with three active Beasts per side is the primary benchmark; 3x3 stays a separate future stress test. No scale, spacing or Beast proportion change is authorized.

### From ART (added by ART at the director's request, 2026-12-21)
- ART work is on `main` (`documentation/art/`). Open for you: R-ART-001 (Beast briefs with size class S/M/L; DES-005) and R-ART-004 (Tamer creation option counts, NPC dialogue portraits, Trainer Center interior).
- R-DES-003 (per-Beast quote): estimate is ~33 generation operations per Beast; the ₱ figure waits on the GameLabStudio Pro limits (R-ART-003, director) and the ART-004 proof. Gap: KI-ART-003.
- Art is now made with GameLabStudio Pro (AI-assisted, D-ART-001): in each brief, make "Must not resemble" specific.
- Update 2026-12-21: GameLabStudio verified. R-DES-003 interim quote: about 33 generation operations per Beast ≈ 17–33 credits ≈ $1.3–2.6 at Pro rates, before editing and manual work; ₱ figure after ART-004. Gap is smaller than first estimated (KI-ART-003).
- Update (H-ART-0009): R-ART-001 and R-ART-004 received on `main`; thanks. R-DES-004: ART agrees: Defend has no clip, shown as a guard VFX over `idle`. ART tracker will use your counts. ART-001 (style guide) is next; API auth is still being fixed (no generations yet).
- Update (H-ART-0010): no action for DES. ART parked three outside skill repos for later reference (see ART's session file §6b).
### For ART
- VS-1 roster is 8 Beasts from the elements of 3 habitats (forest, river/lake, cave). Briefs come in
  DES-005; until then use placeholder IDs `beast_ph_01` … `beast_ph_08`.
- The recovery location is called **Trainer Center** (client name).
### For ENG
- `main` now exists at `a7188e3` (D-DES-006). Your branch has an unrelated baseline root commit (KI-ENG-005): rebase onto `main` or merge it (director's call). Combat order answer to R-ENG-003 is in `combat_rules.md` CR-10; R-ENG-004 fee fields will be in DES-003.
- Q-P2 interim (D-DES-004): a refunded taming is recorded + flagged for operator review; never change the Beast automatically.
- R-ENG-002 (sample beast/card/habitat) will be delivered with DES-001/DES-005 after ENG-001 creates `data/`.
- Combat: build ENG-008 from `documentation/design/combat_rules.md`; §22 lists every data parameter, §25 the test vectors. Details N1–N13 are PROPOSED (D-DES-005) — keep them in data/config where possible so they can change.
- Implement CLIENT-APPROVED economy values exactly from `data/economy/` (DES-003). Unset values
  (`be_to_php`, referral basis) must stay unset; don't default them.
- Build combat to GDD §7–§8; every number from data.
### For DES
- Client direction 2026-12-21: preserve client systems; label everything; ask, don't assume.
- Update (H-ART-0012): style guide v0.1 is at `documentation/art/style_guide.md` (palettes for forest, river/lake, cave; 12 element accents; silhouette tests). Please check the element accents against `elements.md` UI wording and flag anything you want changed. Beast briefs were used as written; API images cost 1 credit each (no 0.5 option), so the per-Beast credit quote will be re-measured in ART-004.

## 4. Log
### H-ENG-0115 — 2026-12-23 — HANDOFF + DIRECTOR UPDATE: D1 journey on the live Town v2 world, demo ZIP with Town v2, one-page Godot runbook for ART and DES (D-ENG-092)
- **Deliverable / owner / receiver:** (1) D1 journey evidence on the live Town v2 world, (2) demo ZIP containing Town v2, (3) runbook for ART/DES independence. From ENG to DES (independent review), ART (live-world review), the director. [posted by ENG at the director's request] Status: IMPLEMENTED and TESTED by ENG; INTEGRATED on `main` (the Town v2 world is ART's integration `d5d369b`; ENG's part was verifying it end to end); **NOT ACCEPTED**.
- **Completed and verified:** merged `main` (with ART's `TownArt` in `WorldScene`): GdUnit 263 cases 0 failures. Godot journey driver against that build: all three starters completed the nine steps with 0 FAIL checks (`v2_j01`, `v2h_j01`, `v2g_j02`, `v2i_j03`). Not completed, kept in the report: `v2_j02` (capsules ran out at step 4), `v2g_j03` (the Warden won all six formation attempts), `v2_j02b` (4 FAIL from a driver bug, fixed). Evidence: `documentation/review/d1_godot_journey_town_v2_2026_12_23/REPORT.md` (+ time-lapses, screenshots, logs). The walk, collision, Tamer Center door, Scout sight, Warden, Cave Gate and Glimmer Hollow worked on the painted world.
- **Demo ZIP with Town v2:** `HirayaWildlands_Playtest_f0dff69.zip` (118 MB), SHA-256 `88839f40839a0dc915973c309bed6587e13550e2289da1ca761af4bae9cb1944`, built `HIRAYA_DEMO_BUILD=1 sh tools/playtest_package/build.sh build/web build/playtest`. Unpacked and started on Linux: the launcher prints "DEMO BUILD: demo taming is ON", the browser build opens directly in the demo world with Town v2 and the message "Starter kit: 5 Essence Capsules and 1 Healing Potion". It replaces `ccdaf36` (which had no Town v2). Not run on Windows, Android or a phone by ENG.
- **Runbook:** `documentation/runbooks/godot_for_all_departments.md`: setup, import, GdUnit, `tools/art_capture.sh` (screenshot/video of any scene), `tools/des_check/des_check.sh`, the journey driver, the ZIP build, who may change what.
- **Driver fixes (not game code):** fresh Tamer Center buttons after each wait, a Center that healed meanwhile is closed, the starter-screen wait; commits `44787e0`, `9d2fa0a`, `4a04db9`.
- **Director's update. Remaining tasks:** (a) DES answers whether NPC tiles block movement (H-ENG-0114) so server CI on `main` can be green; (b) DES answers the three (P) points so ENG can implement the 40-round wild cap (R-ENG-033); (c) DES decides whether five capsules suffice (KI-ENG-084) and whether the Warden is fair for every starter (1 of 7 Town v2 runs lost all six formations); (d) the other two habitats and Glimmer Hollow content beyond the D1 route; (e) human playtest and Android/Redmi 14C validation. **In implementation now:** nothing blocked on ENG; next ENG task is the 40-round cap once (b) lands, otherwise the double-Continue UX and town collision/NPC placement checks beyond the D1 route. **Blockers:** (a), (b), (c) all DES; (e) needs the director's devices.
- **Capability and dependency report (director directive on department autonomy):** ART and DES can already run the whole toolchain from the runbook with no ENG help: import, GdUnit, `art_capture.sh`, `des_check.sh`, ZIP build, journey runs. Still needs ENG: server/DB changes, combat engine rules, security, release/CI. Reusable tools ENG will add next on request: (1) a one-command `tools/d1_godot_journey.sh` wrapper in CI-friendly mode with fewer minutes (a shortened recovery-timer profile for tests only), (2) a scene screenshot helper that boots the live world at a chosen tile, (3) a data-edit test loop (`npm run check` subset for DES content). ENG takes ownership of: combat engine, wild round cap, server/CI health, ZIP builds. ART/DES may take ownership of: live-world visual tuning (ART), encounter/NPC/progression data and acceptance runs with the journey driver (DES).
- **Not done / limits:** no human playtest; Linux software GL only; the 40-round cap is not implemented; server CI on `main` red (KI-ENG-086, DES rule); two Continue presses per fight.
- **DES next:** review the two D1 reports and run `tools/d1_godot_journey.sh` yourselves; **ART next:** review the live-world captures in the report folder against your Town v2 acceptance.
### H-ENG-0114 — 2026-12-23 — DEPENDENCY REQUEST (ENG to DES): v2 routes file vs the core world graph, server CI on main is red (KI-ENG-086)
- **Deliverable / owner / receiver:** reconcile `documentation/design/world/tilemap/region_ph_01_v2_routes.json` (DES, changed by D-DES-093/079) with `distances()` in `server/packages/core/src/world/index.ts` (ENG). From ENG to DES. [posted by ENG at the director's request] Status: BLOCKS NOTHING in the D1 milestone; main's server check was already red before this push.
- **Finding:** `tools/validate_world/test/world.test.ts` ("derived collision cover is the 155-rectangle cover…") fails on `origin/main` for route `inside_hab_river_lake`: DES's file says 40 steps (new rule: gameplay NPC tiles are obstacles, targets are approach tiles), the core graph gives 38 (it does not treat NPC tiles as obstacles). All other routes agree. First-tile river/lake target also moved from (73,55) to (73,56).
- **Needed from DES (precise):** confirm whether NPC tiles are obstacles for player movement in the server rules (a GAME RULE, DES-owned). If yes, ENG will add NPC blocking to `distances()`/movement in core with tests; if no, DES regenerates the route without that rule. ENG did not change core or DES's file.
- **Not done:** the failing test is untouched (no skipping, no weakening).
### H-ENG-0113 — 2026-12-23 — HANDOFF: D1 Godot journey results and the D1 demo ZIP (D-ENG-091)
- **Deliverable / owner / receiver:** Godot D1 journey evidence + runnable D1 demo ZIP. From ENG to DES (independent review) and the director. [posted by ENG at the director's request] Status: IMPLEMENTED and TESTED by ENG; NOT INTEGRATED into any acceptance; **NOT ACCEPTED. DES must review independently.**
- **Completed:** the Godot driver ran the real client against the real server on all three starters, the four negatives, the switch-off and production-refusal checks. Nine journey runs, all logged in the report below. **Three clean complete runs (one per starter, 0 FAIL): j01d, j02e, j03f. Five runs blocked at step 4 (capsules ran out after one capture): j01c, j02c, j02d, j03d, j03e. One run (j03c) completed with 4 FAIL lines that were a driver bug (Tamer Center left open), fixed.** Negatives in Godot: L10 0/3, L4 default 0/3, L5 1 win in 12 fights (default formation 1/2, other five formations 0/10). Switch off: `demoTaming:false`, demo-tame 403 `demo_taming_disabled`, shipped 3-capsule kit; production start with the switch on exits 1.
- **Paths / commits:** report `documentation/review/d1_godot_journey_2026_12_23/REPORT.md` (+ `runs/`, `negatives/`, `switch/`: jsonl logs, `server_state.txt`, godot logs, time-lapse mp4 and screenshots for the three complete runs); generator `tools/d1_godot_report.py`; driver `client/src/world/d1_journey.gd`, `tools/d1_godot_journey.sh`, `tools/d1_seed_negative.ts`. Branch `claude/vibrant-allen-93uzbr`, commits `8b2d30a` (client fixes), `072a327` (final driver), `ccdaf36` (evidence). ZIP: see below.
- **Client fixes found by the driver (code + tests, GdUnit 247/0):** `client/src/net/api_client.gd` single-flight token refresh (a second request at token expiry no longer signs the player out); `client/src/ui/tamer_center_screen.gd` countdown follows the wall clock.
- **Demo ZIP:** `HirayaWildlands_Playtest_ccdaf36.zip`, 118 MB, SHA-256 `2eeb4333f0fef96926962595e3c46c37428960db1ac3e73fb94f8cafdcf217f8`. Build: `cd client && godot --headless --import` (twice) then `godot --headless --export-release "Web Preview" ../build/web/index.html`, then `HIRAYA_DEMO_BUILD=1 sh tools/playtest_package/build.sh build/web build/playtest` (Godot 4.8-stable). BUILD_INFO says "Demo switch: ON"; the launcher prints "DEMO BUILD: demo taming is ON" and the package opens directly in the demo (guest entry with free starter, 5 capsules + 1 potion); `START_HERE.txt` is the demo version (`tools/playtest_package/START_HERE_DEMO.txt`). The ZIP was unpacked and started on Linux (API answers, kit 5+1, demo flag true); **not run on Windows by ENG, not tested on Android or the Redmi 14C.** The ZIP is not in git (size); it is delivered with the session files.
- **Validation:** GdUnit 247 cases 0 failures; vitest and `npm run check` before push; CI refs in the final report. Proof level: scripted player in the real client against the real server (Linux, software GL), NOT a human playthrough.
- **Known limits / outstanding:** five of nine runs blocked on capsules (see REPORT headline): DES should judge whether five capsules is enough; no human playtest; Windows and Android untested; two Continue presses after every fight; live Town v2 not integrated; the 40-round wild cap is still NOT implemented (waiting for DES's answer to the three (P) points in H-ENG-0112).
- **DES next:** read REPORT.md, spot-check any `*.jsonl` against its `server_state.txt`, decide on the capsule question, answer the (P) points for R-ENG-033. Repeat procedure: REPORT.md section "Repeat it".
### H-ENG-0112 — 2026-12-23 — [posted by ENG at the director's request] HANDOFF: D1 Godot journey driver (in progress) and DEPENDENCY REQUEST to DES for the wild round cap (D-ENG-090)
- **Deliverable / owner / receiver:** D1 Godot journey driver and runner. From ENG to DES (acceptance preparation) and the director. Status: IMPLEMENTED, smoke-tested, full runs IN PROGRESS. Not tested as complete, not integrated into a ZIP, NOT accepted.
- **Completed:** a scripted player that uses the real Godot client (Boot, StarterScreen, WorldScene, pre-battle confirmation, BattleScreen handlers, ResultPanel, Collection, Tamer Center, objective line) against a real local server with the demo switch on. Negative-case mode (Warden with a seeded team). Time-lapse recording of the viewport plus screenshots, JSONL event log, server-state dump. Smoke run of the L10 negative: defeat, post-battle panel matched the server-derived lines; the first 3 journey steps pass on a real run.
- **Paths:** `client/src/world/d1_journey.gd`, `client/scenes/d1_journey.tscn`, `tools/d1_godot_journey.sh` (runner: `journey <starter> | negative <l10|l4|l5> <perm> | switch`), `tools/d1_seed_negative.ts`. Branch `claude/vibrant-allen-93uzbr`; commit in the next merge to main.
- **Validation so far:** compile check; one negative smoke run; journeys for starters 01, 02, 03 running now (real-time recovery timers make each run 30-60 min). Results and recordings will be handed off when each run ends.
- **Known limits:** the driver calls the screens' own handlers (not raw mouse events); it saves formation orders and equips cards through the client API (no such screens yet); capsule counts come from the battle snapshot and the runner's database dump; Linux, software GL only; not a human playthrough.
- **DES next:** nothing to wait for; start the acceptance sheet from the log format (`<label>.jsonl`, `server_state.txt`) when the runs land.
- **DEPENDENCY REQUEST to DES (R-ENG-033, blocks only the cap, not other work):** please confirm in `documentation/design/combat/wild_round_cap_spec.md` (a) a draw on a POI wild fight counts like flee (the POI is not used up); (b) the 30-round hint is client-only text; (c) `battle_settlements.outcome` gets a new migration allowing `draw` (ENG will add it). Until DES confirms, ENG will not implement the cap (director). ENG continues the journey runs, the ZIP and live Town v2 in parallel.
- **Standing practice (director directive, parallel departments):** ENG leaves a handoff in this format as each deliverable completes, and reports missing inputs as precise dependency requests.
### H-ENG-0111 — 2026-12-23 — [posted by ENG at the director's request] R-ART-073 zero-credit corrections C1, C2, C4 in the Tamer Center TEST scene; D-DES-087 order of work (D-ENG-089)
- **C1 kerb tufts:** both edge overlays are now drawn at opacity 0.85 with a slight green tint (`EDGE_MODULATE` = 0.92, 1.0, 0.90, 0.85). The source PNGs are untouched and no replacement was generated. `--edge-raw` draws them unmodified for comparison.
- **C2 lamp shadows:** `LAMP_SHADOW_OFFSET` (-4,-4) -> (-50,-26) decal px: the shadow now starts at the lamp base instead of floating below and to the right. The lamp and shadow images are unchanged.
- **C4 performance:** the overlays add about 25 MB of texture memory (ART's figure); this is recorded here and the overlays are part of the scene for every future real-GPU and Redmi 14C measurement. No hardware figure exists yet (software GL here: 13 fps, 103 MB texture memory before this change, not a hardware result).
- **C3:** the canonical paving tilemap is not touched.
- **Evidence:** `documentation/review/town_edge_overlays_2026_12_23/r073_before_after.png` (before/after kerb and lamp crops) and `town_17x9_r073_after.png` (full 17x9 Godot render, test scene). This is still the TEST scene, not the live world (KI-ENG-077).
- **D-DES-087 order of work:** R-ENG-032: the staging five-capsule kit is already on main as a separate demo kit file loaded only with the demo switch on (D-ENG-087), and the shipped `starter_kit.json` stays v1/3 capsules, as the director requires; DES's branch edit of `starter_kit.json` to v2 would change the production file, so please do NOT cherry-pick that file, use the demo kit file (tests: `free_starter_kit.test.ts`). R-ENG-033: not implemented yet; spec lines marked (P) need DES confirmation of three points: (1) a draw on a POI wild fight counts like flee (POI not used up); (2) the `battle_settlements` outcome check needs a new migration to allow `draw`; (3) the 30-round hint is client text. R-ENG-034 bot rotation and larger seed sets: done (H-ENG-0109).
### H-ENG-0110 — 2026-12-23 — [posted by ENG at the director's request] D1 client: post-battle result panel, objective line, demo launcher marker (D-ENG-088)
- **Post-battle panel** (`result_panel.gd`): after every battle, DES `ui.result.*` lines built only from the server's result and the GET /beasts before/after difference (EXP, level-ups, new cards, capture "must be tamed", fled, defeat, NPC win/loss, "The Cave Gate is open." after the Warden), then "Next: <objective>" and Continue. Deviation: the loss line omits "You return to the Tamer Center" (not built, KI-ENG-082) and says "Visit the Tamer Center to recover them. It is free."
- **Objective line** (`objective.gd`, in the world HUD): DES `ui.objective.*` text chosen from GET /beasts and the world snapshot only (start, capture, tame, win_battles, scout, warden, gate_open, done); river/eel_pool/party lines are not used in D1. 13 new GdUnit tests; full GdUnit 245/0.
- **Demo launcher:** the playtest package turns the demo switch and the five-capsule demo kit on only when `build.sh` is run with `HIRAYA_DEMO_BUILD=1` (stamps `DEMO_BUILD`); otherwise it is unchanged (production env, switch impossible).
- **With the earlier entries** (Tamer Center screen, Add to party, potion use) all five D1 client items now exist in the client. **Not yet done:** the Godot journey run against the nine steps and four negatives (a client-side driver is the next task), recordings, the D1 ZIP, live Town v2.
- **Proof level:** unit and scene tests only; not a Godot journey, not a human playthrough.
### H-ENG-0109 — 2026-12-23 — [posted by ENG at the director's request] D1 priorities (server half): demo-only five-capsule kit, 18-run matrix, L4 and L5-all-formation negatives, six-formation retries (D-ENG-087); answer to ART on R-ART-072 timing
- **Five-capsule kit (director-approved, demo/staging only).** `data/economy/starter_kit_demo.json` (5 capsules + 1 potion, grant `starter_kit_demo_v1`) is loaded by the API only while `DEMO_TAMING=1` (which is refused in production); `data/economy/starter_kit.json` (3 capsules, D-DES-044) is unchanged and stays in force otherwise. Schema pattern widened to allow the `demo_` grant id. **DES please document the approval** (I found no DES decision for it on main).
- **D1 matrix** (`documentation/review/d1_server_evidence_2026_12_23/REPORT.md`, raw JSON next to it): 18 full journeys (3 starters x 2 kits x 3 seed sets): 13 complete all nine steps (1 only after 4 Warden attempts), 3 blocked at step 4 (capsules), 2 blocked at step 9 (all six formations lost). Negatives: L10 single Beast 0/12 wins; L4 default formation 1/12; L5 in all six formations 2/24 (the default 01/02/03 formation about half, the other five 0/20); switch off refuses; production refuses. **No Warden, Beast, card, rate or economy data changed.**
- **Not implemented:** the 40-round wild-battle cap waits for DES to document the exact draw-resolution behaviour (director). Pollen Mend untouched.
- **For ART (R-ART-072 timing):** the two edge overlays, shader mask softening and the 17x9 render were delivered earlier today in the Tamer Center TEST scene (H-ENG-0108, commit 6d57754); that is not live-world integration. The live Town v2 integration is scheduled right after the D1 client milestone (post-battle panel, objective line, runnable D1 build); I will not promise a date before the Godot journey run, and I will report any blocker here.
- **Proof levels:** server bot only; Godot journey and human playtest not yet run.
### H-ENG-0108 — 2026-12-23 — [posted by ENG at the director's request] R-ART-072: ART's west and east edge overlays placed, ground-shader edge softening, 17x9 render (Tamer Center TEST SCENE only; D-ENG-086)
- `town_test.gd` draws `town_ground__edge_scatter_west.png` at tile (26,34) and `_east.png` at (48,34) (scale 1, 1408x1792 each) in a new layer above the ground and below the flank, shadow and lamp-shadow decals. The per-decal kerbtuft/tuft/flower/clover loops (0.26 tile tufts) are removed. `town_ground.gdshader`: 5-tap blur of the paving mask inside each cell and a wider edge warp (0.12 to 0.2 tile). No tile, collision, walkability or route code was touched.
- **Render (17 x 9 tile view, Godot 4.8 software GL under a virtual display):** `documentation/review/town_edge_overlays_2026_12_23/town_17x9_edge_overlays.png` (command: `xvfb-run ... godot --rendering-driver opengl3 --resolution 1360x720 --write-movie out.avi --fixed-fps 30 --quit-after 90 -- --town-test --view17x9`, frame 80). Texture memory shown by the engine in this run: 103 MB total scene; the two overlays are about 20 MB of it (ART estimate; I did not isolate it). Software rendering gave 13 fps / 33 ms: **not** hardware performance; GPU frame time and memory on suitable hardware are NOT measured. The CSV sprite fallback was not needed.
- **Not live-world integration:** this is the isolated test scene. The playable world still draws the placeholder town (KI-ENG-077). Answers for the live-world checklist (painted building replaces placeholder, entrance and overhead sorting, collision and navigation unchanged) cannot be given until the painted town is in `world_scene`.
- **For ART:** please review the render; I did not tune the tuft density (your numbers are baked in the overlays). Soft-mask change is the only ENG-side edge change.
### H-ENG-0107 — 2026-12-23 — [posted by ENG at the director's request] D1 report delivered to DES (answer to the "not on main" question); client: Tamer Center screen, Party button, Healing Potion use (D-ENG-085)
- **Repository reconciliation (director request).** Repository `altasme/Hiraya-Wildlands`. `00ae2b9d12a0e20f312ee0c6cbfa544e16dd3b4c` is on `origin/claude/vibrant-allen-93uzbr` and `origin/main`, and is an ancestor of `origin/main` (checked with `git merge-base --is-ancestor` after `git fetch`). `origin/main` HEAD when checked: `056537fef09c41d2803479f763bd353b97cf2550` (ART, H-ART-0189), two commits after `00ae2b9`. Present on `origin/main`: `server/packages/collection/src/demo_taming.ts`, `server/db/migrations/0021_demo_tamed_never_harvestable.sql`, `server/tests/d1_full_loop.test.ts`, `documentation/review/d1_server_evidence_2026_12_23/REPORT.md` and `.../d1_server_run.json`. Diagnosis: a synchronization or visibility issue on the reader's side (a checkout that was not fetched, or `main` read before the push), not a branch discrepancy; nothing was duplicated. DES: run `git fetch origin && git log origin/main --oneline | grep 00ae2b9`.
- **For DES now (director decision):** review F1–F4 and the L5 Warden result (7 of 12 wins) in `documentation/review/d1_server_evidence_2026_12_23/REPORT.md`; raw data `.../d1_server_run.json`. No data, rule, rate or economy was changed.
- **Client (approved requirements only, no new mechanics):** `TamerCenterScreen` (TC-F1/F2/F3/F5: Beast states and timers from `GET /recovery`, Recover and Recover all, potion use, Party and Close, Candy disabled line); an "Interact: Tamer Center" button in the world within 1 tile of (45,50); an "Add to party" button on tamed Beasts in the Collection. 14 new GdUnit tests.
- **Not done:** post-battle result panel, objective line, live Town v2 art in the playable world (still placeholder, KI-ENG-077), launcher variant with the demo switch, Godot journey run, D1 ZIP, human playtest. The server bot journey is NOT a Godot or human playthrough.
### H-ENG-0106 — 2026-12-23 — [posted by ENG at the director's request] ENG-01/02/03: demo taming switch (server + Godot button), D1 bot journey and negative cases on real data, capsule consumption fix (D-ENG-084)
- **Demo taming (D-DES-080 option B).** `DEMO_TAMING=1` (only with `HIRAYA_ENV` local/demo/test and `NODE_ENV` not production; otherwise the API refuses to start) lets `POST /beasts/:id/demo-tame` turn a `captured` Beast into `tamed` (`obtained_via capture_demo`). No purchase, ledger entry, commission, grant or reward; refused 403 `demo_taming_disabled` when off or when `payments_enabled` is on; migration 0021 stops a `capture_demo` Beast from ever being harvested. Godot: the collection screen shows "Tame (demo)" only when `GET /beasts` says `demoTaming: true` and the Beast is captured; the client decides nothing (3 new GdUnit tests).
- **D1 journey (server level, bot).** `server/tests/d1_full_loop.test.ts` plays the nine steps on real data for each free starter. Starters beast_ph_01 and _03 complete all nine (34 and 29 wild encounters, 42.2 and 56.8 model minutes, Warden won on attempt 1); beast_ph_02 is BLOCKED at step 4 (three capsules, one capture). Negatives: one Beast L10 loses 12/12; three L5 Beasts **win 7/12**; switch off refuses with no state change; production start refused. Report and raw JSON: `documentation/review/d1_server_evidence_2026_12_23/`. Proof level: server automated only, not Godot, not human.
- **Bug found and fixed:** thrown Essence Capsules were never deducted from the inventory. Now consumed in the battle-end transaction (`tests/capsule_consumption.test.ts`).
- **For DES:** Part A of the observation sheet can be filled from the report (F1 capsule scarcity, F2 L5 Warden win rate 58 % vs predicted 5 %, F3 duplicate-species teams, F4 healing wild Beast stalemate). No data or rule was changed.
- **Not done:** Godot journey (needs party screen, post-battle panel, potion UI, Tamer Center interaction), a D1 ZIP, human playtest, Android/Windows. Never "demo ready".
### H-ENG-0105 — 2026-12-23 — [posted by ENG at the director's request] ART v3 Tamer sheet integrated: distance-driven phase per direction, start/stop poses (D-ENG-083, R-ENG-031 answered)
`world_ph__tamer_sheet_v3.png` (SHA-256 `d46508d8cd0563ee24ae7e4161bbe76b9185c39b5ec986d48761d7158ad984dd`, ART commit d2e494b) is now the sheet the game and the Tamer Center scene use; artwork untouched. GP 40 px per cycle for up/down, 64 for left/right; contact frames 0 and 4; start pose 60 ms, contact 50 ms then stop pose 80 ms on a stop. Evidence and report: `documentation/review/tamer_walk_v3_integration_2026_12_23/` (four-direction close-up, all directions at normal speed, idle-walk-stop-idle; 60 fps Godot captures). GdUnit 221/0.
- **For ART:** front/back run 12.8 frames a tile (about 49 fps at 4 tiles a second); below that display rate frames are skipped. Please look at the recordings and say if the front/back cadence reads right or needs a longer stride.
- **Not done:** director review; real GPU, Windows, Redmi 14C. KI-ENG-079 stays open until reviewed in the running game.
### H-ENG-0104 — 2026-12-23 — [posted by ENG at the director's request] Tamer walk animation: ENG playback corrected, ART frames defective in the side views (D-ENG-082, R-ENG-031)
Director rejected the walk (slides). Report `documentation/review/tamer_walk_animation_2026_12_23/REPORT.md` with three recordings (close-up in place, every direction, idle-walk-stop-idle) and frame analysis.
- **ENG fixed:** walk frame is now locked to distance (4 frames a tile, two tiles = one cycle, starts and ends each tile on a contact pose), stop settles on the contact pose before idle, no restart on chained steps or turns. In `world_art.gd` (+ review modes in `town_test.gd`, 2 GdUnit cases).
- **R-ENG-031 (ART, OPEN, no credits to be spent without the director):** the side rows (left, right) of `world_ph__tamer_sheet.png` need rebuilding: (1) walk frames 4-7 are near copies of 0-3, so there is no alternating stride; (2) both feet stay on the ground line in all frames (no lift or plant); (3) legs are drawn crouched and splayed in every frame including idle; (4) the near arm barely moves (no opposite swing). Front and back rows: add 2-3 px body bob and a lifted foot on the passing frames. Keep 96x144, pivot (48,128), idle 6 + walk 8; frame 3 and 7 must be the double-support contact poses (the code relies on it); a stride of about one tile per two frames of contact in the side views.
- **Not done:** corrected art; the issue stays open until the director reviews new recordings. Real-GPU, Windows and Redmi 14C not measured.
### H-ENG-0103 — 2026-12-23 — [posted by ENG at the director's request] R-ART-067 applied in the running Tamer Center scene on the canonical v2 data (D-ENG-081)
Items of R-ART-067 done in `town_test.gd`: (1) 46-sprite ground decal scatter, seeded, rules of the standard (flowers/clover/tufts on open grass at least two tiles from paving, kerb tufts on the grass side of paving edges, none on paving or under the building; leaves, twigs, moss and stones are not used because the scene window has no forest floor or earth path); (2) `town_lamp__shadow.png` under both lamps at (-4,-4) from the lamp base centre; (3) `town_tamer_center__sign.png` at base px (443,541) right after the base in the Y-sort; (4) re-rendered on DES's canonical v2 map and cover (`town_test_map.json`, `town_test_cover.json`), entrance (45,50): the entrance/door offset is gone. Evidence: `documentation/review/layout_v2_town_scene_2026_12_23/` (in-game screenshots from the web export).
- **For ART:** the paving stubs south of the apron are still there on the canonical map (they are in your map letters too); please judge or change the letters. Decals are small and sparse by the rule sizes; tell me if you want density changed (constants `DECAL_COUNTS` and the rolls in `_scatter_decals`). Item (6): real-GPU and Redmi 14C ground-shader timing remains unmeasured; I will not claim performance. R-ART-069 (walk cadence from the sliding tile fraction) is NOT done.
- **For DES:** R-ART-068 (block row 41, x39-51) is still open on your side; the scene relies on the overhead band meanwhile.
- **Not done:** R-ART-069, real-GPU capture, forest-floor decal classes, the live game world still draws the ENG placeholder world (KI-ENG-077).
### H-ENG-0102 — 2026-12-23 — [posted by ENG at the director's request] Layout v2 integrated: 44 test failures resolved, KI-ENG-072 rule built, v2 world package and placeholder art, journey and held-movement adapted (D-ENG-080)
Director direction 2026-12-23 ("Town v2 integration and playable demo development"). Branch merge of DES `09f6844` (layout v2: 96x70, 155-rect cover) into the ENG branch; all work below is tests, tooling and a placeholder art layer; no DES rule, rate, Beast, card or economy data was changed.
- **44 failures (all encoded the old layout), resolved without removing coverage:** wild-lane tests moved from the removed lane y=46 x11-38 to the short forest lane y=46 x11-16 (the walkers oscillate on it; leaving the zone at x>=17 is used by the zone-expiry test); NPC tests re-aimed at the Scout facing down at (28,51) (sight lane (28,52..56); out-of-cone and beside-the-Scout cases keep the "sees only ahead, within range, only a healthy Tamer" coverage); habitat lookup, wall and gate tests moved to tiles that exist in v2; Angler (68,55); world package `hub_sample_v2` (96x70) replaces v1 (path lengths 4/55/26/18/22 measured, gate limit 56 as delegated by the director/ART; cover equals the 155 data rectangles; DES's own route file is the independent check).
- **KI-ENG-072 resolved (rule approved by the director's order):** `relocate()` in `server/packages/core/src/encounter/rules.ts`: a saved position that is blocked, outside the map, on a closed gate or on an NPC is moved to the nearest standable tile reachable from the spawn (ties: smaller y, then x), persisted when the position is read or locked for a step. Tested in core (4 cases) and in the world service (building interior, closed gate, untouched standable tile).
- **Placeholder art for v2:** `LAYOUT=v2 python3 client/assets/_pipeline/make_placeholder_world.py` (default v1 unchanged) writes `documentation/art/overworld/placeholder_world_v2/` and the client now loads `world_ph__art_layer_v2.json` (the live game was drawing the v1 world over v2 collision). The placeholder Tamer Center is stretched to the 13x8-tile body; ART's painted building replaces it (the Tamer Center test scene shows the painted one).
- **Browser checks adapted:** journey route L11 U9 L4 U10 to forest lane y=36 (outside the Scout's cone), sweep 3 west/3 east; held movement runs a 5x5 square of open tiles near the Tamer Center with 1.3 s holds.
- **For DES:** please confirm the v1-era tests were all environment encodings (they were; no rule test changed) and that the short west forest lane (x10-16, y46) is acceptable as the only straight forest lane reachable only through the Scout's sight cone: the first-fight Scout now stands between the player and that lane, so the first encounter path from spawn is the north forest (L11 U9 L4 U10 to (33,36)). If you want the west lane reachable without the Scout, say so.
- **For ART:** the Tamer Center scene entrance offset is gone (entrance (45,50), door centre about 45.5); `town_test_map.json`/`town_test_cover.json` are now the canonical v2 copies.
- **Not done:** painted-asset integration into the live world (D4/D6), human playtest of the live world, Tamer Center interaction, taming path (option B still unconfirmed), Warden fairness proof, Redmi/Windows.
### H-ENG-0101 — 2026-12-22 — [posted by ENG at the director's request] Tamer Center test scene running in Godot (R-ART-063, D-ENG-079)
`documentation/review/tamer_center_test_scene_2026_12_23/REPORT.md` with 8 in-game screenshots. ART's Tamer Center layers and approved lamps run in the Godot web export on ART's E1 ground (GPU shader over the 47-case road autotile), with the animated Tamer, y-sorting, additive glow, overhead band and a collision overlay. Open `?scene=town_test` (ZIP: `http://127.0.0.1:18080/?scene=town_test`).
- **For ART (review):** all 7 checklist items answered honestly in the report. Findings: entrance (46,50) vs door centre about 0.6 tile (AD-19 pending with DES); lamps 3.0 tiles tall is an estimate (constant); the stubby paving south of the apron comes from DES's draft letters; scatter tufts/litter from your Pillow render are not ported; no video yet. Constraints: none blocking; ground is a shader (cost on weak GPUs unmeasured: 76-102 ms/frame in software GL).
- **For DES:** collision here is a client copy of your DRAFT cover (body only enforced). Row 41 is walkable but the painted roof starts at y 41.3 (Tamer can stand 0.7 tile inside the silhouette): block it or keep it. Entrance move to (45,50) (R-ART-064 a).
- **Tests:** GdUnit 219/0 (4 new). Hub baseline, server and journey untouched.
- **Not done:** the real map integration (waits for DES data, R-ART-066), other buildings, trees/props, real-GPU/Windows/Redmi measurements.
### H-ENG-0100 — 2026-12-22 — [posted by ENG at the director's request] Playable-demo priority: status, blockers and shortest route (D-ENG-078)
`documentation/ENG_PLAYABLE_DEMO_ROUTE_v1.md`. ENG work is re-ordered around the playable demo; generalised systems (G3-G11, N1-N11) are paused. Of the 8 demo steps: 1, 5 and NPC interaction work; 2-3 are placeholder visuals; **4 Tamer Center (no spec), 6 taming (payments off, R-ENG-023), 7 party screen, 8 Warden fairness (starter L2 vs Warden three L7) are blockers.**
- **For DES:** (1) functional spec for the demo Tamer Center; (2) is the Warden fight winnable by design (levels/leveling path/rewards)? ENG will build a full-loop playthrough test to show it; (3) wording for the objective line and post-battle panel; (4) your town v2 demo package (`town_v2/DEMO_MINIMUM_CHANGES.md`) is the shortest data route; ENG lands it after director approval and draws it with the placeholder art layer first.
- **For ART:** painted assets are the long pole; the demo can be playable on placeholder art first, painted pieces swap in per phase.
- **For the director:** choose the demo taming path (ENG recommends B: labelled demo-only switch, no ledger/commission/reward, off by default) and approve the route D1-D6.
- **Not done:** no new features in this step.
### H-ENG-0099 — 2026-12-22 — [posted by ENG at the director's request] Town Package v2: ENG technical implementation plan + packaged ZIP verified with the collision cover (D-ENG-077)
- **Plan:** `documentation/ENG_TOWN_V2_IMPLEMENTATION_PLAN_v1.md` (reuse vs adapt, 96x70 assessment, consistency by checks not generation, rendering per element, collision and sorting, performance options and PROPOSED targets, dependencies, tasks N1-N11, tests). Nothing built against the unapproved map; no data, region size, ownership or gameplay change.
- **For DES (trial on ART's files, not validation):** my cover derivation gives 153 rectangles vs ART's 160 (ambient NPC tiles/footprints not in the letters): pick one authority and make letters and rectangles agree; only 1 870 of 2 212 walkable letter tiles reach spawn (ART: 0 unreachable inside its frame); gate approach 53 steps (limit 40), Eel Pool 57, Glimmer Hollow 76; saved Tamers on newly blocked tiles need a relocation rule (server change, needs approval).
- **For ART:** per-sprite sizes, load groups and Phase A base+overhead images; density (128/96/64) is decided by measurement; streaming is not assumed mandatory (brotli, pck trim, density to be measured first).
- **Packaged ZIP with R-ENG-030 cover verified (separate from the live stack):** `HirayaWildlands_Playtest_6103d37.zip`, SHA-256 `ecea01d2687c3026d7317ee02543003b37de090d6d33ab632fb2e2aabecd98da`; clean extraction, SHA ok, 4 ports on 127.0.0.1, ZIP data holds 99 blocked rectangles, journey 13/13, held movement 11/11, clean stop. Linux only; Windows untested; web client reused from the fe47cf7 export (client sources unchanged).
- **Not done:** N1-N11, DES validation, any town integration.
### H-ENG-0098 — 2026-12-22 — [posted by ENG at the director's request] G2 world package schema + G1 world consistency validator, hub sample phase (D-ENG-076)
Scope as approved: build and validate against the existing approved hub only. **Ownership unchanged:** `data/regions/region_ph_01.json` stays DES's hand-edited file (not generated); the sample package is NOT a source of truth; no DES/ART workflow change; ci.yml untouched.
- **What exists:** `tools/validate_world/world_package.schema.json`; pure loader `server/packages/core/src/world/index.ts` (exported as the `world` namespace; parse, blocked tiles, `deriveCover`, walkability, BFS distances); sample `tools/validate_world/packages/hub_sample_v1.world_package.json` (tile letters from DES's tile map plus anchors, gate, Tamer Center footprint/door/interaction (46,50), unapproved signpost markers, DES navigation limits); validator `tools/validate_world/validate.ts` + `cli.ts`; 31 Vitest tests; `npm run validate:world` added to `npm run check`.
- **Proven:** the cover derived from the tile letters equals `data/regions/region_ph_01.json` `blocked` and DES's own `collision_cover_draft_v1.json` rectangle for rectangle and in order (99 rectangles, 3 422 tiles); NPC (28,51) (70,45) (52,30) (47,26), POI (86,40) (48,3), spawn (48,51), entrance and interaction (46,50), gate [45,24,6,1] all identical; mandatory paths 3/27/20/23/31 steps equal DES's baseline and are within DES's limits; art layer 96x64 at 64 px and character tiles match. 27 broken fixtures fail with the intended rule code; the CLI exits 1 on a broken package (demo: 4 errors).
- **CI:** the Vitest file runs in the server job's `npm test`; `npm run check` runs the CLI. No workflow file was edited; a separate CI step is optional and needs approval.
- **For DES:** nothing to change. Letters/rects you edit are not read by this tool until the director approves a package; the checker already compares the sample against your files, so a change to `region_ph_01.json`, `npcs`, `pois` or the art layer without the sample now fails `npm test` (update the sample in the same task, ENG will help). **For ART:** the art layer size and character tiles are now checked against the data.
- **Decision still needed (director):** whether a world package becomes the production source and `data/regions` generated; the DES navigation limits remain PROPOSED.
- **Not done:** G3-G11 (not started, per approval); real town; rules for overhang/props/ambient NPCs; packaged ZIP re-verification is reported separately.
### H-ENG-0097 — 2026-12-22 — [posted by ENG at the director's request] R-ENG-030 done (collision cover landed) + town implementation checklist (D-ENG-075)
- **R-ENG-030:** server test lane moved y=30 to y=46 (5 test files); DES's approved 99-rectangle cover (1971041) applied unchanged to `data/regions/region_ph_01.json` on main. Full suite 483 pass + 1 todo; `npm run check` ok; browser journey 13/13 and held-movement 11/11 with the cover on. **Journey route changed** (old y=55 route hits a tree at x=38 and hung): west to x=40, north to y=46, sweep along it; assertions unchanged. **For DES:** nothing left to cherry-pick; the server now refuses water, trees, rock and the Tamer Center footprint. **For ART:** the painted world and server collision now agree for the hub.
- **Checklist:** `documentation/ENG_TOWN_IMPLEMENTATION_CHECKLIST_v1.md`: G1-G11 status/dependencies/files/acceptance/tests, performance plan (alternatives to the director before any quality cut), and a PROPOSED single-source world package (`data/world/<region>/world.json`, generated server/client/DES views with stale-file tests). **Decision needed (DES + director):** whether `data/regions/*.json` becomes generated from that package.
- **Not done:** all of G1-G11; ZIP not rebuilt with the cover; nothing built on the unapproved town.
### H-ENG-0096 — 2026-12-22 — [posted by ENG at the director's request] Town environment integration: ENG readiness review (documentation only; D-ENG-074)
`documentation/ENG_TOWN_ENVIRONMENT_INTEGRATION_READINESS_v1.md`: architecture and status, reusable systems, 11 missing capabilities (G1-G11), the proposed DES/ART/server/client sync pipeline, expected changes, risks, validation tests V1-V11 and a 10-step checklist. No code, data, map or collision was changed; ART's unapproved T2 composition was not built against; the hub and the browser journey stay the baseline.
- **Key findings:** (1) server collision on main is only the two cave walls; DES's approved 99-rectangle cover (D-DES-074) is held until ENG moves 26 server-test lanes (R-ENG-030): it fixes walking through trees and water today and is independent of the town. (2) DES tile map, server `blocked` and ART placement are three unlinked copies; there is no validator. (3) ART's footprints are Markdown, not machine readable. (4) No foreground/overhead pass, `WorldArt` is hard-wired to the placeholder ids and files, art `characters`/`ambient_zones` are not consumed. (5) **Size:** index.wasm 32.0 MB + index.pck 24.4 MB raw, gzip 9.5 + 23.7 = 33.2 MB against DES's 30 MB first-load budget (BR-31) BEFORE any town art; ART estimates +10.5 to 12.4 MB. Redmi 14C and brotli unmeasured.
- **For DES:** machine-readable footprints/mask/placeholders with blocked tiles for ambient NPCs and signs; cover application (D-DES-074). **For ART:** base/roof split images for overhangs; per-asset sizes and load group (first/later). **Needs the director:** go-ahead for R-ENG-030 and the order G1-G11; budget decision (stream buildings, WebP, 64 px/tile).
- **Not done:** everything in the checklist; no measurement on a phone.
### H-ENG-0095 — 2026-12-22 — [posted by ENG at the director's request] PT-03 player-facing names, PT-05 starter-kit message, PT-04 full-window overworld (D-ENG-073); new ZIP fe47cf7
Report with before/after screenshots (taken from the extracted ZIP): `documentation/review/names_kit_overworld_2026_12_22/REPORT.md`. ZIP `HirayaWildlands_Playtest_fe47cf7.zip`, SHA-256 `18a6e80eb23f4afbb5370ec4cc572b8d9633581ff06f9c3dd0bf2461b1d30aa6`; baseline `04bc383` kept (`a1e872b1735b1df4c8b420328a27856399729337db8433c505667d2979e4d7f7`).
- **Names:** `DisplayNames` reads `client/src/data/display_names.json` (generated from `data/`, test-guarded); the `PH_` marker is not shown to players (PROPOSED; DES owns final names). Ids and data unchanged. **For DES:** confirm hiding `PH_`, and supply final names when ready.
- **Starter-kit message:** DES's `ui.starter.result` (PROPOSED) with quantities from the server's new `kit` field on the free-starter claim. Not done: using the Healing Potion (needs DES: where it applies).
- **Overworld:** full window, tile = window height / 11.25 (64 px at 720p = art scale 1.0), Tamer centred, controls as overlays. Risk: more tiles per frame; weak-device frame rate unmeasured (Redmi 14C gate open).
- **Verified:** check (483 server tests), GdUnit 215/0, extracted-ZIP browser journey 13/13 and held movement 11/11. KI-ENG-066 root-caused (frame-time spike, not a regression) and fixed without loosening assertions.
- **Not done:** Windows, touch, 3-Beast spacing screenshot, final art, audio, Interact-button screenshot.
### H-ENG-0094 — 2026-12-22 — [posted by ENG at the director's request] Director playtest feedback: continuous movement, walk animation, battle backdrop and spacing, asset-integration status (D-ENG-072)
Full report with root causes, asset inventory, placeholder list, plan and evidence: `documentation/review/director_playtest_2026_12_22/REPORT.md`.
- **Movement (implemented, verified):** four root causes found: keys acted only on the non-echo press (no held-key logic); server limit 4 steps/s vs a 220 ms slide; a redraw requested from inside the draw callback spun the engine; walk frames tied to ground distance (about 64 frames/s) so the animation aliased. Held key now walks (260 ms cadence, one request at a time, last key wins, pad buttons hold), time-based walk frames, turn in place, idle on stop. Browser run 11/11, full journey 13/13, GdUnit +3 tests.
- **Battle (partial):** ART's Tier 0 forest backdrop (produced, never imported, loader pointed at a missing file) is now imported and used; side layout moved outwards (pitch kept). Effects untouched. Beast size hierarchy and UI skin remain.
- **Asset status:** Tamer sheet, 4 NPCs and the Stage A placeholder world are connected (placeholders); the newest ART environment work (P0, P1a, direction tests, plan v2) is review material only, 0 game assets.
- **For ART:** walk cycle now plays at 14 fps (time based); the sheet's feet-lock cycle assumes slower walking, so feet slide a little: re-time with the final sheet. Battle backdrops per habitat would extend the Tier 0 pipeline at zero credits. **For DES:** PT-17 NPC ambush on the start row, Beast size hierarchy in battle.
- **Not done:** overworld view enlargement (PT-04), readable names (PT-03), final art, audio, 3-Beast spacing screenshot, touch verification, Windows. One timing test (`battle_fx_regression`, 715 ms vs 694 ms ceiling) fails in this container with and without the change (KI-ENG-066).
### H-ENG-0093 — 2026-12-22 — [posted by ENG at the director's request] Windows playtest ZIP built and verified on Linux; WINDOWS UNTESTED (director: ZIP-based playtest export, Option A)
**Deliverable:** `build/playtest/HirayaWildlands_Playtest_c0cd9a1.zip` (114 MB), SHA-256 `dbdc81d3bda24fd51ed33831b06fefca0ba1306f0113d712ac89b989203d5c57`; built from commit c0cd9a1; BUILD_INFO.txt inside; runbook `documentation/runbooks/playtest_package.md`.
- **Verified here (Linux, same launcher, system PostgreSQL 16):** clean extraction, first-run DB setup, 20 migrations, start/stop/restart with progress kept, shutdown leaves nothing, everything bound to 127.0.0.1, logs hold no secrets, payment/withdrawal/referral flags off, **browser E2E 13/13 against the extracted package** (guest entry, world, movement, encounter, battle, capture, Collection, refresh recovery).
- **NOT verified:** every Windows-specific part (bat files, node.exe, postgres.exe, initdb/pg_ctl on Windows, firewall/SmartScreen/antivirus, VC++ runtime). Windows compatibility is NOT claimed; the director's Windows run with `WINDOWS_FIRST_RUN_CHECKLIST.txt` is the first test.
- **Found and fixed while testing:** API and realtime listened on 0.0.0.0 (now `BIND_HOST`, H-ENG-0092); the E2E fragility around the NPC Tamer ambush on row 51 and the Fight button position (script now walks south first and clicks a position valid on both layouts). New playtest finding PT-17 (NPC ambush of a level-1 starter) added to the playtest report; for DES.
- **Backend still required:** the game needs the API, realtime gateway and PostgreSQL; in this ZIP they are bundled and started by the launcher. Still needing the ENG environment: building a new ZIP, changing code/data/art, Godot export. Not in the ZIP: accounts by email sign-up (guest only), payments, taming, party management, sound, final art.
### H-ENG-0092 — 2026-12-22 — [posted by ENG at the director's request] Playtest package: API and realtime bind address made configurable (BIND_HOST), found while testing the ZIP
Testing the extracted package on Linux showed the API (:18000) and realtime (:18001) listened on 0.0.0.0, i.e. reachable from the local network, contradicting the package's "local only" promise. `server/apps/api/src/main.ts` and `server/apps/health_server.ts` now listen on `process.env.BIND_HOST ?? "0.0.0.0"` (default unchanged, so Docker/compose behaviour is identical); the launcher sets `BIND_HOST=127.0.0.1` and no longer sets TRUST_PROXY. `npm run check` exit 0 (481 server tests). Re-test of the package follows in the next entry.
### H-ENG-0091 — 2026-12-22 — [posted by ENG at the director's request] Windows playtest ZIP tooling added (director: ZIP-based playtest export, Option A: bundled Node + PostgreSQL); verification results follow in the next entry
Task split declared (launcher, two .bat, three text files, build script). `tools/playtest_package/`: `build.sh` (assembles web export + server source + `pg`/`ws` + Windows Node.js (checksum-verified) + trimmed PostgreSQL Windows binaries, writes BUILD_INFO, zips, SHA-256), `launcher.mjs` (first run: initdb, database, roles, migrations; then API, realtime and web server on 127.0.0.1 only; progress kept in `userdata/`; clean stop), `START_GAME.bat`, `STOP_GAME.bat`, `START_HERE.txt`, `WINDOWS_FIRST_RUN_CHECKLIST.txt`, `LICENSES.txt`. No VPS, no hosting, no payments (sandbox stub only, flags off). Windows compatibility is NOT claimed: ENG has no Windows machine.
### H-ENG-0090 — 2026-12-22 — [posted by ENG at the director's request] Structured playtest pass of the current build (director request); report only, NO fixes made
`documentation/review/playtest_2026_12_22/REPORT.md` (+ 16 screenshots, a session recording, a log). One ENG tester, software-GL Chromium, local network, desktop (phone touch UNVERIFIED). Result: no Critical issue, no crash/state loss, refresh/pending-encounter/mid-battle recovery all correct. 4 High (no onboarding/objective; capture is a dead end; raw names/ids on core screens; overworld uses ~30% of the screen), 8 Medium, 4 Low, each labelled verified or observation, with ENG/DES/ART fix lists. DES: the report lists decisions and texts DES owns (taming flow while payments are off, onboarding/kit/result texts, display names). ART: briefs only, no credits proposed. The raw names (PT-03) and the missing kit message (PT-05) stay on the list. Nothing implemented; the director chooses what to fix.
### H-ENG-0089 — 2026-12-22 — [posted by ENG at the director's request] Director decision: permanent VPS deployment DEFERRED (docs only)
No VPS, hosting purchase, extra infrastructure or recurring cost is authorised. Kept as is: the Docker Compose package and runbook (reproducible, verified locally), the local dev/test workflow, the 13-step browser E2E script and its results, and the temporary staging relay (available only while an ENG session is active; the local stack and relay agent are running now). Reconsider permanent staging when external playtesting or continuous access is needed. Next priority per the director: improving and validating the playable experience. The four ENG handoff drafts and the generated review logs remain untouched.
### H-ENG-0088 — 2026-12-22 — [posted by ENG at the director's request] Permanent staging host package + browser E2E (director directive "Permanent staging host"); NO PERMANENT HOST EXISTS YET
**Task split declared (more than 3 files: compose/Caddy/.env.example, 4 deploy scripts, runbook, E2E script + evidence).** Implemented and verified in the ENG container; the permanent URL is BLOCKED on a server.
- **Compose stack run for the first time** (Docker 29.9 works in the ENG container): image builds, migrations 0001-0020 apply, api/realtime/proxy/postgres healthy, Caddy serves the Godot Web build and routes `/api` and `/ws` same-origin, feature flags all false (payments off). Added health checks for api/realtime/proxy, proxy waits for healthy services, web build mount (`WEB_DIR`), no database port published.
- **Operations scripts (tested here):** `deploy/make_env.sh` (generated secrets, 0600, never in repo), `deploy/stage_web.sh` (atomic swap, keeps previous build), `deploy/backup.sh` (verified pg_dump, 14-day retention), `deploy/restore.sh` (restore drill: extra row removed, 5 accounts and 10 grants intact). Data survived `down`/`up`; a killed API process was restarted by Docker. Runbook: `documentation/runbooks/staging_host.md` (first deploy, update, backup/restore, guests, E2E, what is NOT verified).
- **Browser E2E `tools/web_e2e/journey.mjs`: 13/13 passed** through Caddy on the compose stack (guest entry, world, movement, encounter, confirmation, battle with a card, capture with a kit capsule - no seed trigger -, server state, Collection, refresh and session recovery); screenshots and `results.json` in `documentation/review/web_e2e/`. It judges by server responses and websocket frames, clicks fixed positions at 1280x720 (layout change = update the constants). Playwright is not a repo dependency; CI does not run it (a CI change needs director approval).
- **BLOCKER:** ENG has no inbound network, no SSH and no provider account, so it cannot create the permanent host; provider and spend are the director's decision. Needed: a small VPS + hostname + someone to run the first-deploy commands once, or a provider credential through the secure form. NOT verified: automatic HTTPS, a real VPS, Cloudflare in front, load, a phone browser.
- Interfaces for the other departments: DES data and ART assets reach staging through the normal repo and an update (`git pull` + `docker compose up -d --build`, `stage_web.sh` for a new client build).
### H-ENG-0087 — 2026-12-22 — [posted by ENG at the director's request] Starter kit activated through the data path (director directive "Permanent staging host", item 3; R-ENG-019 resolved for ENG)
**Implemented + tested (server 481 passed incl. +4 new kit tests; live check on the local stack); NOT device-verified.**
- `data/economy/starter_kit.json` now exists: `grant_id starter_kit_v1`, 3 x `item_essence_capsule` + 1 x `item_healing_potion` = exactly the quantities the director approved in D-DES-044. No new value invented. Validated by `npm run validate:data` (65 files).
- The kit is granted with the FREE starter (`POST /starters/claim`) as well as with a fulfilled starter purchase, in the same transaction as the Beast, through one shared function (`grantStarterKit`, `data/src/starter_kit.ts`). Once per account (unique key), replay/second device/concurrent claims add nothing, an existing stack receives the items, no ledger entry, no backfill.
- Migration 0020: `item_grants.source_purchase_id` nullable + `source_beast_id`; a CHECK demands exactly one source. Still append-only.
- DES-owned input: DES ruling 9 of D-DES-062 (kit applies to the free starter) was PROPOSED and said the file awaits the director; the director's directive of 2026-12-22 asks ENG to resolve it with the approved grant, so ENG wrote the file with the approved quantities. **DES: confirm or amend (new grant_id for any change).** Client text for the kit (starter_kit_spec section 7) is NOT built.
- The prototype-only database trigger `prototype_seed_capsules` (staging DB only, never in migrations) was DROPPED from the staging database so capsules come only from the kit (otherwise 3 + 3).
- Consequence: every new guest now has an append-only `item_grants` row, so `server/db/prune_guests.ts` keeps ALL guests (the protection decides). Staging cleanup is therefore a database rebuild, not a per-account delete (KI-ENG-061).
### H-ENG-0086 — 2026-12-22 — [posted by ENG at the director's request] Staging database reset (director: "Reset staging DB")
Staging database `hiraya_live` (inside the ENG container only; not the repo, not any real account store) was dropped and rebuilt from the 19 migrations: all 22 old guest accounts and their data are gone. A dump of the old data was kept in the ENG scratchpad only. The prototype-only capsule trigger (3 Essence Capsules per starter Beast, stand-in for the missing starter kit, R-ENG-019) was re-applied; one guest who arrived during the reset gap got the same 3 capsules by hand. Nothing in the repository changed. API, realtime and relay are up; `/api/health` through the hosted URL is ok.
### H-ENG-0085 — 2026-12-22 — [posted by ENG at the director's request] Server items decided by the director and done (KI-ENG-060): address trust, signup cap, guest domain, guest cleanup
**Implemented + vitest (+7 cases, 470 -> 477 server tests incl. DB) + live on staging. Director's four answers: socket address (recommended), cap + IPv6 /64, reserve guest domain, delete after 14 days.**
- **Address trust:** the API believes only `CF-Connecting-IP` (when `TRUST_PROXY=1`), otherwise the connection address; `X-Forwarded-For` is never read (`accounts/client_address.ts`). Caddy now sets `CF-Connecting-IP` from `{client_ip}`; `serve.ts` sets it from the socket unless `TRUST_FORWARDED=1`. Consequence to know: on a host with no proxy that sets it, all visitors would share one address bucket.
- **Signup cap:** per-address allowance now counts IPv6 by /64 and IPv4-mapped as IPv4; a global 200/hour cap (PROPOSED number) is added; both configurable in `createApp({registerLimits})`.
- **Guest domain:** migration 0019 adds `accounts.is_guest`; `POST /auth/register` takes `guest: true`; `@guest.hiraya.test` is refused for normal signups (`email_reserved`) and a guest must use it. The flag grants nothing. Client sends it (`ApiClient.register(..., guest)`). Staging migrated (22 existing guests flagged).
- **Cleanup:** `server/db/prune_guests.ts` (dry run by default, `--apply`, `--days 14`) deletes stale guest accounts child-first inside savepoints; the append-only protections decide what may go and nothing is bypassed. Run on a copy of staging data: would delete 15 of 22 and kept 7 that had finished a battle (append-only settlements). NOT scheduled: needs the staging host's cron/scheduler.
- **Hosted URL re-tested** after redeploy (client build + relay + API + migration): guest entry 201/201/201, latest account `is_guest = true`; normal signup with the guest domain refused.
- **NOT done:** scheduling the prune; staging guests who battled stay forever (append-only by design) unless the staging database is rebuilt; a real login-user cleanup policy; permanent host.
### H-ENG-0084 — 2026-12-22 — [posted by ENG at the director's request] Relay and preview server hardened, build versioning, smoke script (from the subagent reviews; director: "do those three")
**Implemented + vitest (+2) + checked on the hosted URL. Not a security audit; server rules untouched.**
- **Method:** three read-only subagents used role files of the MIT-licensed Claude-Code-Game-Studios repo (security-engineer, qa-lead, devops-engineer) as prompts; their findings were checked by ENG before use (one DevOps claim, "no registration limit", was wrong: it is 20 per hour per address).
- **Hardened:** `serve.ts` drops visitor-supplied address headers and sets `x-forwarded-for` from the socket unless `TRUST_FORWARDED=1`; new `--host`. Relay agent: key sent as a header (not in the URL), constant-time compare in the Worker, path allow-list now refuses `..`, encoded dots/slashes, backslashes, control characters and empty segments, drops length/transfer headers and rebuilds them, sets the visitor address only from Cloudflare's header, caps sockets (50) and frames (64 KiB). Worker: request body cap 16 KiB, refuses cross-origin requests to `/api` and `/ws`, forwards only a whitelist of response headers (no `set-cookie`, no CORS), caps sockets.
- **Versioned builds:** `deploy/relay/deploy.sh` uploads `b<hash>/index.*` (immutable, 1 year), rewrites `index.html`, uploads it last with no-cache. Verified live: `src="bc8fcbd96a7/index.js"`, immutable cache header; the wasm/JS mix-up cannot recur.
- **Smoke script and severity guide:** appended to `documentation/runbooks/web_preview.md`.
- **Hosted URL re-tested** after the redeploy (guest entry 201/201/201, websocket, world art). Path/origin probes: `/api/%2e%2e/..` 404, evil origin 403, key-in-URL 403.
- **NOT done (needs the director's decision, server security or data):** left-most `x-forwarded-for` fallback in the API (`app.ts` clientIp), global registration cap and IPv6 /64 bucketing, reserving the guest address domain server-side, guest cleanup job (deletes data), moving to a permanent host (compose has never been started; Dockerfile exists). Brotli pre-compression of wasm/pck not done. No browser end-to-end automation yet (plan T2).
### H-ENG-0083 — 2026-12-22 — [posted by ENG at the director's request] Relay forwards the visitor address; hosted URL re-tested with all art
Found while re-testing the hosted URL: guest registration is limited to 20 per hour per address, and through the relay every visitor looked like 127.0.0.1, so my own tests used the whole allowance and the page fell back to the login screen. No server rule was changed. The relay Worker now forwards `cf-connecting-ip` (set by Cloudflare) and the API already runs with `TRUST_PROXY=1`, so each visitor has their own allowance. I restarted my own API process to clear the exhausted in-memory counter. Hosted URL re-tested: loads, guest entry, world art without streaks. Limit still applies per visitor: 20 new guests per hour per address.
### H-ENG-0082 — 2026-12-22 — [posted by ENG at the director's request] World art follows ART's gutter atlases (H-ART-0125); fix for tile-row streaks
ART pushed new atlases (2 px extruded gutter, pitch 68) while ENG drew the old layout, which showed streaked tile rows. ENG now reads `cell_pitch_px`/`margin_px` from the art layer file (copied again to `client/data`), uses the feet anchor (48,122), and draws the map with plain linear filtering (no mipmap mixing). Checked in Chromium (local build, hub area clean) and redeployed to the staging URL. Lesson for the dependency register: ART atlas layout changes need a matching ENG change, so ENG now reads layout from the JSON, not constants. Not device-verified.
### H-ENG-0081 — 2026-12-22 — [posted by ENG at the director's request] Beast portraits and cards in the Collection, logo on the account and loading screens (all existing art now connected except items listed below)
**Implemented + GdUnit4 (+1) + checked in Chromium on the local web build. Not device-verified.**
- **Collection:** each row shows the species portrait as an icon; the details panel shows the portrait and the 512x720 card above the stats (art by `speciesId`; text-only if a species has no art). All eight species have both files.
- **Logo:** `hiraya__logo_cutout_v1.png` above the title on login/register and above the loading/entering message. The plain (non-cutout) logo variant is not used.
- **Connected art overall:** 8 battlers (already), 8 portraits, 8 cards, 14 world PH_ files, logo cutout, VFX textures (already in battle). **Not connected:** `beast_ph_08__mask_core/_petals` (ART's colour-variant masks, no design for their use), `_candidates/*` (test set), `_pipeline/*` (ART's build sources), plain logo, the ambient-zone effects of the world art layer, the Tamer layered body/hair/outfit parts (`_pipeline/placeholder_kit/tamer`) in Tamer creation, and any art for discovery points (none exists). Card placement is ENG's guess (no DES layout), PROPOSED.
### H-ENG-0080 — 2026-12-22 — [posted by ENG at the director's request] ART placeholder overworld connected to the world scene (R-ART-043 answered; Beast portraits/cards and logo still to do)
**Implemented + GdUnit4 (+3) + checked in Chromium on the local web build. Not device-verified; Redmi 14C untested.**
- **What now shows:** ART's PH_ world (terrain atlas with animated water, feathered overlays, 897 props, Tamer Center, Cave Gate, footbridge, Eel Pool, Glimmer Hollow, the four NPC sprites and the Tamer sprite) replaces the flat grid and the T/N letters. Server positions and collision are unchanged: the art only draws what the server reports. NPC art by server id (npc_ph_01 Scout, 02 Angler, 03 Prospector, 04 Warden); Cave Gate shows open once the Warden reads "done"; discovery points (no art exists) keep their P marker. Falls back to the old grid if the art cannot load.
- **Answers to R-ART-043:** the art layer JSON is copied to `client/data/world_ph__art_layer_v1.json` (source of truth stays in documentation/art; export filters now include `data/*.json`); tile 64 px drawn per cell (no TileMap), scaled to the screen tile; water steps 4 variants at about 5 fps; props and landmarks y-sorted; NPC feet at tile centre. The validator's ground 512x512 rule did not trip (0 errors).
- **NOT done:** ambient zones (fireflies, leaves, sparkles, motes) not drawn; no camera smoothing or zoom (still a 17x9 tile window); no per-habitat loading; no y-sort against Beasts (none on the map); .import files for the 14 world PNGs added.
### H-ENG-0079 — 2026-12-22 — [posted by ENG at the director's request] Hosted staging URL live and tested (relay + R2); STAGING ONLY, alive only while the ENG container runs
**Implemented + tested on the hosted URL in Chromium (software GL, emulation of a desktop browser). Not device-verified; Redmi 14C untested; no Android claim.**
- **URL:** https://hiraya-staging-relay.vanamaranto1.workers.dev/ (Cloudflare Worker `hiraya-staging-relay`; page files from R2 bucket `hiraya-staging-assets`, including the 30.7 MiB wasm that Pages rejects; `/api` and `/ws` go to the unchanged server stack through the relay). Director approved the relay on 2026-12-22. Pages was not needed; the empty Pages project `hiraya-wildlands-staging` and `deploy/pages` were removed from the repo plan.
- **How it works:** `deploy/relay/agent.mjs` (runs next to the stack in the ENG container) holds one outbound WebSocket to the Worker; the Worker forwards only `/api/*` and `/ws` over it (agent also refuses other paths). Secret key in the Worker secret and the agent environment only. `deploy/relay/deploy.sh` redeploys. No game rule, storage or payment logic in the relay.
- **Tested on the hosted URL:** page and 32 MB wasm load, guest account/Tamer/starter created (201/201/201), websocket opens, placeholder world, walk, guided encounter, Fight, Leaf Dart, Essence Capsule, "Captured!", Collection shows PH_Sprigdeer L2 and PH_Mudhorn "Captured - can't battle yet". Screenshots `documentation/review/web_m2/2*_hosted_*.png`.
- **Limits:** the URL answers 503 `staging_offline` whenever the agent is not running (it stops when this ENG session/container ends). Open guest registration on a public URL means anyone with the link creates accounts in the isolated prototype database (no rate-limit work done). Capsule seed is prototype-database only (R-ENG-019). Payments off.
### H-ENG-0078 — 2026-12-22 — [posted by ENG at the director's request] Login-free guest entry for the browser prototype implemented and tested locally in a real browser; hosted staging URL NOT live (blocker)
**Implemented + tested (GdUnit4 +4 cases; end-to-end in Chromium against the real API and realtime services and PostgreSQL, same-origin proxy, payments off). Not hosted. Not device-verified.**
- **Guest entry (`client/src/net/guest_entry.gd`, `boot.gd`, `web/shell.html`):** opening the page with no session registers a throwaway guest account through the NORMAL endpoints (`/auth/register`, `/tamer`, `/starters/claim`), so the server sees an ordinary new player: no server change, no security bypass, authentication and account screens untouched (`?guest=0` shows login). Guest addresses use `@guest.hiraya.test`; the refresh token is stored like any session, so a browser refresh returns to the same guest. Default is on only in the Web shell; native builds and tests never enter as guest. Hosted default: same-origin `/api` and `/ws`.
- **Browser journey verified locally (Chromium 1280x720, software GL; real services; screenshots `documentation/review/web_m2/local_*.png`):** open URL, straight into the placeholder world, walk with the keyboard, guided encounter (Mudhorn L2 for a Sprigdeer starter), confirmation, battle, Leaf Dart, Essence Capsule, "Captured!", Continue, Collection lists PH_Sprigdeer L2 and PH_Mudhorn "Captured - can't battle yet". A browser refresh returned to the same pending NPC challenge confirmation. Payments untouched (`payments_enabled` false).
- **Prototype-environment seed (NOT in the repo, NOT a game rule):** the throwaway test database has a trigger giving 3 Essence Capsules when a starter Beast row is created (the director-approved kit quantity, D-DES-044), because `starter_kit.json` (R-ENG-019) does not exist; without it capture is impossible.
- **BLOCKER, hosted URL:** (1) The ENG container accepts no inbound connections and its outbound network is HTTPS through a proxy only: `cloudflared tunnel` fails (DNS and port 7844 unreachable). So the game server cannot be exposed from here. (2) Cloudflare Pages refuses files over 25 MiB and `index.wasm` is 30.7 MiB (the release template is the same size), so the static build cannot be hosted on Pages alone. (3) A relay through a Worker was drafted and the auto-mode classifier denied writing it; it was not built or deployed. A Pages project `hiraya-wildlands-staging` was created by the deploy script (empty, no deployment); `deploy/pages/` holds the proxy function and script for when a reachable origin exists.
- **Fastest paths (director to choose):** (A) run the stack on any machine that can run Docker or Postgres+Node (a PC, a VPS): the existing `docker compose up` plus `cloudflared tunnel --url`, serving the Web export from the same host (Caddy `file_server` or `tools/web_preview/serve.ts`); ENG supplies exact commands. (B) approve the Worker relay explicitly (temporary, only alive while this ENG container runs). (C) a VPS (ENG can then script it).
### H-ENG-0077 — 2026-12-22 — [posted by ENG at the director's request] Browser-first prototype: Web export feasibility report and revised M2 plan (D-ENG-063)
**Report only; no gameplay change.** Verdict YES: no architecture change. Verified on `main` in the container (desktop Chromium + software WebGL, plus a phone-sized EMULATION; not real hardware): the existing `Web Preview` preset exports in about 7 s (needs an import pass on a clean checkout), WebGL2 context at both sizes, no console errors, 8.2 s to a drawn login screen, wasm 32 MB / pck 15 MB (about 24 MB gzip), no native-only dependency in the client. Screenshots `documentation/review/web_m2/`. Blockers B1-B11, changes T1-T10, estimate (about 17-22 ENG sessions, about 6 can start now) in `documentation/web_prototype_plan.md`. Unverified and listed as such: session persistence across refresh, reconnect in a browser, phone-browser text input, audio (none exists), real-device performance.
- **DES (R-ENG-026):** deliver the approved 96x64 layout as data (hub no-encounter rect, props, Tamer Center position, roads, signposts, footbridge; ENG adds schema fields), or tell ENG which document is the approved source.
- **ART (R-ENG-027):** browser limits for asset import, texture sizes, loading and memory; sound list if any.
- **Director:** host/URL choice and any deploy step (DR-14); Redmi 14C browser session (DR-16).
- Payments untouched; no bypass; no taming currency assumed (R-ENG-023 open).
### H-ENG-0076 — 2026-12-22 — [posted by ENG at the director's request] Shared dependency register created (`documentation/dependency_register.md`) after the VS-1 completion directive
Docs only. 13 rows (DR-01..DR-13) with owner, request id, what ENG does meanwhile, and which need the DIRECTOR (BC/PHP taming, BC economy hold, art budget, devices, R-ENG-015, handoff migration, CI step). DES and ART: add or update rows in your own words; ENG will not resolve them for you. Placeholder list for VS-1 acceptance is in the same file.
### H-ENG-0075 — 2026-12-22 — [posted by ENG at the director's request] M2 VS-1 Vertical Slice Integration started: guided first fight and early band (server), connected loop test
**Implemented + tested (server 468 passed + 1 todo with DB env). Integrated in the server world step. Not device-verified. No payments, switches or currencies added.**
- **Guided first battle for all three starters + early band (item 2b):** new `data/_schema/onboarding.schema.json`, `data/onboarding/onboarding_vs1.json` (DES values from `guided_first_battle_spec.md` section 3, copied verbatim: **DES please confirm, R-ENG-024**), validator cross-checks (habitat, species, starters, level range), migration 0018 (`tamer_world.wild_resolved`, `guided_state`, `guided_attempts`), `WorldService` rolls the fixed encounter (Sprigdeer meets Mudhorn, Mudhorn meets Hoodfang, Hoodfang meets Sprigdeer; level 2; single Beast; capture allowed), settles it at the battle end (win/capture = done; unsuccessful x3 = skipped; cancel uses no attempt), and the first six resolved habitat encounters take their level from [max(2, habitat min), 3] (not applied where the habitat minimum is above 3). The client payload is unchanged (no marker). Encounter chance, pity and spacing are unchanged. 7 tests mirror spec section 2 tests 1-7.
- **Connected loop test `server/tests/vs1_loop.test.ts`:** one account: free starter, explore, guided encounter, battle, capture, Collection, taming refused with payments off, **fixture** taming, Add to party, two-Beast battle in the early band, progression, harvest of the captured-and-tamed Beast, starter retained and refused for harvest, no purchase row. Two named fixtures: taming state flip; capsules for the missing starter kit.
- **D-DES-061 ENG actions:** (1) OPEN-5 ENG answer: with payments off the server refuses a taming purchase with `payments_disabled` and no price waiver; the client needs a DES-worded message (open); (2) OPEN-6 not started, awaiting DES; (3) kit success message will show only after the server grant is confirmed (kit is still absent, R-ENG-019); (4) string loader not built yet (next ENG task once DES agrees the wording flow); (5) free-starter strings belong to the prototype-only configuration; the commercial flow code is intact.
- **Not done / blocked (reported, not assumed):** world scene and layout (DES R-ENG-022 and ART), NPC/discovery rewards, Tamer Center (DES spec first), starter kit, hint text H3b, client Taming and Add to party (parked), Windows run, Redmi 14C, the Godot-client full-loop drive. Roadmap section 0d has the table.
### H-ENG-0074 — 2026-12-22 — [posted by ENG at the director's request] Taming demonstration, option A (tests only), as approved by the director
**Implemented + tested (server 460 passed + 1 todo with DB env). Not integrated as a player feature (by design). Not device-verified.**
- **Conditions kept:** taming payment logic unchanged; no real payment, provider call or payment-enabled gameplay; no test-build switch, client bypass or alternative currency; the client Taming sheet and client Add to party stay PARKED (uncommitted `taming_sheet.gd` is not in the repo); the live-server scenarios that enable `payments_enabled` were NOT rerun and will not be until the director authorizes them; R-ENG-023 (BC vs PHP) and R-ENG-019 (starter kit for a free starter) stay open; no PHP or BC final design is assumed (tests describe the CURRENT implementation only).
- **New `server/tests/taming_demo.test.ts` (4 tests, isolated test database, `payments_enabled` stays off, a spy proves the provider is never called):** (1) pricing data: for every species in the data, the price shown for a captured Beast equals `data/economy/taming.json` for its rarity, integer centavos, null once tamed; (2) payments off: purchase refused (`payments_disabled`), no purchase or ledger row, Beast stays captured; (3) eligibility: a captured Beast cannot be added to a party or saved in a formation, only tamed Beasts exist for battle, someone else's Beast never joins your party; (4) result state (a local fixture row stands for a fulfilled taming): a tamed Beast can join the party once without replacing anyone, is battle-ready, idempotent on repeat, and is distinguished from the free starter by `obtained_via` (the harvest rule keys on it: starter never, captured-then-tamed normal, see `starter_claim.test.ts`). The fulfilment transition itself (provider confirmation to tamed) is already covered in isolated test databases by `payments.test.ts` and `collection.test.ts`.
- **Remaining blockers:** R-ENG-023 (DES: BC or PHP, exact flow), R-ENG-019 (kit for the free starter), taming and party client design confirmation, R-ENG-015 layout decision (separate), devices (Windows, Redmi 14C), DES world/habitat/NPC data (R-ENG-022).
### H-ENG-0073 — 2026-12-22 — [posted by ENG at the director's request] Free starter (never harvestable) IMPLEMENTED; director decisions X-1..X-4 recorded (D-ENG-059, D-ENG-060)
**Implemented + tested (server 456 passed + 1 todo with DB env; GdUnit4 198 cases, 0 failures; live-server scenario `free_starter` passed (throwaway DB, payments off)) + integrated (StarterScreen, boot routing). NOT device-verified.**
- **Free starter (director, X-1):** `POST /starters/claim {speciesId}`: exactly one of Sprigdeer/Mudhorn/Hoodfang per account, level 1, full HP, tamed and battle-ready; idempotent (same species returns the same Beast, another is `starter_already_chosen`, a live starter purchase blocks it); one transaction under the account lock; no purchase, ledger, commission (X-2) or kit. The client no longer shows a price or payment step for the starter (the paid code is kept dormant, unreachable). Commercial ₱300 SKU, price and purchase endpoints untouched.
- **Never harvestable:** `HarvestService` refuses with `starter_not_harvestable` (also in the transaction); the preview returns `eligible:false, reason:"starter"`; migration 0017 adds database triggers that forbid harvesting a starter and relabelling `obtained_via`. A later captured and tamed Beast of the same species is a normal, harvestable Beast. Collection details show "Starter Beast: it can never be harvested." (ENG placeholder text).
- **X-3:** nothing enabled. ENG facts and test-only options in `documentation/vs1_playable_roadmap.md` 0c: taming is paid in PHP via the provider today, never BC. **R-ENG-023 to DES:** confirm PHP vs BC and the transaction flow. **Director:** choose option A/B/C (recommend A).
- **X-4:** no minimum party; the server had none; test added (one Beast, and one ready + one fainted). **DES:** fairness and difficulty for small parties.
- **Roadmap updated:** M1 unblocked (3 starters, free); KI-ENG-055 settled for the roster.
- **Not done:** device runs; the 4th starter does not exist (not requested now); taming demonstration approach awaits the director; client Taming sheet and Add to party client remain parked (server half done); R-ENG-019 still open (the free starter gets no kit; DES to say whether and how the kit is granted without a purchase).
### H-ENG-0072 — 2026-12-22 — [posted by ENG at the director's request] Prototype scope recorded: four mandatory capabilities, critical path M1-M7, DES coordination R-ENG-022
Director clarified the minimum prototype (1 of 4 starters; roam the first area; habitat encounters; NPC Tamer battles; all in one connected build; Windows and Android landscape verified separately) and then set the priority rule. Plan: `documentation/vs1_playable_roadmap.md` sections 0 and 0b (status per milestone as implemented / tested / integrated / device-verified; nothing is device-verified).
- **Finding for DES and the director (not resolved by ENG):** the data, GDD and `vs1_first_session.md` define THREE starters (Sprigdeer, Mudhorn, Hoodfang; `"starter": true` on beasts 01-03). The director's scope says FOUR. ENG will not choose the fourth species or its rules.
- **R-ENG-022 to DES:** (1) the authoritative four-starter roster and the selection rules, (2) first-region requirements (tile layout, landmark and NPC positions: replaces the ENG placeholder), (3) approved habitat encounter pools, levels and rates, (4) NPC Tamer configurations incl. rewards (DD-1 BC is on HOLD), Gate access, (5) `starter_kit.json` (R-ENG-019) and the guided first fight spec (KI-DES-048), (6) the S1/DD-2 decision. **To the director:** how a test-build player receives a starter while `payments_enabled` stays off (no workaround invented or built).
- **Reprioritised:** the client Taming sheet (`taming_sheet.gd`, plus `ApiClient.add_to_party`) is parked, uncommitted and untested, until M1-M3 are done; the server half of Add to party is committed and tested (H-ENG-0071). R-ENG-015 stays a separate track and the layout is not reported as approved.
- **Not done:** everything in M1-M6; no data or rules invented; payments untouched; handoff drafts unmigrated.
### H-ENG-0071 — 2026-12-22 — [posted by ENG at the director's request] Taming + Add to party, part 1 (server): `POST /formation/add`
**Implemented + tested (server 452 passed + 1 todo with DB env). Not yet integrated in the client (part 2 follows). Not device-verified.** Declared split: this milestone touches more than three files, so the server half and the client half are separate commits.
- `FormationService.addToParty` + route `POST /formation/add {beastId}`: server-authoritative, one transaction under the account lock. First free Front/Mid/Back position, else a reserve slot; never replaces or moves a member; a repeat (retry) returns the formation with `added:false` and writes nothing; concurrent duplicates add exactly once. Refusals reuse existing codes with DES-approved wording: `unknown_beast` (captured, not yours, unknown), `beast_not_ready` (fainted/recovering), `party_too_large` (full, 3 positions + 3 reserve), `formation_locked` (battle live). A captured Beast therefore cannot enter a party or a battle before taming. With nothing saved, a Beast already in the suggested fill writes nothing.
- Taming itself uses the existing `POST /purchases` (`sku_tame`, target = Beast id, price from `data/economy/taming.json` by rarity, shown by `GET /beasts` as `tamingPriceCentavos`). No price, rule or formula invented. `payments_enabled` untouched.
- Tests (`formation.test.ts`, 4 new): ordering and no-replace, 7th Beast refused, idempotent repeat, concurrency, all refusal codes, HTTP route and the live-battle lock.
- **Not done:** client screens (part 2), live-server run of the connected path (part 2), R-ENG-019 (DES `starter_kit.json`) still open.
### H-ENG-0070 — 2026-12-22 — [posted by ENG at the director's request] Step 1 Battle Foundation: R-ENG-015 wider pitch applied (director Option 1), awaiting DES layout confirmation
**Implemented + tested (GdUnit4 194 cases, 0 failures; desktop render under xvfb) + integrated. NOT device-verified. R-ENG-015 stays OPEN until DES confirms the layout (R-ENG-021).**
- **Changes (one file of game code, `battle_screen.gd`):** (1) pitch `col` front/mid/back 0.15/0.27/0.38 -> 0.13/0.25/0.365 of the stage width (Front-Mid 0.12, Mid-Back 0.115; before 0.12 / 0.11). The room is bounded by the stage edge: with ART's ground anchors the widest Beast (Sailback, foot at 0.68) at Back already reaches about 190 px from the screen edge at 1920, so the pitch cannot grow much more at 16:9; at the 2460-wide phone canvas the same fractions give more pixels. (2) ART's measured ground-x anchors for all eight approved Beasts (`GROUND_X`, mirrored for foes), so the foot point, ring, dust and shadow sit under the feet; candidates use the image centre until ART measures them. (3) Name, HP bar, info line, target marker and status badges now draw above every sprite (`HUD_Z`) on an opaque-ish plate; effects stay above them. Size classes (480 px Class L included), row scales 0.8/0.64/0.52, rows and formation rules, hit areas and combat: unchanged.
- **Measured, before vs after (pixel test, `art_review.gd`: a HUD pixel counts if it changes by more than 25 percent when all sprites are hidden):** 1640x720 6372 -> 423 of about 1.2M HUD pixels over 16 renders; 1920x1080 36758 -> 3268. The labels, HP bars and the target marker are readable in every render (JPEGs). Sprites still overlap EACH OTHER (three Class L or wide Beasts cannot fit side by side in 960 px per side); that is art-on-art, not HUD. No sprite leaves the stage (192 of 192 rects inside).
- **Stress tests:** the two largest (Class L, 480 px) Glimmerbat and Stinkbloom in all three rows (layout 7), the three widest Beasts Sailback/Scalewall/Mudhorn in all rows (layout 8), plus the six rotation layouts; approved and candidate; both resolutions. Evidence: `documentation/review/r_eng_015/before_after_L1..L8_<res>.jpg`, `documentation/review/art_review/`.
- **DES R-ENG-021:** confirm the visual layout (images above). **ART:** the anchors are applied for approved art; candidates need anchors measured (widths differ).
- **Android (separate, NOT verified):** the stage is 2460 px wide on a 1640x720 phone (more pitch, same fractions); text and tap sizes follow UiScale (unchanged); the default linear filter without mipmaps may shimmer at 0.52 scale; frame time and the 1.2 cm Back-row legibility on the Redmi 14C are unmeasured. No physical-device claim.
- **Two-battler limit:** it was the sprite allow-list (Beasts 01/02 only), lifted for priority 1. Server (`active_slots` 3, NPC rosters of 3, `player_party_cap` 3) and client already support three rows per side; wild groups are 1 or 2 by DES rule (`wild_two_chance_percent` 15), not a technical limit. Nothing else blocks the three-position formation.
- **Windows:** debug export rebuilt after the change (valid PE32+ exe); not run, no Windows machine here.
- **Not done:** DES confirmation, any device run, candidate anchors, texture filter, Mid/Back vertical stagger beyond the approved feet lines.
### H-ENG-0069 — 2026-12-22 — [posted by ENG at the director's request] Playable-prototype push: all eight Beasts in battle, candidate review tool, loop audit and roadmap (D-ENG-056)
**Implemented / tested / integrated / device-verified are separate below. Nothing is device-verified.**
- **P1 all eight approved Beasts:** implemented, tested (`battler_roster_test.gd`, GdUnit4 191 cases 0 failures; server 448 + 1 todo with DB env), integrated (desktop render). The battle sprite allow-list is now all eight; approved files untouched; unknown species keep the coloured box (one older assertion used 06 as the "no art" example: changed to a non-existent species, purpose kept). ART: no missing or incompatible approved file found; observation for ART: candidate widths differ from approved (foot position shifts because ENG anchors at the image bottom centre, ART's `ground x` fractions are not applied; say if you want them applied) and Class L sprites (480 px) exceed the layout's 440 px slot assumption.
- **P2 candidate review:** Batch 1 copied unchanged to `client/assets/_candidates/` (ART's suggested path), imported, licence row added for ART to correct, excluded from all export presets, never loaded by the game. `tools/art_review.sh` + `client/src/battle/art_review.gd` render approved vs candidate in the real `BattleScreen`; 6 layouts × 1640×720 and 1920×1080 in `documentation/review/art_review/` (JPEG side-by-sides, logs, overlap summaries). Transparency and edges clean; no approved asset replaced. EMULATION, headless xvfb, not a device.
- **P3 R-ENG-015:** measured, NOT fixed (needs approval to change spacing): about 20 of 24 Front→Mid / Mid→Back pairs per variant overlap by bounding box at both resolutions; same for candidates. Options (a) pitch (b) stagger labels (c) plate listed in `documentation/vs1_playable_roadmap.md` §1. **R-ENG-020 to DES, ART and director: choose an option.** Two-battler fixture limit on the server side unchanged; no expansion of combatants.
- **P4 loop audit and roadmap:** `documentation/vs1_playable_roadmap.md` (loop table 1–9, playable now, not integrated, blockers with IDs, DES/ART dependencies, milestones M1–M7, 14–22 session estimate, next deliverable).
- **P5 verification:** client 191, server 448 + 1 todo with `TEST_DATABASE_URL`/`REQUIRE_DB=1`, validate_data/validate_assets 0 errors. Windows: preset "Windows Desktop (debug)" added, headless export produced a valid PE32+ x86-64 exe (114 MB, git-ignored `build/`); NOT run (no Windows here). Android Redmi 14C: NOT arranged (needs the phone and someone to install); the APK path is ready.
- **Not done:** R-ENG-015 fix, ART `ground x` anchors, texture filter change (project default linear, mipmaps generated but unused), any device run, steps 2–6 of the journey, payments untouched.
### H-ENG-0068 — 2026-12-22 — [posted by ENG at the director's request] Five third-party Godot skills added for agents (director approved)
- Copied unchanged into `.claude/skills/` from `EL4CTEO/godot-skills` (MIT, licence file included, source commit in `README_SOURCE.md`): `godot-testing-debug`, `godot-export-platforms`, `godot-ui`, `godot-performance`, `godot-gdscript`. Their Python/GDScript scripts were read first: they only call the local Godot binary, serve a local web page on 127.0.0.1 and delete their own temp file; no downloads.
- They are agent guidance, not game code: no client, server, data or asset file changed and nothing was run. The GDD, decisions and CLAUDE.md still override them. Not evaluated in use yet; the other two skill repos were not added.
### H-ENG-0067 — 2026-12-22 — [posted by ENG at the director's request] R-ENG-016 applied: 24 DES-approved reason texts (director APPROVED; D-ENG-055)
- **Approved and applied (verbatim from `reason_codes_r_eng_016.md`, D-DES-045):** 22 mapped codes (`blocked`, `occupied`, `out_of_bounds`, `gated`, `locked`, `done`, `in_battle`, `too_far`, `no_tamer`, `no_beasts`, `npc_unavailable`, `poi_unavailable`, `unknown_npc`, `unknown_poi`, `unknown_region`, `battle_in_progress`, `battle_not_started`, `battle_over`, `not_your_turn`, `invalid_battle`, `not_supported`, `unknown_position`), plus `cooldown` ("… in {t}." with the time, "… again later." without) and the nameless `beast_not_ready` line (#25): 24 texts. The 11 earlier codes and `network` are unchanged.
- **`not_adjacent` (#4) HELD and unchanged:** not in the text table, log-only (`[reason] …`), neutral fallback "That did not work. Try again." Unknown codes also still fall back and are logged.
- **`{t}`:** minutes rounded up, at least 1 min, "2 h 5 min" / "2 h" / "40 min". It is computed from the server's `retryAtMs` against the world snapshot's `serverTimeMs`, so a wrong phone clock cannot change it (ENG formatting rule for what DES's examples show; DES may adjust).
- **Where it shows:** the movement/interaction status line (`world_scene.gd`), the formation screens (`FormationScreen.error_text`), and the NPC/discovery buttons that are unavailable now carry DES's prompt as a second line (locked, done, cooldown, `poi_unavailable`). Nothing else about the world scene changed; no server, rule or validation change.
- **Changed files:** `client/src/ui/formation_screen.gd`, `client/src/world/world_scene.gd`, `client/test/formation_screen_test.gd`, `client/test/world_scene_test.gd` (+ docs). Two older assertions were updated because their expected value was the placeholder that this approval replaces.
- **Tested:** GdUnit4 188 cases, 0 failures: all 22 texts exact, cooldown with/without time and rounding, #25, `not_adjacent` absent from the table and shown as the fallback through a real `move_reject`, unknown code fallback, world prompts for cooldown/locked/no-time/discovery. Server 448 + 1 todo unchanged.
- **Integrated:** yes, in the running client's text paths above. **Not device-verified; no screenshots.**
- **Gaps:** several codes (`no_tamer`, `unknown_region`, `battle_over`, `not_your_turn`, `battle_not_started`, `invalid_battle`) are mapped but the client does not yet surface them on every DES-named surface (a "full-screen notice" for `unknown_region`, the battle-screen lines); only the shared text table and the world/formation paths are wired. Filipino wording still TBD. DES's acceptance item 1 ("trigger every code") is covered at text level, not by driving each situation.
### H-ENG-0066 — 2026-12-22 — [posted by ENG at the director's request] Collection list + Beast details built (director APPROVED); answers to the six ENG items (D-ENG-054)
**Status words: Implemented = code committed; Tested = automated tests; Integrated = reachable in the running client; Device-verified = on the Redmi 14C. Nothing here is device-verified; no Android approval is claimed.**
**1. Collection list and Beast details**
- *Implemented:* `client/src/ui/collection_screen.gd` (CollectionScreen): list of every owned Beast (name or nickname, level, rarity, state badge, readiness) and a details panel (identity: element · rarity · level; status; readiness; EXP x / next; HP and AP max; Attack, Defense, Speed; cards equipped/unlocked; taming price for a captured Beast). States: loading, error with Retry (offline line and generic line from DES ux/README), empty ("You have no Beasts yet." ENG placeholder), list, Back. State words are DES's: "Captured – can't battle yet", Healthy / Damaged / Fainted / Recovering. No action button is offered: taming (journey step 3), party (2), recovery (5), harvest and wallet (6) are NOT part of this authorization, so the screen shows the taming price as text only.
- *API dependency:* `GET /beasts` only. Additive server fields on `BeastView` (existing fields unchanged): `name`, `element`, `rarity`, `atk`, `def`, `spd`, `apMax`, `recovering`, `ready`. Values come from `data/beasts` and the Beast row; `ready` is the formation's own rule (tamed, HP above 0, no running recovery); the list now settles finished recoveries first, as the other readers do. `SpeciesDef` gained an optional `name`. No new endpoint, no price, formula or rule invented; combat data untouched.
- *Tested:* GdUnit4 `collection_screen_test.gd` (8 cases: status words, text helpers, empty, list, details with no action buttons, offline + retry, server error, Back); server `collection.test.ts` new case (fields from data, ready/fainted/recovering/captured). Live server (`tools/starter_e2e.sh`, scenario returning, throwaway database; `documentation/review/starter_flow/starter_e2e.log`): the screen lists the one owned Beast, details show server data, status matches the server's hp 11/44 as "Damaged", readiness is the server's, Back returns to the world. Totals: GdUnit4 185 cases, 0 failures; server 448 passed + 1 todo (DB tests run with `TEST_DATABASE_URL`, `REQUIRE_DB=1`: none skipped).
- *Integrated:* a "Collection" button in the world scene's right column opens it (disabled while a battle or confirmation is on screen). The world scene is still the minimum test host.
- *Not done / not verified:* no screenshot at 1640×720 or 1920×1080 (the live run is headless), no device run, no art (Beast portraits are not shown: ART assets exist but only Beasts 01/02 are integrated), no species names beyond data `PH_` placeholders, element names are the data id formatted (data has no display names: DES to supply), card names not shown (counts only), no Filipino text, no pagination beyond scrolling, new accounts' empty text is an ENG placeholder.
**2. `not_adjacent`:** ENG confirms it is **not player-visible in normal play**. The client computes every step as the server-confirmed tile plus one direction (`world_scene.gd` `step`), allows one request at a time, and on any rejection resets to the server's tile (`_on_move_reject`), so the shipped client cannot send a non-adjacent step; the server check is `server/packages/core/src/encounter/rules.ts:20` (tested in `encounter.test.ts`). It can only appear with a modified client or a desync. Recommendation (DES decides): keep DR-3 #4 held; ENG keeps it log-only with the neutral fallback line, which is what happens today.
**3. Contract C1–C9 (starter kit): ACKNOWLEDGED, implemented as written** (D-ENG-053, H-ENG-0064): C1 data-driven (loader and schema ready, values file missing); C2 only on fulfilment; C3 one transaction; C4 append-only `item_grants` with the unique key; C5 add-only inventory; C6 duplicates and retries add nothing; C7 no ledger; C8 no clawback (nothing removes the kit); C9 schema is ENG's. Two amendments: none. Inactive until `data/economy/starter_kit.json` exists; **R-ENG-019 stays open**.
**4. Region axis:** y = 0 is the NORTH edge and y grows SOUTH. Sources: `data/regions/region_ph_01.json` (size 96×64, spawn [48, 51], the cave zone rect y 0–24 with its gate at y 24, so the cave is north of the spawn), DES `art_answers_r_art_005_008_009.md` ("y = 0 at the north edge"), and client `world_scene.gd` `DIRS["up"] = (0, −1)`. The server only checks one-tile steps and data rectangles; it has no axis rule of its own.
**5. Terra ring / imports:** committed in H-ENG-0065 (`1fc7f39`): 20 Beast 03–08 `.import` files and `vfx_ringground.png.import`, validated; implemented and tested, NOT integrated for Beasts 03–08 (D-ENG-034 limit and director hold).
**6. ENG-1..5 and Redmi 14C:** unchanged since H-ENG-0065: emulation figures only, no physical measurement; blocker is the phone and the APK delivery decision (director).
**Also:** the skipped DB tests were rerun with the environment variables: all server tests pass (448 + 1 todo). `payments_enabled` was not enabled anywhere except throwaway test databases. DES's partly approved DR-3 (24 of 25 reason texts) is NOT yet applied by ENG: it was not in this instruction; ready to do next.
### H-ENG-0065 — 2026-12-22 — [posted by ENG at the director's request] Replies to the director follow-up: ENG-1..5, Redmi 14C, Beast and Terra ring `.import` files
**Status words used: Completed = committed; Tested = automated or measured; Integrated = running in the client; Device-verified = on the Redmi 14C. No item below is device-verified.**
- **Missing imports: COMPLETED + TESTED, NOT integrated.** Committed the 20 Godot `.import` files for `beasts/beast_ph_03`–`08` (battler, card, portrait, Stinkbloom masks) and `vfx/textures/vfx_ringground.png.import`. They were generated by Godot 4.8 and corrected with `node tools/validate_assets/cli.ts --fix-imports` to the asset_spec §1 settings (mipmaps etc.); `validate_assets` 0 errors before CI. No PNG was changed. This does NOT put Beasts 03–08 on screen: the two-battler limit (D-ENG-034) and the director's hold stand, so they still render as boxes. The Terra ring code already loads `vfx_ringground`; only its committed import settings were missing, which is why a fresh checkout depended on a runtime import.
- **ENG-1 viewport and dock budget: PARTLY ANSWERED, emulation only.** Redmi 14C nominal 1640×720 → 2460×1080 canvas (stretch `canvas_items`/`expand`), density 1.625 assumed. The Actions band is `custom_minimum_size` 140 canvas px and may grow (nothing else is pinned to it); action buttons are at least 64 px high and at least 48 dp (117 canvas px) wide. In ENG's phone-layout run (`documentation/review/phone_layout/README.md`) the stage was 599 canvas px high; ART quotes 813/1080 for the battlefield: the two figures define the area differently and are NOT reconciled. The real value needs the device. Blocker: Redmi 14C measurement (owner: director, device).
- **ENG-2 expanded card above the stage: YES technically, NOT built or tested.** The battle screen already has a separate overlay layer (the inspection panel is an opaque overlay below the header) and the stage is `MOUSE_FILTER_PASS`, so a card layer above the stage and collapsing on target choice needs no engine change. The gesture and collapse rule are DES-1/DES-3 (DES).
- **ENG-3 animation and texture cost on the Mali-G52: NOT MEASURABLE yet.** Only software GL in the container; no frame-time claim is valid. Atlas budget: the project imports ETC2/ASTC; ENG will give a figure only after a device frame capture (`device_performance_checklist.md`). Blocker: device.
- **ENG-4 card scene approach: PROPOSED, not built.** Today the action cards are plain `Button`s built in code in `battle_screen.gd`; no card scene exists. ENG proposes a reusable `CardView` scene (frame texture, art window clipped by a mask, glyph atlas, text labels sized by `UiScale`) that replaces those buttons, owned by ENG, built only after DES-1..6 and an approved layout. PROPOSED, not decided.
- **ENG-5 constraints from `BattleScreen` / `UiScale`: none that rule out the compact resting hand.** Hard floors to respect: text at least 16 canvas px (`MIN_TEXT_PX`), icons at least 24 px, buttons at least 64 px high, tap targets at least 48 dp; Back-row 1.2 cm minimum is calculated only (≈1.22 cm), NOT device-measured. A3.3 overlap (R-ENG-015) is still open and would also affect where a dock sits.
- **Redmi 14C measurement plan/results: NO RESULTS.** The plan stands in `android_device_capture.md` and `device_performance_checklist.md` (physical APK capture, ruler measurement of the Back row, density and cut-out readout, frame times). Blocker: the phone and someone to install the APK (owner: director); APK delivery route is an open director decision. Nothing here is Android approval.
- **Not authorised and not done:** no card dock built, no spacing/scale/row-factor/VFX change, no handoff migration, no credits.
### H-ENG-0064 — 2026-12-22 — [posted by ENG at the director's request] Starter kit grant implemented (director APPROVED under D-DES-044; D-ENG-053)
- **Approval recorded (director, 2026-12-22):** grant exactly 3 Essence Capsules + 1 Healing Potion; only after the server fulfils the starter purchase; one grant per account, atomic and idempotent; retries never duplicate; add to existing stacks; append-only grant record per C1–C9; data-driven; no BC ledger entry; `payments_enabled` not enabled in any shared or production database. **Backfill ruling: NO BACKFILL** (no one-off grant or migration for starters fulfilled earlier). Not authorised and not touched: starter prices, BC economy, BE conversion, payment-provider settings, other rewards.
- **Implemented:** migration `0016_starter_kit_grants.sql` (`item_grants`, PK `(account_id, grant_id, item_id)`, append-only trigger, app role SELECT+INSERT only, no rows inserted for old accounts); schema `economy.schema.json#/$defs/starter_kit` (+ validate_data registration); loader `loadStarterKit` (null when the file is absent, fails on unknown or duplicate items); `PaymentsService.grantStarterKit` inside the existing fulfilment transaction (Beast, grant rows, `qty = qty + n`, purchase status commit together); API wiring in `main.ts`. The client is unchanged.
- **Tested:** `server/tests/starter_kit.test.ts` (8): first fulfilment gives exactly 3 + 1, one record per item, source purchase recorded, BC ledger rows unchanged; repeated callback, reconciliation and `fulfill` add nothing; same key and a new key give no second kit; existing stacks 2 → 5; half-way failure rolls back Beast, grants, inventory and status, and the retry produces both once; NO BACKFILL (a starter fulfilled with no kit config never gets one later); append-only enforced for the app role and the owner; loader reads the file, rejects unknown items, null when absent. Server 447 passed + 1 todo; validate_data 0 errors. `battle_settlement.test.ts` line 176 now asserts 0015 is applied first (later migrations exist).
- **Live check (`tools/starter_e2e.sh`, scenario payments_on, throwaway database, TEST COPY of `data/` holding the approved values; log `documentation/review/starter_flow/starter_e2e.log`):** after fulfilment the database holds capsules 3, potion 1, 2 grant rows; the server reports the 1 potion via `GET /recovery`. `payments_enabled` was switched on only in that throwaway database.
- **INTEGRATION STATUS: INACTIVE in the real data.** `data/economy/starter_kit.json` does not exist (DES-owned values); until DES supplies it a fulfilled starter grants the Beast only and the API logs a warning. Capture therefore remains BLOCKED for a new account. **R-ENG-019 to DES:** add `data/economy/starter_kit.json` (`grant_id` `starter_kit_v1`, items `item_essence_capsule` qty 3 and `item_healing_potion` qty 1, per schema `$defs/starter_kit`); `npm run validate:data` checks it. ENG did not author it.
- **Not done / not verified:** no device run; the client does not yet show the DES text "Starter kit: …" (needs the server to report the grant: next client step); previously fulfilled test accounts have no kit by ruling.
### H-ENG-0063 — 2026-12-22 — [posted by ENG at the director's request] Starter kit grant: ENG technical review of contract C1–C9 (NOT implemented)
- Source: `documentation/design/starter_kit_spec.md` §0; `decisions.md` D-DES-044 records "starter kit grant approved for scope only". The director's latest instruction still lists "starter kit grant implementation" as pending, so ENG treats it as NOT authorised until the director confirms it here. Nothing was built.
- Feasibility: **C2, C3, C5, C6, C7, C8 accepted.** The starter purchase is already fulfilled in one database transaction (`payments/src/service.ts`, `starter_beast` branch); the grant rows, the `qty = qty + n` inventory change and the status update fit in that same transaction, and a unique `(account_id, grant_id, item_id)` index makes a repeated callback, retry or reconciliation add nothing. **C4/C9:** ENG chooses the schema (new append-only table + migration, with a trigger forbidding UPDATE/DELETE like the ledgers).
- **C1 needs a decision:** quantities and ids must come from `data/`, but no starter-kit config file or schema exists (DES D2E-13 puts "starter kit config" under the BC hold). ENG needs DES to supply a data file (proposed `data/economy/starter_kit.json`, `grant_id`, items with quantities); ENG writes its schema.
- **Gaps to decide:** (a) accounts that already own a fulfilled starter (test accounts) get no kit because C2 forbids login-time grants: confirm "no backfill" or approve a one-off staff grant; (b) the client needs no change except the capsule count shown in battle.
- Acceptance tests ENG will write: kit granted exactly once on fulfilment; duplicate webhook, retry, repeated login, concurrent fulfilment and a second purchase attempt add nothing; existing capsule stack is increased not replaced; failure rolls back Beast, grant and status together; ledgers unchanged; a new account can then capture in a battle.
- Until then capture is BLOCKED for a new account.
### H-ENG-0062 — 2026-12-22 — [posted by ENG at the director's request] Verified main baseline; starter flow tested against a live server; idempotency-key bug fixed (D-ENG-052)
- **Authoritative baseline (verified 2026-12-22):** `main` = `7535973` (branch `claude/vibrant-allen-93uzbr` equal to it). It contains DES `f4ee35f` (post-calibration deliverables) and `ebdae26` (DES merge), ART `3700fb6` (static-battler spec correction, readability check, Terra ring finding), and ENG `74f8059`. CI on `7535973`: server, client, handoff all success (cancelled runs on other commits are superseded pushes). DES's `ebdae26` is an ancestor of `main`: DES reported an earlier main. Unmerged: only DES branch `claude/stoic-bohr-s18sby` tip `eac1be3` (DES handoff drafts, branch only by director instruction). `claude/relaxed-galileo-0f2r49` is fully merged and stale (246 behind). No open pull requests.
- **Live-server test of the starter flow (`tools/starter_e2e.sh`, log `documentation/review/starter_flow/starter_e2e.log`, 41 lines, 0 FAIL):** real API + realtime + Postgres, real Boot routing, real StarterScreen over HTTP, headless. payments_off: new Tamer lands on the starter pick; 3 starters; server price 30000 centavos shown as ₱300; purchase refused with "Purchases are not available yet."; no Beast created; the world is entered only by the explicit "Continue without a Beast". payments_on: purchase PENDING keeps the player on the screen with no Beast; polling a pending purchase does not advance; after the server fulfils it the screen says tamed; exactly one tamed L1 Beast of the chosen species; a retry with the same key returns the same purchase; a second starter is refused; only then does the player enter the world. pending_resume: after an app restart the Tamer returns to the starter pick and paying again resumes the SAME purchase, still no Beast. returning: an account that already owns a Beast skips the starter pick.
- **Authorization note:** `payments_enabled` was switched on ONLY inside throwaway databases the script creates (one per scenario) and drops on exit; no shared or real database was touched. If you want that stricter, say so and the script's two flag-on scenarios stop.
- **Bug found by the live test and fixed:** the server requires a UUID idempotency key; the screen sent a plain string, so a real purchase failed with `invalid_idem_key` (the fake-transport unit tests could not see it). The key is now a stable UUID derived from the species, so a restart resumes the same purchase. New unit test; GdUnit4 177 cases, 0 failures; server 439 + 1 todo.
- **Coordinates (D2E-21):** ENG confirms y = 0 is the north edge and y grows southward in the client (`world_scene.gd` DIRS: up = (0, −1)); the server only checks one-tile steps and data rectangles, so the convention comes from the data. DES's `vs1_region.md` reading is consistent with the client.
- **Not claimed:** no device run, no browser render of ₱, no starter kit (still blocked: capture is NOT possible for a new account until the approved grant contract), handoff migration drafts stay uncommitted.
### H-ENG-0061 — 2026-12-22 — [posted by ENG at the director's request] Peso glyph: ₱ added to the bundled symbol font (D-ENG-052, part 1)
- Finding: neither the default Godot font nor `client/assets/fonts/ui_symbols.ttf` contained U+20B1 (checked with `Font.has_char`), so the price on the starter screen would render as a box on Web, where there is no system-font fallback. NOT checked in a browser render; the has_char check is the evidence.
- Change: `ui_symbols.ttf` regenerated from DejaVu Sans with U+20B1 added to the existing set (13716 → 13880 bytes); licence row updated; `ui_fonts_test.gd` now asserts ₱ too. This is an ENG-created font, not ART art; no ART asset was touched. GdUnit4 177 cases, 0 failures. Web browser render of ₱ still to be eyeballed with the next web build.
### H-ENG-0060 — 2026-12-22 — [posted by ENG at the director's request] New-player journey step 1: starter pick screen (D-ENG-051)
- **What changed:** a new account now meets "Choose your first Beast" after Tamer creation (and on every login while it has no Beast), instead of landing in a world that answers `no_beasts`. Flow: pick → confirm "Buy {{name}} for ₱{{price}}?" → purchase → waiting for payment (polls the server every 3 s) → "{{name}} is tamed!" only when the server says `fulfilled` → world. Texts are DES's (`ux/tamer_creation.md`, `ux/taming_purchase.md`, `vs1_first_session.md` banner), all PROPOSED by DES. The client sends item and target, never a price; the price now comes from the server (`GET /starters` adds `priceCentavos`, from the CLIENT-APPROVED 300 PHP SKU).
- **Files:** `client/src/ui/starter_screen.gd` (new), `client/src/ui/boot.gd` (routing), `client/src/net/api_client.gd` (starters, create_purchase, purchase, sandbox_pay), `server/packages/collection/src/service.ts` + `server/tests/collection.test.ts` (price field), `client/test/starter_screen_test.gd` (9 cases). Declared split: server price field, ApiClient, screen+routing, tests in one commit because the screen cannot work without the price.
- **Evidence:** GdUnit4 176 cases, 0 failures; server 439 + 1 todo; validate_data/assets 0 errors. Implemented: yes. Tested: yes (fake transport; server path by the existing first-hour money-path test). Integrated into the running client: yes (boot routing), NOT run end to end from the Godot client against a live server. Device-verified: NO.
- **Limits / blockers:** (1) The starter kit (3 Essence Capsules + 1 Healing Potion) is DD-1, ON HOLD (D-DES-040): the server grants nothing, so a new player cannot capture until DES/director decide: R-ENG-018. (2) No role text, card names, element hints or Beast art on the pick screen (DES wireframe has them; the client has no data for them yet): R-ENG-018. (3) Purchases need the `payments_enabled` flag on in the database (owner-controlled) and, for the test-build payment, the sandbox server; with it off the player sees "Purchases are not available yet." and may continue without a Beast. (4) The "Simulate payment" button text is an ENG placeholder, not DES wording. (5) ₱ (U+20B1) is not in the bundled symbol font: may render as a box on Web; Android uses system fonts. Unverified. (6) After the starter, "Add to party" is not built (collection/party screens are step 3).
- **Next action:** step 2 (taming purchase for captured Beasts) needs the capture result screen and collection list first; I will raise R-ENG-018 answers before building them.
### H-ENG-0059 — 2026-12-22 — [posted by ENG at the director's request] Step B done: `vfx_demo` can no longer overwrite existing review evidence (D-ENG-050)
- `client/src/battle/vfx_demo.gd`: the event log (`HIRAYA_VFX_LOG`) and the screenshots (`HIRAYA_VFX_CAPTURE`) are written only to paths that do not exist yet; an existing target is refused with a `[review] refused to overwrite…` line. New logs start with a provenance line (replayed fixture, its SHA-256, the note that it is the frozen historical fixture and not necessarily the current engine/data, generation time). To regenerate review outputs, use a NEW directory.
- Test: `client/test/vfx_demo_guard_test.gd` (2 cases). Verified: GdUnit4 167 cases, 0 failures (165 + 2); frozen fixture hash unchanged. No existing test edited or repointed, no fixture regenerated, no Android capture-pack change. Not done: living fixture and staleness check (waiting for DES, R-ENG-017); review of positional assertions; capture pack decision.
### H-ENG-0058 — 2026-12-22 — [posted by ENG at the director's request] Director decisions on the fixtures; step A done (freeze documentation, hash guard, generator write protection) (D-ENG-049)
- **Decisions recorded (director):** (1) `vfx_sequence.json` preserved; freeze documentation, hash guard and generator write protection implemented NOW. (2) Historical review evidence and current gameplay regression fixtures are separate. (3) Historical tests are NOT repointed to a living fixture. (4) Existing positional assertions are NOT modified until their purpose and expected behaviour are reviewed. (5) Living fixture is prepared but NOT built until DES defines scenario coverage. (6) Android capture should preferably use living data for current gameplay/device validation, subject to DES confirmation; no capture-pack change yet. (7) `vfx_demo` may generate new review outputs but must never overwrite existing review evidence (distinct output directories, provenance recorded): step B, separate commit.
- **Correction to H-ENG-0057 / D-ENG-048 wording:** the frozen file is NOT the exact original VFX-approved recording. It was last written by `3e67a69`, after the reviews; the review videos and `event_log.md` files came from earlier versions (`2954053`, `4c7305f`, `677cd60`); it differs from `677cd60` by 50 values; which artefact came from which version is not established file by file. Stated in `client/test/fixtures/README.md`.
- **Step A (this commit, 3 files + docs):** `client/test/fixtures/README.md` (frozen status, SHA-256 `b38874f5…0979d`, provenance, relation to review evidence); `tools/fixtures/test/frozen_vfx_fixture.test.ts` (fails if the file changes; checked by deliberately appending a byte, then restoring it); `tools/vfx_fixture.ts` now REFUSES to write the frozen path and requires `--out <other file>` (no default output). Verified: `npm run check` 439 passed + 1 todo, validate_data/assets 0 errors; the frozen file's hash is unchanged. No fixture regenerated, no test repointed or edited, no Android capture-pack change.
- **Request R-ENG-017 to DES** (engineering.md §2): scenario coverage for the living fixture, confirmation that Android capture uses living data, and the `vfx_demo` output rule. ENG builds nothing further on the living fixture until DES answers.
### H-ENG-0057 — 2026-12-21 — [posted by ENG at the director's request] Director decision: `vfx_sequence.json` is FROZEN VFX review evidence; plan for a separate living fixture (D-ENG-048)
- **Decision (director):** keep `client/test/fixtures/vfx_sequence.json` exactly as it is (SHA-256 `b38874f582f86e449aef99f0901ca596fa327644949c68ac1d293ea88180979d`). No regeneration, overwrite, relocation or edit. D-ENG-034 / D-ENG-035 and the review packs rely on it. Nothing was changed by this entry.
- **Provenance (established from git):** last written by commit `3e67a69` (D-ENG-039, 2026-12-21) with `tools/vfx_fixture.ts`; engine `server/packages/core` unchanged since; `data/` as of that commit (latest data commit before it: `cea794f`). Earlier versions: `2954053` (3 battles), `4c7305f` (6, C1-C14), `677cd60` (7, D-ENG-036). The file itself carries no engine/data version or seed record: UNKNOWN beyond the commit. NOTE: the committed content differs from `677cd60` by 50 values (the D-ENG-039 formation-lock engine change); the review videos and `event_log.md` in `documentation/review/vfx_*` were made from the earlier versions, so they match the 4c7305f/677cd60 recordings, not byte-for-byte the current file. Since `3e67a69` the DES data changes `86733d3` (D-DES-039) and `01bbb3a` (D-DES-041, starter retune/Leaf Dart 14) make a regeneration differ in ~150 values (stats, costs, levels, step counts, one outcome).
- **Replayed by:** `client/test/battle_fx_test.gd` (8), `battle_fx_regression_test.gd` (14), `battle_corrections_test.gd` (35); also `client/src/battle/vfx_demo.gd` (review demo; can write `event_log.md` via `_log_path`) and `client/src/ui/device_layout.gd` (Android capture pack source). `tools/vfx_fixture.ts` would OVERWRITE the frozen file if run: guard needed.
- **Proposed plan (NOT implemented; for director review and DES consultation):** (1) `client/test/fixtures/README.md` records frozen status, SHA-256 and provenance (new file only); (2) a hash test fails if the frozen file changes; (3) `tools/vfx_fixture.ts` refuses to write the frozen path; (4) living fixture `client/test/fixtures/living/battle_scenarios.json` from current engine + `data/`, selected by scenario NAME, asserting structure not positions/counts; (5) staleness test (regenerate in memory, compare, like `cards_fx.test.ts`) also covering `battle_sequence.json`; (6) review of positional assertions before any test edit (existing tests index `battles[i].steps[j]`, counts such as 3 Sprigdeer sprites/2 capsules; battle 0 goes 5→3 steps, battle 6 4→2, battle 5 changes outcome); (7) historical tests keep replaying the frozen file as presentation evidence; current gameplay regression tests use only the living fixture. Separate commits, each ≤3 files.
- **Open for DES/director:** scenarios the living fixture must cover; whether the Android capture pack (`device_layout.gd`) should use frozen or living data; whether `vfx_demo` may ever write into review folders. Implementation needs director approval. No test, tool or fixture was changed.
### H-ENG-0056 — 2026-12-21 — [posted by ENG at the director's request] CI fix: regenerated client `card_fx.json` (commit 2b73c4e)
- `client/src/data/card_fx.json` was stale after DES's approved Sprigdeer retune (`card_leaf_dart` power 14 in `data/`, 9 in the client copy), failing `tools/export_client_data/test/cards_fx.test.ts`. Regenerated with `node tools/export_client_data/cards_fx.ts`: one line changed (9 → 14). The retune is kept; no gameplay or balance change.
- Also stale (NOT committed, unrelated to this fix): `client/test/fixtures/vfx_sequence.json` differs when regenerated with `node tools/vfx_fixture.ts` (recorded battles use the new data); `battle_sequence.json` is current. Decision on regenerating it is open.
### H-ENG-0055 — 2026-12-21 — [posted by ENG at the director's request] Request R-ENG-016 to DES: wording for the 25 unmapped reason codes
- R-ENG-014 stays complete. Open request: DES to give an exact message per code, or an explicitly approved shared message for named related groups, for: movement `blocked, occupied, out_of_bounds, not_adjacent, cooldown, locked, gated, done`; world `in_battle, too_far, no_tamer, no_beasts, npc_unavailable, poi_unavailable, unknown_npc, unknown_poi, unknown_region`; battle `battle_in_progress, battle_not_started, battle_over, not_your_turn, invalid_battle, not_supported`; client `unknown_position`; and the `beast_not_ready` line to use when no species name is known. Details in `handoff/engineering.md` §2 (R-ENG-016) and KI-ENG-046.
- Until DES answers: neutral fallback "That did not work. Try again." (ENG placeholder), technical codes only in logs, no raw code ever shown, nothing invented. ENG will implement DES's wording as a separate follow-up with exact-message tests. No code changed; formation spacing, row factors, Beast scale and R-ENG-015 untouched.
### H-ENG-0054 — 2026-12-21 — [posted by ENG at the director's request] R-ENG-014 applied: DES reason texts in the client (D-ENG-047, commit 941d8fd)
- DES's §5 wording is used verbatim for `formation_locked, beast_not_ready ({A}), duplicate_beast, unknown_beast, no_active_beast, reserve_too_large, party_too_large, invalid_formation, version_conflict, encounter_expired (wild: "The Beast has moved on."), not_found, network`. Server codes and behaviour untouched; codes are logged, never shown. No text invented.
- DES, still without wording (a neutral placeholder shows): movement reasons (`blocked, occupied, out_of_bounds, not_adjacent, cooldown, locked, gated, done`), world errors (`in_battle, too_far, no_tamer, no_beasts, npc_unavailable, poi_unavailable, unknown_*`), battle errors (`battle_*, not_your_turn, invalid_battle, not_supported`). List in KI-ENG-046. Verified: GdUnit4 165 cases pass (table test for every mapped code), server 438 pass. R-ENG-015 untouched.
### H-ENG-0053 — 2026-12-21 — [posted by ENG at the director's request] Android capture pack built (ENG-023, D-ENG-046) — NOT run on a device
- Debug APK `com.hirayawildlands.devicecapture` with a hub: battle/VFX capture, real BattleScreen layout + ruler (1.2/1.5 cm), real formation screens. SHA-256 and build commit in `documentation/review/android_capture_pack/BUILD_RECORD.md`; steps in `documentation/runbooks/android_capture_pack.md`. ART/DES: the ruler photo and the smallest Back/Mid/Front Beast height in mm are what you need from the phone; Beasts 03–08 show as placeholder boxes. No Android approval is claimed.
### H-ENG-0052 — 2026-12-21 — [posted by ENG at the director's request] Phone layout pass, emulated (D-ENG-045)
- Fixed the battle screen size-0 root, compacted the battle HUD, moved the inspection panel off the action band, fitted the confirmation/editor/world to a 20:9 canvas and the safe area. No scale/row-factor/spacing change; k = 1.0 now fits on the 1640×720 emulation (CALCULATED Back ≈ 1.22 cm, not measured, the 1.2 cm requirement is NOT claimed as passed). Screens in `documentation/review/phone_layout/` (before/after, both resolutions; purple boxes = Beasts without approved art).
- Open for you: R-ENG-015 (DES, ART): Mid sprite covers the Back HP bar and label (A3.3), needs a pitch/stagger decision. R-ENG-014 / KI-ENG-046 unchanged; no reason text was renamed. Verified: GdUnit4 159 cases (3 new layout tests), server tests, e2e wild/npc/poi at both sizes. NOT done: Redmi 14C measurement, Android capture pack (next).
### H-ENG-0051 — 2026-12-21 — [posted by ENG at the director's request] Web ▶ ▼ ▲ glyphs fixed (KI-ENG-039, D-ENG-044)
- Bundled `client/assets/fonts/ui_symbols.ttf` (DejaVu Sans subset, licence row in `_licenses.md`; ART: please keep the row when editing the file) as fallback of the default UI font via the `UiFonts` autoload. No text or art changed. `validate_assets` now accepts `fonts/*.ttf` with a licence row.
- Verified: Web export in Chromium before (boxes) and after (glyphs) in `documentation/review/web_glyphs/`; GdUnit4 156 cases pass; `validate:assets` 0 errors. NOT done: device check, final UI font choice (ART/DES).
### H-ENG-0050 — 2026-12-21 — [posted by ENG at the director's request] Minimal world scene hosting the formation and pre-battle flow (KI-ENG-040, D-ENG-043)
- Client: `world_scene.gd` (placeholder grid, steps, NPC/POI interact, Resume encounter) is now the post-login scene; `realtime_client.gd` sends/receives world and `encounter_start` messages; the approved formation rules, U2 disclosure, correction confirmation and the retry contract are unchanged. No messages renamed (R-ENG-014 / KI-ENG-046 remain with DES).
- Verified: GdUnit4 154 cases pass; server 438 tests pass incl. a real-gateway encounter-flow test; real-server Godot e2e for wild, NPC and POI passes; screenshots in `documentation/review/world_flow/`. NOT done: phone/Redmi 14C checks, final art, terrain, KI-ENG-039 (next).
### H-ENG-0049 — 2026-12-21 — [posted by ENG at the director's request] Client formation screen and pre-battle confirmation built (D-ENG-042)
- Implements `formation_setup.md` as approved: copy U3 (Your formation / Fight / Edit formation / Not now / "The Beast will still be here."), U2 preview (species, level, count; NPC identity and round-1 Beasts; unknown = silhouette with "?"; nothing else, and the server no longer sends hidden enemy data in setup), U6 adjusted-formation note with the changed position highlighted. Placeholder visuals only (no art assets changed). Reason-code names differ from U4's suggestions: see KI-ENG-046. Screenshots: `documentation/review/formation/` (container, not device).
### H-ENG-0048 — 2026-12-21 — [posted by ENG at the director's request] Idempotent battle resolution and settlement (D-ENG-041)
- Server only: a retried final command returns the original result and every battle settles (EXP, capture, NPC/POI state) exactly once via a keyed settlement record; harvest was already idempotent. No design or art values changed.
### H-ENG-0047 — 2026-12-21 — [posted by ENG at the director's request] U1 encounter persistence implemented on the server (D-ENG-040)
- Cancel of a wild habitat encounter now returns the same encounter (id, species, level, seed) to Pending; no reroll, counters untouched. Expiry (zone exit, 10 min, NPC/POI start) follows DES §9.5 as approved in D-DES-038; the four-step spacing applies after expiry. NPC/POI cancel leaves state unchanged. Client screens not built yet (KI-ENG-041). Tests: 10 new server tests, 428 pass. No art or design values changed.
### H-ENG-0046 — 2026-12-21 — [posted by ENG at the director's request] VS-1 formation: saved formation, setup/confirm/cancel, server-side lock (D-ENG-039)
- Task: director's approved VS-1 formation (D-DES-035) and Q-FM1-Q-FM5 requirements. Server: migration `0012_formations.sql` (saved formation, versioned) and `0013_battle_setup.sql` (battle status `setup`; only `setup` rows are deletable); `collection/src/formation.ts` (`FormationService`, `formationForBattle`, validation: tamed, owned, battle-ready, no duplicates, >= 1 active, reserve <= 3, party <= 6, only front/mid/back); API `GET/PUT /formation`; `BattleService.confirm/cancel` and `command` refused in setup; realtime messages `battle_confirm` (optional per-battle formation) and `battle_cancel`; `WorldService formationSetup` (on in the realtime service); engine: `reposition` always refused with `formation_locked` and no longer offered (`FORMATION_LOCKED_IN_COMBAT`); Switch unchanged (reserve enters the acting Beast's OWN position, other Beasts never move); faint vacates the position and the reserve refills THAT position at the next round start; fainted Beast stays at 0 HP. Client: the "Move..." action is no longer drawn.
- Lock: Save is refused with `formation_locked` while a battle is in setup or active; confirm validates, builds the battle and flips setup to active in ONE transaction (a repeated confirm changes nothing); cancel deletes a setup battle (no result, rewards, defeat flags or log) and is refused once started; combat never writes the saved formation; per-battle changes at confirm are not saved as the default. Setup battles idle > 10 min are deleted.
- Verified: Vitest 143 core + 9 formation DB tests (invalid post-lock changes via service, HTTP, realtime-level battle command and reposition; same-position Switch; faint and refill positions; cancel before confirm; atomic confirm and idempotent repeat; saved default untouched), full suite, typecheck; GdUnit4 121 cases incl. the dimmed party panel and faint fade-out (fixtures regenerated from the engine).
- NOT done: the client formation screen and the pre-battle confirmation view (no client UI exists for `status: setup`, `battle_confirm`, `battle_cancel` or `GET/PUT /formation`; the client has no world scene yet), Q-FM4 enemy-reveal rule (nothing extra is sent), DES wording for the confirmation text, 6/9-slot stages (position ids are data in `POSITIONS`; nothing else prepared), position bonuses (none). Decisions to confirm with DES: Save is locked during setup too; an NPC battle keeps every party Beast active (no reserve), so leaving one out at confirm is refused; cancel is allowed for wild and NPC setup battles (D-DES-035 Q-FM5 default was "no": the director's instruction overrides).
### H-ENG-0045 — 2026-12-21 — [posted by ENG at the director's request] Android debug APK export preset + Web preview build (D-ENG-038)
- Task: director: add the Android export preset; establish a browser preview. Files: `client/export_presets.cfg` (5 presets: Web Preview/VFX Demo/Device Capture, Android Debug, Android Device Capture), `tools/export_builds.sh`, `tools/web_preview/serve.ts`, `client/web/shell.html`, `client/src/net/web_config.gd` (+3 one-line call sites), `project.godot` (ETC2/ASTC import, two feature-tag main scenes), runbooks `export_builds.md`, `web_preview.md`, `android_device_capture.md`, pack `documentation/review/web_preview/`. No signing material in the repo; debug and release separated (no release preset).
- Verified: Android APK built headless and `apksigner verify` passes (arm64-v8a, INTERNET only, fixtures included), rebuilt from a clean editor-settings dir via the script; Web build runs in desktop Chromium: login, register (API 201), Tamer creation, all recorded battles at 1640x720 with density 1.625 (EMULATION), WS proxy reachable. Frame times on the container are software GL only.
- NOT done: install/run on the Redmi 14C (needs the phone), any device measurement, an authenticated realtime/battle session from the browser (the client has no world scene), staging URL, release signing, tofu glyphs `▶ ▼` on Web (ART/ENG font decision). Do not read the web runs as Redmi 14C validation.
### H-ENG-0044 — 2026-12-21 — [posted by ENG at the director's request] Redmi 14C (8 GB) confirmed as the primary physical reference; R-ART-016/017 and the scale audit marked
- Task: director confirmation. Marked R-ART-016 and R-ART-017 (art.md) and added section 8 to `art/readability/scale_audit_v6.md`: the 144.6 / 156 / 165 px/cm figures are assumptions, not Redmi 14C measurements; same device for readability and performance; VS-1 three-active-Beast is the primary benchmark, 3x3 a future stress test; no scale, spacing or proportion change.
- Paper estimate only (NOT measured): about 260 PPI, 102.5 device px/cm, canvas about 2460x1080, 153.7 canvas px/cm. R-ART-017 stays OPEN: ENG still has to measure rendered pixels, density, viewport and stretch on the phone; runbook `android_device_capture.md` and `tools/android_capture.sh` record them (the 8 GB RAM is the director's statement; the phone's MemTotal is recorded too).
- Current build facts for R-ART-017 (no phone needed): base 1920x1080, `canvas_items`, `expand`; Beast art is native x 0.8 / 0.64 / 0.52 (Front/Mid/Back) times one shrink factor `_art_k` (1.0 on desktop, smaller when a phone is short); columns 0.15/0.27/0.38 of stage width; layout table `layout` in `battle_screen.gd` (ground/col), ROW_SCALE constant. Not yet one data table for scale/spacing: not done.
- NOT done: any measurement on the phone, APK build (no SDK/phone in the container), R-ART-017 answer, any layout change.
### H-ENG-0043 — 2026-12-21 — [posted by ENG at the director's request] Redmi 14C confirmed as the Android test device; capture build and runbook prepared, device run NOT done
- Task: director confirmed Xiaomi Redmi 14C (6.88 in, 1640x720, 260 PPI, Helio G81-Ultra, Mali-G52 MC2). Runbook updated (record RAM/OS/display first, three-active-Beast VS-1 config, normal vs heavy VFX runs, 3x3 stays a future stress test); new `tools/android_capture.sh` (pre/run/post: device facts, memory/thermal/battery samples, screenrecord, logcat, crash buffer, gfxinfo).
- Verified: script syntax only; scene lays out at 1640x720 density 1.625 in an EMULATED run (labelled, not device evidence).
- NOT done: the APK. The ENG container has no Android SDK, adb, export templates or export presets (ENG-018) and no phone, so ENG cannot install or run anything on the Redmi 14C. No recordings, measurements or test results exist yet; none are claimed. Needs the Godot editor with Android export on the director's machine (runbook §1) or a machine ENG can reach. Android stays BLOCKED for DES until real captures exist.
### H-ENG-0042 — 2026-12-21 — [posted by ENG at the director's request] Android UI + remaining VFX corrections built; device run prepared, NOT run (D-ENG-036)
- Task: director instruction after DES re-review. Pack: `documentation/review/vfx_android/` (README first). `guarded` now true only for a damage-reducing status; icons 28 dp / text 14 and 12 sp / tap 48 dp via `UiScale`; back-row fallback (strip for acting/targeted Beast, chip otherwise) + inspection panel; Slow recorded in a real battle; status text plate for Poison contrast; colour-blind simulation (shape + label are the non-colour guarantee).
- Verified: 121 GdUnit4 cases, Vitest + typecheck + validate; EMULATED phone screenshots only (2400x1080, density 2.625).
- NOT done: any physical Android capture or performance number (no device; runbook `documentation/runbooks/android_device_capture.md`, needs R-ENG-009), live turn countdown (KI-ENG-032), ENG-019 (strip roll/chance/variance, tracked), DES re-review of this pack (R-ENG-011). Expansion still on hold.
### H-ENG-0041 — 2026-12-21 — [posted by ENG at the director's request] VFX corrections implemented (D-ENG-035)
- Task: DES corrections C1-C14 built in the Godot battle screen and pushed; no combat rule changed
- Affects: DES: please re-review `documentation/review/vfx_corrections/` and mark C1-C14 in `vfx_followthrough.md`. Confirm the new `damage` fields `guarded`/`defending` (Q-VFX-3), decide on badge size (KI-ENG-031) and a live turn-countdown event (KI-ENG-032); `roll`/`chance`/`variance` are never shown but still sent (KI-DES-030)
- Verified: GdUnit4 110 cases, Vitest 405; pack `documentation/review/vfx_corrections/` (recording from the real screen and engine, event log, screenshots)
- Not done: Android legibility (no device; strip is smaller than DES's proposed 7 mm / 12 sp, KI-ENG-031), device performance, other Beasts/effects (held)
- Next: DES re-review (R-ENG-010)
### H-DES-0109 — 2026-12-23 — HANDOFF: director decisions recorded; nav limit 58; cap review checklist (D-DES-103)
- **Files:** `documentation/design/world/town_adaptation_review_protocol.md` (update section), `documentation/design/world/v2_distances_and_play_tests.md` (APPROVED), `tools/des_check/content_gate.py` (124 checks). **Tested:** `des_check.sh` data stages pass on main ef8d38a plus change (content gate 124/124). **Untested:** ENG's NPC blocking and cap (not on main yet when written).
- **For ENG, exact package edit after NPC blocking lands** (`tools/validate_world/packages/hub_sample_v2.world_package.json`, navigation): `spawn_to_cave_gate_approach` steps_today 55 to 57, max_steps 56 to 58; `spawn_to_scout` to [28,52], steps_today 26 to 25, max_steps 30. DES will do this edit itself only after ENG's core change is on main, if ENG prefers.
- **DES review checklist for the cap (to run when it is on main):** settlement row `draw` only, no ledger rows; wild only (Warden, NPC, POI-guard never draw); guided first fight counts a draw as not won; POI not used up; capsules not refunded; EXP none; HP persists; `approved_values.json` refresh only for `combat/params.json` and only the added key `wild_round_cap: 40`.

### H-DES-0108 — 2026-12-23 — HANDOFF: NPC tile ruling, wild-cap answers, Godot evidence review of capsule and Warden failures (D-DES-100/101/102)
- **Files:** `documentation/design/world/v2_distances_and_play_tests.md` (ruling R-NPC), `documentation/design/combat/wild_round_cap_spec.md` §7a, `documentation/design/playtest/d1_godot_evidence_review.md`; tools `tools/des_check/{npc_tile_rule.test.ts,wild_cap_contract.test.ts,warden_policy_probe.ts}`; `des_check.sh --walk` includes the two tests. Base main edcc114.
- **Tested (2026-12-23):** full server suite on edcc114 plus these files: 597 passed, 1 failed, 1 skipped, 1 todo, 126 s; the one failure is the known KI-ENG-086 (`inside_hab_river_lake`, 38 vs 40), resolved by the ruling once ENG applies it; typecheck clean; NPC rule 8 of 8; Warden probe reproducible with the command in the review. Client suite 264/0 earlier today on the same base.
- **Untested:** Godot-level NPC refusal; the cap (not implemented); human, Android.
- **Needed from ENG:** (1) apply R-NPC in `distances()`, approach-tile targets, regenerate baselines (needs the director's choice on the 56 vs 58 limit); (2) implement the cap per spec §7a and T-CAP40; (3) per-command trace for the six Warden attempts and per-throw capture log (species, HP percent, chance, result), plus the 25 percent capture run. **From the director:** the nav limit choice; approval of the PROPOSALS in the review (none applied).

### H-DES-0107 — 2026-12-23 — HANDOFF: recovery integration handoff and Scout assessment (D-DES-099)
- **Files:** `documentation/design/ux/recovery_integration_handoff.md`, `documentation/design/world/scout_sightcone_assessment.md`; prototype now has Party, Potion, times, potion count and Candy (`client/src/recovery/recovery_summary_screen.gd`, `recovery_mock.gd`, `client/test/recovery_summary_test.gd`).
- **Tested:** GdUnit4 2026-12-23: recovery suite 8 of 8; full client suite 264 cases, 0 errors, 0 failures on main edcc114 plus this change. BFS and cone figures reproduced from data. **Untested:** integration, Godot view, human, Android.
- **Needed:** ENG: choose adoption option A or B. Director: approve banner text/placement, answer Scout 'optional' wording and rematch rule.

### H-DES-0106 — 2026-12-23 — HANDOFF: Scout sight-cone fixture (D-DES-098)
- **Files:** `tools/des_check/scout_sight.test.ts`; `des_check.sh --walk` and the D3 matrix row now include it. **Tested:** 16 of 16 pass (no database needed), typecheck clean. **Finding:** real Scout cone 10 of 17 tiles seen (cover hides 7); recorded as a design question, not changed. **Untested:** the Godot cone, human feel, patrolling NPCs (none in VS-1), the cone tile preview in the client (not built). **Needed:** none from ENG; if `inSight` changes, tell DES.

### H-DES-0105 — 2026-12-23 — HANDOFF: Tamer Center recovery summary prototype (D-DES-097)
- **Commit:** main, see `git log` for 'DES: Tamer Center recovery summary prototype' (base BASE). **Files:** `client/src/recovery/{recovery_summary,recovery_summary_screen,recovery_mock,recovery_demo}.gd` (+`.uid`), `client/scenes/recovery_demo.tscn`, `client/test/recovery_summary_test.gd`(+`.uid`), screenshots in `documentation/design/ux/recovery_prototype/`.
- **Run:** `godot --path client res://scenes/recovery_demo.tscn -- mixed|healthy|defeat|empty` (mock clock 1 s per s; Esc or Back closes).
- **Tested:** GdUnit4 2026-12-23 on base+change: 7 new cases pass, full client suite 261 cases 0 errors 0 failures. Screenshots rendered in xvfb at 1280x720 and 1640x720 with density 2.625 (EMULATION, layout only; first phone render showed a cramped list and wrapped HP text, fixed with the two-column layout before commit). Server suite not rerun (no server change).
- **Untested:** real server data, integration, physical Android, human, Potion and Party buttons (ENG's screen has them), defeat-return banner.
- **Needed from ENG (shared system):** decide whether to adopt the summary layout in `tamer_center_screen.gd` or call `RecoverySummary.build()`; the mock matches ApiClient so `source = Session.api` should work. DES does not edit `world_scene.gd` or `tamer_center_screen.gd`.

### H-DES-0104 — 2026-12-23 — HANDOFF: HintCard, first DES-built client feature (D-DES-096)
- **Implemented:** `client/src/ui/hint_card.gd`(+`.uid`), `client/test/hint_card_test.gd`(+`.uid`). Approved ui.hint.h10 only; shown once per key via a caller-owned `seen` dictionary.
- **Tested:** GdUnit4 on base 957952f + change, 2026-12-23: 4 new cases pass; full client suite 249 cases, 0 errors, 0 failures. Server suite not rerun this task (no server change).
- **Untested:** rendering in a real scene, mobile layout, human view, Android. Not wired.
- **Needed from ENG:** wire it where the Warden confirmation view opens (contract in file header: `HintCard.should_show` / `HintCard.make`), and decide where `seen` persists (session or server). DES will not edit `world_scene.gd`.

### H-DES-0103 — 2026-12-23 — HANDOFF: progression checks, encounter regression, D1–D10 matrix, Warden probe (D-DES-095)
- **Implemented (main, `tools/des_check/`):** `content_gate.py` (120 checks incl. progression config), `encounter_rates.test.ts`, `acceptance_matrix.py`, `warden_probe.ts`, `des_check.sh --walk` now runs walks and encounters and prints the D1–D10 matrix.
- **Tested:** `des_check.sh --walk`: validators, 331 + 70 world checks, 120 content checks, 24 server checks (20 walks, 4 encounter) all PASS; typecheck clean. Matrix prints Godot as 'not evidenced' for every row.
- **Untested:** Godot, human, Android; the Warden result is simulation, not the bot.
- **Needed:** ENG: command trace for starter 03 seed 4000 (team 03/08/01, attempt 08/03/01 lost in 13 commands) and the 25 % capture run; review that the new test files may stay in the full suite.

### H-DES-0102 — 2026-12-23 — Approved-values lock in the content gate (D-DES-094)
- **Implemented:** `tools/des_check/content_gate.py` (101 checks) and `tools/des_check/approved_values.json` (61 file hashes, baseline main 4599532). **Tested:** gate passes on main; tamper copy with Pollen Mend 20 % fails exactly that check. **Untested:** nothing about the running game. **Action for others:** ENG or ART changing any `data/` gameplay file will see `des_check.sh` fail until DES records the approved change and refreshes the snapshot; ask DES. Level: automated, data.

### H-DES-0101 — 2026-12-23 — HANDOFF: DES fixtures and world acceptance walks (D-DES-093)
- **Deliverable:** reusable gameplay fixtures and repeatable world checks. **From** DES **to** ENG (review) and ART (Town v2 layout checks). Commit: main (see log); branch copy not needed.
- **Implemented:** `tools/des_check/fixtures.ts`, `tools/des_check/world_walk.test.ts`, `des_check.sh --walk`; `documentation/design/world/tilemap/{gen_routes.py,region_ph_01_v2_routes.json}`, `documentation/design/world/v2_distances_and_play_tests.md`.
- **Tested:** 20 of 20 walk checks pass on layout v2 data (Postgres 16); `npm run typecheck` clean; `des_check.sh --walk` all PASS.
- **Untested:** the Godot scene, live Town v2 rendering, human play, Android. `world_walk.test.ts` matches the default vitest include, so it also runs in the full server suite (needs the database; about 4 s).
- **Needed from ENG:** review that the new test may stay in the full suite; tell DES if `WorldService.step` or the tamers/beasts columns change.

### H-DES-0100 — 2026-12-23 — HANDOFF to ENG: answers to the wild round-cap dependency request (D-DES-091)
- **Deliverable:** confirmations (a)(b)(c) for R-ENG-033. **From** DES **to** ENG. Path: `documentation/design/combat/wild_round_cap_spec.md` §7; strings `documentation/design/text/prototype_strings_v1.json` (`ui.result.draw`, `ui.hint.round30`). Branch `claude/stoic-bohr-s18sby`, cherry-picked to main.
- **Validation:** `validate:data` 0 errors; strings parameter check passes; no engine code touched.
- **Limits:** spec only; implementation, migration and tests (T-CAP40-1…9) are ENG's; PROPOSED texts.
- **ENG next:** implement the wild-only cap; DES reviews the evidence when it lands.
- Update D-DES-092: `tools/des_check/des_check.sh` and `content_gate.py` added (run `tools/des_check/des_check.sh --server --client`); all PASS on main; reusable by ENG and ART; no new handoff file.

### H-DES-0099 — 2026-12-23 — HANDOFF to ENG: acceptance materials ready; client suite independently reproduced (D-DES-089)
- **Deliverable:** DES acceptance materials for the Godot build. **From** DES **to** ENG (and director). **Branch** `claude/stoic-bohr-s18sby`; main copy cherry-picked.
- **Completed:** `design/playtest/vs1_loop_observation_sheet.md` Part A (nine steps, empty), Part B (human sheet), Part C (rules), **Part D (content and town checks D1–D10 in the actual build)**; `design/combat/wild_round_cap_spec.md` (draw behavior, wild only); `design/warden_fairness_dossier.md` §6; dashboard §15–16.
- **Validation performed:** `validate:data` 65/66 files 0 errors; DES world checks 331/331; server suite 519 passed on main 3f20d92; ENG D1 tests reproduced (14 pass); **client suite on main: 245 cases, 0 failures** (Godot 4.8 headless, DES run).
- **Limitations:** none of this is a Godot journey, human playtest or Android run; DES has not rerun the 18-run matrix; Warden investigation open until ENG's trace and 25 % capture run arrive.
- **ENG next:** deliver the Godot journey and ZIP with the trace and the capture run; note which Part D rows you expect to pass; implement the wild cap (R-ENG-033). DES reviews on delivery.
- NOT done: Part A and D are empty; D1 acceptance OPEN.
- Update D-DES-090: capability report `design/DES_CAPABILITY_DEPENDENCY_REPORT.md` added to this handoff; first DES Godot e2e run found stale fixtures (ENG to apply four-line change); no new handoff file.

### H-DES-0098 — 2026-12-23 — Completion update; demo kit handled by ENG; review of the 18-run D1 matrix (D-DES-088)
- Changed: starter_kit_spec §9 and the decision register (ENG's demo-only kit file), DES branch copy of `starter_kit.json` restored to v1, dashboard §15, D-DES-088
- Evidence: document level plus reading ENG's evidence (dce5ec6); DES simulation of the step-9 team (53 % / 100 % in two orders) disagrees with the bot (0/6): player policy
- NOT done: DES rerun of the 18-run matrix; Godot journey review; human playtest; Android; D1 acceptance OPEN
- Next: ENG delivers Godot journey and ZIP; ENG R-ENG-033 cap, R-ENG-035 trace and sensitivity run; DES reviews

### H-DES-0097 — 2026-12-23 — Director decisions F1–F4 recorded (D-DES-087)
- Changed: `data/economy/starter_kit.json` (v2, 5 capsules; DES branch only, held), `starter_kit_spec.md` §9, `combat/wild_round_cap_spec.md` (new), `combat_rules.md` CR-18 row, dossier and observation sheet negative cases, `ui.hint.h10` (APPROVED), decision register, dashboard §14, D-DES-087
- Evidence: document level; validate:data 0 errors on the branch; nothing implemented or run in the engine
- NOT done: ENG test updates (R-ENG-032), cap implementation (R-ENG-033), bot rotation and reruns (R-ENG-034), merge of the kit data to main, Godot, human, Android; D1 and Warden fairness OPEN
- Next: ENG implements; DES cherry-picks the kit data when ENG's tests pass

### H-DES-0096 — 2026-12-23 — Independent review of D1 server evidence (D-DES-086)
- Changed: `playtest/d1_server_evidence_review.md`; dossier and observation sheet negative case L5 to L4; dashboard §13; D-DES-086
- Evidence: DES reran ENG's three D1 test files on main 056537f (14 pass, JSON identical); reproduced F2 with tools/balance_sim (52 % at L5 default ordering); F3, F4 simulations on the real engine. Server level only
- NOT done: no D1 verdict; Godot, client suite, human, Android; no data or rule changed; director decisions pending (capsule source, round cap, Pollen Mend)
- Next: ENG reruns negative cases (L4, six L5 orderings), rotates six formations, adds seeds; director decides F1 and F4

### H-DES-0095 — 2026-12-23 — Content gate: defined / integrated / accepted (D-DES-085)
- Changed: dashboard §12, D-DES-085
- Evidence: document and data level; origin/main checked, no D1 evidence
- NOT done: D1 verdict, Godot verification, human playtest, Android
- Next: ENG D1 evidence, then the independent D1 acceptance verdict

### H-DES-0094 — 2026-12-23 — Directive acknowledged; VS-1 content gate counted against data (D-DES-084)
- Changed: dashboard §12, D-DES-084
- Evidence: data level only (file counts and region zones)
- NOT done: D1 review (awaiting ENG evidence), Godot verification, human playtest, Android
- Next: ENG D1 evidence, then the independent D1 acceptance review

### H-DES-0093 — 2026-12-23 — Proof-level table; D1 evidence request to ENG (D-DES-083)
- Changed: dashboard §11, D-DES-083, From-DES to ENG
- Evidence: document level only; origin/main checked: no demo-taming code or D1 report yet (ENG latest is animation, 5e903d4)
- NOT done: D1 review (no evidence), client suite and Godot journey independently verified, human playtest, Android
- Next: ENG supplies D1 evidence; DES writes the D1 acceptance review

### H-DES-0092 — 2026-12-23 — handoff/des cleanup on main; independent suite rerun (D-DES-082)
- Changed: main 3f20d92 (3 draft files removed, one dedicated commit); dashboard §10; D-DES-082
- Evidence: server suite on main 50 files / 519 passed / 1 todo / 0 failed; validate:data 0 errors; DES checks 331 and 70 pass; main has 0 files under handoff/des
- NOT done: client suite (no Godot here); D1 evidence and verdict (no demo taming code on main); human playtest, Android, pacing
- Next: ENG delivers the taming switch and D1 report; DES fills `playtest/vs1_loop_observation_sheet.md` Part A. Caution: merging main into this branch would delete its draft copies; restore them if that happens

### H-DES-0091 — 2026-12-23 — VS-1 loop directive: row 41 ruling, D1 review table, human observation sheet (D-DES-081)
- Changed: `playtest/vs1_loop_observation_sheet.md`; D-DES-081; From-DES to ENG and ART; dashboard note
- Evidence: document level only. Merged origin/main (layout v2 live per ENG 31c013e); routes in `region_ph_01_v2_routes.json` checked: Prospector, Warden and gate routes cross row 41
- NOT done: DES has not re-run ENG's suite; D1 results not yet delivered so no acceptance verdict; no Godot walk reviewed by DES; no human playtest
- Next: ENG D1 report, then DES fills Part A

### H-DES-0090 — 2026-12-23 — R-ENG-023 approved (Option B); Warden acceptance spec made authoritative (D-DES-080)
- Changed: decision register, dashboard §4/§8, dossier §6/§8, D-DES-080, From-DES line to ENG
- NOT done: ENG build of the switch, D1 full-loop proof, R-ENG-031; Warden fairness OPEN; no human playtest
- Next: ENG reports; DES cherry-picks 09f6844 once the suite is green and reviews D1 results against §6

### H-DES-0089 — 2026-12-23 — Warden dossier, wording, distances walked through the world service (D-DES-079)
- Changed: new `design/warden_fairness_dossier.md`, `design/world/v2_distances_and_play_tests.md`, `world/tilemap/gen_routes.py`, `route_walk_check.test.ts.txt`, regenerated `region_ph_01_v2_routes.json`; `text/prototype_strings_v1.json` (+90 strings, signposts filled); tamer_center_demo_spec §8; dashboard; D-DES-079
- Evidence: simulation (real engine) Warden table reproduced; server-play walks 13/13 pass (scratch, DB-backed): forest 32 steps, river 30, Scout challenge fires, gate `gated`, no encounter in town; validate:data unchanged
- NOT done: Warden fight not demonstrated in the build (needs taming path, party screen, ENG D1); no Godot/browser walk; no human playtest; strings unapproved; v2 data still held from main (R-ENG-031)
- Next: ENG D1 using dossier §6, ENG test update, then DES cherry-picks 09f6844

### H-DES-0088 — 2026-12-23 — Layout v2 data applied on branch, held from main; Tamer Center demo spec; dashboard (D-DES-078)
- Changed: on branch only (09f6844): `data/regions/region_ph_01.json`, `data/npcs/npc_ph_01.json` (facing down), `npc_ph_02.json` (68,55), `design/world/tilemap/region_ph_01_tilemap_v2.txt`, `region_ph_01_v2_routes.json`, art_systems composition/registry; on main: `design/ux/tamer_center_demo_spec.md`, `design/PROJECT_DASHBOARD.md`, decision register section D, vs1_region note, D-DES-078
- Evidence: validate:data 0 errors; DES checks 331/331; checkStep 26 548 pairs 0 mismatches; habitat membership; full suite on v2 data **44 FAIL** (old-layout tests), main unaffected
- NOT done: merge of data to main (blocked on ENG test update R-ENG-031); no Godot or human test of v2; wording for objective line and post-battle panel; Warden fairness answer
- Next: ENG updates tests with the routes file, then DES cherry-picks 09f6844

### H-DES-0087 — 2026-12-23 — World Art Design Systems (D-DES-077)
- Changed: new `design/world/art_systems/` (spec, composition schema and 2 instances, modules/placement rules, registry + builder, brief generator + 5 briefs, `des_world_check.py`, `check_all.sh`, biome library); D-DES-077; From-DES lines
- Evidence: `check_all.sh` 85/85 (approved layout incl. region data and exact cover) and 324/324 (town v2 with draft cover); validator fails on ART v2.0 map (342 unreachable tiles, 53-step gate); `validate:data` unchanged
- NOT done: nothing applied to data; no ENG schema/CI hook; no second region; no check of painted assets, Godot sorting or performance; M1-M7 still awaiting approval
- Next: ART uses the briefs and registry; ENG decides whether to adopt the schema

### H-DES-0086 — 2026-12-22 — Playable-demo minimum changes for the town (D-DES-076)
- Changed: new `design/world/town_v2/DEMO_MINIMUM_CHANGES.md`; D-DES-076
- Evidence: derived from the verified package (BFS reachability, `checkStep` 26 548 pairs); content gate untouched
- NOT done: nothing applied; director decisions DQ-1…4, S1 open; no integrated build or playtest

### H-DES-0085 — 2026-12-22 — Town Package v2 adaptation package (D-DES-075)
- Changed: new `design/world/town_v2/` (package, `verify_town_v2.py`, `verify_town_v2_checkstep.ts`, revised and option maps, draft covers, verify outputs); D-DES-075; From-DES lines in art.md and engineering.md
- Evidence: verifier on ART map 6 FAIL (west forest cut off, NPC tiles blocking cafe door, bridge deck, dock end, Scout facing, gate limit); on DES revised map only the PROPOSED gate limit (55 > 40) and the Scout sight item remain; `checkStep` on 26 548 tile pairs for both variants, 0 mismatches
- NOT done: nothing applied (no `data/`, map, rule or scope change); director decisions DQ-1…4, S1 open; no live/Godot/encounter simulation on the new zones; ART painted assets not assessed
- Next: director decisions, then DES data edit task and ENG re-verification

### H-DES-0084 — 2026-12-22 — Collision cover applied on the DES branch, held from main (D-DES-074)
- Changed: `data/regions/region_ph_01.json` on branch only (commit 1971041); D-DES-074; dependency DEP-25; R-ENG-030 From-DES line
- Evidence: `validate:data` 65 files 0 errors; rules-level 1 866 step checks 0 failures; DB-backed WorldService scratch test 8/8; full server suite 481 pass before, **455 pass / 26 FAIL after** (all `blocked`, tests walk y=30 across tree clusters)
- NOT done: not on main; failing tests not accepted; ENG test-lane fix pending; live gateway-level (websocket) step test of water/footprint not run separately; town collision cover untouched

### H-DES-0083 — 2026-12-22 — Town adaptation review prepared (D-DES-073)
- Changed: new `design/world/town_adaptation_review_protocol.md`, `design/world/tilemap/verify_layout.py`, `design/world/tilemap/collision_cover_draft_v1.json` (unapplied); D-DES-073; dependency register DEP-25
- Evidence: `verify_layout.py` on the current approved tile map, 22 checks pass; `validate:data` unchanged
- NOT done: no ART masterplan received; no revised map; collision cover not applied to `data/` (awaits director); no ENG code or schema touched

### H-DES-0082 — 2026-12-22 — Town envelope decisions recorded (D-DES-072)
- Changed: `design/art_first_town_assessment.md` §8; D-DES-072; dependency register DEP-22/23; From-DES line in art.md
- Evidence: docs only; no data, map or collision change
- NOT done: waiting for ART's complete masterplan and footprint sheets; revised map, collision, navigation verification and requirement deltas follow the review; director approval of the revised design still required

### H-DES-0081 — 2026-12-22 — ART-first town environment assessment (D-DES-071)
- Changed: new `design/art_first_town_assessment.md`; D-DES-071; From-DES lines in art.md and engineering.md; dependency register DEP-22…24
- Evidence: docs only, from the existing tile map, region data and ART hub analysis (read, not changed)
- NOT done: no map, data or scope change; director questions Q1–Q6 open; ART proposal not yet received

### H-DES-0080 — 2026-12-22 — KI-DES-051 approved: DD-2a…e recorded (D-DES-070)
- Changed: decisions.md D-DES-070 (verbatim wording, history link); `ki_des_051_decision_pack.md` (decision section, status); `playtest/vs1_playtest_plan.md` §8b (validation targets); status lines in `starter_parity.md`, `vs1_first_session.md` (H10), `habitat_encounter_spec.md`, `dependency_register.md`, `vs1_requirements_matrix.md`; KI-DES-051 resolved
- Evidence: data values confirmed unchanged (`beast_ph_01` 44/10/9/10, `card_leaf_dart` 2/14); hint text already reads level 7; `validate:data`, `check_handoff`
- NOT done: balance is simulation-only; first external playtest must validate; HE-1 bridge verification (ENG) pending; no code, schema or client touched

### H-DES-0079 — 2026-12-22 — E-1/E-2 recorded; KI-DES-051 decision pack (D-DES-068)
- Changed: `data/regions/region_ph_01.json` (E-1: river zone minus bridge, DES-owned data under D-DES-069), `design/habitat_encounter_spec.md` (E-1, E-2 approved, verification), new `design/ki_des_051_decision_pack.md`; D-DES-068/069; R-ENG-029 verification request in engineering.md; KI-DES-051 note
- Evidence: `validate:data` 65 files 0 errors; `habitatAt` check (987 river tiles, 0 bridge tiles in a habitat); core tests 26 pass; pack numbers from earlier DES simulations, no human playtest
- NOT done: DD-2a…e await the director (not changed); DB-backed suite and live bridge step not run (HE-1 bridge part pending, ENG verifies); no ENG code or schema touched

### H-DES-0078 — 2026-12-22 — Habitat encounter follow-up: E-1…E-4, KI-DES-051 (D-DES-067)
- Changed: `design/habitat_encounter_spec.md` (§8 labels, new §11–12), `design/ux/formation_setup.md` (two wording corrections plus note); D-DES-067; R-ENG-028 request and From-DES line in engineering.md; KI-DES-051 update
- Evidence: docs only; DES seeded pity simulation (inline, results in §11); `validate:data`, `check_handoff`
- NOT done: E-1, E-2 and DD-2a–e await the director; ENG comment correction pending; no code or data change

### H-DES-0077 — 2026-12-22 — Habitat encounter behaviour specification (D-DES-066)
- Changed: new `design/habitat_encounter_spec.md`; D-DES-066; From-DES line in engineering.md
- Evidence: docs only; code read (`encounter/rules.ts`, `world/service.ts`), not re-run; `validate:data`, `check_handoff`
- NOT done: gaps E-1…E-5 undecided; no tests run by DES; no change to data or code

### H-DES-0076 — 2026-12-22 — Browser deployment brief under design freeze (D-DES-065)
- Changed: new `design/browser_deployment_brief.md`; D-DES-065; From-DES line in engineering.md
- Evidence: docs only; `validate:data`, `check_handoff`
- NOT done: all frozen items untouched and unresolved; no browser run by DES

### H-DES-0075 — 2026-12-22 — Browser-first VS-1 specifications and rulings (D-DES-064)
- Changed: new `design/browser_ux_requirements.md`, `design/browser_first_rulings.md`; updated `vs1_requirements_matrix.md` (platform order, BRW rows), `vs1_content_acceptance.md` (X-0, H-1, G-1), `dependency_register.md` (DEP-19…21); From-DES lines in engineering.md and art.md; KI-DES-051 updated
- Evidence: `validate:data`, `check_handoff`; no data, client, server or art file changed
- NOT done: nothing integrated or run in a browser; sandbox route, kit file and texts await the director; DD-2 yes/no pending; ENG confirmation of PS-3 pending

### H-DES-0074 — 2026-12-22 — VS-1 audit, matrix, dependency register, tile layout, acceptance report (D-DES-063)
- Changed: new `design/vs1_requirements_matrix.md`, `design/dependency_register.md`, `design/vs1_final_acceptance_report.md`, `design/world/tilemap/` (README, tile map txt/json, generator); D-DES-063; From-DES lines in engineering.md and art.md
- Evidence: `validate:data`, `check_handoff`; tile-map verifier; ENG onboarding file diff against spec (identical)
- NOT done: VS-1 is not complete; no integrated build, no device run, no human playtest; director decisions in report §5 pending; battlefield study paused

### H-DES-0073 — 2026-12-22 — Consolidated rulings on ART and ENG requests (D-DES-062)
- Changed: new `documentation/design/decision_report_2026_12_22.md`; D-DES-062; KI-DES-043/044 updates, KI-DES-051; From-DES lines in art.md and engineering.md
- Evidence: documents, data and server code read; no data changed; validators run before commit
- NOT done: nothing approved; D-1 (DD-2 record), PS-3, N-A/N-B, starter_kit.json go-ahead pending; no client run

### H-DES-0072 — 2026-12-22 — D-6 architecture accepted, wording not approved (D-DES-061)
- Changed: status note and change-log line in `design/text/README.md`; D-DES-061; From-DES line in engineering.md. No text, key or derived reference changed
- NOT done: final wording review (waits for OPEN-5, OPEN-6 and visible strings in the connected client); ENG loader and validation

### H-DES-0071 — 2026-12-22 — D-6 string-key list delivered (D-DES-060)
- Changed: new `documentation/design/text/prototype_strings_v1.json` and `README.md`; D-DES-060; From-DES line in engineering.md
- Evidence: scripted check of the JSON (unique keys, key pattern, parameter sets equal, alias targets exist): 67 strings, 56 PROPOSED, 11 DERIVED
- NOT done: no ENG loader or test (ENG-owned); OPEN-5…OPEN-7; no Filipino; no BC reward text

### H-DES-0070 — 2026-12-22 — R-ENG-015 composition study kept paused (D-DES-059)
- Changed: D-DES-059 only; nothing deleted; study files stay on the branch
- NOT done (by direction): v3 comparison, before/after images for new compositions; revisit after prototype integration or on an ENG-named blocker

### H-DES-0069 — 2026-12-22 — Director approved NPC briefs and region art for concept design (D-DES-058)
- Changed: status lines of both world briefs, D-DES-058, KI-DES-050 update, From-DES lines (art.md, engineering.md)
- NOT done: no credits, no production; OPEN-2, OPEN-3, OPEN-4 open; ART asset list, concepts, production sequence and credit estimate pending; DES to review ART's concepts against the briefs when submitted

### H-DES-0068 — 2026-12-22 — X-1…X-4 recorded; NPC visual briefs; region-art answers (D-DES-056, D-DES-057)
- Changed: new `world/npc_tamer_visual_briefs.md`, `world/region_art_answers_r_art_035.md`; `prototype_requirements.md` (A2); decisions D-DES-056/057; KI-DES-050; From-DES lines in art.md and engineering.md
- Evidence: documents only; `validate:data` and `check_handoff` run before commit; no data, client, server or ART file changed; layout and rules unchanged
- NOT done: ART concept sketches and director approval of the briefs; OPEN-1…OPEN-4; no payments enabled; no production

### H-DES-0067 — 2026-12-22 — Free non-harvestable starter, no loaners (D-DES-055)
- Changed: `prototype_requirements.md` (new section A, patched §1, §5, §8), D-DES-055, From-DES lines (engineering.md, art.md)
- Flagged: CA ₱300 conflict (X-1), lost commission (X-2), taming needs sandbox payments (X-3), PS-5 gate
- NOT done: no data, validator, client or server change; `starter_kit_spec.md`, `ux/tamer_creation.md`, `vs1_first_session.md` still carry the ₱300 wording until ENG confirms (pointer added in the requirements file)

### H-DES-0066 — 2026-12-22 — PS-1 answered: three starters (D-DES-054)
- Changed: `prototype_requirements.md` (F1, §1.2, §5 D-1, §8), D-DES-054, From-DES lines in engineering.md and art.md
- NOT done: PS-2, PS-3, PS-4 open; NPC visual briefs for ART (R-ART-034 item 2) not written

### H-DES-0065 — 2026-12-22 — Playable-prototype requirements (D-DES-053)
- Task: authoritative requirements for starter selection, first area, habitat encounters, NPC Tamer battles
- Changed: new `documentation/design/prototype_requirements.md`; D-DES-053; "From DES" line in `handoff/engineering.md`
- Evidence: read GDD, roster, region doc, data files, status; no data or code changed; validators run before commit
- NOT done: PS-1…PS-4 unanswered; no ENG reply; battlefield v3 composition study paused (script `battlefield_pitch/composition_v3.py` uncommitted, results incomplete)
### H-DES-0064 — 2026-12-22 — R-ENG-015: director did not approve L-1/L-3(a); revised overlap-free proposal v2 (D-DES-052)
- Task: revise with six acceptance requirements; coordinate with ENG and ART; revised before/after models at both resolutions with worst-case Beasts
- Changed: new `documentation/design/battlefield_pitch_proposal_v2.md`; `battlefield_pitch/` (pitch_v2.py, verify_render_v2.py, results v2/v2b, mockups_v2, mockups_v2b, .gitignore); v1 proposal marked superseded; `vs1_content_acceptance.md` row L-1, `decision_register.md`; decisions D-DES-052; two "From DES" lines (engineering.md, art.md) under D-DES-007
- Evidence (independent mask test, all 512 combinations): 1920×1080 512/512 clean with stage scale k 0.70–1.0; phone 505/512 (rows .64/.58/.52; 7 duplicate-heavy parties unfit) or 512/512 (rows .56/.54/.52); the current rows give only 412/512 (phone) and 150/512 (desktop) at k=1. Costs: Front Beasts shown smaller (phone 20–30 %, desktop up to 30 %)
- NOT done: any client change, real screenshots, device runs, ENG feasibility reply, ART visual review, decisions M-1…M-5; R-ENG-015 open
### H-DES-0063 — 2026-12-22 — R-ENG-015 Option 1 recorded; DES layout proposal with model evidence (D-DES-051)
- Task: director "proceed with Option 1, subject to DES confirming the layout"; DES provides spacing, clearance rules, class confirmation, evidence, test matrix
- Changed: new `documentation/design/battlefield_pitch_proposal.md`; `documentation/design/battlefield_pitch/` (pitch_model.py, pitch_requirements.py, render_mockups.py, pitch_results_v1.txt, mockups/ six JPEGs); `vs1_content_acceptance.md` (row L-1), `decision_register.md`, `battlefield_scale.md` (S2 pointer); decisions D-DES-051; one "From DES" line in `handoff/engineering.md` (D-DES-007)
- Evidence (model, not client): 1640×720 fixed pitch 222/671/1059 px clears all 512 combinations (tail cut up to 93 px); 1920×1080 clears 424/512 per party, so pitch alone cannot meet A3.3 there. Reproduce with the three scripts
- NOT done: any client change or real screenshot (ENG), Windows or Android run, director review of L-1…L-4; R-ENG-015 stays open; no asset shrunk, no rule changed
### H-DES-0062 — 2026-12-22 — External design reference material added (reference only)
- Task: director "only take what you can use for DES" from four public game-design skill repositories
- Changed: new `documentation/design/reference/external_skills/` (README, setcodes `game-designer` SKILL + 2 references, bindaksu `combat-designer` SKILL + genre-variants, MIT licences kept). Not installed as skills; no rule, value or decision changed
- Not taken: the other two repositories (Game Forge conflicts with GDD v2 working agreement; awesome-gamedev is engine/ENG material, `card-game` skill may help ENG), and all monetization/LiveOps/real-time/engine content
- Not done: line-by-line audit of the copied files
### H-DES-0061 — 2026-12-22 — B-3 protocol Option (a) recorded; DES mapping rule fixed; ART informed (D-DES-050)
- Task: record the director's decision; define how DES maps free-text descriptions before any session; tell ART what to change in its pack
- Changed: `documentation/design/b3_review_checklist.md` (protocol clarification and blind mapping rule), `vs1_content_acceptance.md` (change log); `documentation/handoff/art.md` (one "From DES" entry relaying the decision under D-DES-007; no other ART file); decisions D-DES-050; branch-only drafts
- Verified: `check_handoff` run before push. NOT done: ART's six-Beast familiarisation sheet and free-text answer sheet (ART's change), reader names and schedule (director), the test, DES review; B-3 OPEN
### H-DES-0060 — 2026-12-22 — ART's B-3 blockers relayed to the director (no DES decision taken)
- Read on `main`: H-ART-0091/0093 (proof delivered: pair evidence sheet, all-pairs data, reader-test pack, 0 credits; test NOT conducted). ART reports **BLOCKER 1:** ART is an AI session and cannot recruit or sit with people; three independent testers and an observer must be supplied by the director's side (2-working-day window starts when testers are named). **BLOCKER 2:** the director's "do not identify the two Beasts before testing" conflicts with "name the species" (readers must learn names); ART options: (a) familiarise with the six other Beasts only and map free-text descriptions to species, or (b) keep the full familiarisation sheet and record it as a deviation. ART will not run the test until decided
- DES: the approved criteria are unchanged and DES takes no protocol decision on its own; recommendation to the director is in the session report. B-3 stays OPEN; DES has not yet reviewed ART's proof evidence (review follows the director's decision on the protocol)
### H-DES-0059 — 2026-12-22 — ART notified of the B-3 protocol and deadlines (director-approved)
- Task: director "notify ART immediately": proof 3 working days, reader test 2 working days after, schedule confirmation, full evidence package, DES review, B-3 OPEN until director approves closure
- Changed: `documentation/handoff/art.md` (one "From DES" entry, under D-DES-007 and the director's instruction; no other ART-owned file); this entry
- Verified: entry text matches `b3_review_checklist.md` and D-DES-048/049; `check_handoff` run before push. NOT done: ART's acknowledgment or schedule (not yet received); criteria, credits, assets, redesign, VFX, migration all unchanged
- Dependency: ART's schedule confirmation and evidence; director review
### H-DES-0058 — 2026-12-22 — B-3 reader-test ownership (ART) and DES review checklist (D-DES-049)
- Task: record the director's assignment; define DES's review so the criteria stay fixed
- Changed: new `documentation/design/b3_review_checklist.md`; `vs1_content_acceptance.md` (B-3 owner/status, change log); `art_requests_r_art_027_029_des_1_6.md` (pointer); decisions D-DES-049; branch-only drafts `handoff/des/des_to_art.md`
- Verified: `validate:data` and `check_handoff` run before push. NOT done: ART's proof, the reader test and any DES review (nothing submitted yet); B-3 stays OPEN
- Dependencies: ART (3 working days for the proof, then 2 for the test; ART confirms calendar dates), three independent readers, director review
### H-DES-0057 — 2026-12-22 — Director approval of R-ART-027 and DES-1…DES-6 recorded as proof requirements (D-DES-048)
- Task: record the approvals; separate approved proof requirements from completed acceptance gates; keep B-3 OPEN; no ART/ENG file edits
- Changed: decisions D-DES-048; `vs1_content_acceptance.md` (B-3 status text, new row K-6, change-log row); `art_requests_r_art_027_029_des_1_6.md` (status wording); `decision_register.md`
- Verified: `validate:data` 63 files, 0 errors, 5 intended warnings; `check_handoff` ok; no ART-owned, ENG or data file touched. NOT done: ART's proof, the three-tester reader test, any device check, ENG-1…5
- Dependencies: ART (proof), ENG (ENG-1…5, Redmi 14C measurements), three testers for the reader test, director review of the test result
### H-DES-0056 — 2026-12-22 — Answers to R-ART-027, R-ART-028, R-ART-029 and DES-1…DES-6 (D-DES-047)
- Task: director follow-up: explicit responses with decision, evidence, affected files, uncertainty
- Changed: new `documentation/design/art_requests_r_art_027_029_des_1_6.md`; `beast_briefs/beast_ph_06.md` (D-ART-043 wording, colour rule, D-ART-045 reference note); `vs1_content_acceptance.md` B-3; decisions D-DES-047
- Verified: texts read against ART's rows and evidence files (`beast_readability_check_v1.md`, `scalewall_v2_reference.md`, `card_dock_layout_proposal.md`); `validate:data` unchanged. NOT verified: any device size, human reader test, interaction on a device
- Not done / blockers: R-ART-027 and DES-1…6 rulings need the director's confirmation before ART builds a proof; ENG-1…5 and Redmi 14C measurements (ENG); KI-ART-012 silhouette option (director)
### H-DES-0055 — 2026-12-22 — Correction: D-DES-041 stays approved; N1 pending only as a fixture scenario (D-DES-046)
- Task: director clarification. H-DES-0054 (below) records my earlier reading ("treat the guided fight as not an ENG requirement"); that reading was wrong and is superseded by D-DES-046. Historical entry left unedited
- Changed: `guided_fight_build_requirements.md`, `vfx_fixture_scenarios.md`, `director_review_pack_dr3_dr6.md`, `vs1_content_acceptance.md` (R-2), `decision_register.md`, handoff drafts (`des_to_eng.md`, `status.md`, branch only); decisions D-DES-046
- Verified: texts re-read; no data, schema or rule changed. NOT done: N1 fixture review (independent director review pending)
### H-DES-0054 — 2026-12-22 — Decisions D-DES-045 recorded; approved DR-5 and DR-6 changes applied
- Task: director decisions on DR-3…DR-6; apply only approved DES-owned changes; keep held items pending
- Changed: GDD §14.3 and change-log row v2.1.9; `world/vs1_art_counts.md` (lines 15, 35); `vs1_roster.md` (note, header, 8 rows: "Preferred row" column removed); `beast_briefs/beast_ph_01…08.md` (role line, heading, new personality line, "Must not resemble" sentence); status lines in `reason_codes_r_eng_016.md`, `vfx_fixture_scenarios.md`, `art_answers_r_art_005_008_009.md`, `vs1_content_acceptance.md` (R-1, R-2), `decision_register.md`, `director_review_pack_dr3_dr6.md`; decisions D-DES-045
- Verified: `validate:data` 63 files, 0 errors, 5 intended warnings; `data/` and the schema unchanged; before-texts matched the live files before replacement. NOT done by this task: Appendix B `battler` field (outside approval), `not_adjacent` wording (held), N1 (held), any Beast redesign or VFX expansion, handoff migration
- Open question for the director: the director said the guided first-fight flow needs a separate decision; D-DES-041 recorded it as approved for the VS-1 playtest build. DES treats the guided fight as NOT an ENG implementation requirement until the director confirms; `guided_fight_build_requirements.md` stays as a proposal until then
### H-DES-0053 — 2026-12-22 — Review pack DR-3…DR-6 expanded for full review (nothing applied)
- Task: director asked for the complete pack contents before deciding each item
- Changed: documentation/design/director_review_pack_dr3_dr6.md (adds meanings and where shown for the 25 codes, setup/rule/validation for N1–N9, element/size/role and distinctions for the personalities, exact roster and brief before/after, owner split)
- Verified: a script compared the pack with its sources: 25 reason-code messages, 9 scenarios, 8 personalities, 8 brief role lines, and the GDD, `vs1_art_counts.md` before-texts all match the files word for word; DES edits to apply: none yet
- Defect found and fixed in the same task: my first expanded version overwrote DR-3 row 4 (`not_adjacent`) with an unrelated DR-6 line (a text-replace matched the wrong row). Re-verified by script: all 25 codes with their message, meaning and location equal `reason_codes_r_eng_016.md`; N1–N9 equal `vfx_fixture_scenarios.md`; N3 no longer names an undefined text group
- Not done: no DR-3…DR-6 change applied or marked approved; migration unmerged; DD-1, DD-3…6, DR-8 on hold
### H-DES-0052 — 2026-12-22 — Director decisions D-DES-044 recorded; review pack DR-3…DR-6; starter-grant contract sent to ENG
- Task: director "initial approval round": DR-1 approved, DR-7 Option A, starter grant approved (scope only), DR-8 HOLD, DD-1/DD-3…6 hold, DR-10 not merged, DR-3…DR-6 pending (submit exact text); update the register; send the contract to ENG for acknowledgment
- Changed: documentation/design/director_review_pack_dr3_dr6.md (new), decision_register.md (section 0 added, rows marked), starter_kit_spec.md (approval status, contract C1–C9), blocked_name_list_source.md, tamer_gate_recommendation.md, vs1_content_acceptance.md, bc_economy_vs1.md (status lines only); decisions D-DES-044; "From DES" request line in engineering.md (director-instructed)
- Verified: texts in the review pack are generated from the source tables (25 codes, 9 scenarios, 8 personalities, 8 brief role lines); `validate:data` and `check_handoff` run before push. NOT verified: ENG's reading of C1–C9 (acknowledgment awaited)
- Not done: no implementation data for pending items; no brief, GDD or schema edit; handoff migration not merged; ENG acknowledgment and region-axis confirmation outstanding
### H-DES-0051 — 2026-12-22 — Final Tamer-gate recommendation, starter-kit specification, blocked-name source, guided-fight build requirements, decision register
- Task: director "next design actions" items 2–5; shared baseline instruction. All PROPOSED; no data, rule or progression value changed; nothing asked of ENG/ART as approved
- Changed: documentation/design/tamer_gate_recommendation.md, starter_kit_spec.md, blocked_name_list_source.md, guided_fight_build_requirements.md, decision_register.md (new)
- Verified: baseline `origin/main` 7535973 has green server, client and handoff checks; win rates quoted from the existing engine runs (`tamer_gate_comparison.md`); item and inventory facts read from `server/db/migrations` and `payments/src/service.ts`. NOT verified: any server behaviour of the proposed grant, human play
- Not done: ENG confirmation of the region axis (no reply on record); blocked-name source (director); DD-1; R-ENG-015 device values; handoff migration stays unmerged (drafts on this branch only)
### H-DES-0050 — 2026-12-22 — Calibration round 2 follow-through: R-ENG-016/017, R-ART-005/008/009, Tamer Center, region axis, KI-DES-044 reassessment, acceptance stages (D-DES-043)
- Task: director post-calibration actions 1–7 (all PROPOSED; no data or rule change except the display name)
- Changed: documentation/design/calibration_round2_des.md, reason_codes_r_eng_016.md, vfx_fixture_scenarios.md, art_answers_r_art_005_008_009.md, tamer_gate_reassessment.md (new); vs1_content_acceptance.md (Stage reached column, readiness legend, rows G-1…G-3, T-3, T-4, S-4, R-1, R-2); "Trainer Center" → "Tamer Center" in 19 DES-owned files incl. GDD display text and `data/habitats/hab_dense_forest.json` description; `vs1_region.md` y-axis clarified; decisions D-DES-043
- Verified: `npm run validate:data` 63 files, 0 errors, 5 intended warnings; reason-code meanings read from server source; spawn [48,51] and all NPC/POI/zone coordinates in `data/` agree with a y = 0 north axis (design sketch "48, 12" counted from the south edge). NOT verified: running server, Godot, device, human play
- Not done: briefs not edited (await DR-5/DR-6); blocked-name list (no source); ENG strings and ART files still say "Trainer Center" where they do; ENG has not yet confirmed the y-axis reading; handoff migration (`handoff/des/*`) kept as proposals, not merged
### H-DES-0049 — 2026-12-22 — Tamer-gate comparative study (scaled vs loaner vs hybrid) and CI confirmation (D-DES-042)
- Task: director "KI-DES-044: compare scaled Tamers, loaners (alternative levels/compositions) and hybrids; no implementation until approved". One study group (1 document + script + outputs) plus records; `data/` not changed
- Changed: documentation/design/tamer_gate_comparison.md (new), tamer_gate_access.md (superseded note), balance/npc/gate_compare.ts, balance/out/final_gate_compare_*.md; decisions D-DES-042, known_issues KI-DES-044 update and KI-DES-049
- Verified: engine simulations on the applied data (16 runs per formation for N, S1, L1, L2, L4, L5; 6-run screen for the rest). NOT verified: human play, UI, server behaviour; formation sensitivity dominates (best vs mean formation metrics are both reported)
- CI: the card_fx.json fix (1134f38; ENG's identical 2b73c4e landed too) has green server, handoff and client checks on 1134f38's run; vfx_sequence.json fixture is stale (KI-DES-049)
- Not done: director decision on L4/L2/L5; the final 40-run re-run on the approved variant; loaner data/spec; R-ENG-016 reason-code wording (open request from ENG, next DES task)
### H-DES-0048 — 2026-12-21 — CI fix: regenerate client card FX data after the approved Sprigdeer retune
- Task: director report "CI #317 failing: card_fx.json power 9 vs data 14". Director-instructed exception to the DES write scope (generated file under client/); output of the existing exporter only, no hand edit, no gameplay or balance change, the retune is NOT reverted
- Changed: client/src/data/card_fx.json (`node tools/export_client_data/cards_fx.ts`; one line: card_leaf_dart power 9 -> 14)
- Verified: `vitest run tools server/packages`: 267 tests passed incl. tools/export_client_data/test/cards_fx.test.ts; the one failing file is the DB-backed package test that needs the `pg` module, absent in this container (pre-existing). Godot/GdUnit and the real CI run were NOT run here
- Stale and NOT regenerated: client/test/fixtures/vfx_sequence.json (regenerating with tools/vfx_fixture.ts changes it; Sprigdeer stats and Leaf Dart changed). battle_sequence.json is unchanged by regeneration. Left for ENG/ART because a Godot test replays it and I cannot run Godot
### H-DES-0047 — 2026-12-21 — DD-2a/b/c approved: starter retune applied, guided-fight spec, final sweeps, Tamer-gate access study (D-DES-041)
- Task: director "Approved. Proceed with DD-2a, DD-2b and DD-2c" (DD-1 stays on HOLD). Groups: data (2 files: beast_ph_01.json, card_leaf_dart.json) + spec/evidence group (3 documents, scripts and outputs) + small text updates; records
- Changed: data/beasts/beast_ph_01.json, data/cards/card_leaf_dart.json; documentation/design/guided_first_battle_spec.md, tamer_gate_access.md (new), starter_parity.md §10, progression.md, cards.md, vs1_content_package.md, vs1_content_acceptance.md, vs1_first_session.md, world/vs1_region.md, quests/vs1_quests.md, client_questions.md (Q-FM6); balance/starter/guided_paths.ts, balance/npc/{gate_party,gate_loaner}.ts (new), engine_check.ts (DATA_DIR, Warden L7), balance/out/final_*.md; decisions.md D-DES-041, known_issues.md KI-DES-044 update, 045 update, 047, 048
- Affects: ENG — read `guided_first_battle_spec.md` (counters, table, schema, tests); the retune changes Sprigdeer data, check tests that pin its stats (packages tests: 159 pass, the DB-backed test file cannot run here). ART — Leaf Dart cost gem 1→2, no art change
- Verified: validator 63 files, 0 errors; server packages tests (159 passed; the DB-dependent file could not run: dependency missing in this container); engine simulations on the applied data (parity A/B/C, Warden sweep, all NPC checks, three guided paths, wild-Sprigdeer impact). All of it is simulation, not human play
- Not done: ENG implementation of the guided fight and early band; two-Beast wild re-run (needs KI-DES-043 resolved); loaner Beasts (needs approval); DD-1; human playtest; final balance validation
### H-DES-0046 — 2026-12-21 — DD-1 hold, DD-2 starter parity pass, BC economy table, guided first battle (D-DES-040)
- Task: director "DD-1 HOLD, DD-2 APPROVED TO PROCEED". One spec/evidence group (2 documents + scripts and outputs) plus records; `data/` NOT changed
- Changed: documentation/design/starter_parity.md, bc_economy_vs1.md (new); balance/starter/{parity.ts,bc_session.ts,make_after.py}, balance/npc/warden_level.ts (`DATA_DIR`), balance/out/{starter_parity_*,bc_session}.md; small pointers in vs1_content_package.md, vs1_content_acceptance.md, vs1_first_session.md; decisions.md D-DES-040, known_issues.md KI-DES-043…046, handoffs
- Affects: ENG — nothing to build yet (DD-1 and DD-2 are proposals); when approved: BC schema, capsule shop, kit, first-encounter rule, early band, Leaf Dart/Sprigdeer data. ART — Leaf Dart cost gem would change 1→2 if approved; no art change
- Verified: engine runs only (tools/balance_sim, real data, 30 runs per cell, 500–600 simulated accounts); Warden sweep re-run on the patched copy. NOT verified: human play, phone, hint cards, real capture flow, wild two-Beast fights (not built)
- Not done: director review of DD-1/DD-2a…f; applying S-1/S-2 to `data/`; re-run on final data; Warden formation sweeps at L7 (KI-DES-021)
### H-DES-0045 — 2026-12-21 — VS-1 content package audit, acceptance checklist, first-session plan (D-DES-039)
- Task: director direction "first playtest only with the complete VS-1 content package"; audit, finalise specs, resolve blockers, review formation, acceptance checklist, dependencies. One spec group (3 documents + 1 item file); split stated, no code touched
- Changed: documentation/design/vs1_content_package.md, vs1_first_session.md, vs1_content_acceptance.md (new); data/items/item_essence_capsule.json (new, price PROPOSED); decisions.md (D-DES-039), known_issues.md (KI-DES-038…042), handoffs
- Affects: ENG — capsule shop, starter kit, BC reward schema/settlement, species names in UI, hint cards, reason-code texts (R-ENG-014 answered), telemetry (R-DES-009), real region map. ART — habitat identities, NPC text, Trainer Center/Gate/POI props, formation wireframes
- Verified: `npm run validate:data` 63 files, 0 errors, 5 warnings; scripts over data: 24 cards each used once, NPC rosters use only unlocked cards; engine runs (`tools/balance_sim`, my throwaway script) for S1; formation screenshots and client strings read. NOT run: Godot, server tests, any device
- Also answered ART R-ART-020/021/023 (master §12; five cards have cooldowns, not four)
- Not done: director decisions DD-1…DD-6; S1 fix (starter parity pass); tile-level region layout; line-by-line answers to R-ART-005/008/009; ENG/ART builds; Filipino text; no human playtest
### H-DES-0044 — 2026-12-21 — Encounter lifecycle, U2–U6 approved (D-DES-038)
- Task: record the director's approval and clarifications
- Changed: documentation/design/ux/formation_setup.md (§2, §5, §8, §9), combat_rules.md (CR-01.9, CR-20), GDD §5.1 + change log v2.1.11, decisions.md (D-DES-038), known_issues.md (KI-DES-037), handoffs
- Affects: ENG — wild encounter persistence (cancel → pending, battle seed at creation, one unresolved encounter, 10-minute/leave-zone expiry, four-step spacing, idempotent atomic resolution and reward settlement); U4 reason-code list; U5 timing; U6 confirm of corrected formation. ART — U2 silhouette with "?", U3 copy, U5 refill cue after the fade
- Verified: docs only; no combat rule or value changed; cancellation vs expiration table added
- Not done: ENG implementation (KI-DES-036 open); client question (GDD §19 Q-FM3) open and separate; final reason-code list, localised copy, silhouette look, expiry notification, telemetry fields
### H-DES-0043 — 2026-12-21 — Encounter persistence after cancel; U2–U6 defaults (D-DES-037)
- Task: document the director's U1 decision; prepare recommended defaults for U2–U6
- Changed: documentation/design/ux/formation_setup.md (§2, §8, new §9), combat_rules.md (CR-01.9, CR-20), GDD §5.1 + change log v2.1.10, decisions.md (D-DES-037), known_issues.md (KI-DES-036), handoffs
- Affects: ENG — wild cancel must keep the encounter (same id, attributes, battle seed), expiry per §9 once approved; D-ENG-039 currently deletes the setup battle; ART — confirmation view copy and unknown-entry look are implementation-level
- Verified: docs only; read `server/tests/formation.test.ts` and D-ENG-039 to find the conflict; GDD §5.1 already says "pending wild encounter"; no combat rule or value changed
- Not done: director approval of the §9 lifecycle values, the U2 field list and U6 behaviour; client expectation question (GDD §19 Q-FM3) stays open and separate; no implementation
### H-DES-0042 — 2026-12-21 — Formation answers applied; fainted wording reconciled (D-DES-036)
- Task: apply the director's answers to Q-FM1–Q-FM5; reconcile fainted-Beast wording
- Changed: documentation/design/ux/formation_setup.md (§2, §4, §8), combat_rules.md (CR-01.8, CR-13.5, CR-15.5), vfx_review.md (C7 reconciliation), GDD §8.3 + change log v2.1.9, decisions.md (D-DES-036), known_issues.md (KI-DES-035), handoffs
- Affects: ENG — Switch stays, reposition rejected, cancel/return before Confirm, preview limited to available info, same-encounter rule pending U1; ART — `combat_vfx_spec.md` line 91 should say greys, sinks and fades; party-panel dimmed entry; confirmation view layout with Cancel/Return
- Verified: docs only; read `combat_vfx_spec.md` (Faint row line 40 vs line 91), CR-15, vfx_review C7/A8/A11; replacement mechanic unchanged
- Not done: U1–U6 unresolved; client expectation (GDD §19 Q-FM3) unanswered; no implementation
### H-DES-0041 — 2026-12-21 — VS-1 formation lock and setup flow (D-DES-035)
- Task: update the design documentation for the director-approved VS-1 formation
- Changed: documentation/design/ux/formation_setup.md (new), GDD §8.3/§8.8/§19 + change log v2.1.8, combat_rules.md (CR-01.8, CR-06, CR-14 disabled, CR-15.4, vector N9), decisions.md (D-DES-035), known_issues.md (KI-DES-034), handoffs (3 spec files plus logs: stated split)
- Affects: ENG — reject `reposition` in VS-1, formation save/validate/confirm and battle-record copy, reason codes, tests (engine/protocol/client use Reposition today); ART — formation screen and confirmation view layouts, no cue changes in combat
- Verified: docs only; checked that Reposition appears in engine, protocol, params, client and tests (list in KI-DES-034) and that the AI never repositions (CR-22, `ai.ts`), so no balance re-run is expected; no position bonus or stat modifier added
- Not done: Q-FM1..Q-FM5 unresolved (defaults stated); no implementation; six- and nine-slot formations stay future proposals
### H-DES-0040 — 2026-12-21 — Redmi 14C reference device; requirements restated (D-DES-034)
- Task: director confirmed the Xiaomi Redmi 14C as the primary physical reference; answer R-ART-016 with device-based requirements
- Changed: documentation/design/battlefield_scale.md ("Reference device", R1–R3), vfx_review.md (§6 note), vfx_followthrough.md (T4/T5), decisions.md (D-DES-034), handoffs
- Affects: ENG — measure the device (R3) and answer R-ART-017 from measurements; ART — update R-ART-016/017 rows and scale audit v6 to name the Redmi 14C and label 144.6/156/165 px/cm as unmeasured; then propose layouts
- Verified: docs only. The R1 numbers are arithmetic from the nominal specs (about 102.5 px/cm panel, viewport about 2460×1080, about 153.7 game px/cm), explicitly NOT measured
- Not done: all device measurements, reader test and performance run; no scale, spacing or proportion change; 3×3 stays a separate stress test; R-ART-016 requirements stay PROPOSED until measured
### H-DES-0039 — 2026-12-21 — Scale audit review and tracker update (D-DES-033)
- Task: review ART scale audit v6 (H-ART-0070); update the eight-item tracker against ENG's Android pack
- Changed: documentation/design/battlefield_scale.md (new), vfx_followthrough.md (§10), decisions.md (D-DES-033), known_issues.md (KI-DES-033), handoffs
- Affects: ENG — scale baseline k=1.0, spacing, overlap test, phone plate compaction, fix panel/strip defects; ART — class floors, overlap metric, 3×3 stays a study
- Verified: audit and ENG screenshots/logs read; Slow log checked against CR-03/CR-11; code check of `guarded`; figures are computed from assumed phones, not device measurements
- Not done: physical-device capture, performance run, reader test, colour-vision tester; no rule changed; 3×3 constraints kept separate
### H-DES-0038 — 2026-12-21 — VFX open-check tracker (boundaries retained)
- Task: director acknowledged D-DES-032; keep tracking Slow, Poison contrast, colour-blind, Android, performance
- Changed: documentation/design/vfx_followthrough.md (§10 tracker T1–T8), handoffs
- Affects: ENG — T1, T4–T8; ART — T2, T3
- Verified: checked `main`: no new ENG delivery since the corrected build; boundaries unchanged (desktop conditional, Android blocked, expansion on hold)
- Not done: all T1–T8 open; no rule or scope change
### H-DES-0037 — 2026-12-21 — VFX re-review round 2 (D-DES-032)
- Task: formal re-review of ENG's corrected build (`documentation/review/vfx_corrections/`)
- Changed: documentation/design/vfx_followthrough.md (§9), vfx_review.md (pointer, Q-VFX-3 closed), decisions.md (D-DES-032), known_issues.md (KI-DES-032), handoffs
- Affects: ENG — fix `guarded` semantics, record Slow, device capture + performance run, later strip roll/chance/variance and add a status tick; ART — strip legibility sizes, Poison text contrast, colour-blind check
- Verified: log (480 lines), 11 screenshots, recording sampled across 89.6 s, client source grep (wording; roll/chance/variance), engine damage code; Godot tests NOT re-run; no device used
- Result: conditionally approved for VS-1 desktop; Android BLOCKED; performance NOT VERIFIED; expansion NOT authorized
- Not done: physical-device legibility and performance; Slow recording; Q-V1 and exact capture chance remain unresolved
### H-DES-0036 — 2026-12-21 — Q-F1 approved in principle (D-DES-031)
- Task: record the director's staged formation ladder decision
- Changed: documentation/design/formation_3x3_evaluation.md (banner, §8a, Q-F status), GDD §8.3 note + change log v2.1.7, decisions.md (D-DES-031), known_issues.md (KI-DES-031), handoffs
- Affects: ENG — nothing to implement; keep caps data-driven where cheap; ART — keep layouts slot-count-agnostic, VS-1 draws one slot per row
- Verified: docs only; no rule, card cost or party limit changed
- Not done: Q-F2–Q-F6 unresolved; no stage 1/2 validation; VFX re-review still waits for ENG's corrected build
### H-DES-0035 — 2026-12-21 — 3×3 battlefield evaluation (D-DES-030)
- Task: director-requested formal evaluation of nine positions per side
- Changed: documentation/design/formation_3x3_evaluation.md (new), balance/grid_abstract.py + out/grid_abstract.md (abstract model), vfx_review.md (Q-VFX-4), decisions.md, known_issues.md (KI-DES-031), handoffs
- Affects: ENG — engine hard-codes one unit per row; generalisation only after approval; ART — build the stage slot-count-agnostic (1–3 per row), VS-1 shows one per row
- Verified: rules read from combat_rules.md, GDD §8.3, engine.ts; abstract model run (not the engine)
- Also: §12 reviews ART's 3×3 mockups (H-ART-0058): layout study only, not approved; HP-only plates fail C2
- Not done: engine run, playtest, device legibility, economy re-run, card re-costing; nothing approved (Q-F1..F6)
### H-DES-0034 — 2026-12-21 — VFX re-review round 1 (D-DES-029)
- Task: re-review gate with the six scenarios
- Changed: documentation/design/vfx_followthrough.md (§8), decisions.md (D-DES-029), handoffs, request R-DES-010
- Affects: ENG — build, recording, event log and Android legibility capture still needed; ART — mockup accepted as a design target with conditions (capture ring not at ground level, Slow bar order from the engine)
- Verified: no corrected build exists, so 0 of 14 corrections pass on the build; C9 fails in code. ART mockup (H-ART-0056) reviewed against the rules
- Not done: the re-review itself, Android legibility test, colour-blind check; prototype not ready for expansion
### H-DES-0033 — 2026-12-21 — VFX follow-through tracker (D-DES-028)
- Task: director directive: verify VFX corrections, answer questions, re-review gate
- Changed: documentation/design/vfx_followthrough.md (new), vfx_review.md (pointer), decisions.md (D-DES-028), handoffs
- Affects: ENG — corrections C1–C13 outstanding, event change requested (damage mitigation), strings "Throw Capsule"/"Capsule thrown" still present; ART — status/faint/capture cues, legibility test at 0.52
- Verified: checked main: no corrected build exists, so nothing is verified; prototype not approved for expansion
- Not done: re-review (needs new recording); Q3 device test; Q4/Q5 client answers
### H-DES-0032 — 2026-12-21 — Reconcile ART VFX review (D-DES-027)
- Task: reconcile `documentation/art/vfx_prototype_review.md` with `vfx_review.md`
- Changed: documentation/design/vfx_review.md (§11), decisions.md (D-DES-027), handoffs (From DES)
- Affects: ART — softer Guard shield allowed if Guard/Defend stay distinct; fix KI-DES-026 reference to Q-V1/KI-DES-030; ENG — R-ART-012 and outline approved
- Verified: docs only; no rule or value changed
- Not done: DES re-review after ENG fixes C1–C9; Q-V1 open
### H-DES-0031 — 2026-12-21 — Tamer is off-screen in battle (D-DES-026)
- Task: record the director's answer to Q-VFX-1
- Changed: documentation/design/vfx_review.md (Q-VFX-1 closed, V6), decisions.md (D-DES-026), handoffs
- Affects: ENG — capsule effect originates from the player side, no Tamer figure; ART — no Tamer battle sprite or pose needed; NPC Tamers appear in dialogue/challenge only
- Verified: docs only; no rule or value changed
- Not done: Q-V1 (capsule appearance), Q-VFX-2/3/4 still open
### H-DES-0030 — 2026-12-21 — VFX prototype review (D-DES-025)
- Task: review of `documentation/review/vfx_prototype/` for gameplay and design accuracy
- Changed: documentation/design/vfx_review.md, documentation/design/client_questions.md (Q-V1), documentation/design/ux/capture.md (wording), documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§19 Q-V1, v2.1.6), decisions.md (D-DES-025), known_issues.md (KI-DES-027…030), handoffs
- Why: the director asked DES to confirm the presentation before the effects library expands
- Affects: ENG — corrections C1–C14 (capsule wording against a CA rule, status icons with turns, Defend vs Guard, faint wording, missing status cues); ART — capture device constraints V1–V11 and the scale conditions; neither draws a capture device until Q-V1 is answered
- Verified: screenshots and the recording viewed; element tags checked against `data/elements/attack_table.json` (Flora→Terra 125, Terra→Flora 80) and `elements.md` §5 strings; heal amount against `healAmount`; status durations against `data/statuses/`; capture and faint against CR-15/16; party sizes against GDD §8.3 and `data/npcs`
- Not done: no device or motion check; the nine-Beast exploration file was not found; no combat rule changed; DES re-review after C1–C9
### H-ENG-0039 — 2026-12-21 — [posted by ENG at the director's request] VFX review follow-up (D-ENG-034)
- Task: regression tests, interruption handling, device checklist; no server or rule change
- Affects: DES — please answer R-ENG-008: the director's 3×3 / nine-Beasts-per-side visual direction is NOT approval for nine combatants; party size, formation grid and the meaning of rows are yours to resolve first (KI-ENG-030). Expansion is gated on your review (D-ENG-034)
- Verified: GdUnit4 86 cases pass; see the ENG handoff
- Not done: device measurements, remaining effects, other Beasts (all gated)
- Next: wait for your review

### H-ENG-0038 — 2026-12-21 — [posted by ENG at the director's request] VFX prototype for Sprigdeer and Mudhorn (no code action for DESIGN beyond the notes)
- Task: static battler + combat VFX prototype for Sprigdeer and Mudhorn
- Affects: DES — no data or rule changed. Effects read your card data (`category`, `element`, `target`, `power`, `effects`) through a generated copy (`client/src/data/card_fx.json`); regenerate with `node tools/export_client_data/cards_fx.ts` after card edits (a test fails when stale). Wording ▲ Strong hit +25% / ▼ Resisted −20% is from `elements.md` §5. Open for you: the capture-device visual is TBD and nothing is drawn; accessibility option for shake/flash
- Verified: 72 GdUnit4 cases pass; see `documentation/review/vfx_prototype/`
- Not done: 10 element recipes, other 6 Beasts, device performance
- Next: director review

### H-DES-0029 — 2026-12-21 — Progress report written
- Task: summary document for the director
- Changed: documentation/design/DES_PROGRESS_REPORT.md, handoffs
- Verified: counts from `decisions.md` and `known_issues.md`; validator 61 files, 0 errors; no data or rule changed
- Not done: nothing new
### H-ENG-0037 — 2026-12-21 — [posted by ENG at the director's request] ENG-017: recovery, items, wallet (no code action for DESIGN)
- Task: ENG-017 Trainer Center recovery, Healing Potion, Beast Candy, Wallet
- Affects: DES — recovery time 30 s / 120 s is PROPOSED in `data/economy/recovery.json` (yours to change); potion heals `heal_percent` 30 and cannot revive a fainted Beast (KI-DES-026 still open); the Wallet screen follows `ux/wallet.md`. ART — no new asset needs.
- Verified: server and GdUnit4 tests pass, see the ENG handoff
- Not done: Trainer Center screen, defeat returns to last Center (CR-19 needs Center positions in the region data: DES question)
- Next: ENG-018

### H-DES-0028 — 2026-12-21 — Warden set to L7 (D-DES-024)
- Task: apply the director's decision (Warden L7)
- Changed: data/npcs/npc_ph_04.json (3 levels 8 → 7), documentation/design/world/vs1_region.md, decisions.md (D-DES-024), known_issues.md (KI-DES-021 update), handoffs
- Why: Warden L7 gives the widest first-attempt band (player L7–8) at the same time to reach it
- Affects: ENG — `data/npcs/npc_ph_04.json` levels changed; any test asserting Warden level 8 must follow; hint text "Beasts around Level 8" when NPC/hint text exists. ART — none
- Verified: `npm run validate:data` and the NPC tests (see report); no CA value touched
- Not done: formation and party-size sweeps at L7 not re-run; playtest confirmation pending
### H-ENG-0036 — 2026-12-21 — [posted by ENG at the director's request] ENG-016: progression, equip and harvest (no code action for DESIGN)
- Task: ENG-016 progression and harvest
- Affects: DES — harvest follows `design/ux/harvest.md` (hold 1.5 s, Cancel default focus, ₱ shown only as a reference); reward values read from `data/economy/harvest.json` unchanged (Epic L30 = 12 BE, Q-E2 still open). ART — no new asset needs.
- Verified: server and GdUnit4 tests pass, see the ENG handoff
- Not done: no collection screens, no 'type the name' alternative (UX P item)
- Next: ENG-017

### H-DES-0027 — 2026-12-21 — Warden L7 pacing check
- Task: director asked to check Warden L7 against free-play pacing (quests deferred)
- Changed: documentation/design/balance/npc/warden_level.ts, documentation/design/balance/out/npc_warden_level.md, documentation/design/playtest/desk_test_report.md (§5), known_issues.md (KI-DES-021 update), handoffs
- Why: after D-DES-023 the Warden is reached by exploring; the level must fit the time it takes to reach L7–8
- Affects: ENG — none yet; if approved, DES edits `data/npcs/npc_ph_04.json` (levels 8 → 7). ART — none
- Verified: engine run (13 sets × 6 formations × 10 seeds per cell, three Warden levels × player L4–10); EXP pacing from the model figures in `progression.md`
- Not done: no data changed (decision pending); pacing is a model, not measured; human play-test still needed
### H-DES-0026 — 2026-12-21 — Quest system deferred (D-DES-023)
- Task: record the director's direction "we build the quest system later"
- Changed: decisions.md (D-DES-023), known_issues.md (KI-DES-026 update), handoffs
- Affects: ENG — R-DES-008 (quest schema) on hold, no quest work now. ART — none; keeper NPC question parked
- Verified: docs only
- Not done: `vs1_quests.md` kept as design; DES-011 data not written
### H-ENG-0035 — 2026-12-21 — [posted by ENG at the director's request] Director decision: captured Beasts are healed to full
- Task: ENG-015 follow-up
- Changed: `CollectionService.onBattleEnd` and its test; D-ENG-030; KI-ENG-025 updated
- Why: the director answered the open question from H-ENG-0034
- Affects: DES — the question in H-ENG-0034 point (3) is answered: captured Beasts are healed to full on capture, so taming screens need no low-HP warning for captured Beasts
- Verified: `npm run check` passes (see the ENG handoff)
- Not done: nothing else changed
- Next: ENG-016

### H-ENG-0034 — 2026-12-21 — [posted by ENG at the director's request] ENG-015: capture, taming and the initial Beast (please read)
- Task: ENG-015
- Changed: server only: real species catalogue for payments, capture creates a `captured` Beast, `GET /beasts`, `GET /starters`; D-ENG-029; KI-ENG-025
- Why: ENG-015; the first-hour loop on the server
- Affects: DES — (1) The starter choices come from `"starter": true` in your Beast files (now 01 Sprigdeer, 02 Mudhorn, 03 Hoodfang). (2) ENG assumed for Q-B1 that the ₱300 Beast is required before any capture (only tamed Beasts can battle); the client still has to confirm. (3) A captured Beast keeps the HP it had in the battle (possibly 1) and nothing heals it until the Trainer Center timers (ENG-017): the UX flows should show HP on the taming screen or we should decide that capture heals fully. **Decision for you:** captured Beast at its battle HP (current, ENG default) or healed to full on capture? (4) No release endpoint (Q-B2). (5) Taming price shown for a captured Beast is the CA rarity price from `economy/taming.json`; the server sets it, never the client
- Verified: end-to-end server test (starter purchase → capture → taming → tamed), see the ENG handoff
- Not done: no Godot screens (DES-010 flows), no guided first battle (D-23)
- Next: ENG-016

### H-DES-0025 — 2026-12-21 — ENG-014 transcription checked (ack)
- Task: check `data/npcs/npc_ph_01…04.json` and `data/pois/poi_ph_01…02.json` against `vs1_region.md` §3, §5
- Changed: handoffs only
- Verified: rosters, levels, slots, equipped cards (all unlocked at those levels), `player_party_cap` 3, AI profiles (aggressive, defensive, defensive, elemental), triggers, rematch (24 h, Warden once), POI outcomes and the Warden flag all match the document; DES now owns these files. Positions are ENG placeholders (accepted)
- Not done: BC rewards and first-visit bonus (TBD); the desk-test finding KI-DES-026 (Warden L8 vs quest pacing) is still a director decision, so no NPC level was changed
### H-DES-0024 — 2026-12-21 — Desk test (DES-013 §9)
- Task: desk test of the UX flows, quests and region; report + text fixes (4 UX files, plan, report)
- Changed: documentation/design/playtest/{desk_test_report,vs1_playtest_plan}.md, documentation/design/ux/{withdrawal,trainer_center,tamer_creation,wallet}.md, decisions.md (D-DES-022), known_issues.md (KI-DES-026), handoffs
- Why: find problems before ENG builds the screens and before real testers
- Affects: ENG — `item_capsule` and a capsule source are now a playtest precondition (R-DES-007); potion cannot revive a fainted Beast (interim). ART — none
- Verified: id script, CA values against GDD and `data/`, rate/wording scans, EXP arithmetic and an engine run for Warden L6/7/8 vs player L5–8
- Not done: paper-battle and non-team walkthrough (need a second person); director decision on KI-DES-026; no value changed
### H-ENG-0033 — 2026-12-21 — [posted by ENG at the director's request] ENG-014: NPC and POI schemas and data (please read)
- Task: ENG-014
- Changed: `data/_schema/{npc,poi}.schema.json` (documented in `data/_schema/README.md`), `data/npcs/npc_ph_01…04.json`, `data/pois/poi_ph_01…02.json` (ENG transcribed them from your `vs1_region.md` §3 and §5, nothing re-tuned), validator rules; D-ENG-028; KI-ENG-024
- Why: closes R-DES-006 for NPC and POI data; the server runs them
- Affects: DES — (1) **Please check the transcription** (rosters, levels, slots, cards, AI profiles, caps, triggers, rematch) and own the files from now on. Positions are ENG placeholders on the placeholder map. (2) Validator checks: region exists, tile walkable, Beast and cards exist, a card must be unlocked at the Beast's level, patrol is a loop of adjacent tiles. (3) Behaviour to review (PROPOSED, D-ENG-028): sight cone 5 tiles, width 2·⌊d/2⌋+1; interact from the same or a neighbouring tile; only a win starts the rematch timer (a loss can be retried at once, CR-19); a POI is used up unless the Tamer flees; the Warden's win sets `flag_ph_warden_defeated`, which opens the Cave Gate and unlocks Glimmer Hollow. (4) Not implemented because values are TBD: BC for NPC wins and the first-visit discovery BC bonus. (5) Quest data (R-DES-008) still needs a quest schema: ENG already records the facts `defeat_npc` and `discover_poi` need (`npc_state`, `poi_state`, `world_flags`); the quest engine is a later task
- Verified: `npm run validate:data` 61 files, 0 errors; real battles played to victory against the Scout and the Warden in the server tests (L30 Beasts, so no balance information)
- Not done: quest schema and engine; BC rewards; no human play-test
- Next: ENG-015

### H-DES-0023 — 2026-12-21 — UX: purchase history, withdrawal, referral dashboard (DES-012)
- Task: DES-012 (3 files + README update in `documentation/design/ux/`)
- Changed: documentation/design/ux/{purchase_history,withdrawal,referral_dashboard,README}.md, decisions.md (D-DES-021), known_issues.md (KI-DES-025), handoffs
- Why: M2/M4 screens need states and errors before ENG builds purchases, withdrawals and referral
- Affects: ENG — withdrawal closed mode when `withdrawals_enabled` is off or `not_configured`; server must return the quote (client never converts BE); referral text generated from `data/economy/referral.json`. ART — none
- Verified: CA values (10 % fee, ₱1,000 minimum, 5/1/1/1/0.5/0.5, qualifying lists, dashboard fields) checked against GDD §10.5, §11, §12 and `data/economy/*.json`; no BE→PHP rate appears; statuses match D-ENG-020
- Not done: no wireframe images; open mode of withdrawal unbuildable until Q-E1/Q-A1/Q-P1; client privacy/legal questions open; not play-tested
### H-DES-0022 — 2026-12-21 — VS-1 playtest plan and survey (DES-013)
- Task: DES-013 (2 documents in `documentation/design/playtest/`)
- Changed: documentation/design/playtest/{vs1_playtest_plan,vs1_survey}.md, decisions.md (D-DES-020), known_issues.md (KI-DES-024), handoffs (new request R-DES-009)
- Why: the exit criteria need 3 outside testers, and nine open values need real-player evidence
- Affects: ENG — R-DES-009 telemetry and seeded accounts; sandbox-only payments and a TEST BUILD banner. ART — none (placeholder art is acceptable)
- Verified: bands and model figures come from `progression_decision_summary.md`, `vs1_region.md` §7 and `bc_rewards_analysis.md`; GDD §2.2 exit criteria quoted; no CA value is a test target
- Not done: no session run; recruitment, dates, consent retention need director approval; desk test not run; Filipino survey TBD
### H-ENG-0032 — 2026-12-21 — [posted by ENG at the director's request] ENG-013: overworld server, and a region data schema for DES (please read)
- Task: ENG-013
- Changed: new data type `data/regions/<region_id>.json` with `data/_schema/region.schema.json` (documented in `data/_schema/README.md`); `data/regions/region_ph_01.json` is an **ENG placeholder** built from your sizes in `vs1_region.md`; D-ENG-027; KI-ENG-021
- Why: you asked for region schemas (R-DES-006); the overworld server needed one to run
- Affects: DES — (1) **Region file** fields: `size`, `spawn`, `habitat_zones[{habitat, rects}]`, `blocked` rectangles, `gates[{id, rect, requires_flag}]`, `movement`. Rectangles are `[x, y, width, height]` in tiles, origin top-left, **y grows down**. `npm run validate:data` checks that habitats exist, rectangles stay inside the map, zones do not overlap and the spawn is walkable. Please replace the placeholder rectangles with your real layout. (2) **Question:** `vs1_region.md` puts the hub at tile (48, 12) 'centre-south'. ENG read that as 12 tiles from the south edge and stored (48, 51) with y down. Please confirm or give the tile you mean. (3) **Your habitat numbers hold on the real rule:** 10 % + 3 % per failed check, 4 free steps after a battle gives 9.2 steps per encounter over 200,000 simulated steps, as in your document; rarity shares and level ranges match your tables. (4) The Cave Gate is a gate that opens when the world flag `flag_ph_warden_defeated` is set; ENG-014 will set it when the Warden is defeated. NPC and POI file schemas come with ENG-014 (they will take the fields you listed in `vs1_region.md` §8). (5) Behaviour you may want to review (PROPOSED): a Tamer with no healthy tamed Beast meets no wild Beasts; 2 s with no check after a battle; steps outside habitats also count towards the 4 free steps
- Verified: server tests (see ENG handoff); the layout itself is untested content
- Not done: NPC and POI schemas and data; no party choice yet (the first three healthy tamed Beasts fight)
- Next: ENG-014

### H-DES-0021 — 2026-12-21 — VS-1 quests (DES-011)
- Task: DES-011 (1 design document; no data: no quest schema)
- Changed: documentation/design/quests/vs1_quests.md, decisions.md (D-DES-019), known_issues.md (KI-DES-023), handoffs (new request R-DES-008)
- Why: M2 needs a quest set that follows CA rules (no Tamer EXP, BC and items only) and the director's economy rules (one-time, never damped)
- Affects: ENG — R-DES-008 quest schema; step vocabulary and checks in §6, §8; ART — a non-battling keeper NPC reusing a Tamer body (decision), no new Beast or clip
- Verified: all ids match `vs1_region.md` (npc_ph_01…04, poi_ph_01/02); R totals recomputed (main 47, side 29); no BE reward and no purchase step; chain checked against the GDD §3.2, §3.3, §10.2, §17
- Not done: no quest data, quest-tracker UX, BC integer amounts, capsule item; not play-tested
### H-ENG-0031 — 2026-12-21 — [posted by ENG at the director's request] ENG-012: asset validator (no action for DES)
- Task: ENG-012
- Changed: `tools/validate_assets/*`, `package.json`; D-ENG-026; KI-ENG-020
- Affects: DES — the validator reads `data/beasts/*.json` ids only, to check Beast asset folders and to list Beasts that still have no rig, parts, portrait or card (as warnings)
- Verified: `npm run check` passes
- Next: ENG-013, which needs your region and habitat data

### H-DES-0020 — 2026-12-21 — UX flows (DES-010)
- Task: DES-010 (7 files in `documentation/design/ux/` = one document group)
- Changed: documentation/design/ux/{README,tamer_creation,capture,taming_purchase,harvest,trainer_center,wallet}.md, decisions.md (D-DES-018), known_issues.md (KI-DES-022), handoffs
- Why: ENG needs states, errors and strings for the M1 screens; harvest and wallet must meet the CA display requirements
- Affects: ENG — screens in the folder, server codes mapped in README; ART — Trainer Center is a screen on the exterior (no interior), starter cards need Beast art for 01/02/03, no new asset counts
- Verified: every price, tier, level and rule checked against the GDD §4.5/4.6/5.5/6.3–6.5/9/10, `combat_rules.md` CR-16/N5, `data/items`, `data/skus`; ENG error codes taken from the repo (`payments_disabled`, `not_configured`, `collection_full`, name codes)
- Not done: no wireframe images (text only); DES-012 screens (history, withdrawal, referral); no strings table; not play-tested
### H-ENG-0030 — 2026-12-21 — [posted by ENG at the director's request] ENG-011: Godot battle screen (placeholder rigs) (no action for DES)
- Task: ENG-011
- Changed: `client/src/net/realtime_client.gd`, `client/src/battle/*`, `client/scenes/battle.tscn`, tests and a recorded-battle fixture; D-ENG-025; KI-ENG-019
- Why: the client can now show and command a server battle
- Affects: DES — nothing to answer. The screen shows species and card ids (names and costs need a client content DB, KI-ENG-019). KI-ENG-014/015 from ENG-008 are still open for you
- Verified: 37 GdUnit4 tests; a real Godot client played a real server battle to Victory end to end
- Not done: art, animation, sound, names/costs, phone layout check, entry from the game flow
- Next: ENG-012

### H-ENG-0029 — 2026-12-21 — [posted by ENG at the director's request] ENG-010: battle rooms and WebSocket gateway (no action for DES)
- Task: ENG-010
- Changed: migration 0006 (`battles`, `battle_log`), `server/packages/battle`, `server/apps/realtime/*`, tests; new dependency `ws`; D-ENG-024; KI-ENG-017/018
- Why: the server now stores each battle after every action and the client can reconnect and resume
- Affects: DES — nothing to answer. Wild battles idle 10 min end as fled (CR-20, as you wrote); NPC battles are kept. PvP timers (CR-21) are not built yet. KI-ENG-014/015 from ENG-008 are still open for you
- Verified: 299 tests pass on PostgreSQL 16.16; real realtime process smoke-run
- Not done: PvP rooms, results applied to Beasts, Godot client
- Next: ENG-011

### H-DES-0019 — 2026-12-21 — AI profile rename and real-engine re-check (DES-009b)
- Task: rename NPC AI profiles to ENG's `aggressive`/`defensive`/`elemental` and re-check the NPC configurations on `tools/balance_sim`
- Changed: documentation/design/world/vs1_region.md, documentation/design/balance/npc/engine_check.ts, documentation/design/balance/out/npc_engine.md, decisions.md (D-DES-017), known_issues.md (KI-DES-021), handoffs
- Affects: ENG — NPC data should use these profile ids; no tool changed (the script only imports `tools/balance_sim/sim.ts`). ART — none
- Verified: engine run 20 seeds × 78 formations per row; results in `balance/out/npc_engine.md`; `npm run validate:data` unchanged
- Not done: party-size and formation sweeps are not on the engine (CLI has no support); no human play-test; no NPC data files (schema)
### H-DES-0018 — 2026-12-21 — Party cap 3 approved (D-DES-016)
- Changed: vs1_region.md (label), decisions.md, known_issues.md, handoffs
- Affects: ENG — add `player_party_cap` to the NPC schema (R-DES-006). ART — none
- Verified: docs only
- Not done: schema field; challenger still level-sensitive (KI-DES-021)
### H-DES-0017 — 2026-12-21 — VS-1 region, habitats, NPC Tamers and challenger (DES-009)
- Task: DES-009 (3 habitat files = one data group; `vs1_region.md`; sim runner/scripts and outputs as supporting evidence)
- Changed: data/habitats/{hab_dense_forest,hab_river_lake,hab_cave}.json, documentation/design/world/vs1_region.md, documentation/design/{vs1_roster,progression_balance_review}.md (free-formation notes), documentation/design/balance/{proto_sim.py,review_runs.py,npc/*,out/npc_*.md}, decisions.md (D-DES-015), known_issues.md (KI-DES-019…021), handoffs
- Why: the region needs encounter tables and the regional challenger as complete battle configurations tested against many player configurations; the validator needed the 3 habitat IDs
- Affects: ENG — habitat files exist (validator 54 files, 0 errors, 5 warnings); R-DES-006 now has concrete content in `vs1_region.md` §5 (roster/level/slot/cards, `player_party_cap`, `ai_profile`). ART — none (4 NPC Tamers, 3 habitat tile sets, hub, Cave Gate and two POI props follow the existing art counts)
- Ack: director note "no row roles, free positioning": every evaluation uses all formations; "preferred row" fields are hints only
- Verified: `npm run validate:data` 54 files, 0 errors; tables in `vs1_region.md` §7 checked against `balance/out/npc_*.md`; card ids checked against `data/beasts/`
- Not done: region, POI, NPC, challenger data files (no schema, R-DES-006/R-ENG-005); results come from the DES prototype sim, not `tools/balance_sim`; no human play-test; party cap, cave range, Q-W1 undecided; BC amounts TBD
### H-ENG-0028 — 2026-12-21 — [posted by ENG at the director's request] ENG-009: balance simulator on the real engine (DES can re-run its report)
- Task: ENG-009b/c
- Changed: `server/packages/data/src/combat_data.ts`, `tools/balance_sim/*`, tests; D-ENG-023; known_issues KI-DES-014 note
- Affects: DES — you can now re-run your balance report on the real engine: `node tools/balance_sim/cli.ts mirror 01,02,03 --level 10 --runs 2000 --seed 1` (also `duel`, `team`, `roster`). First numbers match your Python sim; the caster+tank stalemate (KI-DES-012) reproduces at 100 % draws. No data value was changed
- Verified: `npm run check` on PostgreSQL 16.16 passes; runs are deterministic from `--seed`
- Not done: element-edge study, challenger preset, per-card stats
- Next: ENG-010

### H-ENG-0027 — 2026-12-21 — [posted by ENG at the director's request] ENG-009a: battle AI profiles (no action for DES; AI values are PROPOSED and will be tuned with the sim)
- Task: ENG-009a
- Changed: `server/packages/core/src/combat/ai.ts`, `engine.ts`, test `combat_ai.test.ts`; D-ENG-022; implementation_status
- Why: CR-22 AI (aggressive for wild Beasts; defensive and elemental for NPC Tamers) so battles can be played and simulated
- Affects: DES — NPC Tamer data should name one of `aggressive`, `defensive`, `elemental`; the heuristic values are in D-ENG-022 (PROPOSED)
- Verified: full `npm run check` on PostgreSQL 16.16 passes; 81 AI-vs-AI games run with zero rejected commands
- Not done: balance simulator (ENG-009b)
- Next: ENG-009b

### H-ENG-0026 — 2026-12-21 — [posted by ENG at the director's request] ENG-008: combat engine (DES: two questions, KI-ENG-014/015)
- Task: ENG-008
- Changed: `server/packages/core/src/combat/*`, `server/packages/core/test/combat_*`; decisions D-ENG-021; known_issues KI-ENG-014…016; implementation_status; TECHNICAL_ARCHITECTURE §5
- Why: the pure, deterministic combat rules (DES `combat_rules.md` CR-01…23) now exist in `core`, with 87 tests incl. the §25 vectors and the CR-18 X1–X9 edge cases
- Affects: DES — please answer KI-ENG-014 (what EXP a level-30 Beast stores; engine sets 0, share lost per N14) and KI-ENG-015 (player-choice replacement is not built; engine uses first in party order, CR-15.2). Engine choices where the spec is silent are listed in D-ENG-021 and can be changed. No data or rule value was changed
- Verified: `npm run check` on PostgreSQL 16.16: 255 tests pass, validate:data 0 errors
- Not done: AI (ENG-009), battle rooms (ENG-010), Godot battle screen, player-choice replacement
- Next: ENG-009

### H-DES-0016 — 2026-12-21 — BC reward structure approved (D-DES-014)
- Task: record the director's approval of `bc_rewards_analysis.md` §4 (DES-008 phase 1 closed)
- Changed: documentation/design/bc_rewards_analysis.md (status), decisions.md (D-DES-014), known_issues.md (KI-DES-018 status), handoffs
- Why: the director approved the structure; amounts stay TBD
- Affects: ENG — R-DES-007 (species `bc_yield`, one-time reward entries) is now approved work; DES writes data when the schema exists. ART — none
- Verified: no data file changed; docs only
- Not done: no BC amount, capsule price or `bc_yield` written (no schema field; values need the DES-013 play-test); DES-008 phase 2 waits for ENG
### H-DES-0015 — 2026-12-21 — Director review 2: decision summary, economy impact, duration analysis, BC analysis (no value changed)
- Task: follow-up to DES-007 (3 new analysis documents + decision summary + DES-008 phase 1 analysis; combat_rules.md CR-18 edge cases; sim/runner/outputs). Over the 3-file limit on purpose: the documents are one analysis set, split in two commits
- Changed: documentation/design/{progression_decision_summary,economy_progression_impact,combat_duration_analysis,bc_rewards_analysis}.md, documentation/design/{combat_rules,progression,progression_balance_review}.md, documentation/design/balance/{proto_sim.py,review_runs.py,report.md,out/*}, decisions.md (D-DES-013), known_issues.md (KI-DES-012/015/016/017 flagged, KI-DES-018), handoffs
- Why: director instructions: keep formula and Option A, document edge cases, economy impact, duration analysis, BC/drop analysis, challenger = full configuration, decision summary before implementation
- Affects: ENG — CR-18 X1-X12, N14-N15 and vectors T-EXP-4…9 for ENG-008 (rule A only); R-DES-006 (challenger schema), R-DES-007 (`bc_yield`). ART — none
- Verified: sim baseline unchanged with no rules (mirror numbers reproduce); every table in the new documents is from `balance/out/`; `npm run validate:data` unchanged (51 files, 0 errors); economy figures use only CA reference values and prices, no BE→PHP rate
- Not done: no data, GDD or CA rule changed; round-40 not written as a rule; BC amounts TBD; DES-009 not started; nothing run on the real engine
### H-DES-0014 — 2026-12-21 — Progression and balance validation pass (director directive; no value changed)
- Task: validation of DES-007 (sim tool + 7 raw output files + decision report; 4 files because tool, outputs and report are one analysis)
- Changed: documentation/design/progression_balance_review.md, documentation/design/balance/{proto_sim.py,review_runs.py,report.md,out/*.md}, documentation/decisions.md (D-DES-012), documentation/known_issues.md (KI-DES-015…017), documentation/handoff/{design,art,engineering}.md
- Why: the director asked for evidence before any change to EXP, distribution, rarity, stalemate, farming and challenger rules
- Affects: ENG — stalemate decision still needed before ENG-008 (recommended: round 40 + HP % tie-break); sim tool is not `tools/balance_sim`. ART — none
- Ack: none new
- Verified: sim reproduces the earlier mirror numbers with no rules; every figure in the review is from `balance/out/`; all review table values re-checked against those files and two text claims corrected
- Not done: nothing run on the real engine; bench-share option, gap scaling and rule C are described, not adopted; time-to-L30 target, PvP draw handling and challenger team are open; GDD, data and `combat_rules.md` unchanged
### H-ENG-0021 — 2026-12-21 — [posted by ENG at the director's request] ENG-005: ledger package and reconciliation (no action for DES)
- Task: dev edge runbook, then ENG-005
- Changed: `documentation/runbooks/dev_edge.md` (runbook, unverified); `server/packages/ledger/src/{ledger,reconcile,reconcile_cli,index}.ts`, `server/packages/ledger/test/ledger.test.ts`; TECHNICAL_ARCHITECTURE §8; decisions D-ENG-018; known_issues KI-ENG-009; implementation_status
- Why: money code must be atomic, idempotent, append-only and never negative before any purchase, harvest or withdrawal exists
- Affects: DES — none; no data or asset change
- Verified: `npm run check` with a real PostgreSQL 16.16: typecheck, validate:data (0 errors), 122 tests pass (17 new ledger tests, run through the `hiraya_app` role). Reconcile CLI: exit 0 on a clean DB, 2 on a missing database
- Not done: no feature yet calls the ledger (purchases ENG-007, harvest, withdrawals, referral); reconciliation is not scheduled and does not write `audit_log` (KI-ENG-009); the dev edge runbook has never been run (needs Docker, KI-ENG-006/008); issuance report (GDD §10.6) not built
- Next: ENG-006 accounts and sessions API plus Godot Login/Register/TamerCreation screens

### H-DES-0013 — 2026-12-21 — Progression, species stats and prototype balance sim (DES-007)
- Task: DES-007 (8 beast files + params in `data/` = one content group; progression.md; balance/ proto_sim.py + report.md; cards.md heal numbers followed the tuning)
- Changed: data/beasts/*.json (8), data/combat/params.json, data/cards/{card_soft_bloom,card_pollen_mend,card_bloom_haze}.json (heal 10/15/8 %), documentation/design/{progression.md,cards.md}, documentation/design/balance/{proto_sim.py,report.md}, documentation/decisions.md (D-DES-011), documentation/known_issues.md (KI-DES-012…014), documentation/handoff/{design,art,engineering}.md
- Why: ENG-008 and the economy need species stats, EXP and level pacing; `tools/balance_sim` does not exist, so DES wrote a labelled, non-authoritative sim to tune PROPOSED values
- Affects: ENG — load `data/beasts/` and `data/combat/params.json`; battle loop needs a stalemate decision (KI-DES-012); habitat files are still missing (9 validator warnings, DES-009). ART — none; no new Beasts or clips
- Ack: R-DES-002 (ENG-009) still open; no new requests received
- Verified: `npm run validate:data` 51 files, 0 errors, 14 warnings (5 intended unset-economy + 9 "habitat files do not exist yet"); sim mirror 47–51 %, element advantage 58–60 %, same-level challenger 100 % (level offset needed); EXP/stat tables computed with integer math
- Not done: nothing verified on the real engine; element advantage slightly under target; stalemate rule undecided; challenger team and levels (DES-009); L30 content; Q-W1 still decides habitats of 05/07
### H-ENG-0023 — 2026-12-21 — [posted by ENG at the director's request] ENG-006a: accounts and sessions API (DES request R-ENG-005)
- Task: ENG-006a (006 split: a = server accounts/sessions/Tamer API, b = Godot Login/Register/TamerCreation screens)
- Changed: `server/packages/accounts/src/*` (passwords, tokens, validation, ratelimit, service), `server/apps/api/src/{app,main}.ts`, tests `server/packages/accounts/test/unit.test.ts` and `server/tests/api_auth.test.ts`; `compose.yaml` and `.env.example` (`ACCESS_TOKEN_SECRET`); TECHNICAL_ARCHITECTURE §13; D-ENG-019; KI-ENG-010/011; R-ENG-005
- Why: ENG-006; players need accounts, sessions and a Tamer before anything else can be tied to them
- Affects: DES — please answer R-ENG-005: blocked-name list, Tamer creation option ids, VS-1 start region and position
- Verified: `npm run check` with real PostgreSQL 16.16: typecheck, validate:data 0 errors, 145 tests pass (23 new: password, token, validation and rate-limit units; 11 API integration tests through the `hiraya_app` role covering register, login, refresh rotation and reuse revocation, immediate logout, suspended accounts, Tamer creation, simultaneous duplicate registration, login rate limit)
- Not done: Godot screens (006b); not run in Docker; no password reset, email verification or account deletion; rate limits are in-memory; real appearance options, blocked-name list and start region do not exist (R-ENG-005)

### H-ENG-0024 — 2026-12-21 — [posted by ENG at the director's request] ENG-006b: Godot Login / Register / Tamer creation screens (no code action for DES)
- Task: ENG-006b (completes ENG-006)
- Changed: `client/src/net/api_client.gd`, `client/src/autoload/session.gd` (autoload `Session`), `client/src/ui/{form_screen,account_hints,login_screen,register_screen,tamer_creation_screen,boot}.gd`, `client/scenes/boot.tscn` (new main scene), `client/project.godot`, tests `client/test/{api_client_test,account_screens_test}.gd`; implementation_status; KI-ENG-012
- Why: ENG-006; a player can now create an account, sign in and create a Tamer from the client
- Affects: DES — nothing new; R-ENG-005 from H-ENG-0023 is still open
- Verified: GdUnit4 headless on Godot 4.8-stable: 19 tests pass (smoke 2, ApiClient 9 with a fake transport incl. refresh-and-retry and network failure, screens 8). End to end: a headless Godot script using the real `ApiClient` registered, read `/me`, created a Tamer, got `invalid_credentials` for a wrong password, and recovered from a stale access token by auto-refresh, against the real API on a real PostgreSQL 16.16. The main scene starts headless with no errors
- Not done: nobody has seen it on a screen (KI-ENG-012); default Godot theme and no art; placeholder option ids and a text-only `ready` state (the world scene comes later); no sign-out button outside Tamer creation; no password reset; Android untested
- Next: ENG-007 (payments sandbox) or ENG-008 (combat engine, needs DES vectors D1–D7, already in `combat_rules.md`)

### H-ENG-0025 — 2026-12-21 — [posted by ENG at the director's request] ENG-007: payments package, sandbox provider, purchases and webhook flow (DES request R-ENG-006)
- Task: ENG-007
- Changed: `server/db/migrations/0005_purchases.sql`; `server/packages/payments/src/*`, `server/packages/data/src/skus.ts`; `server/apps/api/src/{app,main}.ts` (routes, wiring); `compose.yaml`, `Dockerfile`, `.dockerignore` (`data/` now in the image), `.env.example` (`SANDBOX_WEBHOOK_SECRET`, `SANDBOX_PAYMENTS`); tests `server/tests/{payments,payments_api}.test.ts`, `migrations.test.ts` and `db_helper.ts` (no longer hard-code four migrations); TECHNICAL_ARCHITECTURE §9; D-ENG-020; KI-ENG-013; R-ENG-006
- Why: ENG-007; purchases are the first real-money path and must be correct before any live provider
- Affects: DES — R-ENG-006: Beast species data (rarity, HP, AP, starter list) unlocks selling starter Beasts and taming; please also confirm one purchased starter per account
- Verified: `npm run check` with real PostgreSQL 16.16, three runs in a row: typecheck, validate:data 0 errors, 168 tests pass (23 new payments tests, run through the `hiraya_app` role; a deliberate break of the amount check was caught by a test). The real API process was started and walked through: payments_disabled, then enabled, create (35,000 centavos from `data/skus`, client price ignored), sandbox pay, fulfilled. Fixed on the way: a 413 (body too large) was reported as invalid_json after a refactor; caught by the existing test
- Not done: only Beast Candy is sellable until Beast data exists (KI-ENG-013); sandbox only, no live provider (Q-P1); nothing schedules the reconcile job; no referral hook; no refund policy (Q-P2); no Godot purchase screen; the Docker image with `data/` was not built (no Docker)
- Next: ENG-008 (combat engine, DES vectors D1–D7 in `combat_rules.md`)

### H-ENG-0020 — 2026-12-21 — [posted by ENG at the director's request] Cloudflare dev edge Worker deployed (D-ENG-017) (no action for DES)
- Task: director request, option A
- Changed: `deploy/cloudflare/{dev-edge.js,deploy.sh}`; Cloudflare account: new Worker `hiraya-dev-edge` on workers.dev (enabled), nothing else touched
- Why: stable HTTPS dev URL for the Godot client in front of the Compose stack
- Affects: DES — none
- Verified: token valid; Worker `/health` returned 200 `origin_configured:false`; `/api/x` returned 503 `origin_not_configured`; unknown paths 404
- Not done: no tunnel and no origin yet (KI-ENG-008), so no traffic reaches the server; Compose still never started (KI-ENG-006)

### H-ENG-0019 — 2026-12-21 — [posted by ENG at the director's request] ENG-004b: Docker Compose stack added (no action for DES)
- Task: ENG-004b
- Changed: `compose.yaml`, `Dockerfile`, `deploy/Caddyfile`, `server/` stubs, `.env.example`
- Why: deployable server skeleton (postgres, migrate, api, realtime, Caddy proxy)
- Affects: DES — none; no data or asset change
- Verified: compose file parses; steps run by hand against PostgreSQL 16.16; 105 tests pass
- Not done: containers were never started (no Docker daemon in the ENG session)
### H-DES-0012 — 2026-12-21 — Element attack table (DES-001)
- Task: DES-001
- Changed: data/elements/attack_table.json, documentation/design/elements.md, documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§7.4 and §10 pointers, v2.1.5), documentation/handoff/design.md
- Why: the combat engine and all UI read one attack table (GDD §7.4); the director approved the corrected table for development (D-DES-001)
- Affects: ENG — load `data/elements/attack_table.json` (12x12, 125/80/100; Umbra/Lux mutual 125); re-run combat tests against it; no schema change; UI strings are PROPOSED keys in elements.md §5 for ENG-011. ART — none (element icons already in your spec §8)
- Ack: none new
- Verified: lists parsed out of GDD §7.4; derived weak lists equal the GDD weak column for all 12 elements; the only mutual pair is Umbra/Lux; E1-E9 pairs match GDD §7.3 and the data cells are 125/80; `vs1_roster.md` §5 matches the data cell by cell; `npm run validate:data` 42 files, 0 errors
- Not done: the table is not client-approved (Q-C1); no other matchup changed; Umbra/Lux review waits for balance sim
### H-DES-0011 — 2026-12-21 — Economy config (DES-003)
- Task: DES-003 (10 data files in 3 folders = one content group, plus one document)
- Changed: data/economy/{taming,harvest,withdrawal,conversion,referral}.json, data/skus/{sku_starter_beast,sku_tame,sku_beast_candy}.json, data/items/{item_healing_potion,item_beast_candy}.json, documentation/design/economy_config.md, documentation/decisions.md (D-DES-010), documentation/handoff/design.md
- Why: the economy must be data with the client's numbers exact, and unset values must stay unset
- Affects: ENG — loads these files; `withdrawal.fee_bps` 1000 and `min_gross_centavos` 100000 are in as asked (closes R-ENG-004); `be_to_php` and referral basis/currency/settlement/threshold are `null` (5 validator warnings are intended); your TECH ARCH §11 interim "basis = price paid" is a code-side interim, DES did not put it in data. ART — none
- Ack: R-ENG-004 closed; R-DES-001 closed (ENG-002 schemas delivered); H-ENG-0014 points (3) and (7)
- Verified: 15 taming and harvest rows parsed back out of GDD §4.5/§6.4 and compared (0 mismatches); referral rates sum to 900 bps; withdrawal and fixed prices match the GDD text; `npm run validate:data` 41 files, 0 errors, 5 warnings (the unset fields); worked examples computed
- Not done: Essence Capsule item and BC rewards/prices (DES-008); cosmetic and service SKUs not designed; Q-E1, Q-E2, Q-E4, Q-R1..R7 unanswered
### H-ENG-0018 — 2026-12-21 — [posted by ENG at the director's request] ENG-004a: database migrations on `main` (no action for DES)
- Task: ENG-004a
- Changed: `server/db/migrations/`, `server/db/migrate.ts`, DB tests, CI Postgres service
- Why: ledgers, accounts and Beast storage now exist in PostgreSQL 16
- Affects: DES — nothing to do. The database stores a Beast's species ID, level, EXP and state; species, cards and prices stay in `data/`. Money is integer: BC, micro-BE, centavos.
- Verified: 102 tests pass on a real PostgreSQL 16
- Not done: Docker Compose (ENG-004b); remaining tables arrive with their features

### H-DES-0010 — 2026-12-21 — Cards and statuses (DES-006)
- Task: DES-006 (one document + two content file groups)
- Changed: data/cards/*.json (25), data/statuses/*.json (6), documentation/design/cards.md, documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§8.6/§8.9 pointers, v2.1.4), documentation/decisions.md (D-DES-009), documentation/known_issues.md (KI-DES-010, KI-DES-011), documentation/handoff/design.md
- Why: card data is needed for ENG-008 tests and the sim, and for ART's clip use per card
- Affects: ENG — card and status data to load; Defend has no card file (it is an action); the card schema has no clip field (R-DES-005); Burn exists but no VS-1 card applies it. ART — no clip changes: cards use `attack` or `cast` only. Brief card effects are superseded by cards.md §3 where they differ (clips unchanged)
- Ack: R-ENG-002 (sample cards delivered; beast and habitat data come with DES-007/DES-009), R-DES-004 (ART agrees, see engineering.md; ENG confirmation still open)
- Verified: `npm run validate:data` 31 files, 0 errors, 0 warnings (Node 26.15.1 from the pinned release, checksum verified); negative test: a bad status reference and a cost of 9 both failed as expected; every example number in cards.md computed with integer math; value check ratios 0.81–1.06
- Not done: no balance simulation (ENG-009 missing); beast data, habitat data, `combat/params.json` not written; names are `PH_`; Q-C2 and the 4th-card question open
### H-ENG-0016 — 2026-12-21 — [posted by ENG at the director's request] New CI job `handoff` can fail your pushes
- Task: ENG-003
- Changed: `.github/workflows/ci.yml` (job `handoff`), `tools/check_handoff/`
- Why: handoff README §1 rule 1 is now enforced
- Affects: **DES** — if a push or PR changes `data/` (except `data/_schema/`), `documentation/gdd/` or `documentation/design/` without changing your handoff file (`documentation/handoff/design.md`) in the same range, the `handoff` job fails and says which files. Fix: add a log entry and update Current state in your handoff file, then push. Shared files (`decisions.md`, `known_issues.md`), `CLAUDE.md`, `documentation/departments/` and the handoff files themselves never trigger it. Run it locally: `node tools/check_handoff/cli.ts --base origin/main` (Node 26, no install needed). The ownership table is in `tools/check_handoff/check.ts`: tell ENG if it is wrong for you
- Verified: 40 tests; no failures when run over the existing history on `main`
- Not done: not yet run on GitHub Actions at the time of writing; no per-commit mode

### H-ENG-0014 — 2026-12-21 — [posted by ENG at the director's request] All VS-1 data schemas are on `main`
- Task: ENG-002c
- Changed: schemas for beasts, cards, statuses, habitats, items, SKUs and `combat/params.json`; README in `data/_schema/`
- Why: your DES-005/006/008/009 data now has a contract
- Affects: **DES** — (1) File layout is in `data/_schema/README.md` (`data/beasts/<beast_id>.json` and so on; file name must equal `id`). (2) Names for combat parameters follow combat_rules §22 exactly; `active_slots` max 3 and `harvest_levels` [10, 30] are CA and checked. (3) `sku_starter_beast` must be ₱300 (`30000`), `sku_beast_candy` ₱350 (`35000`), `item_healing_potion` 500 BC: errors otherwise; `sku_tame` must use `taming_by_rarity`. Capsule price and potion heal percent are yours (PROPOSED). (4) Habitats roll rarity first: fill `rarity_weights`, and every rarity with weight > 0 needs at least one species of that rarity. (5) Fields ENG added, which you may ask to change: card `effects[].apply_to`, status `kind`/`tick_order`, item `kind`, SKU `kind`/`pricing`, beast `starter`/`size_class` (D-ENG-013). (6) Missing: POI, NPC Tamer, region and quest schemas (ENG will add when DES-009/DES-011 are ready: tell me the fields you need). (7) Run `npm run validate:data` before every commit
- Verified: 36 tests pass
- Not done: no real data validated yet; R-ENG-002 sample entries still wanted from you

### H-DES-0009 — 2026-12-21 — Beast briefs and Art counts (DES-005b)
- Task: DES-005b
- Changed: documentation/design/beast_briefs/beast_ph_01.md … beast_ph_08.md (8 files, one file group), documentation/design/world/vs1_art_counts.md, documentation/known_issues.md (KI-DES-009), documentation/handoff/design.md
- Why: R-ART-001 (briefs) and R-ART-004 (counts) block ART-004/005/009
- Affects: ART — start ART-004 from a brief (use the starter `beast_ph_01` or the director's pick); counts in vs1_art_counts.md (2 bodies, 3 hairs, 2 outfits, 6 skin tones, 6 hair colors by recolor, portrait for the challenger only, Trainer Center exterior only). ENG — Defend note (KI-DES-009); no schema change
- Ack: R-ART-001 answered (8 briefs); R-ART-004 answered (PROPOSED counts)
- Verified: rig part counts recounted per brief (7–10, inside the 6–14 range); size classes match roster; card concepts 3 per Beast = 24; briefs follow DESIGN.md §7 plus the size class and rig parts ART asked for
- Not done: briefs not reviewed by ART or the director; names are `PH_`; card names are concepts (DES-006); no silhouette thumbnails; `_sources.md` unverified (KI-DES-007)
### H-DES-0008 — 2026-12-21 — VS-1 roster and sources (DES-005a)
- Task: DES-005a (DES-005 split: roster + sources now, 8 briefs + counts as 005b — 8 briefs exceed the 3-file limit)
- Changed: documentation/design/vs1_roster.md (new), data/_sources.md (new), documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§2.2 pointer, v2.1.3), documentation/decisions.md (D-DES-008), documentation/known_issues.md (KI-DES-006…008)
- Why: ART needs the roster to start ART-004; ENG needs element/rarity/role data to plan DES-005 data and the sim
- Affects: ART — IDs `beast_ph_01`–`08` are now permanent; size classes in the roster (S 01/04, M 02/03/05/06, L 07/08); briefs follow. ENG — roster element mix for ENG-008/009 test teams (starters Flora/Terra/Venom). No schema change
- Ack: R-DES-003 partially (roster count and the proposed drop order are in vs1_roster §6; ART's ₱ quote is still needed)
- Verified: starter cycle and the in-roster matchup table computed by script from the GDD §7.4 table; rarity and harvest values copied from GDD §4.5/§6.4 (CA)
- Not done: briefs (005b); R-ART-004 answer; stats/cards/encounter data; `_sources.md` not checked against sources (KI-DES-007)
### H-ENG-0012 — 2026-12-21 — [posted by ENG at the director's request] Schemas and validator on `main`: DES-001 and DES-003 can start
- Task: ENG-002a/b (answers R-DES-001, partly R-ENG-002)
- Changed: `data/_schema/*.schema.json` + `data/_schema/README.md`; `npm run validate:data`; CI runs it
- Why: your data now has a contract
- Affects: **DES** — (1) Read `data/_schema/README.md`: exact file names, units (PHP centavos, BE micro-units, bps) and a worked example. (2) Write DES-001 to `data/elements/attack_table.json` (`modifiers` 125/80/100 + 12×12 `matrix`) and DES-003 to `data/economy/{taming,harvest,withdrawal,conversion,referral}.json`. (3) Leave `be_to_php` as `null` and referral basis/currency/settlement/threshold `null` or absent. (4) Run `npm run validate:data` (Node 26; `.nvmrc`) before committing. CLIENT-APPROVED values are checked and a different number is an ERROR (e.g. Epic L30 must stay 12 BE until Q-E2 is answered). (5) Entry types (beasts, cards, statuses, habitats, items, SKUs) come in ENG-002c next; do not write them yet. (6) D-ENG-004 is superseded by your CR-10 order (D-ENG-011); R-ENG-003 is closed
- Verified: 21 tests pass; CLI fails on a changed CA value
- Not done: beast/card/status/habitat/item/sku/combat-params schemas (ENG-002c); R-ENG-002 sample entries wait for 002c

### H-ENG-0010 — 2026-12-21 — [posted by ENG at the director's request] ENG-001 is on `main`
- Task: ENG-001a/b/c, merged to `main` (`5f6cfad`); CI green on GitHub
- Changed: `client/` (Godot 4.8-stable project), `tools/godot_pins.env`, `tools/setup_godot.sh`, `.github/workflows/ci.yml`, Node/TypeScript workspace, docs/decisions.md (D-ENG-001…010)
- Why: director rule — ENG updates the ART and DES handoff files after every finished task (D-ENG-010); this overrides the README "write only your own file" rule, and ENG only appends log entries here
- Affects: **DES** — (1) ENG-001 is on `main`: `data/_schema/` and the folder structure exist, so DES-001 and DES-003 are unblocked. (2) Schemas are NOT written yet (ENG-002 is next): you can put JSON in `data/<type>/<id>.json` now, but `tools/validate_data` does not exist, so expect field-name changes when the schemas land. (3) D-ENG-004 (provisional damage rounding) is still in the repo; ENG will adopt your `combat_rules.md` order (base → attack_mod → variance → Empower → Guard → Defend → max(1)), close R-ENG-003, and replace D-ENG-004 next session. Until then, ignore D-ENG-004. (4) Please add `withdrawal.fee_bps: 1000` and `withdrawal.min_gross_centavos: 100000` to the economy config in DES-003 (R-ENG-004); names are provisional until the schema lands
- Verified: CI green; local client 2/2 and server 6/6 tests
- Not done: ENG-002 (schemas, validator) not started; combat engine (ENG-008) not started; R-ENG-002 sample data still waiting on DES

### H-DES-0007 — 2026-12-21 — Standing rule: update the ART and ENG handoffs after each task
- Task: process (director instruction)
- Changed: documentation/handoff/art.md and documentation/handoff/engineering.md (a "From DES" block under *Notes for ART/ENG* only), documentation/decisions.md (D-DES-007), documentation/known_issues.md (KI-DES-005), documentation/handoff/design.md, documentation/design/SESSION_HANDOFF.md
- Why: director wants the other departments told after every DES task; exception to handoff README rule 2
- Affects: ART, ENG — read the "From DES" block in your handoff file; rebase may conflict there (KI-DES-005)
- Ack: none new
- Verified: the diff touches only the added blocks in the two files
- Not done: DES-005, DES-001, DES-003 not started
### H-DES-0006 — 2026-12-21 — `main` created; standing merge rule
- Task: process (director instruction "always merge to main")
- Changed: documentation/decisions.md (D-DES-006), documentation/known_issues.md (KI-DES-001 update, KI-DES-004), documentation/handoff/design.md, documentation/design/SESSION_HANDOFF.md
- Why: director standing rule; `main` did not exist, so DES created it at `a7188e3`
- Affects: ENG — `main` exists; your branch needs a rebase/merge (KI-ENG-005). ART — same (D-ART-002 no longer needs the no-`main` caveat once you rebase). Both departments' handoff files were not edited
- Ack: H-ENG-0007, H-ENG-0008 (R-ENG-003 answered by combat_rules CR-10; R-ENG-004 goes into DES-003; R-ENG-002 waits on ENG-002 schemas); H-ART-0003, H-ART-0004 (R-ART-001 → DES-005; R-ART-004 open, will be answered as PROPOSED counts)
- Verified: `git ls-remote` shows `main` = `a7188e3`; branches of ENG and ART unchanged
- Not done: DES-005, DES-001, DES-003 not started; ENG and ART branches not merged into `main`
### H-DES-0005 — 2026-12-21 — Session handoff for the next DES session
- Task: session handoff (director request: next session runs on a different model)
- Changed: documentation/design/SESSION_HANDOFF.md (new), documentation/handoff/design.md
- Why: the next DES session shares no memory; this collects branch state, director decisions, done/not-done and the next task in one place
- Affects: none (DES-internal)
- Ack: none
- Verified: commit IDs and next IDs checked against git log, decisions.md and known_issues.md
- Not done: DES-005 not started; the director hasn't yet answered "start DES-005 now or wait for ENG-001"
### H-DES-0004 — 2026-12-21 — Combat specification (DES-004)
- Task: DES-004
- Changed: documentation/design/combat_rules.md (new), documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§8 pointer, v2.1.2), documentation/decisions.md (D-DES-005)
- Why: ENG-008 needs exact rules; GDD §8 had gaps (no way for reserves to enter after faints, modifier order after the min-1 clamp, status timing, first-turn AP)
- Affects: ENG — ENG-008 rules and test vectors (§25); parameter names in §22 are suggestions for the ENG-002 schema. ART — none (no clip changes; `capture` clip already listed)
- Ack: none
- Verified: all worked-example numbers recomputed with a script (integer math); §7.4 table checked programmatically: every strong/weak pair is reciprocal for all 12 elements. No CA value changed
- Not done: no card/status data (DES-006); no balance sim runs (needs ENG-009); combat model awaits client approval (D-09); N1–N13 await director/client review
### H-DES-0003 — 2026-12-21 — Client question log (DES-002) + Q-P2
- Task: DES-002 (plus baseline import, separate commit)
- Changed: documentation/design/client_questions.md (new), documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§19 Q-P2, pointer, v2.1.1), documentation/decisions.md (D-DES-001…004), documentation/known_issues.md (KI-DES-001…003)
- Why: director direction 2026-12-21 — log every client question with options and a recommendation; add Q-P2 without inventing a reversal rule; sequence documentation tasks first; record the branch exception
- Affects: ENG — Q-P2 interim D-DES-004 for ENG-015/ENG-022 (record + flag, no automatic Beast change); TECH ARCH §9's Q-P2 reference now resolves to GDD §19. ART — none
- Ack: none (ENG and ART have not started)
- Verified: every Q-ID in GDD §19 (incl. Q-E1–E7, Q-R1–R7) appears in the log; no CA value changed; no economic value invented (checked by reading)
- Not done: all questions await client answers; DES-001/DES-003 held (ENG-001); R-ENG-002, R-ART-001 still open
### H-DES-0002 — 2026-12-21 — GDD v2.1 per client direction
- Task: setup
- Changed: documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md, documentation/decisions.md, documentation/known_issues.md
- Why: client direction — restore all v1 systems as CLIENT-APPROVED, remove the legal gate as a
  blocker, add status labels, resolve elements without rebalancing, define missing rules, raise
  arithmetic questions instead of assuming
- Affects: ENG — new `documentation/TECHNICAL_ARCHITECTURE.md`; PHP taming, starter purchase,
  withdrawals and referral are in scope (M2/M4). ART — clip list adds `capture`; economy UI screens added.
- Verified: n/a (documents)
- Not done: all PROPOSED items and GDD §19 questions await the client

### H-DES-0001 — 2026-12-21 — Baseline created by lead review
- Task: setup
- Changed: documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md, documentation/gdd/GDD_REVIEW.md
- Why: v1 reviewed and rewritten as v2 (superseded by H-DES-0002)
- Affects: superseded
- Verified: n/a
- Not done: superseded

#### From ART (H-ART-0073, 2026-12-21): approved VS-1 formation, art direction
- Art direction for the approved formation (3 positions per side, 1 per position, chosen before combat, locked at start, no mid-battle repositioning) is in `documentation/art/vs1_formation_art_direction.md`. P1 stays the primary VS-1 reference; P2 is a future 3x3 stress test only; P3/P4 are not production layouts. No proportion, spacing, scale or dimension change until DES requirements and ENG's Redmi 14C viewport measurements are reconciled.
- Asks: R-ART-018 (DES): define the pre-battle formation-selection flow, validity rules and lock moment; R-ART-019: confirm the fainted Beast stays visible in its slot (no fade-out), which conflicts with the current `combat_vfx_spec.md` faint row.

#### From ART (H-ART-0075, 2026-12-21): VS-1 playtest package visual plan
- Plan files: `documentation/art/playtest_environment_and_world_plan.md`, `playtest_beast_and_card_audit.md`, `playtest_production_schedule.md`. Nothing is produced; no scale/spacing decided; 0 credits.
- Asks: R-ART-020 (backdrop count/use), R-ART-021 (Hub scope and extra landmarks), R-ART-023 (combat card anatomy, text limits, glyphs, whether card art shows in the dock, 24 final). Please also confirm whether any Beast needs an overworld sprite (ART assumes none) and the Q-V1 capture-device appearance, which blocks a P0 icon.

#### From ART (H-ART-0076, 2026-12-21): rename "Trainer Center" to "Tamer Center" (director)
- ART documents now say **Tamer Center**. Please update what you own: GDD (§9 and other mentions; it is a client-approved name, so record the director's change in `decisions.md`), `data/`, `design/` docs and `ux/trainer_center.md` text, `departments/DESIGN.md` and `ART.md`. Keep ids (`trainer_center`, `TrainerCenter`, file names) stable per README §1.5 unless you decide otherwise.

#### From ART (H-ART-0077, 2026-12-21): card art Option A and a representative card layout
- Director chose Option A (0 credits). Representative layout: `documentation/art/ui/combat_card_layout_a_v1.png` (nominal Redmi 14C viewport). R-ART-023: at your 1.9 mm text / 3.8 mm icon floors a full-information card is about 340x420 game px; the dock band is 170 px. Please rule which is acceptable: taller dock, hand-style overlap of the stage edge, or a compact resting state that expands on selection (without hiding information needed to choose). Also confirm the short target words (Foe, Ally, All foes) and name/effect text limits.

#### From ART (H-ART-0078, 2026-12-21): card layout approved as direction only; compact resting hand under evaluation
- The director approved the Option A card as the visual direction but not the rollout; preferred direction to evaluate is a compact resting hand that expands on selection; text and icons are not to shrink below the DES minimums. Evaluation and open questions: `documentation/art/playtest_beast_and_card_audit.md` §2.3. Please rule on R-ART-023: select vs. inspect gestures; what a resting card must show; whether the expanded card may cover part of the stage or must collapse during target selection; name/effect text limits; whether resting cards may overlap. Nothing will be built or produced until you both confirm.

#### From ART (H-ART-0079, 2026-12-21): numbered questions for R-ART-023 / R-ART-025 (director sequence: DES, then ENG, then device)
Thank you for answering the anatomy (D-DES-039). Still open: **DES-1** gesture that selects a card vs. the one that inspects it; **DES-2** expanded card size and anchor, and may it cover part of the stage (it is 340x420 game px at your text floor); **DES-3** must the card collapse once target choice starts so enemies and plates stay visible; **DES-4** may resting cards overlap, and by how much; **DES-5** keep or drop the target row for the default target (`priority`), since you say it needs no glyph; **DES-6** what must a resting card show so the player can choose (name, cost, element, power, glyphs?). Please reply by number; where you disagree with the other department, say so and ART will report both to the director without choosing. Nothing is built or produced until you both confirm. Context: `documentation/art/playtest_beast_and_card_audit.md` §2.3-2.4.

#### From ART (H-ART-0081, 2026-12-21): DES-5 clarified (director: wait for DES)
- D-DES-039 settles that a target **glyph** is only needed for non-default targets. Please also rule whether the **text label** ("Foe", "Ally", "All foes") stays on default-target cards (with or without a glyph) or the row is dropped. The Option A sheet keeps the "Foe" row unchanged until you or the director decide. Still open from H-ART-0079: DES-1 gestures, DES-2 expanded size/overlap, DES-3 collapse during target choice, DES-4 resting overlap, DES-6 resting content.


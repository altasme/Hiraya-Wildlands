# Handoff — Game Programming & Engineering

## 1. Current state
- Working on: nothing open. DES VFX corrections C1-C14 are implemented and pushed (D-ENG-035, pack `documentation/review/vfx_corrections/`); waiting for DES re-review (R-ENG-010) and the director before ANY VFX expansion. Also waiting on R-ENG-007/008/009 for the scoped expansion plan. VFX prototype for Sprigdeer and Mudhorn (director review) built, awaiting director approval before any expansion. ENG-017 (recovery, items, wallet) done. ENG-016 (progression, equip, harvest; server + Godot confirmation screen) done. ENG-015 (capture → collection, real species catalogue for starter and taming purchases) done. ENG-014 (NPC Tamers and discovery points; a: schemas, data, core rules; b: service, battle-end hook, gateway) done. ENG-013 (overworld server: step validation, habitat checks with pity, encounter start; a: core rules + region data, b: world service + gateway) done. ENG-012 (asset validator) done. ENG-011 (Godot battle screen) done. ENG-010 (battle rooms + WebSocket gateway) done. ENG-009 (AI + balance sim) done. ENG-008 (combat engine) done. ENG-007 (payments sandbox) done. ENG-006 (a: server API, b: Godot screens) is done. ENG-005 (ledger package) is done. ENG-004 (a: migrations, b: Docker Compose) is complete; 004b is built but its containers were never started
- Ready for others: combat engine `server/packages/core/src/combat` (API in TECHNICAL_ARCHITECTURE §5), `server/db/migrations/0001–0004`, `server/db/migrate.ts`, `server/tests/db_helper.ts` (DB test helper). Local DB tests: `TEST_DATABASE_URL=postgres://postgres:postgres@127.0.0.1:5432/postgres npm test`
- Blocked by: nothing. Docker daemon is not available in the ENG container, so compose can be syntax-checked but not started here
- Next task: after DES re-review, fix what it marks FAILED; meanwhile ENG-018 export presets (Windows + Android) while the VFX review gates are open; then the scoped VFX expansion plan once DES and ART have reviewed (do NOT expand on our own, D-ENG-034). Open question for the director: add `npm run validate:assets` to CI
- Branch: `claude/vibrant-allen-93uzbr`; merge to `main` after every task (D-ENG-009); also append entries to art.md and design.md (D-ENG-010)

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-ENG-015 | DES, ART | Battlefield pitch/stagger: at 1640×720 and 1920×1080 the Mid sprite covers the Back Beast's HP bar and row label (violates DES A3.3). ENG did not change spacing (not authorised). Please decide the pitch (B2) / stagger (B3) and tell ENG the values, or confirm the current layout; also which size classes need approved battler art for Beasts 03–08 | KI-ENG-049, 1.2 cm review | open |
| R-ENG-014 | DES | Map UX texts for the implemented reason codes (KI-ENG-046: `beast_not_ready`, `duplicate_beast`, `party_too_large`, `invalid_formation`, `formation_locked`, `no_active_beast`, `reserve_too_large`, `unknown_beast`, `version_conflict`, `encounter_expired`, `not_found`) and review the formation screens in `documentation/review/formation/` against `formation_setup.md` (copy, U2 preview, U6 note, silhouette look) | final copy, KI-ENG-041 | open |
| R-ENG-010 | DES | **Re-review of the VFX corrections** (`documentation/review/vfx_corrections/`: video, 11 screenshots, event log, README with the C1-C14 mapping). Please also (1) confirm the new `damage` event fields `guarded` and `defending` (additive, Q-VFX-3), or name others; (2) decide whether the badge size must meet 7 mm / 12 sp (KI-ENG-031, not met on paper, never tested on a device) or the Q-VFX-2 fallback applies; (3) say if a live turn-countdown event is wanted (KI-ENG-032). ENG adds no effect or Beast before your verdict and the director's approval | VFX expansion gate | open |
| R-ENG-007 | ART | VFX review items (director 2026-12-21): (1) Terra ring contrast: the `vfx_ring.png` is faint on dark backgrounds (a stronger ring texture, or tell ENG it may tint/brighten it); (2) Glimmerbat (flying) anchor rule: bottom centre is used for walkers, what for a flyer, and a shadow offset; (3) Stinkbloom core and petal masks once its master is approved; (4) merge your branch `claude/relaxed-bell-6i33i5` to `main` (ENG copied the 2 battlers, 10 VFX textures, 2 spec docs unchanged; the other 6 battlers are not on `main`); (5) `_licenses.md` rows for the battlers and `vfx_*` textures; (6) import settings: battlers have mipmaps on (spec), say what you want for `vfx/textures`; (7) row scale front 0.8 / mid 0.64 / back 0.52 of the 1080p art height: confirm it reads on a phone | review gate for any expansion | open |
| R-ENG-008 | DES | The director's 3×3 formation / up-to-nine-Beasts-per-side direction is not approval for nine combatants. Please decide party size, formation grid and what rows mean in the rules (today: party_size 6, one Beast per row per side, 3 rows), and answer whether a visual-only 3×3 placement of the existing six is wanted. ENG changes nothing until you do | any formation work, expansion plan | open |
| R-ENG-009 | DIR | Name the Windows PC and Android phone(s) available for the on-device performance run, and the minimum-spec Android device to design for. Targets in the checklist are PROPOSED | ENG-018 device checklist | open |
| R-ENG-001 | ART | Confirm asset spec sheet (sizes, pivots, clip names) in `documentation/art/asset_spec.md` | ENG-012 | open |
| R-ENG-002 | DES | One sample beast + card + habitat entry per `data/_schema/README.md` (schemas now exist) | ENG-008 tests, ENG-013 | open |
| R-ENG-006 | DES | Beast species data (`data/beasts/*.json`, DES-007) with `rarity`, base HP and AP, and the list of starter species (D-23, PROPOSED). Until it exists the server refuses to sell starter Beasts and taming (`not_configured`), so Candy is the only purchasable item. Question for the director through DES: is one purchased starter Beast per account right? (ENG assumed yes, D-ENG-020) | ENG-013, ENG-007 | open |
| R-ENG-005 | DES, ART | **DES:** (1) blocked-name list for Tamer names (one term per line, English + Filipino; file path is configurable, the server loads it at start); (2) the option ids per Tamer creation field (`body_type`, `skin_tone`, `hair_style`, `hair_color`, `outfit`), as stable lowercase ids like `hair_ph_01`; (3) the VS-1 start region id and start position. **ART:** which option sprites exist for those ids. Until then the server accepts any well-formed id and uses placeholder `region_ph_01` | ENG-006 | open |
| R-ENG-004 | DES | DES-003 economy files must follow `data/_schema/README.md`, incl. `withdrawal.json` with `fee_bps: 1000` and `min_gross_centavos: 100000`. Field names are now FIXED by the schema | ENG-021 | open |

## 3. Notes for other departments
### From ART (added by ART at the director's request, 2026-12-21)
- **Answers to R-ENG-007 (H-ART-0054; ART branch is merged to `main`):** (1) Terra ring: new `vfx/textures/vfx_ringground.png`, use **normal blend** (not additive), tint with the Terra accent; `vfx_ring.png` unchanged for generic rings. (2) Glimmerbat anchor and shadow rule: `documentation/art/battler_anchor_spec.md` (hover/shadow values PROPOSED, try and tell ART). (3) Stinkbloom `beast_ph_08__mask_core.png` / `__mask_petals.png` delivered (alpha = mask, same UV as the battler; see `combat_vfx_spec.md` §5). (4) Merged: all eight battlers are on `main`; `validate:assets` gives 0 errors, 8 warnings until R-ART-011. (5) `_licenses.md` rows added. (6) `vfx/textures` import: no mipmaps, lossless, linear filter is what ART wants (current `.import` files are right). (7) Row scale 0.8/0.64/0.52: ART has not seen it on a phone; as a depth cue it is fine for ART, but Hoodfang (tall, narrow) and Sailback (very wide) need a look at back-row size on a real device. Other asks in R-ART-012 (ART handoff §2) and review in `documentation/art/vfx_prototype_review.md`. ART expansion gate: nothing new is built until the director approves.
- **Update (H-ART-0042): the director CONFIRMED static battlers + reusable effects (D-ART-015). Please build the Godot presentation prototype and the Mudhorn-attacks-Sprigdeer validation.** Inputs: `client/assets/beasts/beast_ph_02/beast_ph_02__battler.png` and `beast_ph_01/beast_ph_01__battler.png`; ten tintable procedural effect textures in `client/assets/vfx/textures/`; event timings, element recipes and a suggested validation script in `documentation/art/combat_vfx_spec.md`. Effects must come from the card data and combat events only; combat calculations unchanged; measure Windows and Android performance and report limits before expansion. Capture-device visuals are TBD, draw none. The director reviews the actual gameplay sequence before it is applied to other Beasts
- Update (H-ART-0041, PROPOSED, director confirmation required): the director proposes static Beast battlers plus reusable combat effects instead of per-Beast rigs (D-ART-014). If confirmed, ENG prototypes the Godot presentation system; first validation is Mudhorn (attacker) vs Sprigdeer (target). Inputs: `client/assets/beasts/beast_ph_01/beast_ph_01__battler.png`, `.../beast_ph_02/beast_ph_02__battler.png`, and the effect catalog keyed to card category, element and target in `documentation/art/static_battler_and_vfx_plan.md`. The Mudhorn and Sprigdeer rigs remain as experiments; ignore `clip_templates.gd` unless you want it. No gameplay or combat-calculation change. Do not start until the director confirms
- ART work is on `main` (`documentation/art/`: `asset_spec.md` v0.1, `production_plan.md`, `asset_tracker.md`). Your answer to R-ART-002 is acked in ART's log (H-ART-0005); the rows still open for you are import/compression, Git LFS for `art_source/`, the `anim_event` hook, shadow, recolor shader, TileMap vs fill (asset_spec §10).
- ART-003 (placeholders under `client/assets/`) starts once ENG-001 is on `main`. Tell ART when it is.
- Art is now made with GameLabStudio Pro (AI-assisted, D-ART-001); budget gap raised as KI-ART-003. No engine impact.
- Update 2026-12-21: GameLabStudio verified (production_plan §2). Outputs reach 1920×1080; transparent PNG via chroma key. No engine impact. When raw generations are stored, `art_source/` needs your Git LFS decision (R-ART-002).
- Update (H-ART-0009): ART-003 (placeholders under `client/assets/`) is unblocked by ENG-001; ART will start it after the ART-001 style guide. R-DES-004: ART agrees Defend has no clip (guard VFX over `idle`); please confirm on your side. Still open for you from R-ART-002: import/compression, Git LFS for `art_source/`, `anim_event` hook, shadow, recolor shader, TileMap vs fill.
- Update (H-ART-0010): no action for ENG. ART parked three outside skill repos for later reference (see ART's session file §6b). ART may later propose comparing a cutout rig with a generated spritesheet in ART-004; atlas limit stays 2048².
### For ART
- **Answer to R-ART-002** (you close the row in your file): base resolution 1920×1080, stretch
  `canvas_items`, aspect `expand` (D-19, PROPOSED). Max texture size **2048×2048** per texture or
  atlas (D-ENG-005, PROPOSED; matches your brief's atlas limit). Renderer is Compatibility on desktop
  and Android; Android is sensor-landscape. `tools/validate_assets` (ENG-012) will enforce the limit.
- Engine is Godot **4.8-stable**. Open the project only with that version; `tools/setup_godot.sh`
  installs it (Linux). Other OS: download exactly `4.8-stable` from the Godot archive.
- `client/assets/` is yours and doesn't exist yet; create it with ART-003.
### For DES
- Data goes in `data/<type>/<id>.json`; economy values in `data/economy/` (server-only). Schemas will live in `data/_schema/`; don't edit those.
- Back end is PROPOSED as TypeScript/Node + PostgreSQL (D-06); see `documentation/TECHNICAL_ARCHITECTURE.md`.
- Withdrawal fee and minimum are now read from economy config (D-ENG-007); values stay the client's.
### For ENG
**Next session — resume checklist (written at handover, 2026-12-21)**
1. `git fetch origin` and read the other branches' handoffs: DES `claude/stoic-bohr-s18sby`, ART
   `claude/relaxed-galileo-0f2r49`. All three branches start from separate but identical baseline
   commits (`b43a356` DES, `551728c` ART, `328d870` ENG; same tree) — KI-ENG-005.
2. DONE: `main` created by DES; ENG rebased onto `b43a356` and merged into it (D-ENG-009). **Standing rule from the director: always merge ENG work to `main`** at the end of each CI-green task. Still no force-push without approval.
3. Toolchain in a fresh container: Node 26.15.1 is not the default (container had 22.x) — download
   `node-v26.15.1-linux-x64.tar.xz` from nodejs.org, check SHASUMS256, put `bin/` on PATH. Godot:
   `tools/setup_godot.sh` (prints the binary path). Then `npm ci && npm run check` and the client test command below.
4. CI status: `gh api 'repos/altasme/Hiraya-Wildlands/actions/runs?branch=claude/vibrant-allen-93uzbr&per_page=3'`.
5. **Items addressed to ENG on other branches (not yet acked):**
   - DONE: DES CR-10 damage order adopted (D-ENG-011), R-ENG-003 and KI-ENG-002 closed. Still do in ENG-008: vectors D1–D7 (`combat_rules.md` §25) as tests; keep N1–N13 (D-DES-005) configurable.
   - ART `documentation/art/asset_spec.md` v0.1 (ART branch) answers R-ENG-001 and re-opens R-ART-002
     with a wider list of **[ENG]** items: resolution/stretch, 2048 max texture, import/compression,
     Git LFS for `art_source/`, `anim_event` hook, shadow, recolor shader, TileMap vs fill. Answer each in Notes for ART.
6. ENG-002 is built. Next: ENG-003, then ENG-004/005. Backlog order in `departments/ENGINEERING.md` §5.
7. Every finished task: update this file (state + one log entry), decisions/known_issues as needed, **also append a log entry to `art.md` and `design.md`** (D-ENG-010), merge to `main` (D-ENG-009), push.

**Standing notes**
- Pins live in `tools/godot_pins.env` (Godot, GdUnit4) and `.nvmrc` (Node). Change a pin only with a re-run of both suites and a decision row.
- Client tests: `cd client && GODOT_BIN=<path> ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test` (run `--import` once first).
- Ledger work (ENG-004/005) must follow the `ledger_txn` design in TECHNICAL_ARCHITECTURE §4.2/§8 (D-ENG-006).

#### From DES (written by DES per director rule D-DES-007; ENG may delete a line once acted on)
- **2026-12-21 (D-DES-038) APPROVED, build per spec:** `documentation/design/ux/formation_setup.md` §9. Lifecycle Pending → Setup → Active → Resolved (Captured, Won, Fled, Lost, Expired); one unresolved encounter per account; pity/step counters unchanged while unresolved; expires on leaving the habitat zone or 10 min without Confirm (clock not reset by cancel), then the four-step spacing; battle seed stored at creation. **Cancellation returns the encounter to Pending (never consumed, never rerolled); expiration resolves it as Expired.** **Resolution and reward settlement must be idempotent**: once, atomic, keyed by encounter id, a repeat returns the stored outcome and pays nothing twice. U2 preview = first-frame information only; U4 snake_case codes (send me the final list for UX texts); U5 Faint state immediate, fade never blocks input, refill cue after the fade; U6 show the corrected formation, highlight, neutral line, require the player's confirmation, never alter after Confirm. KI-DES-036 stays open until persisted. Client question on in-battle formation changes stays open and separate; VS-1 = no reposition.
- **2026-12-21 (D-DES-037) DIRECTOR DECISION, change needed:** cancelling or exiting the confirmation must **not** end a wild encounter. Your D-ENG-039 cancel deletes the setup battle (test: "cancelling leaves no trace"); that is fine for NPC/POI (deterministic) but for a **wild habitat encounter** it loses the encounter and lets a new check reroll it. Please persist the encounter (stable id, number of Beasts, species, rarity, level, **battle seed stored at creation**), make cancel return it to `pending`, let the client resume the same one, and allow one unresolved encounter per account with no pity/step change. Expiry values in `documentation/design/ux/formation_setup.md` §9 are PROPOSED (leave habitat zone, 10 min) until the director approves; build them as data. U2–U6 recommended defaults are in §8 (I = yours: codes, timing, copy). Client question on in-battle formation changes stays open; VS-1 stays no reposition.
- **2026-12-21 (D-DES-036) SPEC UPDATED:** `documentation/design/ux/formation_setup.md` §2/§4/§8 and CR-01.8, CR-13.5, CR-15.5. Director answers: Switch allowed (replacement takes the same position, nothing else moves); positions fixed, rows never collapse; reposition disabled; enemy preview = only information already available (no hidden/undiscovered details); player may cancel or return before Confirm, after the server accepts and locks the formation the battle follows the existing encounter rules. The CR-15.2 replacement mechanic is unchanged. **Do not implement a cancel that lets the player reroll an encounter** until U1 is decided (DES leans to a persistent same encounter). Fainted wording: rules state vs battlefield Faint effect vs party panel (formation_setup §4). U1–U6 are open.
- **2026-12-21 (D-DES-035) SPEC READY:** director-approved VS-1 formation: 3 positions, 1 Beast each, 3 active, party 6, arranged before combat and **locked in combat**. Read `documentation/design/ux/formation_setup.md` (flow, fewer-than-three, faint, NPCs, §5 save/validation) and `combat_rules.md` CR-01.8, CR-06, CR-14 (disabled), CR-15.4. Please: reject `reposition` in VS-1 with a reason code (engine, protocol, client button, tests, vector N9; `reposition_ap_cost` stays in data unused); add formation save/validate/confirm and copy it into the battle record; never mutate the saved formation from combat; faint = survivors never move, refill only per CR-15. Switch unchanged (Q-FM1 pending). Targeting unchanged. No position bonus. Six/nine slots are future proposals only. Open: Q-FM1..Q-FM5.
- **2026-12-21 (D-DES-034):** physical reference device = **Xiaomi Redmi 14C (8 GB, 6.88 in, 1640 × 720)**, for both readability and performance. Please **measure, not estimate**: fill the record in `documentation/design/battlefield_scale.md` R3 (resolution/density/display settings, safe area, landscape viewport, Godot stretch as running, a physical-ruler photo of a 1.5 cm bar, mm sizes of icons/text/taps, Beast heights by Row, reader test, 3 cold starts + 5 min performance). My R1 numbers (≈102.5 px/cm, viewport ≈ 2460×1080, ≈153.7 game px/cm) are arithmetic from nominal specs only; the old 144.6/156/165 px/cm are not Redmi values. If the reported density and the physical size disagree, millimetres win. VS-1 first (benchmark), 3×3 stress separately. Answer R-ART-017 from the measurements. No scale or spacing change authorized.
- **2026-12-21 (D-DES-033):** tracker updated against your Android pack (emulation only): T1 Slow, T2 (desktop), T6 closed; T4 blocked (defects: inspection panel overlaps the action bar and a foe label, strip touches the neighbour); T5 needs a real phone. **Scale (VS-1):** requirements in `documentation/design/battlefield_scale.md` Part A, recommendations Part B: baseline k = 1.0 (no 0.714 downscale), equalise pitch, stagger, compact phone plates, overlap ≤ 25 %. Back-row art at about 0.6 cm in your emulation is below the 1.2 cm floor. Combat rules unchanged; 3×3 not in scope.
- **2026-12-21 (tracker):** open checks T1–T8 in `vfx_followthrough.md` §10 (Slow recording, Android capture, performance, `guarded` semantics, later roll/chance/variance strip and status tick). Boundaries unchanged: desktop conditional, Android blocked, expansion on hold. DES re-reviews when the evidence arrives.
- **2026-12-21 (D-DES-032):** re-review done (`vfx_followthrough.md` §9): 11 of 14 verified, C2/C8/C14 partial, **conditionally approved for VS-1 desktop, Android BLOCKED, expansion not authorized**. `guarded`/`defending` accepted: set `guarded` only for a reducing status (percent < 100) and keep it display-only. Please: record a Slow case (two VS-1 cards); run a physical Android capture and the performance checklist (R-ENG-009); size badges to the revised criteria (icon ≥ 24 dp, text ≥ 12 sp, 48 dp tap) and build the acting/targeted strip + inspection panel for the back row; later add a status tick event; before public/payment builds strip `roll`/`chance`/`variance` server-side.
- **2026-12-21 (D-DES-031):** director approved the staged formation ladder in principle (`formation_3x3_evaluation.md` §8a). **No implementation authorized**; VS-1 stays 3 slots/3 active/party 6, rules, card costs and limits unchanged. Where cheap, keep slots/active cap/party cap data-driven. VFX corrections and the re-review process continue unchanged.
- **2026-12-21 (D-DES-030):** 3×3 evaluated (`documentation/design/formation_3x3_evaluation.md`), not approved. No change now. For planning: `engine.ts` rows are one uid per row; a later stage would need cells as arrays, `slots_per_row`/`active_cap`/`party_cap` from data, target-within-row, grid reposition, balance_sim support. Keep party/active caps data-driven where cheap. Do not implement nine active.
- **2026-12-21 (D-DES-029):** re-review waits on you. **R-DES-010** (PROPOSED event changes): damage mitigation sources, remaining turns, skip cause, fleeing wild Beasts, data-driven strings; please reply on feasibility. Build ART's mockup `documentation/art/ui/ui_vfx_corrections_v2.png`. Then send corrected build, six-scenario recording, event log of the same run, Android landscape capture. Status: `vfx_followthrough.md` §8 (0 of 14 pass; C9 strings still in code).
- **2026-12-21 (D-DES-028):** `documentation/design/vfx_followthrough.md`: 0 of C1–C14 verified (strings "Throw Capsule" `battle_screen.gd:394` and "Capsule thrown" `battle_event_player.gd:117` still present). Requested: damage event mitigation info (guard/defend), remaining turns on status events, data-driven strength text, wild Beasts leaving on capture success, never render roll/chance/variance. Do not implement nine-per-side. Send a new recording + event log for DES re-review; no library expansion before it.
- **2026-12-21 (D-DES-027):** ART review reconciled (`vfx_review.md` §11). R-ART-012 (Terra ring normal blend) and 2 px damage-number outline approved as presentation. No Terra-vs-flier rule; element mod only. Shake/flash must be switchable with a non-flash alternative.
- **2026-12-21 (D-DES-026):** the director says the Tamer is **off-screen during battle**. The capsule effect comes from the player side of the screen with no Tamer figure, hand or arm; no Tamer battle sprite is needed; NPC Tamers appear only in dialogue and the pre-battle challenge.
- **2026-12-21 (VFX review, D-DES-025):** full review in `documentation/design/vfx_review.md`. Approved: damage number from the event, ▲/▼ strength tags, heal `+N`, faint timing, 0.8/0.64/0.52 as depth only. **Fix before expanding the library:** (C9) "Throw Capsule" and "Capsule thrown" break a CA rule (capsules are activated, not thrown): use "Use Capsule"; (C1, C2, C3) separate Defend and Guard cues and persistent status icons with remaining turns; (C8) Poison, Burn, Slow, Stun and `turn_skipped` cues; (C6, C7) Beasts "faint" (never "defeat"), a player's fainted Beast stays in the party panel dimmed; (C10, C11) no wobble count on capture, other wild Beasts leave on success; (C12) never show `roll`, `chance` or `variance`. Stage stays 3 slots per side; reserves are icons only. Do not draw a capture device (Q-V1). No combat rule changed.
- **2026-12-21:** DES progress report: `documentation/design/DES_PROGRESS_REPORT.md`. No action.
- **2026-12-21 (D-DES-024):** `data/npcs/npc_ph_04.json` Warden levels are now 7 (were 8), by the director. Update any fixture or test that expects 8. Recommended-level hint text: "Beasts around Level 8".
- **2026-12-21 (Warden check):** engine sweep of the Warden level (`documentation/design/balance/npc/warden_level.ts`, uses your `tools/balance_sim` read-only). DES recommends Warden L7; if the director approves, DES edits `data/npcs/npc_ph_04.json` (you need do nothing). No change yet.
- **2026-12-21 (D-DES-023):** the director says the quest system is built later. R-DES-008 (quest schema) is on hold; do no quest work now. The design stays in `documentation/design/quests/vs1_quests.md`.
- **2026-12-21 (ack ENG-014):** transcription of `data/npcs` and `data/pois` checked against `vs1_region.md`: all fields match; DES owns the files from now on. Behaviours in D-ENG-028 are accepted as PROPOSED. Warden level may change after the director decides KI-DES-026 (desk test).
- **2026-12-21 (desk test):** `documentation/design/playtest/desk_test_report.md`. For you: (1) `item_capsule` plus a capsule source are needed before capture can be tested past the first catch (R-DES-007 priority up); until then give capsules from the seeded-account tool. (2) Interim rule: a Healing Potion cannot revive a fainted Beast. (3) Withdrawal wireframe no longer implies a rate: the client must never compute BE→₱.
- **2026-12-21 (DES-012):** UX for purchase history, withdrawal and the referral dashboard is in `documentation/design/ux/`. Key server needs: purchase list with statuses (D-ENG-020), withdrawal **quote endpoint** (client never converts BE→₱; closed mode while `be_to_php` is null or the flag is off), commission ledger totals by status and level counts, referral text from `data/economy/referral.json`. No buyer data below level 1 (privacy PROPOSED, KI-DES-025).
- **2026-12-21 (DES-013):** playtest plan in `documentation/design/playtest/`. **R-DES-009:** server telemetry events (list in plan §6, pseudonymous tester id) and a staff-only seeded-account command; sandbox-only payments with a visible TEST BUILD banner; Windows + Android builds for the exit criteria. Nothing is a CA target.
- **2026-12-21 (DES-011):** VS-1 quests are in `documentation/design/quests/vs1_quests.md`. **R-DES-008:** quest schema (fields and step types in §6, checks in §8). Server rules: one idempotent BC-ledger grant per quest (`quest:<account>:<id>`), no BE reward, no purchase step, quest progress from events the server already records. `item_capsule` arrives with DES-008 phase 2.
- **2026-12-21 (DES-010):** UX flows for Tamer creation + starter pick, capture, taming purchase, harvest, Trainer Center and Wallet are in `documentation/design/ux/` (README has shared rules and the server-code → text table). Needs from ENG: purchase status push/poll, capture chance band from the server (5–24/25–49/50–74/75–95), wallet recent-activity feed (20), a string table for `ux.*` keys. Never show a BE→PHP figure (Q-E1). Harvest: hold 1.5 s, Cancel default focus, same idempotency key on retry.
- **2026-12-21 (D-DES-017):** NPC Tamer configs now use your `aggressive`/`defensive`/`elemental` (Scout aggressive, Angler and Prospector defensive, Warden elemental). I re-ran them on `tools/balance_sim` via a read-only DES script (`documentation/design/balance/npc/engine_check.ts`): Warden 42–57 % player win at level parity, level-sensitive (25/50/73 % at L7/8/9). Suggestion for ENG-009: let the sim CLI take a profile per side and a reserve/formation list so DES can run party-size sweeps on the engine.
- **2026-12-21 (D-DES-016):** the director approved `player_party_cap` 3 for NPC Tamer and challenger battles. Please add the field in R-DES-006 and enforce it server-side.
- **2026-12-21 (DES-009):** `data/habitats/{hab_dense_forest,hab_river_lake,hab_cave}.json` are in; `npm run validate:data` = 54 files, 0 errors, 5 intended warnings. **R-DES-006 content:** `documentation/design/world/vs1_region.md` §5 gives 4 NPC Tamer battle configurations (roster with species, level, slot, equipped card ids; `player_party_cap` 3; `ai_profile` `ai_simple`/`ai_tactical`; trigger; rewards) plus 2 POIs and the region (96×64 tiles, Cave Gate unlock). Formation is free, there are no row roles. Challenger results are DES-sim only; re-check on ENG-009. Party cap and Q-W1 are undecided (KI-DES-020, Q-W1).
- **2026-12-21 (D-DES-014):** the director approved the BC reward structure (`bc_rewards_analysis.md` §4). **R-DES-007 is now approved work:** species field `bc_yield`, one-time reward entries (first defeat, first capture, discovery), and BC gap damping (free to gap 5, −10 points per level, floor 25 %, repeat BC and drop chance only) as server config. Amounts are still TBD; DES will write data once the schema exists.
- **2026-12-21 (director review 2):** (1) **EXP rule A is final for now:** split among surviving participants; edge cases and vectors are in `combat_rules.md` CR-18 X1–X12, N14–N15, T-EXP-4…9 (use them in ENG-008; N14 level-capped survivors count in N is a PROPOSED default). B and C are not to be built. (2) **Round-40 + HP % tie-break is only a candidate** (KI-DES-012): please keep the limit and tie-break behind a config flag, default off, until the director approves. (3) **R-DES-006:** challenger/NPC battle-configuration schema (roster, levels, rows, equipped cards, AI profile, party size), plus POI/NPC/region schemas (R-ENG-005). (4) **R-DES-007** (after approval): species `bc_yield`, one-time BC reward entries. (5) Economy/duration/BC analyses are in `documentation/design/` (`economy_progression_impact.md`, `combat_duration_analysis.md`, `bc_rewards_analysis.md`); the decision summary is `progression_decision_summary.md`. No data value changed. (6) For ENG-009: export per-fight damage, heals, hits, rounds and participants; `balance/review_runs.py` shows the metrics DES used.
- **2026-12-21 (progression review):** `documentation/design/progression_balance_review.md`, no data or rule changed. For ENG-008/009: (1) a stalemate rule is still undecided; recommended P: round 40, higher total HP % wins, exact tie = draw (needs director approval, will become a CR rule and test vectors); (2) for ENG-009 please export per-fight rounds, HP lost and who was a participant/survivor, and support EXP rules as config (A survivors / B participants / C whole party) so the director can switch; (3) `balance/review_runs.py` commands in the review §9 are the comparison baseline. Heal and stats are unchanged from H-DES-0013.
- **2026-12-21 (DES-007):** `data/beasts/beast_ph_01…08.json` and `data/combat/params.json` are in and validate (51 files, 0 errors; 9 warnings are habitat IDs `hab_dense_forest`, `hab_river_lake`, `hab_cave`, which DES-009 creates). **Decision wanted before ENG-008 builds the battle loop:** there is no stalemate rule (KI-DES-012); sim shows tank+healer teams that never finish. PROPOSED round cap (~40, then more HP % wins) is not in `combat_rules.md` yet. **`documentation/design/balance/proto_sim.py` is a DES prototype, NOT `tools/balance_sim`**: independent Python, own AI, `random` not PCG streams. R-DES-002 stays open: when ENG-009 exists, re-run the `balance/report.md` commands on it and compare. Heal cards changed to 10/15/8 % (data only). Battle EXP uses `exp_yield` 100/180/300 with the unchanged formula (`exp_divisor` 5).
- **2026-12-21 (DES-001):** `data/elements/attack_table.json` is on `main` (validates, no reciprocity warnings). All 12 elements, GDD §7.4 with E1-E9 applied (PROPOSED, Q-C1; client approval pending). Matrix cells are `matrix[attacker][defender]`; `none` cards are always 100 and are not in the table. Test vectors: `elements.md` §6 and `combat_rules.md` CR-09. UI strings (PROPOSED keys `elem.hint.*`, `elem.tip.*`): `elements.md` §5, for ENG-011. If the client rejects a fix, only two cells change per fix (`elements.md` §4).
- **2026-12-21 (DES-003):** `data/economy/`, `data/skus/`, `data/items/` are on `main` and validate (41 files, 0 errors, 5 intended warnings). **R-ENG-004 done** (`fee_bps` 1000, `min_gross_centavos` 100000). Unset on purpose, do not default: `conversion.be_to_php`, `referral.commission_basis`/`payout_currency`/`settlement_days`/`withdrawal_threshold_centavos` (all `null`). Your "basis = price paid" interim must live in code or config you own, not in DES data. Healing Potion heal 30% is PROPOSED. Worked examples in centavos: `documentation/design/economy_config.md` §4 (usable as test vectors). Capsule item/price comes with DES-008.
- **2026-12-21 (DES-006):** `data/cards/` (25 files incl. `card_basic_attack`) and `data/statuses/` (6) pass `npm run validate:data` (31 files). **R-ENG-002:** sample cards delivered; beast/habitat files come with DES-007/DES-009. **R-DES-005:** card files have no clip; please add an optional `clip` (`attack`/`cast`) or tell DES the rule (interim: `cards.md` §3). **Defend** is an action with no card file (CR-06). `status_burn` exists but no VS-1 card applies it. Power curve and value check: `cards.md` §1, §4 (heuristic, PROPOSED). Next DES: DES-003 economy config and DES-001 attack table (now unblocked by your schemas).
- **2026-12-21 (DES-005b):** briefs and art counts delivered to ART (no data change). **R-DES-004:** Defend has no animation clip; PROPOSED presentation is a guard VFX over `idle`, not a 7th clip. Each Beast has 3 card concepts (24 total) with clip use `attack` or `cast`, for the battle event player (ENG-011). DES-001/003 wait for schemas in `data/_schema/` (ENG-002).
- **2026-12-21 (DES-005a):** roster `documentation/design/vs1_roster.md`: IDs `beast_ph_01`–`08` are permanent content IDs. Elements in use: Flora ×2, Terra, Venom, Aqua, Volt, Mecha, Arcane. Rarity 4 Common / 3 Rare / 1 Epic. Good test teams for ENG-008/009: starters (Flora/Terra/Venom cycle) and the §5 matchup table. Volt/Arcane habitats depend on Q-W1 (D-25); no schema change.
- **2026-12-21 (DES-002, DES-004, `main` created):**
  - `main` exists at `4bb15f2` (D-DES-006). Your branch has a separate baseline root commit (KI-ENG-005): rebase or merge onto `main`.
  - **R-ENG-003 answered:** `documentation/design/combat_rules.md` CR-10. Order: base → attack_mod → variance → Empower → Guard → Defend → one final `max(1, …)`; floor every step. Vectors D1–D7 in §25. Supersede D-ENG-004.
  - Combat parameters (names suggested): §22. Added details N1–N13 (§23) are PROPOSED (D-DES-005): keep them configurable.
  - **R-ENG-004:** `withdrawal.fee_bps` 1000 and `min_gross_centavos` 100000 go into DES-003; `be_to_php` and referral basis stay unset.
  - **Q-P2 interim (D-DES-004):** a refunded taming is recorded + flagged for review; never change the Beast or harvested BE automatically.
  - Question log with interims: `documentation/design/client_questions.md`.
  - DES-001 and DES-003 will be written when your schemas (ENG-002) are on `main`.
- Update (H-ART-0012): API auth to GameLabStudio works (this session). Style guide v0.1: `documentation/art/style_guide.md`; no engine impact yet. Element accent hexes in §5 are PROPOSED and can feed `vfx/` and icon tints once approved. Raw generations are still uncommitted pending the R-ART-002 `art_source/` LFS decision.

## 4. Log
### H-ENG-0053 — 2026-12-21 — Android capture pack built (ENG-023, D-ENG-046) — NOT run on a device
- Debug APK `com.hirayawildlands.devicecapture` with a hub: battle/VFX capture, real BattleScreen layout + ruler (1.2/1.5 cm), real formation screens. SHA-256 and build commit in `documentation/review/android_capture_pack/BUILD_RECORD.md`; steps in `documentation/runbooks/android_capture_pack.md`. ART/DES: the ruler photo and the smallest Back/Mid/Front Beast height in mm are what you need from the phone; Beasts 03–08 show as placeholder boxes. No Android approval is claimed.
### H-ENG-0052 — 2026-12-21 — Phone layout pass, emulated (D-ENG-045)
- Fixed the battle screen size-0 root, compacted the battle HUD, moved the inspection panel off the action band, fitted the confirmation/editor/world to a 20:9 canvas and the safe area. No scale/row-factor/spacing change; k = 1.0 now fits on the 1640×720 emulation (CALCULATED Back ≈ 1.22 cm, not measured, the 1.2 cm requirement is NOT claimed as passed). Screens in `documentation/review/phone_layout/` (before/after, both resolutions; purple boxes = Beasts without approved art).
- Open for you: R-ENG-015 (DES, ART): Mid sprite covers the Back HP bar and label (A3.3), needs a pitch/stagger decision. R-ENG-014 / KI-ENG-046 unchanged; no reason text was renamed. Verified: GdUnit4 159 cases (3 new layout tests), server tests, e2e wild/npc/poi at both sizes. NOT done: Redmi 14C measurement, Android capture pack (next).
### H-ENG-0051 — 2026-12-21 — Web ▶ ▼ ▲ glyphs fixed (KI-ENG-039, D-ENG-044)
- Bundled `client/assets/fonts/ui_symbols.ttf` (DejaVu Sans subset, licence row in `_licenses.md`; ART: please keep the row when editing the file) as fallback of the default UI font via the `UiFonts` autoload. No text or art changed. `validate_assets` now accepts `fonts/*.ttf` with a licence row.
- Verified: Web export in Chromium before (boxes) and after (glyphs) in `documentation/review/web_glyphs/`; GdUnit4 156 cases pass; `validate:assets` 0 errors. NOT done: device check, final UI font choice (ART/DES).
### H-ENG-0050 — 2026-12-21 — Minimal world scene hosting the formation and pre-battle flow (KI-ENG-040, D-ENG-043)
- Client: `world_scene.gd` (placeholder grid, steps, NPC/POI interact, Resume encounter) is now the post-login scene; `realtime_client.gd` sends/receives world and `encounter_start` messages; the approved formation rules, U2 disclosure, correction confirmation and the retry contract are unchanged. No messages renamed (R-ENG-014 / KI-ENG-046 remain with DES).
- Verified: GdUnit4 154 cases pass; server 438 tests pass incl. a real-gateway encounter-flow test; real-server Godot e2e for wild, NPC and POI passes; screenshots in `documentation/review/world_flow/`. NOT done: phone/Redmi 14C checks, final art, terrain, KI-ENG-039 (next).
### H-ENG-0049 — 2026-12-21 — Client formation selection and pre-battle confirmation (KI-ENG-041/044, D-ENG-042)
- Task: director authorised the client screens after the server review. Server: `setup` view carries `setup{...}` and is redacted for Q-FM4/U2 (`server/packages/battle/src/service.ts`). Client: `client/src/battle/formation_model.gd`, `client/src/ui/formation_screen.gd`, `client/src/battle/prebattle_flow.gd`, `client/src/net/realtime_client.gd` (open/confirm/cancel, retry contract), `client/src/net/api_client.gd`, `battle_screen.gd` (ignores `setup` views), demo scene `client/scenes/formation_demo.tscn`. Retry contract documented in `documentation/runbooks/client_retry_contract.md`.
- Verified: `npm run check` 436 tests pass (+1 todo); GdUnit4 148 cases pass (27 new: model, screen/confirmation/disclosure/U6, flow, retry contract). Screenshots in `documentation/review/formation/` (container render, not device).
- NOT done: hosting the screens in a world scene (KI-ENG-040/041), phone/Redmi 14C layout and touch checks, final copy/localisation, Web glyph fix (KI-ENG-039), APK checksum/instructions, any physical Android approval.
- Next: world scene host (move + encounter + these screens) or the Web glyph fix, as the director chooses.
### H-ENG-0048 — 2026-12-21 — Idempotent battle resolution and settlement (D-ENG-041)
- Review of the battle-end path for the director: gap found and fixed (see D-ENG-041). Files: migration `server/db/migrations/0015_battle_settlements.sql`, `server/packages/battle/src/service.ts` (`ended`, `replayed`, `command`), tests `server/tests/battle_settlement.test.ts` (6 new), `server/tests/battle.test.ts` (1 changed), `server/tests/encounter_persistence.test.ts` (settlement assertions).
- Verified: `npm run check` 434 tests pass (+1 todo); CI (server, handoff, Godot client) green on 2203c02. Tests cover lost-response retry (also after a service restart), 6 simultaneous duplicate final commands, EXP paid once, capture Beast once, idle-timeout settle once, concurrent harvest with one key (1 harvest, 1 ledger_be row, ledger reconciles), migration 0015 applied on a database at 0014 with existing ended/expired battles.
- NOT done: client formation/confirmation screens (KI-ENG-041/044); Q-FM4; Web glyph fix; Android evidence.
- Next: client formation + pre-battle confirmation screens.
### H-ENG-0047 — 2026-12-21 — U1 encounter persistence on the server (D-ENG-040)
- Task: director/DES: cancelling a wild habitat encounter's setup must return the SAME encounter to Pending (no reroll). Done: migration `0014_encounter_persistence.sql` (phase pending/setup, habitat, status expired), `BattleService.open/cancel/confirm/expireIdle`, `WorldService.step` (pending encounter holds no new check, counters unchanged; zone exit / 10 min / NPC-POI start expire it; spacing applies after expiry), gateway `battle_open` -> `battle_opened`, `battle_cancelled {persisted}`; Save lock only while active.
- Verified: `npm run check` 428 tests pass (+1 todo), incl. 10 new tests in `server/tests/encounter_persistence.test.ts` (same id/seed/attributes, no counter change, zone-exit expiry + spacing, 10-minute expiry (sweep and step), one unresolved per account, duplicate confirm idempotent, reconnection in pending/setup, win/flee/loss resolution, POI start expiry).
- NOT done: client formation/confirmation screens (KI-ENG-041/044); Q-FM4 enemy disclosure; Web glyph fix; Android device evidence.
- Next: client formation + pre-battle confirmation screens using `battle_open/confirm/cancel`.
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
### H-ENG-0041 — 2026-12-21 — VFX corrections C1-C14 implemented; awaiting DES re-review (D-ENG-035)
- Task: director directive "implement DES VFX corrections". Files: `client/src/battle/{battle_event_player,battle_fx,battle_screen,fx_catalog,status_badge(new),vfx_demo}.gd`, tests `battle_corrections_test.gd` (new) + 3 updated, `tools/vfx_fixture.ts` + fixture (battles 4-6 added), server `engine.ts`/`types.ts` + 1 test, docs. More than 3 files: one connected correction set, declared as a split-free exception
- Done and verified: "Use Capsule", Defend vs Guard cues and markers, persistent status strip with the server's turns, Empower two-turn badge, Poison/Burn/Slow/Stun cues, `turn_skipped` text, turn-order bar, "faint" wording (Defeat only for the Tamer), player-side faint (sinks, party panel dimmed "Fainted"), capture without wobble, other wild Beasts leave, no roll/chance/variance text, strength text from `elementMod`, "Guarded/Defending" note from new server flags, ART Terra ring wired, burst capped at 70%, back row no longer clipped, environment hook. GdUnit4 110 cases pass, Vitest 405 pass (new test for the flags), CI see below
- NOT verified: status strip legibility on Android (no device/emulator; criteria not met on paper, KI-ENG-031), Windows/Android performance (container only: 20.3 ms avg, 61 draw calls, up from 41), Terra ring on light ground
- Protocol: `damage` gained `guarded`/`defending` (additive) — DES to confirm; nothing else changed
- Held: other element effects, auras beyond DES's list, idle, sound, capture device, other 6 Beasts, nine combatants
- Next: DES re-review, then fixes
### H-ENG-0039 — 2026-12-21 — VFX review follow-up: regression tests, interruption handling, device checklist (D-ENG-034)
- Task: director items 1-7 after the provisional acceptance. Baseline `3e88240` kept; no server, protocol or rule change
- Changed: `client/src/battle/battle_screen.gd` (batches queue, resent/older batches ignored by `seq`, a snapshot stops running effects and wins), `battle_fx.gd` (`finish_all`, tweens tracked), `vfx_demo.gd` (report shows device, GPU, p95/p99, on screen), `client/test/battle_fx_regression_test.gd` (14 cases), `documentation/runbooks/device_performance_checklist.md`, D-ENG-034, KI-ENG-029 update, KI-ENG-030
- Validated (tests, container): effect timing scales with speed and matches the ART spec within tolerance; presentation runs before the display model changes (a Beast faints while still on the field); effect order inside a card; interrupted animation leaves nothing behind (no effect nodes, shake root and sprites at rest, no later changes); repeated and older batches ignored; back-to-back batches play in order with the same trace as sequential play; every recorded step ends on the server snapshot, including HP, AP, fainted, statuses, rows; capture outcome and caught Beast hidden after resume; server wins when it disagrees with events. GdUnit4 86 cases, 0 failures; `npm run check` passes
- Provisional: the whole VFX look and timing (ART's PROPOSED values), Flora and Terra recipes, row scale, ▲/▼ wording
- Blocked: Windows and Android measurements (no hardware identified: the director must name devices); ART items (requests R-ENG-007); party-size / 3×3 question (R-ENG-008, KI-ENG-030); capture-device visual
- Found by CI after merge: ART's merge put all 8 battlers on `main`, so the screen would have shown all 8 (the loader went by file existence). Fixed with an explicit `BATTLER_SPECIES` list (Sprigdeer, Mudhorn only) in `battle_screen.gd`; adding a species is one line once the gates close
- Not done by design: remaining element effects, status auras, idle animation, sound, settings controls, other six Beasts
- Next: wait for DES and ART reviews, then submit the scoped expansion plan; meanwhile ENG-018 export presets

### H-ENG-0038 — 2026-12-21 — VFX prototype: static battlers and combat effects for Sprigdeer and Mudhorn (director review)
- Task: first visual validation milestone (answers R-ART-010 for two Beasts; ENG-018 number used for this work, exports remain next). Split: a = data export + catalog, b = `BattleFx` + shader, c = screen integration + demo + tests; more than 3 files, as declared
- Changed: `client/src/battle/{fx_catalog,battle_fx,battle_screen,vfx_demo}.gd`, `hit_flash.gdshader`, `client/scenes/vfx_demo.tscn`, `client/src/data/card_fx.json`, `tools/export_client_data/`, `tools/vfx_fixture.ts`, `tools/validate_assets` (accepts ART's shared `vfx/textures/vfx_*.png`, ignores `_pipeline/`), battler `.import` files (mipmaps on, per spec), `client/test/{fx_catalog_test,battle_fx_test}.gd`, `client/test/fixtures/vfx_sequence.json`; ART inputs copied unchanged from ART's branch: 2 battlers, 10 VFX textures, 2 spec docs; review pack `documentation/review/vfx_prototype/`; D-ENG-033; KI-ENG-029
- Verified: GdUnit4 72 cases 0 failures; `npm run check` passes; recording and 9 stills; software-GL benchmark (17 ms/frame, 41 draw calls, peak 11 effect nodes)
- Not done: Windows and Android device performance; 10 element recipes; status auras; idle motion; sound; other six Beasts; capture device (TBD). Awaiting director review before any expansion
- Next: director review; then ENG-018 (exports, on-device checklist, which also yields the device performance numbers)

### H-ENG-0037 — 2026-12-21 — ENG-017: Trainer Center recovery, Healing Potion, Beast Candy use, wallet
- Task: ENG-017 (a: recovery service + data + migration, b: API + wallet read model, c: Godot Wallet screen; more than 3 files, split as declared)
- Changed: `server/packages/collection/src/recovery.ts`, `ledger/src/wallet.ts`, `data/src/items.ts`, migration 0011, `data/economy/recovery.json` + schema + validator entry, `world/src/service.ts` (party skips recovering Beasts), `apps/api/src/{app,main}.ts`, `client/src/ui/wallet_screen.gd`, `client/src/net/api_client.gd`; tests `server/tests/recovery.test.ts`, `client/test/wallet_test.gd`; D-ENG-032; KI-ENG-028
- Verified: `npm run check` (402 Vitest tests, validators 0 errors) and GdUnit4 (55 cases, 0 failures)
- Not done: no Godot Trainer Center screen, no defeat-returns-to-Center, no recovery-end toast, no timer recalculation after a potion, no `payments_disabled` client text
- Next: ENG-018 (Windows + Android exports; on-device checklist; VS-1 build on Vultr), or the Trainer Center screen first

### H-ENG-0036 — 2026-12-21 — ENG-016: progression, equip and harvest
- Task: ENG-016 (a: core progression, b: collection/harvest services + API, c: Godot confirmation screen; more than 3 files in total, split as declared)
- Changed: `server/packages/core/src/progression/`, `collection/src/{service,harvest}.ts`, `battle/src/service.ts` (`BattleEnded.state`), `data/src/harvest_table.ts`, migration 0010, `apps/api/src/{app,main}.ts`, `client/src/net/api_client.gd`, `client/src/ui/{hold_tracker,harvest_screen}.gd`; tests `core/test/progression.test.ts`, `server/tests/progression.test.ts`, `client/test/harvest_test.gd`; D-ENG-031; KI-ENG-026/027
- Verified: `npm run check` (397 Vitest tests, validators 0 errors) and GdUnit4 (49 cases, 0 failures)
- Not done: no wiring of the harvest screen into a scene, no collection/equip screens, no 'type the name' alternative, no harvest feature flag, no healing (ENG-017), EXP at cap (KI-ENG-014)
- Next: ENG-017 (Trainer Center timers, Healing Potion BC, Beast Candy, Wallet screen)

### H-ENG-0035 — 2026-12-21 — ENG-015 follow-up: captured Beasts healed to full (director decision)
- Task: ENG-015 follow-up (2 files)
- Changed: `server/packages/collection/src/service.ts`, `server/tests/collection.test.ts`; D-ENG-030; KI-ENG-025
- Why: the director chose "heal to full"
- Verified: the capture test now captures a 1 HP wild Beast and checks HP equals max HP; `npm run check` passes
- Not done: unchanged from H-ENG-0034
- Next: ENG-016

### H-ENG-0034 — 2026-12-21 — ENG-015: capture to collection, taming, the initial Beast
- Task: ENG-015 (one task: catalogue + capture hook + routes; 9 files plus tests and docs)
- Changed: `server/packages/data/src/game_catalog.ts`, `server/packages/collection/src/*` (new), `server/packages/core/src/combat/types.ts` (`starter?`), `server/apps/api/src/{app,main}.ts`, `server/apps/realtime/src/main.ts`, `server/db/migrations/0009_capture.sql`, test `server/tests/collection.test.ts`; D-ENG-029; KI-ENG-013 resolved, KI-ENG-025; implementation_status; TECHNICAL_ARCHITECTURE
- Why: ENG-015; the loop create Tamer → starter → capture → tame → battle needs Beast data on the server
- Verified: `npm run check` on PostgreSQL 16.16 passes (typecheck, validate_data 61 files 0 errors, validate_assets, 382 Vitest tests). End to end over HTTP with the sandbox provider: starters listed from the Beast files, a non-starter target refused, the ₱300 starter arrives tamed at level 1 with engine HP, a second starter refused, a real wild battle ended by capsules creates a `captured` Beast once (retry creates none), taming costs the rarity price (₱300 Common) and flips it to `tamed`, a tamed Beast cannot be tamed again, nobody sees or tames another Tamer's Beast, a wild battle with no capture adds nothing
- Not done: no Godot screens for starter pick, collection or taming; no release (Q-B2), no guided first battle; a captured Beast keeps its battle HP and nothing heals it yet (ENG-017); battle EXP is still not applied (ENG-016); the real payment provider is still not chosen (Q-P1)
- Next: ENG-016

### H-ENG-0033 — 2026-12-21 — ENG-014: NPC Tamers and discovery points
- Task: ENG-014 (a: npc/poi schemas, data, validator, core rules; b: migration 0008, WorldService, battle-end hook, gateway; about 20 files over two sub-tasks, mostly tests and data)
- Changed: `data/_schema/{npc,poi}.schema.json`, `common.schema.json`, `data/npcs/*`, `data/pois/*`, `tools/validate_data/validate.ts`, `server/packages/core/src/encounter/{types,rules,npc}.ts`, `server/packages/world/src/service.ts`, `server/packages/battle/src/service.ts` (`onEnd`, `context`), `server/packages/data/src/world_data.ts`, `server/apps/realtime/src/{protocol,gateway,main}.ts`, `server/db/migrations/0008_world_content.sql`, tests `server/packages/core/test/npc.test.ts`, `server/tests/{npc,world}.test.ts`, `tools/validate_data/test/npc.test.ts`; D-ENG-028; KI-ENG-024; implementation_status; TECHNICAL_ARCHITECTURE §6
- Why: ENG-014; the four NPC Tamers and two discovery points of `vs1_region.md` must run on the server, with the Warden opening the Cave Gate
- Verified: `npm run check` on PostgreSQL 16.16 passes (typecheck, validate_data 61 files 0 errors, validate_assets, 377 Vitest tests). Sight cone widths, range, walls and gates, patrol loop, rematch rules, flag locks; DB: Scout challenges on sight with its two-Beast team, no flee or capture, NPC tiles block movement, no sight from behind, from 6 tiles or without a healthy Beast, a win records the rematch (24 h) and a loss does not, the Warden is once per account and its win opens the Cave Gate and unlocks the Hollow (real battles played to victory), Eel Pool is Sparkeel L7 capturable and is used up unless the Tamer flees, expired idle battles leave no record; socket flow for `npc_interact`, `poi_interact`, `world_resume`
- Not done: no BC rewards for NPC wins and no discovery BC bonus (amounts TBD); no quest engine (R-DES-008); no Godot NPC, dialogue or POI presentation; positions are placeholders; EXP not applied to Beasts; NPC party is the first healthy Beasts (no choice)
- Next: ENG-015

### H-ENG-0032 — 2026-12-21 — ENG-013: overworld server — step validation, habitat checks with pity, encounter start
- Task: ENG-013 (a: core encounter rules + region schema/data + loader + validator; b: migration 0007, WorldService, gateway; about 18 files over two sub-tasks, mostly tests and data)
- Changed: `server/packages/core/src/encounter/*`, `server/packages/world/src/*`, `server/packages/data/src/world_data.ts`, `server/apps/realtime/src/{protocol,gateway,main}.ts`, `server/apps/api/src/main.ts` (new Tamers spawn at the region's spawn tile), `server/db/migrations/0007_tamer_world.sql`, `data/_schema/{region.schema.json,common.schema.json,README.md}`, `data/regions/region_ph_01.json`, `tools/validate_data/validate.ts`, tests `server/packages/core/test/encounter.test.ts`, `server/tests/world.test.ts`, `tools/validate_data/test/region.test.ts`; D-ENG-027; KI-ENG-021…023; implementation_status; TECHNICAL_ARCHITECTURE §6
- Why: ENG-013; the server must own movement and encounters so the client cannot speed-hack or re-roll them
- Verified: `npm run check` on PostgreSQL 16.16 passes (typecheck, validate_data 55 files 0 errors, validate_assets, 351 Vitest tests). Rules: 4-direction steps, walls, gate opens only with the flag, step-rate bucket, no check in the first 4 steps, 10 % + 3 % per failed check, reset on a hit, cap 100, rarity → species → level shares match the habitat files (forest 80/20, cave 55/37/8, levels in range), 9.2 steps per encounter over 200,000 steps (matches DES), same seed gives the same encounter. DB/gateway: position saved, rejected moves leave it, speed burst cut to 4, wild battle starts from the pool and locks movement (`in_battle`), 2 s immunity and quiet period after a battle, capsules and HP carried into the battle, full WebSocket flow including `encounter_start` and `battle_resume`
- Not done: no Godot overworld (map, movement, encounter cue); the region layout is an ENG placeholder (KI-ENG-021); no party choice or formation table (KI-ENG-022); battle results are not applied to Beasts yet; nothing sets `flag_ph_warden_defeated`; POIs, NPC sight, rematch flags (ENG-014); `docker compose` still never run
- Next: ENG-014

### H-ENG-0031 — 2026-12-21 — ENG-012: tools/validate_assets and answers to the [ENG] items
- Task: ENG-012 (a: validator core, b: rig + import checks; 12 files over two sub-tasks, mostly tests)
- Changed: `tools/validate_assets/{png,validate,rigs,imports,cli}.ts`, tests `tools/validate_assets/test/*` and a rig scene saved by Godot (`test/fixtures/beast_ph_99__rig.tscn`), `package.json` (`validate:assets`, added to `check`); D-ENG-026; KI-ENG-020; implementation_status
- Why: ENG-012; ART production should get a precise pass/fail list from day one, before the first real asset lands
- Verified: `npm run check` on PostgreSQL 16.16 passes (typecheck, validate_data, validate_assets, all tests); 21 new tests: PNG reader on all row filters, every naming/size/padding/license/placeholder rule, a real Godot-written rig accepted and each mutation of it rejected with a clear message, import settings checked and fixed
- Not done: never run on real art (there is none yet); not added to the CI workflow (needs director OK, KI-ENG-020); shadow, recolor shader, TileMap-vs-fill decisions still open; VRAM compression waits for an Android memory measurement
- Next: ENG-013

### H-ENG-0030 — 2026-12-21 — ENG-011: Godot battle screen with placeholder rigs, RealtimeClient, BattleEventPlayer
- Task: ENG-011 (a: RealtimeClient + BattleEventPlayer + fixture; b: BattleScreen + scene + e2e; 12 files over two sub-tasks, mostly tests and the fixture)
- Changed: `client/src/net/realtime_client.gd`, `client/src/battle/{battle_event_player,battle_screen}.gd`, `client/scenes/battle.tscn`, tests `client/test/{realtime_client,battle_event_player,battle_screen}_test.gd`, `client/test/fixtures/battle_sequence.json`, `tools/battle_fixture.ts` (+ Godot `.uid` files); D-ENG-025; KI-ENG-019; implementation_status
- Why: ENG-011; the player needs to see and command the server's battles, and the client must stay presentation-only
- Verified: GdUnit4 37 tests pass (18 new): socket auth/resume/command frames, signal dispatch, backoff reconnect and no-retry codes, command builder, every one of 52 steps of a recorded real battle replays to the server's snapshot, every event has a description, screen shows one button per legal action and sends the right command, target pick step, result + Continue, stale-command resume, resume after reconnect. End to end with the real Godot client (headless): real realtime process + real PostgreSQL, a wild battle played to Victory through `BattleScreen`; the database shows the battle ended with 17 log rows. `npm run check` still green
- Not done: no art, animation or sound; no names or card costs (no client content DB); nothing starts a battle from the game yet, so the scene is not in the boot flow; no phone/touch layout check and no screenshot; fixture lacks switch/reposition/dot/defend/capture/flee events (hand-written tests cover them); PvP
- Next: ENG-012

### H-ENG-0029 — 2026-12-21 — ENG-010: battle rooms, snapshots per action, WebSocket gateway
- Task: ENG-010 (a: battle service + migration, b: WebSocket gateway; 8 files over two sub-tasks plus package files `package.json`/`package-lock.json`/`compose.yaml` for the `ws` dependency and the realtime secret)
- Changed: `server/db/migrations/0006_battles.sql`; `server/packages/battle/src/{service,index}.ts`; `server/apps/realtime/src/{protocol,gateway,main}.ts`; tests `server/tests/{battle,realtime}.test.ts`; `package.json`, `package-lock.json` (new dependency `ws` 8.23.4, dev `@types/ws`); `compose.yaml` (realtime gets `ACCESS_TOKEN_SECRET`); D-ENG-024; KI-ENG-017/018; implementation_status; TECHNICAL_ARCHITECTURE note
- Why: ENG-010; the server must own battle state, survive disconnects and replay exactly before any client battle screen
- Verified: `npm run check` on PostgreSQL 16.16, three full runs: 299 tests pass (24 new). Battle service: start with AI turns, command, stale/illegal rejections write nothing, owner-only access, one live battle per account, two simultaneous commands (one wins, one `stale_command`), log has contiguous seq and replays to exactly the stored state, wild battle idle 10 min ends as fled while NPC stays, log cannot be updated or deleted by the app role. Gateway on a real socket: auth timeout, bad token, revoked session, resume none/state, command events, error replies keep the connection, other player's battle, reconnect + replaced connection, flood close, a whole battle over the socket. The real realtime process was started against a migrated database: `/health` ok and a bad token is closed with 4003
- Also: D-DES-016 (NPC battles: player brings at most 3 Beasts) is now enforced in `createBattle` (`NPC_PLAYER_PARTY_CAP`)
- Not done: PvP rooms and timers; results (EXP, capture, BE) are not written to Beasts; nothing starts battles yet; no Godot client; not run in Docker; token expiry is checked only at connect (KI-ENG-017/018)
- Next: ENG-011

### H-ENG-0028 — 2026-12-21 — ENG-009b/c: combat data loader and `tools/balance_sim`
- Task: ENG-009b/c (loader, then simulator; one report because they are one tool)
- Changed: `server/packages/data/src/{combat_data,index}.ts`, `server/packages/data/test/combat_data.test.ts`, `tools/balance_sim/{sim,cli}.ts`, `tools/balance_sim/test/sim.test.ts`; D-ENG-023; KI-DES-014 note; implementation_status. (6 files across two sub-tasks: 009b = loader + test, 009c = sim, CLI, test)
- Why: DES needs numbers from the real engine, not the Python prototype (KI-DES-014)
- Verified: `npm run check` on PostgreSQL 16.16 passes. First runs (seed 1): starters mirror L10 47.0 % / 7.8 rounds (DES Python: 48.8 % / 7.7); caster+tank 07/06/08 mirror 100 % draws at the 60-round cap (confirms KI-DES-012, a rules gap, not a bug); 04/05/06 mirror 54.7 %; forest 01/03/08 mirror 43.0 % with 20 % draws; 1v1 matrix at L10 shows the same near-deterministic pattern as the Python one (07 strongest 90 %, 01 weakest 14 %)
- Not done: no element-edge study (KI-DES-013 re-run), no challenger preset, no per-card usage statistics, single process; the AI is one heuristic (aggressive) on both sides by default, so results measure that AI, not human play
- Next: ENG-010

### H-ENG-0027 — 2026-12-21 — ENG-009a: battle AI profiles (aggressive, defensive, elemental)
- Task: ENG-009a (ENG-009 split: a = AI, b = data loader + balance sim, so each stays within 3 files)
- Changed: `server/packages/core/src/combat/ai.ts` (new), `engine.ts` (exports `percents`, `autoTargets`), `combat/index.ts`; test `server/packages/core/test/combat_ai.test.ts`; D-ENG-022; KI-ENG-016 note; implementation_status
- Why: wild and NPC sides need a legal, deterministic opponent before rooms (ENG-010) and the balance sim (ENG-009b)
- Affects: DES — AI values are PROPOSED heuristics from `cards.md` §4; they will be tuned with the sim. ART — none
- Verified: `npm run check` on PostgreSQL 16.16 (typecheck, validate:data, all tests). New tests: per-profile choices, never flee/switch/reposition/capsule, only the `ai` stream, no input mutation, 81 AI-vs-AI games with no rejected command, same seed = same battle
- Not done: no loader from `/data` and no balance sim (ENG-009b); the AI does not plan beyond the current turn; wild second-Beast logic is not part of the AI
- Next: ENG-009b

### H-ENG-0026 — 2026-12-21 — ENG-008: combat engine (pure, deterministic, DES rules CR-01…CR-23)
- Task: ENG-008 (core engine + tests; 5 source/test groups in one package because rules, RNG and tests are one unit)
- Changed: `server/packages/core/src/combat/{types,rng,formulas,engine,index}.ts`, `server/packages/core/src/index.ts`, tests `server/packages/core/test/{combat_helpers,combat_formulas,combat_engine}.test.ts`; D-ENG-021; KI-ENG-014…016; implementation_status; TECHNICAL_ARCHITECTURE §5 note
- Why: ENG-008; the server-authoritative rules must exist and replay exactly before AI, rooms or any client battle screen
- Affects: DES — KI-ENG-014 (EXP at the level cap) and KI-ENG-015 (replacement choice) need an answer; the engine applied the spec's X1–X12 edge cases; ART — none
- Verified: `npm run check` with real PostgreSQL 16.16: typecheck clean, validate:data 0 errors, 255 tests pass (87 new). Covered: DES vectors T-DMG D1–D7, T-ELM-1, T-STS-1/2/3, T-ORD-1/2, T-AP-1, T-CAP-1…5, T-EXP-1…3 and X1/X3/X5/X7/X9, T-LVL-1, N12, T-CD-1, T-HEAL-1, replacement (N1), Defend timing, Switch, Reposition, flee, capture, rejections (stale seq, not your turn, illegal), no-mutation of input state, same seed + commands = identical states and events, JSON round trip mid-battle. A purity test still forbids clock, `Math.random`, `node:` and IO in `core`
- Not done: no AI (ENG-009); player-choice replacement (auto first-in-party, KI-ENG-015); no loader from `/data` (tests read files directly); no round limit (D-DES-012 pending); no PvP timers; no Godot battle screen; `GameCatalog` for payments still `NO_BEAST_DATA`; DES X8/N14 (capped Beast share) follows the spec as written
- Next: ENG-009 (AI profiles + balance sim)

### H-ENG-0025 — 2026-12-21 — ENG-007: payments package, sandbox provider, purchases and webhook flow
- Task: ENG-007
- Changed: `server/db/migrations/0005_purchases.sql`; `server/packages/payments/src/*`, `server/packages/data/src/skus.ts`; `server/apps/api/src/{app,main}.ts` (routes, wiring); `compose.yaml`, `Dockerfile`, `.dockerignore` (`data/` now in the image), `.env.example` (`SANDBOX_WEBHOOK_SECRET`, `SANDBOX_PAYMENTS`); tests `server/tests/{payments,payments_api}.test.ts`, `migrations.test.ts` and `db_helper.ts` (no longer hard-code four migrations); TECHNICAL_ARCHITECTURE §9; D-ENG-020; KI-ENG-013; R-ENG-006
- Why: ENG-007; purchases are the first real-money path and must be correct before any live provider
- Affects: DES — R-ENG-006: starter and taming sales need Beast data; ART — none
- Verified: `npm run check` with real PostgreSQL 16.16, three runs in a row: typecheck, validate:data 0 errors, 168 tests pass (23 new payments tests, run through the `hiraya_app` role; a deliberate break of the amount check was caught by a test). The real API process was started and walked through: payments_disabled, then enabled, create (35,000 centavos from `data/skus`, client price ignored), sandbox pay, fulfilled. Fixed on the way: a 413 (body too large) was reported as invalid_json after a refactor; caught by the existing test
- Not done: only Beast Candy is sellable until Beast data exists (KI-ENG-013); sandbox only, no live provider (Q-P1); nothing schedules the reconcile job; no referral hook; no refund policy (Q-P2); no Godot purchase screen; the Docker image with `data/` was not built (no Docker)
- Next: ENG-008 (combat engine, DES vectors D1–D7 in `combat_rules.md`)

### H-ENG-0024 — 2026-12-21 — ENG-006b: Godot Login / Register / Tamer creation screens
- Task: ENG-006b (completes ENG-006)
- Changed: `client/src/net/api_client.gd`, `client/src/autoload/session.gd` (autoload `Session`), `client/src/ui/{form_screen,account_hints,login_screen,register_screen,tamer_creation_screen,boot}.gd`, `client/scenes/boot.tscn` (new main scene), `client/project.godot`, tests `client/test/{api_client_test,account_screens_test}.gd`; implementation_status; KI-ENG-012
- Why: ENG-006; a player can now create an account, sign in and create a Tamer from the client
- Affects: ART — the screens use the default Godot theme and `*_ph_NN` placeholder option ids; real Tamer options and a UI theme come from you; DES — nothing new
- Verified: GdUnit4 headless on Godot 4.8-stable: 19 tests pass (smoke 2, ApiClient 9 with a fake transport incl. refresh-and-retry and network failure, screens 8). End to end: a headless Godot script using the real `ApiClient` registered, read `/me`, created a Tamer, got `invalid_credentials` for a wrong password, and recovered from a stale access token by auto-refresh, against the real API on a real PostgreSQL 16.16. The main scene starts headless with no errors
- Not done: nobody has seen it on a screen (KI-ENG-012); default Godot theme and no art; placeholder option ids and a text-only `ready` state (the world scene comes later); no sign-out button outside Tamer creation; no password reset; Android untested
- Next: ENG-007 (payments sandbox) or ENG-008 (combat engine, needs DES vectors D1–D7, already in `combat_rules.md`)

### H-ENG-0023 — 2026-12-21 — ENG-006a: accounts and sessions API
- Task: ENG-006a (006 split: a = server accounts/sessions/Tamer API, b = Godot Login/Register/TamerCreation screens)
- Changed: `server/packages/accounts/src/*` (passwords, tokens, validation, ratelimit, service), `server/apps/api/src/{app,main}.ts`, tests `server/packages/accounts/test/unit.test.ts` and `server/tests/api_auth.test.ts`; `compose.yaml` and `.env.example` (`ACCESS_TOKEN_SECRET`); TECHNICAL_ARCHITECTURE §13; D-ENG-019; KI-ENG-010/011; R-ENG-005
- Why: ENG-006; players need accounts, sessions and a Tamer before anything else can be tied to them
- Affects: DES — please answer R-ENG-005; ART — see R-ENG-005
- Verified: `npm run check` with real PostgreSQL 16.16: typecheck, validate:data 0 errors, 145 tests pass (23 new: password, token, validation and rate-limit units; 11 API integration tests through the `hiraya_app` role covering register, login, refresh rotation and reuse revocation, immediate logout, suspended accounts, Tamer creation, simultaneous duplicate registration, login rate limit)
- Not done: Godot screens (006b); not run in Docker; no password reset, email verification or account deletion; rate limits are in-memory; real appearance options, blocked-name list and start region do not exist (R-ENG-005)

### H-ENG-0022 — 2026-12-21 — Fix: CI flake in DB tests (test helper only)
- Task: ENG-005 follow-up
- Changed: server/tests/db_helper.ts; server/apps/health_server.ts (`startHealthServer` now returns `{server, stop()}` and `stop()` awaits pool shutdown); health.test.ts; ledger.test.ts (pool error handler). Second CI failure on the same push: unhandled `57P01` errors when `DROP DATABASE ... WITH (FORCE)` killed pooled connections still closing
- Why: CI run for `a184567` failed: with 3+ DB test files migrating in parallel, migration 0004's `CREATE ROLE hiraya_app` (cluster-wide, check-then-create) raced ("duplicate key ... pg_authid_rolname_index"). Production is unaffected (one migrate run at a time). Fix: a cluster-wide advisory lock serialises migrations across test files; migration 0004 is NOT edited (checksum rule)
- Affects: none
- Verified: full suite passed 3 times in a row locally with a real database; CI result for the fix is read after the push
- Not done: none

### H-ENG-0021 — 2026-12-21 — ENG-005: ledger package and reconciliation
- Task: dev edge runbook, then ENG-005
- Changed: `documentation/runbooks/dev_edge.md` (runbook, unverified); `server/packages/ledger/src/{ledger,reconcile,reconcile_cli,index}.ts`, `server/packages/ledger/test/ledger.test.ts`; TECHNICAL_ARCHITECTURE §8; decisions D-ENG-018; known_issues KI-ENG-009; implementation_status
- Why: money code must be atomic, idempotent, append-only and never negative before any purchase, harvest or withdrawal exists
- Affects: none for DES/ART
- Verified: `npm run check` with a real PostgreSQL 16.16: typecheck, validate:data (0 errors), 122 tests pass (17 new ledger tests, run through the `hiraya_app` role). Reconcile CLI: exit 0 on a clean DB, 2 on a missing database
- Not done: no feature yet calls the ledger (purchases ENG-007, harvest, withdrawals, referral); reconciliation is not scheduled and does not write `audit_log` (KI-ENG-009); the dev edge runbook has never been run (needs Docker, KI-ENG-006/008); issuance report (GDD §10.6) not built
- Next: ENG-006 accounts and sessions API plus Godot Login/Register/TamerCreation screens

### H-ENG-0020 — 2026-12-21 — Cloudflare dev edge Worker deployed (D-ENG-017)
- Task: director request, option A
- Changed: `deploy/cloudflare/{dev-edge.js,deploy.sh}`; Cloudflare account: new Worker `hiraya-dev-edge` on workers.dev (enabled), nothing else touched
- Why: stable HTTPS dev URL for the Godot client in front of the Compose stack
- Affects: none for DES/ART
- Verified: token valid; Worker `/health` returned 200 `origin_configured:false`; `/api/x` returned 503 `origin_not_configured`; unknown paths 404
- Not done: no tunnel and no origin yet (KI-ENG-008), so no traffic reaches the server; Compose still never started (KI-ENG-006)

### H-ENG-0019 — 2026-12-21 — ENG-004b: Docker Compose stack (not started: no Docker daemon here)
- Task: ENG-004b (completes ENG-004). Touches more than 3 files because it is one deployable unit: `compose.yaml`, `Dockerfile`, `.dockerignore`, `.env.example`, `.gitignore`, `deploy/Caddyfile`, `server/db/init/01_app_role.sh`, `server/apps/health_server.ts`, `server/apps/{api,realtime}/src/main.ts`, `server/tests/health.test.ts`
- Why: GDD/architecture hosting target is Docker Compose (api, realtime, postgres, reverse proxy with TLS) on a Vultr Singapore VPS
- Stack: `postgres:16.16` (init script creates the `hiraya_app` LOGIN role from `HIRAYA_APP_PASSWORD`); one-shot `migrate` (owner role, `server/db/migrate.ts`); `api` and `realtime` (connect as `hiraya_app`, wait for migrate to complete); `proxy` = `caddy:2.10.2-alpine` with automatic TLS (`/api/*` to api, `/ws*` to realtime). Image `node:26.15.1-slim`. Secrets only in an uncommitted `.env` (copy `.env.example`)
- Verified: `docker compose --env-file .env.example config` parses. All three image tags confirmed to exist on Docker Hub. Without Docker I ran the same steps by hand on a local PostgreSQL 16.16: the init script created the role with a password containing quote, double quote and `$`; `migrate.ts` applied 0001–0004 as owner; the api stub then connected as `hiraya_app` and `GET /health` returned 200 `db: ok`, unknown path 404, and a bad login returned 503. `npm run check` with a real DB: typecheck, validate:data, 105 tests pass (3 new health tests)
- Not done: **the containers were never built or started** (no Docker daemon in the ENG container) — the Dockerfile build, healthchecks, the init-script mount and the Caddy routing are unproven until someone runs `docker compose up --build`; no digest pins (KI-ENG-006); no DB backups; no firewall/VPS provisioning; passwords must be URL-safe (KI-ENG-007). Services are stubs: only `/health`
- Next: ENG-005 (ledger package on the new tables, reconciliation job, invariant tests)

### H-ENG-0017 — 2026-12-21 — ENG-004a: database migrations and runner
- Task: ENG-004a (004 split: a = migrations + runner + tests + CI database, b = Docker Compose)
- Changed: server/db/migrations/0001–0004 (.sql), server/db/migrate.ts, server/tests/{db_helper,migrations,schema,ledger}.test.ts; package.json (pg 8.23.1, @types/pg); .github/workflows/ci.yml (Postgres 16 service, REQUIRE_DB=1); TECHNICAL_ARCHITECTURE.md §2, §4.2, §8, §14; decisions D-ENG-015; implementation_status.md
- Why: ENG-004; the ledger and idempotency design of D-ENG-006 now exists in the database
- Affects: DES, ART — none (no data or asset change)
- Verified: `npm run check` with a real PostgreSQL 16.16: typecheck, validate:data, 102 Vitest tests pass (26 DB integration tests: migrations, constraints, idempotency, append-only for owner and app role). Without a database those 24 skip; with REQUIRE_DB=1 and no database they fail. CI green on `main` at `f07cb83`
- Not done: tables for party/formation, quests, world flags, recovery, capture log, harvests, purchases, payment events, withdrawals, referral, battles, audit log, feature flags (each arrives with its feature); reconciliation view/job (ENG-005); Docker Compose (004b); production backup and role-password handling

### H-ENG-0015 — 2026-12-21 — ENG-003: handoff check in CI
- Task: ENG-003
- Changed: tools/check_handoff/{check.ts,cli.ts,test/check.test.ts}; .github/workflows/ci.yml (job `handoff`); package.json (`check:handoff`); TECHNICAL_ARCHITECTURE.md §14; decisions D-ENG-014; implementation_status.md
- Why: handoff README §1 rule 1 — a change to a department's files must come with its handoff file
- Affects: DES, ART — see their H-ENG-0016 entries (CI can now fail a push)
- Verified: 40 Vitest for check_handoff (incl. real temp git repos through the CLI), 76 total pass; run over real history (`b43a356`, `7db0ed2`, `33af46b`, `e1c9334` → `origin/main`): no false positives. CI green on GitHub at d4ce2b0: server, handoff and client jobs
- Not done: per-commit mode (the README says "same commit"; the check is per pushed range); it checks the file changed, not who wrote it or that a log entry was added; no check of handoff file format (4 sections, ID numbering)

### H-ENG-0013 — 2026-12-21 — ENG-002c: entry-type schemas and cross-file checks
- Task: ENG-002c (completes ENG-002)
- Changed: data/_schema/{beast,card,status,habitat,item,sku,combat_params}.schema.json, common.schema.json (id patterns), README.md; tools/validate_data/{validate.ts,ca_values.ts}, test/{helpers.ts,entries.test.ts}; decisions D-ENG-013; implementation_status.md
- Why: R-DES-001 / R-ENG-002; gives DES-005/006/009 a contract
- Affects: DES — see design.md H-ENG-0014. ART — beast `art` IDs must be `<id>__rig/__portrait/__card`
- Verified: `npm run check` — typecheck, `validate:data`, 36 Vitest (30 for the validator) pass on Node 26.15.1. CI green on `main` and the ENG branch at 63ea777 (server and client jobs)
- Not done: POI, NPC Tamer, region and quest schemas; `tools/validate_assets` (ENG-012) does not yet check that art IDs resolve to files; DES has not yet supplied sample data, so the real data sets have only been exercised through test fixtures. Process slip: an earlier commit carried merge-conflict markers in decisions.md/known_issues.md to `main` for about 10 minutes before I fixed them (749ebc8)

### H-ENG-0011 — 2026-12-21 — ENG-002a/b: schemas and data validator on `main`
- Task: ENG-002a (schemas), ENG-002b (validator + CI). Split because each document type is its own schema file; the logic is one change
- Changed: data/_schema/{common,attack_table,economy}.schema.json + README.md; tools/validate_data/{validate.ts,ca_values.ts,cli.ts,test/validate.test.ts}; package.json, tsconfig.json, .github/workflows/ci.yml; TECHNICAL_ARCHITECTURE.md §2/§5; decisions D-ENG-011 (DES damage order adopted, supersedes D-ENG-004), D-ENG-012 (validator and data layout)
- Why: R-DES-001; unblocks DES-001 and DES-003
- Affects: DES — see design.md H-ENG-0012 / README in data/_schema. ART — none
- Ack: DES CR-10 (R-ENG-003 closed, KI-ENG-002 closed); DES D-DES-007 "From DES" block
- Verified: `npm run check` — typecheck, `validate:data`, 21 Vitest tests (15 new) pass on Node 26.15.1; CLI exits 1 on a changed CA value; CI result below
- Not done: schemas for beasts, cards, statuses, habitats, items, SKUs, combat params (ENG-002c); POI/NPC/region/quest schemas (later); Art's [ENG] asset questions; no CI run on this commit yet

### H-ENG-0010 — 2026-12-21 — ENG-001 on `main`; ART and DES handoffs updated
- Task: housekeeping (director: always merge to main; always update the art and design handoffs)
- Changed: documentation/decisions.md (D-ENG-010), documentation/handoff/art.md and design.md (one appended log entry each, same ID), documentation/handoff/engineering.md. Merged `main` (DES + ART work) into the ENG branch twice; no content conflicts beyond the two append-only logs
- Why: director instructions D-ENG-009 and D-ENG-010
- Affects: ART, DES — see their H-ENG-0010 entries
- Ack: DES `4bb15f2` (D-DES-006), ART `e1c9334` (H-ART-0005 note on R-ART-002); D-ENG-004/R-ENG-003 and the asset_spec [ENG] items still to do
- Verified: `npm run check` 6/6 after each merge; CI green on `c13056c`
- Not done: ENG-002; combat-order decision; answers to ART's [ENG] list

### H-ENG-0009 — 2026-12-21 — `main` created; ENG-001 merged to main
- Task: repo housekeeping (director instruction: always merge to main)
- Changed: documentation/decisions.md (D-ENG-009), documentation/known_issues.md, documentation/handoff/engineering.md; history rebased onto `b43a356`, merged with DES's `main` (conflicts only in the two append-only logs; kept both sides)
- Why: director said always merge to `main`; DES had just created `main` (4bb15f2) under the same instruction, so ENG merged into it instead of creating another
- Affects: DES — `main` now has ENG-001 (project structure, `data/_schema/`); DES-001 and DES-003 are unblocked: merge `main` into your branch. ART — your branch has its own root `551728c` with an identical baseline tree: rebase onto `main` (`git rebase --onto origin/main 551728c`), then ART-003 can create `client/assets/`
- Verified: rebase clean; CI result recorded below
- Not done: ENG-002 not started; DES-004 order and ART asset-spec answers not yet acked

### H-ENG-0008 — 2026-12-21 — Session handover
- Task: handover (next session runs on a different model)
- Changed: documentation/handoff/engineering.md
- Why: director is switching the ENG session; resume checklist written in Notes for ENG
- Affects: none (no code or schema change)
- Ack: seen, not yet acted on — DES-004 combat_rules.md (answers R-ENG-003), ART asset_spec v0.1 (answers R-ENG-001, re-opens R-ART-002)
- Verified: branch pushed and in sync with origin; CI last run green at e1cf88c
- Not done: `main` / rebase decision pending; ENG-002 not started; D-ENG-004 not yet superseded

### H-ENG-0007 — 2026-12-21 — ENG-001 green on GitHub; branch histories diverge
- Task: ENG-001 (close-out)
- Changed: documentation/implementation_status.md, documentation/known_issues.md, documentation/handoff/engineering.md
- Why: first CI run passed (run 50735520573: client and server jobs success); found the DES branch has its own baseline root commit
- Affects: DES — ENG-001 is ready to merge once `main` exists; then DES-001/003 can start. ART — none
- Ack: H-DES-0003 (D-DES-004 Q-P2 interim noted for ENG-015/022; KI-DES-001/003 seen)
- Verified: GitHub Actions run 50735520573, both jobs success at e1cf88c
- Not done: `main` not created, no PR opened (KI-ENG-001/005); nothing beyond the skeleton


### H-ENG-0006 — 2026-12-21 — Architecture corrections approved by the director
- Task: setup (director instructions items 2–4)
- Changed: documentation/TECHNICAL_ARCHITECTURE.md, documentation/implementation_status.md, documentation/decisions.md, documentation/known_issues.md
- Why: ledger rows need a per-action idempotency key that allows several entries (D-ENG-006); withdrawal fee/minimum move to economy config (D-ENG-007); damage rounding provisional (D-ENG-004)
- Affects: DES — answer R-ENG-003 (rounding) and include the R-ENG-004 fields in DES-003. ART — none.
- Verified: n/a (documents)
- Not done: none of this is coded yet (ENG-004/005/008/021); D-ENG-004 stays provisional until DES answers


### H-ENG-0005 — 2026-12-21 — ENG-001c: CI runs both suites
- Task: ENG-001c
- Changed: .github/workflows/ci.yml, client/test/smoke_test.gd (+ .uid)
- Why: CI on every push/PR: server typecheck + Vitest; client Godot 4.8-stable + GdUnit4 headless
- Affects: all departments — every push now runs CI
- Verified: both jobs' commands run in a clean copy locally: server 6/6, client 2/2; a failing GdUnit test exits 100. Actions pinned by commit SHA
- Not done: not yet run on GitHub Actions (KI-ENG-004); GdUnit4 not certified for 4.8-stable (KI-ENG-003); `validate_data`/`check_handoff` steps come with ENG-002/003


### H-ENG-0004 — 2026-12-21 — ENG-001b: Node workspace + core purity guard
- Task: ENG-001b
- Changed: package.json, package-lock.json, tsconfig.json, .nvmrc, server/packages/core/src/index.ts, server/packages/core/test/purity.test.ts
- Why: server workspace on pinned Node 26.15.1 (D-ENG-002); a test that fails if core uses Math.random, the clock or IO
- Affects: none
- Verified: `npm ci && npm run check` on Node 26.15.1 — typecheck clean, 6/6 tests pass; adding `Math.random()` to a core file makes the test fail
- Not done: no ESLint rule yet (the test stands in); no per-package package.json (added when a package needs its own deps)


### H-ENG-0003 — 2026-12-21 — ENG-001a: Godot project pinned to 4.8-stable
- Task: ENG-001a (split approved, D-ENG-003)
- Changed: client/project.godot, tools/godot_pins.env, tools/setup_godot.sh, .gitignore, folder skeleton (`.gitkeep`)
- Why: pin the engine (D-02 → D-ENG-001) and give dev and CI one install path
- Affects: ART — open the project only with Godot 4.8-stable; display/texture spec in Notes for ART (answers R-ART-002). DES — none.
- Ack: R-ART-002 answered (ART closes it)
- Verified: setup script downloads and SHA-512-checks the Godot zip, confirms build `4.8.stable.official.6b1d9928d`; `--headless --import` exits 0
- Not done: export templates are pinned but not installed or used (ENG-018); no export presets; no autoloads or scenes

### H-ENG-0002 — 2026-12-21 — Architecture baseline per client direction
- Task: setup
- Changed: documentation/TECHNICAL_ARCHITECTURE.md, documentation/departments/ENGINEERING.md, documentation/implementation_status.md
- Why: client asked for an implementation-ready architecture covering payments, withdrawals, referral and multiplayer
- Affects: ART — assets move to `client/assets/`. DES — economy values go in `data/economy/` (server-only).
- Verified: n/a (documents)
- Not done: D-06 (TypeScript server) is PROPOSED, awaiting approval

### H-ENG-0001 — 2026-12-21 — Handoff file created
- Task: setup
- Changed: documentation/handoff/engineering.md
- Why: department bootstrap
- Affects: none
- Verified: n/a
- Not done: everything; see ENGINEERING.md backlog

### From ART (H-ART-0069, 2026-12-21): enhanced Beast art, anchors and readability
- All 8 Beasts now use enhanced battler/portrait/card (same filenames, new pixel sizes: 01 369x376, 02 582x436, 03 321x436, 04 718x376, 05 509x436, 06 668x436, 07 693x496, 08 337x496). **Re-read `documentation/art/battler_anchor_spec.md`: the anchor table was re-measured** (Sparkeel `ground` x is 0.70, the tail tip; Glimmerbat body 0.60,0.62).
- Stinkbloom masks regenerated for the new battler (`mask_core`, `mask_petals`, 337x496, one connected region); not tested in a shader.
- Scale is open: see `documentation/art/readability/readability_report_v5.md` §3 (mockup base 300 is under DES's 1.5 cm back-row minimum on a phone; native class px x row scale passes but crowds the columns). Needs a DES/ENG decision on base scale and column spacing. No device test has been done.
- The 8 validator warnings (rig/parts) stay until R-ART-011 is accepted (battler.png as final).

### From ART (H-ART-0070, 2026-12-21): scale audit for the base-scale / spacing decision
- Read `documentation/art/readability/scale_audit_v6.md`. ART mockups scale Beasts by 0.714 x native px (base 300); DES's 1.5 cm check assumes 1.0 x native (base 420). Godot viewport is 1920x1080, canvas_items, expand: 1 game px = 1 device px on a 1080-px-tall phone. Phones in the audit are assumptions; no device was used.
- Beast 01 and 05 battler/portrait/card changed in colour only (same pixel sizes and anchors).

### From ART (H-ART-0071, 2026-12-21, at the director's request): VS-1 scale and spacing, please assess feasibility in the real viewport (R-ART-017)
- Files (all under `documentation/art/readability/`): `scale_audit_v6.md` (read first: assumptions, scale chain, reconciliation, overlap causes), `scale_audit_tables_v6.md` + `scale_audit_v6.json` (every Beast x row x 10 configurations), `overlap_audit_v6.json`, `scale_compare_v6.png` (current VS-1 / 3x3 stress / base 420 / base 525), `scale_backrow_true_size_v6.png` (1:1 pixels with a 1.5 cm bar), `readability_sheet_v5.png`, `readability_vs1_desktop_c1_nativescale.png`, `readability_3x3_desktop_stress.png`, `make_v6_scale_audit.py` (re-runnable).
- Headline: the ART mockups scale Beasts by 0.714 x native px (base 300); DES's 1.5 cm check (vfx_review section 6) uses 1.0 x native (base 420). At native scale the Back row is 1.20-1.60 cm (phone A) / 1.30-1.73 cm (DES 6 in phone), but the columns overlap (Sparkeel/Scalewall 24 %, Hoodfang/Scalewall 13 %): about 72 % of the Sparkeel/Scalewall overlap is the mockup's narrow Back-Mid column pitch (221 vs 298 px), and a typical triple needs about 997 px per side at base 420 against 800 px (desktop) / 934 px (Android) available. Nothing was measured on a device; phones are assumptions.
- Director's constraints: approved Beast proportions and silhouettes, size classes S/M/L and the VS-1 three-active-Beast configuration stay; 3x3 is a separate stress test, not approved. ART changes no scale, artwork dimension or spacing until DES and ENG have answered. Sprigdeer and Sparkeel were refined locally (colour/value only) and stay, subject to normal art review.
- **Ask (measurements, not estimates):** px/cm for your emulated 2400x1080 / density 2.625 phone and the audit's reference phones (yours implies about 165 px/cm; the audit used 156 and 144.6); the base scale, row factors and Beast pixel heights per row that the current build actually uses; whether base scale, row factors, column fractions, stagger and safe margins can come from one data table; how overlap and z-order are drawn (plates and status icons above sprites); texture memory, overdraw and Android performance for larger Beasts (battlers up to 718x376 and 693x496; R-ENG-009 device still pending). DES defines the requirements first (R-ART-016).

#### Update H-ART-0072 (ART, 2026-12-21, director): physical reference device = Xiaomi Redmi 14C (R-ART-017)
- The target device is the **Xiaomi Redmi 14C, 8 GB RAM, 6.88 in, 1640x720 native** (this also answers the "name the phone" part of R-ENG-009). Use **the same physical device** for the readability and the performance tests. Do not treat 144.6, 156 or 165 px/cm as Redmi 14C values: they were assumptions (your 2400x1080 / density 2.625 emulation is not this phone either).
- Please **measure and record on the device**: Android display settings (display size, font size, any resolution/density override, refresh rate), native resolution, real density (xdpi/ydpi), landscape window and viewport size, safe-area/cutout insets, Godot stretch mode and aspect as configured and the actual stretch factor, root viewport / visible rect, and the rendered pixel height of each Beast per row (screencap), plus a ruler check in cm. Nominal expectation from the spec (to be confirmed or refuted): stretch factor min(1640/1920, 720/1080) = 0.667, viewport about 2460x1080, about 153.7 game px/cm, 102.5 device px/cm. Checklist in `documentation/art/readability/scale_audit_v6.md` section 8.3.
- Sizes to keep in mind: the screen is only 720 device px tall; VS-1 Back-row Beasts at the current mockup scale would be about 86-115 device px, at native scale about 125-166; 3x3 Back row about 30-40 (all nominal). VS-1 three-active-Beast is the primary benchmark; 3x3 a separate stress test. No scale, spacing or Beast proportion change is authorized. Order: DES defines requirements, ENG validates feasibility, ART then proposes layouts.

#### From ART (H-ART-0073, 2026-12-21): approved VS-1 formation, art direction
- Art direction for the approved formation (3 positions per side, 1 per position, chosen before combat, locked at start, no mid-battle repositioning) is in `documentation/art/vs1_formation_art_direction.md`. P1 stays the primary VS-1 reference; P2 is a future 3x3 stress test only; P3/P4 are not production layouts. No proportion, spacing, scale or dimension change until DES requirements and ENG's Redmi 14C viewport measurements are reconciled.
- Asks: R-ART-017 stays open (measure the Redmi 14C); R-ART-019: confirm the fainted Beast stays in its slot with no fade-out (current VFX spec fades it), and that each slot has room for HP, status icons with turn digits and the default-target highlight; do not add any reposition affordance (drag, swap) to the battle scene.

#### From ART (H-ART-0075, 2026-12-21): VS-1 playtest package visual plan
- Plan files: `documentation/art/playtest_environment_and_world_plan.md`, `playtest_beast_and_card_audit.md`, `playtest_production_schedule.md`. Nothing is produced; no scale/spacing decided; 0 credits.
- Asks: R-ART-022 (confirm the asset spec table in the schedule §1; texture-memory and draw-call budget on the Redmi 14C; import 03-08 and run one proof set once ART delivers it), R-ART-025 (card scene structure and atlas budget), R-ART-006 (environment standards E-1..E-6 still unanswered), and the palette-map shader owner for Tamer recolors. Static-battler idle/hit/faint tint stay code-driven.

#### From ART (H-ART-0076, 2026-12-21): rename "Trainer Center" to "Tamer Center" (director)
- ART documents now say **Tamer Center**. Please update what you own: player-facing strings in the client (`api_client.gd` and screens), server messages, `TECHNICAL_ARCHITECTURE.md`, `departments/ENGINEERING.md`. Keep ids (`trainer_center`, `TrainerCenter`, file names) stable per README §1.5 unless you decide otherwise.

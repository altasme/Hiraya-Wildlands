# ART calibration round 2: reconciled asset inventory, gaps, dependencies and estimate (DRAFT)

Status: **DRAFT FOR DIRECTOR REVIEW. NOT COMMITTED.** Written 2026-12-22 against `main` at `91eaa98`. Audit and proposal only: no scope, rule, artwork, asset, layout or credit change. Approval status is kept **separate** from implementation and verification status (director's shared rule). Evidence is cited as file path or commit; nothing is copied from specifications, only linked.

## 1. How "status" is graded (six levels, each must be true on its own)
| Level | Meaning | Evidence accepted |
|---|---|---|
| S Specified | an authoritative written spec exists | path of the spec |
| C Created | the file exists in the repo | path; `client/assets/` for shippable, `documentation/art/` for mockups and concepts |
| I Imported | Godot import data is committed (`.import`) or an ENG run imported it | `.import` file; `client/assets/**` list below |
| G Integrated | a scene or script of the intended screen loads it | code reference (file:line) |
| R Reviewed | looked at by the named reviewer; **in-engine** review is stated separately from review of the PNG | review file or decision ID |
| D Device-verified | seen or measured on the **physical** Redmi 14C | none exist; emulation is never counted |
**A file in `client/assets/` is "Created", nothing more.** Evidence base: `.import` files under `client/assets` (only Beasts 01 and 02 and the 10 VFX textures have them); `res://assets` references in `client/src` (only `beasts/%s/%s__battler.png`, `vfx/textures/`, `fonts/ui_symbols.ttf` and `environments/battle_default.png`); `implementation_status.md`; ENG review files under `documentation/review/`; `npm run validate:assets` (0 errors, 8 warnings, run today).

## 2. Reconciled inventory
Legend: yes / no / partial / n/a. "Approval" is shown separately.
### 2.1 Beasts
| Asset | S | C | I | G | R | D | Approval | Evidence and notes |
|---|---|---|---|---|---|---|---|---|
| Battlers 01 Sprigdeer, 02 Mudhorn | yes (`battler_anchor_spec.md`, `static_battler_and_vfx_plan.md`) | yes | yes | **yes** | PNG: director; in-engine: ENG/DES VFX review (desktop conditional, Android blocked) | no | director-approved art (D-ART-028 to 031) | `battle_screen.gd:18` `BATTLER_SPECIES` |
| Battlers 03 to 08 | yes | yes | **no** (no `.import`) | **no** (gated by D-ENG-034; ENG shows boxes) | PNG: director; in-engine: **none** | no | director-approved art | `battle_screen.gd:16-18`, D-ENG-034; B-2/B-3 OPEN in DES acceptance |
| Portraits 01 to 08 (512x512) | yes (`asset_spec.md` §4) | yes | 01, 02 only | **no** (no code reference) | PNG only | no | art approved | portrait use in turn bar and collection not built |
| Collection cards 01 to 08 (512x720) | yes (`asset_spec.md` §4) | yes | 01, 02 only | **no** | PNG only | no | art approved | same |
| Stinkbloom masks (`__mask_core`, `__mask_petals`) | partial (plan; ENG shader owner not confirmed) | yes | no | no | composite check only, **shader untested** | no | PROPOSED | R-ART-012 shader part open |
| Rigs / parts / clips | superseded | experiments only (`_pipeline/`) | n/a | n/a | n/a | n/a | not used (D-ART-015) | validator warns 8 times |
### 2.2 Environments, world, NPCs, discovery, Tamer Center
| Asset | S | C | I | G | R | D | Approval | Evidence and notes |
|---|---|---|---|---|---|---|---|---|
| Habitat ground, 3 habitats (placeholder tiles, 2 each) | yes (bible §5, standards, pipeline, DES §5) | **placeholder only** (`_pipeline/placeholder_kit/world`) | in kit only | **no** (world is a 17x9 marker grid, `world_scene.gd`) | no | no | PROPOSED | DES H-1 BLOCKED |
| Painted habitat sets (trees, rocks, props, paths, water, cave pieces) | yes (counts in the playtest plan, PROPOSED) | **none** | no | no | no | no | PROPOSED, not started | |
| Hub, roads, footbridge, signs, props | yes (DES R-ART-021) | none | no | no | no | no | DES answer PROPOSED | |
| Region map (96x64) | partial (DES zone sizes only; tile-level layout N3 is DES's next task) | none | no | no | no | no | PROPOSED | **blocker: tile layout** |
| Player Tamer layers (2 bodies, 3 hairs, 2 outfits) | yes (`asset_spec.md` §5, DES counts) | placeholder rig only (kit) | no | no | no | no | counts PROPOSED | tamer creation UI is a placeholder |
| 4 NPC Tamers incl. Warden, Warden portrait | yes (DES §5a; ART plan §4.1) | none | no | no | no | no | PROPOSED | |
| 2 discovery locations (Eel Pool, Glimmer Hollow) | yes (DES §5a; ART plan §4.2) | none | no | no (P marker) | no | no | PROPOSED | |
| Tamer Center exterior + shop prop | yes (DES, ART plan §4.3) | none | no | no (T marker) | no | no | PROPOSED | name per D-ART-038 |
| Cave Gate (blocked and open) | yes | none | no | no | no | no | PROPOSED | gameplay done server-side |
### 2.3 Battle backgrounds
| Asset | S | C | I | G | R | D | Approval | Evidence |
|---|---|---|---|---|---|---|---|---|
| Concepts A, B, C (forest) | yes | yes, as **concepts** in `documentation/art/concepts/battle_bg` (not in the client) | no | no | director | no | **A approved as visual direction only** | |
| Forest layered final | yes (`battlefield_production_plan.md` §2) | no | no | no | no | no | PROPOSED, credits not approved | |
| River/lake and cave backdrops | yes (DES: 3 backdrops by habitat, D-DES-039) | no | no | no | no | no | PROPOSED | |
| `stage__shadow` | yes | no | no | no | no | no | PROPOSED | |
| `environments/battle_default.png` | referenced by ENG | **file does not exist** (directory absent) | no | code path only | no | no | ENG placeholder | `battle_screen.gd:30`; ENG shows a default dark background |
### 2.4 Combat cards, UI and branding
| Asset | S | C | I | G | R | D | Approval | Evidence |
|---|---|---|---|---|---|---|---|---|
| 24 combat cards + Basic Attack | yes (`cards.md`, DES §12, `card_dock_layout_proposal.md`) | **4 mockup cards on one sheet** (`documentation/art/ui/combat_card_layout_a_v1.png`), 0 production cards | no | no (ENG renders text buttons, `battle_screen.gd:746`) | director: direction only | no | Option A baseline; layout direction approved; rollout NOT approved | compact resting hand PROPOSED |
| Card kit (frame, gem, glyphs, states) | yes (proposal) | no | no | no | no | no | PROPOSED | |
| Status badges | yes (7 x 64 spec) | no files | n/a | implemented by ENG in code (`status_badge.gd`) | DES C1-C14 review | Android blocked | DES C-items verified (D-DES-032) | art spec and ENG code differ in implementation, not in meaning |
| Element, action, currency icons, HP/AP bars, UI skin | yes (`ui_component_spec.md`, inventory) | **mockups only** (generated PNGs) | no | no (default Godot theme + `UiScale`) | director: mockups | no | UI v2 approval as direction not recorded as a decision ID (to confirm) | `client/assets` has no UI skin |
| Formation screen art | yes (`vs1_formation_art_direction.md`) | none | no | ENG FormationScreen uses plain controls | no | no | PROPOSED | |
| Logo | yes | `brand/hiraya__logo_v1.png` (cutout ragged) | no | no reference in client | director | no | brand supplied by client | |
| Fonts | partial (Marcellus/Noto [VERIFY]) | `fonts/ui_symbols.ttf` (ENG's DejaVu subset) | yes | yes (`UiFonts`) | n/a | web glyph test | licence row exists | design fonts unverified |
### 2.5 VFX and animation
| Asset | S | C | I | G | R | D | Approval | Evidence |
|---|---|---|---|---|---|---|---|---|
| 10 tintable VFX textures | yes (`combat_vfx_spec.md`) | yes | yes | **yes** (`battle_fx.gd` `TEX_DIR`) | ENG/DES desktop conditional (D-DES-032) | **Android BLOCKED** | PROVISIONAL (D-ENG-034; expansion not approved) | |
| `vfx_ringground.png` (Terra) | yes | yes | **no `.import`** | yes (`battle_fx.gd`, R-ART-012a) | composite check | no | as above | verify import |
| Element recipes (7 elements) | yes | n/a | n/a | **2 of 7 designed** (Terra burst, Flora swirl, `fx_catalog.gd`); others generic | partial | no | expansion NOT approved (D-ENG-034) | |
| Beast idle, hit, faint | rules only | n/a (static) | n/a | hit flash shader and faint fade/sink exist (ENG) | DES C6/C7 | no | DES rules verified on desktop | not ART files |
| Tamer idle/walk, NPC cues | yes | none | no | no | no | no | PROPOSED | |
**Total picture:** production-grade art exists for the 8 Beasts and the VFX textures only. Of that, 2 battlers and 11 textures are integrated. **Nothing is device-verified.** Everything else in the VS-1 content gate is specified but not created.

## 3. VS-1 content gate: missing assets (against `vs1_content_acceptance.md`)
| Gate row | Missing from ART | Blocked by |
|---|---|---|
| B-2, B-3 (Beast images pass; read at 64 px and by element colour) | the 64 px silhouette and element-colour review was never recorded; validator has 0 errors but 8 warnings that DES may count as failing | ART review task; R-ART-011 |
| H-1, H-3 (walkable region with 3 habitats, hub, bridge, gate; banner and cue) | all habitat, hub, bridge, gate art and zone cue art | DES tile layout N3; ENG standards E-1..E-6 (R-ART-006); credit approval |
| N-1..N-4 (4 NPCs) | 4 NPC overworld sprites, Warden portrait, sight-cone cue | ENG rig and shader owner; credits |
| P-1 (2 POIs) | 2 POI sets with dormant/active states | credits |
| T-1 (Tamer Center) | exterior and shop prop | credits, DES Hub scope (answered) |
| K-3 (every card plays its clip/VFX) | 5 of 7 element recipes are generic; capsule appearance Q-V1 | DES Q-V1; expansion approval |
| X-2, X-4 (Redmi 14C; colour-vision) | device verification; ART colour-vision review of Beasts | ENG device measurements |
| Cards and UI (no single gate row, but part of the package) | 24 cards, card kit, icons, UI skin, formation screen art | DES-1..6, ENG-1..5 |

## 4. Static-battler specification reconciled with D-ART-015
D-ART-015 (director): static battlers plus reusable effects are the VS-1 presentation. Documents that still contradict it (listed, **not edited**; ART owns the first three, ENG the validator):
| Document | Outdated content | Proposed correction (for the director's review) |
|---|---|---|
| `documentation/art/asset_spec.md` §3, §3.1-3.2 | rig scene contract, 6 clips, `__rig.tscn`, `__parts.png` as Beast requirements | add a **Static battler contract** section (`__battler.png` RGBA with 8 px padding; body height by size class S 360, M 420, L 480; anchors from `battler_anchor_spec.md`; `__portrait` 512x512 with 4 px edge; `__card` 512x720; optional masks) and mark rig/parts/clips **superseded, kept as experiments in `_pipeline/`** |
| `documentation/departments/ART.md` §3 and §8 | Beast definition of done around rig and clips; tool wording (KI-ART-006) | static-battler definition of done; GameLabStudio as the production tool |
| `documentation/art/asset_tracker.md` §2 | rows for rigs and clips; Beast 01 "awaiting director review"; per-Beast credits that do not reconcile with 65 total | one row per asset group with the six status levels (the new `status.md`); credits taken from the ledger only |
| `tools/validate_assets/validate.ts:18` `BEAST_FILES` (**ENG**) | requires `rig.tscn`, `parts.png` | make them optional for static battlers; request R-ART-011 (open) |
| `documentation/art/session_handoff.md` | API key still described as a problem (KI-ART-008 is resolved) | retire or rewrite; replaced by the new status file |
| `documentation/art/ui_asset_inventory.md` v0.3 | card art "not decided" | note Option A (D-ART-039) |

## 5. Tamer Center terminology
Director: **Tamer Center** (D-ART-038). Counts of "Trainer Center" text outside ART today (by owner, for the migration list, not edited):
| Owner | Files | Occurrences |
|---|---|---|
| DES | GDD (§2.2 table, §9, others; **client-approved name, needs the director's formal change**), `data/`, `documentation/design/**`, `departments/DESIGN.md` and brief mentions | about 6 + 2 + 55 + 5 |
| ENG | `client/src` (1), `server/packages` (3), `server/db` (migrations; ids and names stay), `TECHNICAL_ARCHITECTURE.md`, `implementation_status.md` | about 12 |
| Historical logs | `decisions.md`, `known_issues.md`, older handoff entries | about 46: **keep** (append-only; history) |
| ART | `documentation/art/**` display text already "Tamer Center" | done; identifiers `trainer_center` stay (README §1.5) |
Rule proposed: display text says "Tamer Center"; identifiers (`trainer_center`, `TrainerCenter`, migration and file names) never change; KI-ART-005 gets an append-only update closing it.

## 6. Dependencies (by owner; each has the question ID where one exists)
| Need | From | ID |
|---|---|---|
| Card interaction rulings: gestures, expansion, target visibility, overlap, resting content, "Foe" row | DES | DES-1..6 (R-ART-023) |
| Real viewport, dock/button/log/hint budget, layer feasibility, animation cost, card scene, BattleScreen constraints | ENG | ENG-1..5 (R-ART-025) |
| Redmi 14C measurements | ENG / device | R-ART-017 |
| Tile-level region layout (N3), display names, Q-V1 capsule | DES | KI/N3, Q-V1 |
| Environment standards E-1..E-6, asset spec table, texture budget, proof-set run | ENG | R-ART-006, R-ART-022 |
| Beasts 03-08 import and display; validator update | ENG | D-ENG-034, R-ART-011 |
| Tamer recolour shader owner | ENG | R-ART-002 item |
| Formation screen flow; faint wording | DES | R-ART-018/019 |
| Credits, proof set, backdrop approval | Director | R-ART-026 |
Needs from ART by others: backdrops, habitat sets, NPC art, layout proposals after measurements, VFX recipe art when expansion is approved.

## 7. Production sequence and credit estimate (updated; **no scope reduced**)
Gated, not scheduled: **Gate 0** DES + ENG answers and Redmi 14C measurements; **Gate 1** proof set accepted by ENG; **Gate 2** cohesion composite; **Gate 3** all Beasts pass on all backdrops in the build. Durations are unmeasured and not estimated.
| Step | Work | Credits (low-high) | Needs approval |
|---|---|---|---|
| 0 | answers, measurements, Beasts 03-08 imported, doc corrections | 0 | none |
| 1 | environment proof set (1 forest chunk) | 6-10 | director |
| 2 | forest set | 14-23 | after Gate 1 |
| 3 | Hub + Tamer Center + common props | 9-15 | after Gate 2 |
| 4 | river/lake set + footbridge + Eel Pool | 22-38 | after Gate 2 |
| 5 | cave set + Cave Gate + Glimmer Hollow | 20-33 | after Gate 2 |
| 6 | player Tamer layers | 30-48 | shader answer |
| 7 | 4 NPC Tamers + Warden portrait | 30-48 | step 6 |
| 8 | 3 battle backdrops + `stage__shadow` (includes the 8-credit request) | 8-14 | director, after scale reconciled |
| 9 | 24 combat cards (Option A) | 0 | DES/ENG rulings, director review of revised proof |
| 10 | UI kit, icons, formation screen art | 0-6 | |
| 11 | Beast validation (import, anchors, contrast, shader, colour-vision) | 0 | ENG |
| 12 | element VFX recipes, capture/hit/faint cues | 0-10 | VFX expansion approval |
| **P0 total** | | **139-245** | |
| Credits left (ledger: 65 of 250 used) | | **185** | |
**Reading:** at the low end P0 fits with 46 spare; at the high end it is 60 short. The earlier text figure "about 150-240" in `playtest_production_schedule.md` §4 does not match this table (139-245); **this table is the corrected figure** (my arithmetic error, to be fixed in the migration). P1 adds 14-36 (menu art, painted card art) and P2 adds 10-25. Ranges are planning figures from `asset_tracker.md`; one measured rate exists (1 credit per image at 1536x1152); real yield per asset is unmeasured until the proof set. Levers (not applied, director's choice): reuse and recolour families, fewer unique props, procedural ground and atmosphere, more credits. **No credit is spent or committed.**

## 8. Findings (new in this round; earlier findings are in the first calibration report)
1. `client/assets/environments/battle_default.png` is loaded by `BattleScreen` (`battle_screen.gd:30`) but does not exist; ENG shows a default dark background. Not an ART delivery yet; the SR-01 forest crop was never shipped to `client/assets`.
2. DES acceptance B-2 says "ART reports all 8 built; not re-run": validator run today is 0 errors, 8 warnings (rig/parts); B-3 (64 px silhouette and element colour) was never reviewed by ART.
3. DES H-1 and ENG both depend on a **tile-level region layout (N3)** that does not exist yet.
4. Only 2 of 7 element VFX recipes are designed in the build (`fx_catalog.gd`); the rest is generic, and expansion is not approved (D-ENG-034).
5. `.import` files exist for 01 and 02 but not for `vfx_ringground.png`; verify in an ENG run.
6. Card art: ENG uses text buttons; the card kit is ART-side only and unbuilt.
7. UI v2 mockup approval as a direction is not recorded under a decision ID (art.md §1 says "not yet approved"); confirm with the director.
8. My own earlier estimate text (150-240) mismatches the schedule table (139-245), corrected above.

## 9. Combat dock (unchanged)
The compact resting-card proposal remains the preferred direction, **not** final. No revised proof and no additional cards until DES resolves DES-1..6, ENG confirms viewport/dock constraints (ENG-1..5) and Redmi 14C measurements exist. The four reference cards, the Option A sheet and the "Foe" row are untouched (`combat_card_layout_a_v1.png`, H-ART-0084).

## 10. Proposed handoff files (drafts, uncommitted)
`documentation/handoff/art/status.md`, `art_to_des.md`, `art_to_eng.md` are written as drafts in the working tree for review. They link to this report instead of copying it. The existing `documentation/handoff/art.md` is **not** modified or removed; migration, README changes and any CI change (`tools/check_handoff`, ENG-owned) wait for the director's review.

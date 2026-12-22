# ART production roadmap toward the playable prototype (H-ART-0105, PROPOSED)

Director direction 2026-12-22: stop holding for concept approvals; produce. The eight selected concepts are the approved visual direction (D-ART-058). Redmi 14C validation (ENG), the B-3 reader test and DES content run **in parallel and do not gate production**. Credits: 32 of 185 Beast-redesign credits spent, **153 left, none committed, none requested by this report**. Approved originals untouched. No VFX expansion. Status words stay separate: *produced* (candidate) / *imported* / *integrated* / *visually reviewed* / *device-verified*.

> **Update (H-ART-0106):** B3 is re-scoped by `environment_proof_scope_v2.md`: Tier 0 forest backdrop stand-in done at 0 credits; Tier 1 = 8 generated images (7 forest-chunk pieces + final forest battle backdrop), quote 8 / expected 10 / max 13 credits, **held by the director pending scope confirmation from DES/ENG**. ENG test package: `ENG_INTEGRATION_PACKAGE_BEASTS_v1.md` (R-ART-031).

## 0. Done this step (Batch 1, 0 credits)
Eight Beasts as production candidates: battler + portrait + card each (24 files) in `production_pilot/batch1/`, preview sheet and README with dimensions, import spec, naming, checklist, limitations. Status: **produced only**. Checks pass (one piece, no islands, padding, class height, no magenta key leak). This covers Priority 1 as candidates. Scalewall's pilot battler stays the reference; its portrait/card are in Batch 1.

## 1. Remaining VS-1 art deliverables (sources: GDD §2.2, `vs1_production_integration_plan.md`, `vs1_credit_estimate_v2.md`)
| Pri | Deliverable | Count | State |
|---|---|---:|---|
| 1 | Beast battlers, portraits, cards | 8 x 3 | **candidates produced (Batch 1)**; need review, import, fixes |
| 1 | Ability card art (Option A kit, 24 cards + Basic Attack) | 25 | layout proved on 4 cards; production needs DES-1..6/ENG-1..5 final rulings; 0 credits |
| 2 | Battle backdrops (forest, river/lake, cave), `stage__shadow` | 3+1 | not started; replaces card placeholders |
| 2 | Ground tiles, paths, decor, props per habitat (forest, river/lake, cave) | ~3 sets | not started (needs proof set, Gate 1) |
| 2 | Hub, Tamer Center exterior, Cave Gate (2 states), footbridge, 2 discovery POIs (Eel Pool, Glimmer Hollow) | ~6 | not started |
| 2 | Player Tamer layers (body, outfit, hair, accessory; 4 directions, idle/walk) | 1 base + options | not started; option counts per DES R-ART-004 |
| 2 | NPC Tamers (3 to 4 incl. challenger/Warden) + Warden portrait, encounter/discovery cues | 4+1 | not started; NPC designs and names DES |
| 3 | Tamer Center interior (if DES wants one), UI kit skin, icons, formation screen art, remaining screen illustrations | per screen inventory | not started |
| 3 | Element VFX, polish | | deferred by the director |

## 2. Production order and batch sizes
| Batch | Contents | Size | Gate to start | Credits (PROPOSED) |
|---|---|---|---|---|
| **B1 (done)** | 8 Beast battler/portrait/card candidates | 24 files | none | 0 |
| **B2** | Beast fixes from ENG import and review (portrait crops, anchors, edge touches, Sparkeel tips); approved-to-replace decisions; per-Beast anchor table | up to 24 files | ENG/director review of B1 | 0 |
| **B3** | Environment proof set (1 forest chunk, 7 images) then **3 battle backdrops + shadow** | 7 + 4 | director approves credits; Gate 1 on proof | 7 to 11, then 8 to 14 |
| **B4** | Forest ground/decor set, Hub, Tamer Center exterior | ~12 | Gate 1 passed, DES tile layout N3 | 23 to 38 (forest 14-23 + hub 9-15) |
| **B5** | River/lake set + bridge + Eel Pool; cave set + Cave Gate + Glimmer Hollow | ~16 | B4 | 42 to 71 |
| **B6** | Player Tamer layers; 4 NPC Tamers + Warden portrait; sight/encounter cues | ~9 sets | ENG recolour-shader owner; DES NPC list | 60 to 96 |
| **B7** | 25 ability cards (Option A kit, composed from existing assets) | 25 | DES-1..6 / ENG-1..5 rulings | 0 |
| **B8** | UI kit, icons, formation and remaining screen art; cohesion review set | per inventory | UiScale (ENG) | 0 to 6 |
Order rationale: Beasts first (done), then backdrops because they unblock both battle presentation and the card backgrounds, then the overworld habitats, then people, then UI. B7 can run any time it is unblocked (no credits).

## 3. Effort and credits
- Credits remaining 153 (Beast redesign money, but the only balance on the ledger; the 185 authorisation was for Beasts, so the director must say these may be used for environment/people).
- Environment, people and UI steps (from `vs1_credit_estimate_v2.md`, excluding VFX step 12): **minimum 140, expected about 188, maximum about 236.** Against 153: minimum leaves 13 spare; **expected short by about 35; maximum short by about 83.** The estimate predates this spend and is unmeasured per image beyond 1 credit/image; the proof set (7 to 11) is the first real yield measurement. Nothing is requested until the proof set has been quoted and approved (as promised).
- Options to close the gap without losing scope (director decides): fewer NPC variants by recolour in the shader, one body base for the Tamer, reuse props across habitats, top up credits, or paint-over by a human artist (not budgeted).
- ART working effort (unmeasured, PROPOSED, in ART sessions): B2 1; B3 2; B4 3; B5 4; B6 4; B7 2; B8 2. About 18 sessions, no calendar dates because the director's sessions are time-boxed; measured replacements follow B3.

## 4. What ENG can integrate immediately
1. **Now, no new ART work:** the eight approved existing Beast files already in `client/assets/beasts/` (ENG import files for 03-08 are committed); extending `BATTLER_SPECIES` beyond 01/02 is an ENG decision (D-ENG-034).
2. **B1 candidates** for comparison via a non-overwriting path (`_candidates`), per R-ART-030 (Scalewall) and now for all eight; replacement only after review.
3. Existing brand, logo, VFX textures, `placeholder_kit`.
Nothing in B1 counts as imported or integrated until ENG says so.

## 5. Dependencies needing DES or ENG decisions
| Owner | Decision | Blocks |
|---|---|---|
| ENG | Import path and loader flag for candidates; accept import spec; anchors rule (per-file fractions) | B1/B2 review |
| ENG | Redmi 14C validation of Scalewall, Back/Mid/Front heights measured (R-ART-017), stage height 599 vs 813/1080 | B3 backdrop scale, B2 sizing |
| ENG | Asset-spec table for world scene (R-ART-022), tile/prop loading path, y-sort, ground tiling method | B4-B5 |
| ENG | Tamer recolour shader owner/schema | B6 |
| ENG | UiScale and card dock rulings (ENG-1..5) | B7, B8 |
| DES | Tile layout N3, habitat/POI list and placement, Tamer option counts (R-ART-004), NPC list, roles, names, challenger/Warden, Tamer Center interior yes/no | B4-B6 |
| DES | Body-height sizing ruling (only if the silhouette-height rule is to change); Q-W1 habitats for Sparkeel/Glimmerbat (affects card backgrounds) | B2, B3 |
| Director | Credit use for environment/people; approve B1 portrait crop style; who paints if a human pass is wanted | B3 onward |

## 6. Expected delivery milestones (relative, gate-driven)
M1 Batch 1 candidates (done) -> M2 B2 fixed set after ENG import feedback -> M3 proof set + backdrops (first playable-looking battle) -> M4 forest + hub (walkable first zone) -> M5 river and cave + POIs (all three habitats) -> M6 Tamer and NPCs (people on the map) -> M7 cards and UI skin (full VS-1 screen set) -> M8 cohesion review. No dates are promised until M3 gives a measured credit yield and session cost.

## 7. Risks that could delay the playable prototype
1. **Credit gap** (about 35 expected, about 83 maximum) stops B3-B6 mid-way; the largest lines are Tamer layers and NPCs.
2. **Environment style mismatch or low yield** at the proof set (not yet tested against Beasts).
3. **Generated-image cleanliness:** the Beast cut-outs are procedural; fine detail noise and edge softness may not hold up on device; a hand pass is unbudgeted.
4. **Layout/scale unresolved** (stage height conflict, Mid covering the Back HP bar R-ENG-015) can force Beast or backdrop rework.
5. **Device unverified:** no Redmi 14C measurements yet; texture memory with 8 Beasts + backdrops + tiles unknown.
6. **DES/ENG decisions late** (NPCs, tile layout, shader, card rulings) idle ART's later batches.
7. **Beast confusion pairs** (Mudhorn/Scalewall, Sailback/Scalewall) remain B-3 risks; a late failure could mean a Beast revision after production.
8. **Repo size:** concept and candidate PNGs add about 90 MB; consider moving large concept folders off `main`.
9. Approval churn: the director asked for selections to be final; further redesign after B2 would cost rework.

## 8. Not done
No production file imported or integrated; no device check; no environment, people or UI assets started; no credits requested; B-3 open; handoff drafts uncommitted.
